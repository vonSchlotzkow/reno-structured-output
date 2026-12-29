from pathlib import Path

from nox import Session, options
from nox_uv import session

options.default_venv_backend = "uv"


@session(
    python=["3.9", "3.10", "3.11", "3.12", "3.13", "3.14"],
    uv_groups=["dev"],
)
def test(s: Session) -> None:
    s.run("pytest")


@session(uv_groups=["build"])
def build(s: Session) -> None:
    out_dir = Path(s.create_tmp()) / "dist"
    s.run("python", "-m", "build", "--outdir", str(out_dir))
    dist_files = sorted(str(path) for path in out_dir.iterdir())
    s.run("python", "-m", "twine", "check", "--strict", *dist_files)


@session
def example(s: Session) -> None:
    s.install("build", "hatchling", "pytest", ".")
    s.run(
        "pytest",
        "-o",
        "addopts=",
        "-m",
        "integration",
        "tests/test_bundled_example.py",
    )
