"""Hatchling build hook plugin for bundling structured release notes."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from hatchling.builders.hooks.plugin.interface import BuildHookInterface
from hatchling.plugin import hookimpl

from reno_structured_output._build_support import run_build_hook


class RenoStructuredOutputBuildHook(BuildHookInterface):
    """Generate and bundle ``reno-structured-output`` JSON during builds."""

    PLUGIN_NAME = "reno-structured-output"

    def initialize(self, version: str, build_data: dict[str, Any]) -> None:
        run_build_hook(
            root=Path(self.root),
            target_name=self.target_name,
            version=version,
            build_data=build_data,
            output=self.config.get("output"),
            rel_notes_dir=self.config.get("rel-notes-dir"),
            indent=self.config.get("indent", 2),
        )


@hookimpl
def hatch_register_build_hook() -> type[RenoStructuredOutputBuildHook]:
    return RenoStructuredOutputBuildHook
