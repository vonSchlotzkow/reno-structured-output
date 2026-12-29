"""Shared build-hook logic for bundling structured release notes as JSON."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from reno_structured_output.collect_notes import Config, collect_notes


def resolve_output_path(root: Path, output: object) -> tuple[Path, str]:
    """Validate hook ``output`` path and return ``(absolute_path, posix_relpath)``."""
    if not isinstance(output, str) or not output.strip():
        msg = (
            "Missing or invalid 'output' setting under "
            "[tool.hatch.build.hooks.reno-structured-output]. "
            "Expected a non-empty relative path string."
        )
        raise ValueError(msg)

    rel_candidate = Path(output)
    if rel_candidate.is_absolute():
        msg = f"Hook 'output' path must be relative to the project root: {output!r}"
        raise ValueError(msg)

    resolved_root = root.resolve()
    resolved_output = (resolved_root / rel_candidate).resolve()
    try:
        posix_relpath = resolved_output.relative_to(resolved_root).as_posix()
    except ValueError as exc:
        msg = f"Hook 'output' path must stay within the project root: {output!r}"
        raise ValueError(msg) from exc

    return resolved_output, posix_relpath


def _resolve_rel_notes_dir(rel_notes_dir: object) -> str | None:
    if rel_notes_dir is None:
        return None
    if not isinstance(rel_notes_dir, str) or not rel_notes_dir.strip():
        msg = "Hook 'rel-notes-dir' setting must be a non-empty string."
        raise ValueError(msg)
    return rel_notes_dir


def _resolve_indent(indent: object) -> int | None:
    if indent is None or indent is False:
        return None
    if isinstance(indent, bool) or not isinstance(indent, int):
        msg = "Hook 'indent' setting must be an integer or false."
        raise TypeError(msg)
    return indent


def _record_artifact(build_data: dict[str, Any], rel_posix_path: str) -> None:
    artifacts: list[str] = build_data.setdefault("artifacts", [])
    if rel_posix_path not in artifacts:
        artifacts.append(rel_posix_path)


def generate_release_notes_json(
    root: Path,
    output_path: Path,
    *,
    rel_notes_dir: str | None = None,
    indent: int | None = 2,
) -> None:
    """Collect structured release notes from ``root`` and write UTF-8 JSON."""
    structured_notes = collect_notes(Config(str(root), relnotesdir=rel_notes_dir))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(structured_notes, indent=indent, sort_keys=False) + "\n",
        encoding="utf-8",
    )


def run_build_hook(
    root: Path,
    target_name: str,
    version: str,
    build_data: dict[str, Any],
    *,
    output: object,
    rel_notes_dir: object = None,
    indent: object = 2,
) -> None:
    """Execute the shared sdist/wheel/editable build-hook logic."""
    output_path, rel_posix_path = resolve_output_path(root, output)
    resolved_notes_dir = _resolve_rel_notes_dir(rel_notes_dir)
    resolved_indent = _resolve_indent(indent)
    has_git = (root / ".git").exists()

    if target_name == "sdist":
        generate_release_notes_json(
            root,
            output_path,
            rel_notes_dir=resolved_notes_dir,
            indent=resolved_indent,
        )
        _record_artifact(build_data, rel_posix_path)
        return

    if target_name == "wheel":
        if has_git:
            generate_release_notes_json(
                root,
                output_path,
                rel_notes_dir=resolved_notes_dir,
                indent=resolved_indent,
            )
            _record_artifact(build_data, rel_posix_path)
        elif output_path.exists():
            _record_artifact(build_data, rel_posix_path)
        elif version == "editable":
            return
        else:
            msg = (
                f"Cannot build wheel without bundled {rel_posix_path} "
                "or a .git directory."
            )
            raise RuntimeError(msg)
