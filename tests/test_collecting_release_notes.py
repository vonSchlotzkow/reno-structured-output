from importlib import metadata
from unittest.mock import patch

from reno_structured_output import collect_notes


def test_collect_notes_as_python_structure():
    notes = collect_notes()
    assert isinstance(notes, dict)
    assert "meta" in notes
    assert notes["meta"]["title"] == "structured release notes"
    assert notes["meta"]["generated_by"].startswith("reno_structured_output version ")
    assert "v0.0.2" in list(notes["relnotes"])


def test_collect_notes_meta_version_fallback_when_uninstalled():
    with patch.object(
        metadata,
        "version",
        side_effect=metadata.PackageNotFoundError("reno_structured_output"),
    ):
        notes = collect_notes()
    assert notes["meta"]["generated_by"] == "reno_structured_output version unknown"
