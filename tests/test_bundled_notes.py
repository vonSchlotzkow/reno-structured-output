import importlib.resources
import json
import sys
from unittest.mock import MagicMock

import pytest
import yaml

from reno_structured_output import cli, format_release_notes, load_bundled_notes


def test_load_bundled_notes_reads_json(tmp_path, monkeypatch):
    payload = {
        "meta": {"title": "structured release notes", "generated_by": "test 1.0"},
        "relnotes": {
            "v1.0.0": {"meta": {"released": True}, "notes": {"features": ["Added x"]}}
        },
    }
    resource_file = tmp_path / "release_notes.json"
    resource_file.write_text(json.dumps(payload), encoding="utf-8")

    fake_files = MagicMock()
    fake_files.joinpath.return_value.joinpath.return_value = resource_file
    monkeypatch.setattr(importlib.resources, "files", lambda _pkg: fake_files)

    result = load_bundled_notes()
    assert result == payload


def test_load_bundled_notes_missing_raises_actionable_error(monkeypatch):
    missing = MagicMock()
    missing.read_text.side_effect = FileNotFoundError("no such file")
    fake_files = MagicMock()
    fake_files.joinpath.return_value.joinpath.return_value = missing
    monkeypatch.setattr(importlib.resources, "files", lambda _pkg: fake_files)

    with pytest.raises(FileNotFoundError, match="Bundled release notes"):
        load_bundled_notes()


def test_format_release_notes_dumps_yaml():
    data = {
        "meta": {
            "title": "structured release notes",
            "generated_by": "reno_structured_output version 1.0.0",
        },
        "relnotes": {
            "*working-copy*": {
                "meta": {"released": False},
                "notes": {"features": ["Added x"]},
            },
            "v1.0.0": {
                "meta": {"released": True},
                "notes": {"fixes": ["Fixed crash"]},
            },
        },
    }
    rendered = format_release_notes(data)
    assert yaml.safe_load(rendered) == data


def test_cli_release_notes_success(capsys, monkeypatch):
    sample = {
        "meta": {"title": "structured release notes", "generated_by": "test 0.1"},
        "relnotes": {
            "v0.1.0": {"meta": {"released": True}, "notes": {"features": ["Hello"]}}
        },
    }
    mock_collect = MagicMock()
    monkeypatch.setattr(sys, "argv", ["reno-structured-output", "--release-notes"])
    monkeypatch.setattr(cli, "load_bundled_notes", lambda: sample)
    monkeypatch.setattr(cli, "collect_notes", mock_collect)

    exit_code = cli.main()

    captured = capsys.readouterr()
    assert exit_code == 0
    assert yaml.safe_load(captured.out) == sample
    assert captured.err == ""
    mock_collect.assert_not_called()


def test_cli_release_notes_missing(capsys, monkeypatch):
    def _raise_missing():
        msg = "not bundled"
        raise FileNotFoundError(msg)

    monkeypatch.setattr(sys, "argv", ["reno-structured-output", "--release-notes"])
    monkeypatch.setattr(cli, "load_bundled_notes", _raise_missing)

    exit_code = cli.main()

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "not bundled" in captured.err
    assert captured.out == ""
