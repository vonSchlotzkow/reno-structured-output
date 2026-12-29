"""End-to-end integration test for examples/bundled-release-notes/."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

import pytest

EXAMPLE_SRC = (
    Path(__file__).resolve().parent.parent / "examples" / ("bundled-release-notes")
)


def _venv_bin_dir(venv_path: Path) -> Path:
    return venv_path / ("Scripts" if os.name == "nt" else "bin")


def _run(
    cmd: list[str], *, cwd: Path | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603
        cmd,
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    )


def _init_example_git_repo(repo_dir: Path) -> None:
    def _git(*args: str) -> None:
        _run(["git", "-C", str(repo_dir), *args])

    _git("init")
    _git("config", "user.name", "Example Test")
    _git("config", "user.email", "example@example.com")
    _git("add", ".")
    _git("commit", "-m", "Initial release")
    _git("tag", "v0.1.0")

    upcoming_note = (
        repo_dir / "releasenotes" / "notes" / "upcoming-2222222222222222.yaml"
    )
    upcoming_note.write_text(
        "---\nfixes:\n  - Fix unreleased example note check.\n",
        encoding="utf-8",
    )
    _git("add", ".")
    _git("commit", "-m", "Add upcoming fix note")


def _assert_sdist_and_wheel_notes(sdist: Path, wheel: Path) -> None:
    with tarfile.open(sdist) as tf:
        assert any(n.endswith("resources/release_notes.json") for n in tf.getnames()), (
            f"release_notes.json missing from sdist {sdist}"
        )

    with zipfile.ZipFile(wheel) as zf:
        matches = [
            n for n in zf.namelist() if n.endswith("resources/release_notes.json")
        ]
        assert matches, f"release_notes.json missing from wheel {wheel}"
        bundled = json.loads(zf.read(matches[0]).decode("utf-8"))

    assert "meta" in bundled
    assert "v0.1.0" in bundled.get("relnotes", {})


@pytest.mark.integration
def test_bundled_release_notes_example(tmp_path: Path) -> None:
    assert not (EXAMPLE_SRC / "hatch_build.py").exists(), (
        "Example should use the distributed Hatchling plugin, not hatch_build.py"
    )

    repo_dir = tmp_path / "demo-app"
    shutil.copytree(
        EXAMPLE_SRC,
        repo_dir,
        ignore=shutil.ignore_patterns(
            "__pycache__", "build", "dist", "*.egg-info", "release_notes.json"
        ),
    )
    _init_example_git_repo(repo_dir)

    # 1) Standard two-stage build: sdist (with .git) -> wheel (gitless sdist)
    dist_dir = repo_dir / "dist"
    _run(
        [
            sys.executable,
            "-m",
            "build",
            "--no-isolation",
            "--outdir",
            str(dist_dir),
            str(repo_dir),
        ]
    )
    sdists = list(dist_dir.glob("*.tar.gz"))
    wheels = list(dist_dir.glob("*.whl"))
    assert len(sdists) == 1
    assert len(wheels) == 1
    _assert_sdist_and_wheel_notes(sdists[0], wheels[0])

    # 2) Direct wheel build from git checkout (without prior sdist)
    (repo_dir / "src" / "demo_app" / "resources" / "release_notes.json").unlink(
        missing_ok=True
    )
    direct_wheel_dir = tmp_path / "direct-wheel"
    _run(
        [
            sys.executable,
            "-m",
            "build",
            "--no-isolation",
            "--wheel",
            "--outdir",
            str(direct_wheel_dir),
            str(repo_dir),
        ]
    )
    direct_wheels = list(direct_wheel_dir.glob("*.whl"))
    assert len(direct_wheels) == 1
    with zipfile.ZipFile(direct_wheels[0]) as zf:
        assert any(n.endswith("resources/release_notes.json") for n in zf.namelist())

    # 3) Clean runtime venv with zero dependency on reno / reno-structured-output
    runtime_venv = tmp_path / "runtime-venv"
    runtime_dir = tmp_path / "non-git-cwd"
    runtime_dir.mkdir()
    bin_dir = _venv_bin_dir(runtime_venv)
    runtime_python = bin_dir / "python"
    runtime_cli = bin_dir / "demo-app"

    uv_bin = shutil.which("uv")
    assert uv_bin is not None, "uv is required to create the isolated runtime venv"
    _run([uv_bin, "venv", str(runtime_venv)])
    _run([uv_bin, "pip", "install", "--python", str(runtime_python), str(wheels[0])])
    _run(
        [
            str(runtime_python),
            "-c",
            (
                "import importlib.util; "
                "assert importlib.util.find_spec('reno') is None; "
                "assert importlib.util.find_spec('reno_structured_output') is None"
            ),
        ]
    )

    output = _run([str(runtime_cli), "--release-notes"], cwd=runtime_dir).stdout
    for expected in (
        "v0.1.0:",
        "released: true",
        "Bundle structured release notes JSON during package builds.",
        "released: false",
        "Fix unreleased example note check.",
    ):
        assert expected in output
