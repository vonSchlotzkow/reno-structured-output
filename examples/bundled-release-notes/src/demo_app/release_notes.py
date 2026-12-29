"""Load and dump release notes bundled inside demo-app."""

from __future__ import annotations

import importlib.resources
import json
from typing import Any

import yaml

RESOURCE_FILENAME = "release_notes.json"
_MISSING_NOTES_MSG = (
    "Bundled release notes are not available. "
    "Install a built distribution or run a package build to generate them."
)


def load_release_notes() -> dict[str, Any]:
    """Load bundled structured release notes JSON from package resources."""
    package_name = __package__ or "demo_app"
    resource = (
        importlib.resources.files(package_name)
        .joinpath("resources")
        .joinpath(RESOURCE_FILENAME)
    )
    try:
        raw_text = resource.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise FileNotFoundError(_MISSING_NOTES_MSG) from exc
    data: dict[str, Any] = json.loads(raw_text)
    return data


def format_release_notes(data: dict[str, Any]) -> str:
    """Serialize structured release notes as YAML for simple display."""
    return yaml.safe_dump(data, sort_keys=False).rstrip()
