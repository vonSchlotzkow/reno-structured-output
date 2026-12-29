import importlib
import json
import sys
import types
from pathlib import Path
from typing import Any, cast

import pytest

from reno_structured_output import _build_support

SAMPLE_NOTES = {
    "meta": {"title": "structured release notes", "generated_by": "test 1.0"},
    "relnotes": {
        "v1.0.0": {"meta": {"released": True}, "notes": {"features": ["Added x"]}}
    },
}


@pytest.mark.parametrize("bad_output", [None, "", "   ", 123, "/abs/path.json", "../x"])
def test_resolve_output_path_rejects_invalid(tmp_path: Path, bad_output: object):
    with pytest.raises(ValueError, match="output"):
        _build_support.resolve_output_path(tmp_path, bad_output)


def test_resolve_output_path_valid(tmp_path: Path):
    abs_path, rel_posix = _build_support.resolve_output_path(
        tmp_path, "src/demo/resources/release_notes.json"
    )
    assert abs_path == (tmp_path / "src/demo/resources/release_notes.json").resolve()
    assert rel_posix == "src/demo/resources/release_notes.json"


def test_run_build_hook_sdist_and_dedup_artifacts(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(_build_support, "collect_notes", lambda _conf: SAMPLE_NOTES)
    rel_output = "src/pkg/resources/release_notes.json"
    build_data = {"artifacts": [rel_output]}

    _build_support.run_build_hook(
        root=tmp_path,
        target_name="sdist",
        version="standard",
        build_data=build_data,
        output=rel_output,
        indent=False,
    )

    written = (tmp_path / rel_output).read_text(encoding="utf-8")
    assert "\n" not in written.rstrip("\n")
    assert json.loads(written) == SAMPLE_NOTES
    assert build_data["artifacts"] == [rel_output]


def test_run_build_hook_wheel_with_git_and_rel_notes_dir(tmp_path: Path, monkeypatch):
    captured = {}

    def _fake_collect(conf):
        captured["reporoot"] = conf.reporoot
        captured["relnotesdir"] = conf.relnotesdir
        return SAMPLE_NOTES

    (tmp_path / ".git").mkdir()
    monkeypatch.setattr(_build_support, "collect_notes", _fake_collect)
    build_data: dict = {}

    _build_support.run_build_hook(
        root=tmp_path,
        target_name="wheel",
        version="standard",
        build_data=build_data,
        output="src/pkg/resources/release_notes.json",
        rel_notes_dir="custom_notes",
        indent=2,
    )

    assert captured["relnotesdir"] == "custom_notes"
    assert build_data["artifacts"] == ["src/pkg/resources/release_notes.json"]
    assert (tmp_path / "src/pkg/resources/release_notes.json").exists()


def test_run_build_hook_wheel_reuses_existing_without_git(tmp_path: Path, monkeypatch):
    called = False

    def _fail_collect(_conf):
        nonlocal called
        called = True
        return SAMPLE_NOTES

    output_file = tmp_path / "src/pkg/resources/release_notes.json"
    output_file.parent.mkdir(parents=True)
    output_file.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(_build_support, "collect_notes", _fail_collect)
    build_data: dict = {}

    _build_support.run_build_hook(
        root=tmp_path,
        target_name="wheel",
        version="standard",
        build_data=build_data,
        output="src/pkg/resources/release_notes.json",
    )

    assert not called
    assert build_data["artifacts"] == ["src/pkg/resources/release_notes.json"]


def test_run_build_hook_editable_without_git_skips(tmp_path: Path):
    build_data: dict = {}
    _build_support.run_build_hook(
        root=tmp_path,
        target_name="wheel",
        version="editable",
        build_data=build_data,
        output="src/pkg/resources/release_notes.json",
    )
    assert build_data == {}


def test_run_build_hook_wheel_without_git_or_file_raises(tmp_path: Path):
    with pytest.raises(RuntimeError, match="Cannot build wheel"):
        _build_support.run_build_hook(
            root=tmp_path,
            target_name="wheel",
            version="standard",
            build_data={},
            output="src/pkg/resources/release_notes.json",
        )


@pytest.mark.parametrize("bad_rel_dir", ["", "   ", 42])
def test_run_build_hook_rejects_invalid_rel_notes_dir(
    tmp_path: Path, bad_rel_dir: object
):
    with pytest.raises(ValueError, match="rel-notes-dir"):
        _build_support.run_build_hook(
            root=tmp_path,
            target_name="sdist",
            version="standard",
            build_data={},
            output="src/pkg/resources/release_notes.json",
            rel_notes_dir=bad_rel_dir,
        )


@pytest.mark.parametrize("bad_indent", [True, "2", 1.5])
def test_run_build_hook_rejects_invalid_indent(tmp_path: Path, bad_indent: object):
    with pytest.raises(TypeError, match="indent"):
        _build_support.run_build_hook(
            root=tmp_path,
            target_name="sdist",
            version="standard",
            build_data={},
            output="src/pkg/resources/release_notes.json",
            indent=bad_indent,
        )


def test_run_build_hook_ignores_unknown_target(tmp_path: Path):
    build_data: dict = {}
    _build_support.run_build_hook(
        root=tmp_path,
        target_name="custom",
        version="standard",
        build_data=build_data,
        output="src/pkg/resources/release_notes.json",
    )
    assert build_data == {}


def test_hatch_hooks_registration_and_initialize(tmp_path: Path, monkeypatch):
    hatchling_mod = types.ModuleType("hatchling")
    builders_mod = types.ModuleType("hatchling.builders")
    hooks_mod = types.ModuleType("hatchling.builders.hooks")
    plugin_mod = types.ModuleType("hatchling.builders.hooks.plugin")
    interface_mod = types.ModuleType("hatchling.builders.hooks.plugin.interface")
    hatch_plugin_mod = types.ModuleType("hatchling.plugin")

    class _FakeBuildHookInterface:
        def __init__(
            self,
            root: str,
            config: dict[str, Any],
            build_config: Any,
            metadata: Any,
            directory: str,
            target_name: str,
            app: Any = None,
        ) -> None:
            self.root = root
            self.config = config
            self.build_config = build_config
            self.metadata = metadata
            self.directory = directory
            self.target_name = target_name
            self.app = app

    monkeypatch.setattr(
        interface_mod, "BuildHookInterface", _FakeBuildHookInterface, raising=False
    )
    monkeypatch.setattr(hatch_plugin_mod, "hookimpl", lambda fn: fn, raising=False)

    monkeypatch.setitem(sys.modules, "hatchling", hatchling_mod)
    monkeypatch.setitem(sys.modules, "hatchling.builders", builders_mod)
    monkeypatch.setitem(sys.modules, "hatchling.builders.hooks", hooks_mod)
    monkeypatch.setitem(sys.modules, "hatchling.builders.hooks.plugin", plugin_mod)
    monkeypatch.setitem(
        sys.modules, "hatchling.builders.hooks.plugin.interface", interface_mod
    )
    monkeypatch.setitem(sys.modules, "hatchling.plugin", hatch_plugin_mod)
    sys.modules.pop("reno_structured_output.hatch_hooks", None)

    hatch_hooks = importlib.import_module("reno_structured_output.hatch_hooks")
    hook_cls = hatch_hooks.hatch_register_build_hook()
    assert hook_cls.PLUGIN_NAME == "reno-structured-output"

    captured = {}

    def _fake_run(**kwargs):
        captured.update(kwargs)

    monkeypatch.setattr(hatch_hooks, "run_build_hook", _fake_run)
    hook = hook_cls(
        str(tmp_path),
        {
            "output": "src/pkg/resources/release_notes.json",
            "rel-notes-dir": "notes",
            "indent": 4,
        },
        cast(Any, None),
        cast(Any, None),
        str(tmp_path),
        "sdist",
    )
    build_data: dict = {}
    hook.initialize("standard", build_data)

    assert captured == {
        "root": tmp_path,
        "target_name": "sdist",
        "version": "standard",
        "build_data": build_data,
        "output": "src/pkg/resources/release_notes.json",
        "rel_notes_dir": "notes",
        "indent": 4,
    }
