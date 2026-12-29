"""Custom Hatchling build hook to bundle reno-structured-output's own release notes.

Delegates to ``reno_structured_output._build_support`` imported from the local
``src/`` tree to avoid a circular self-dependency in ``[build-system].requires``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from hatchling.builders.hooks.plugin.interface import BuildHookInterface

OUTPUT_PATH = "src/reno_structured_output/resources/release_notes.json"


class CustomBuildHook(BuildHookInterface):
    def initialize(self, version: str, build_data: dict[str, Any]) -> None:
        root = Path(self.root)
        src_dir = str(root / "src")
        added = src_dir not in sys.path
        if added:
            sys.path.insert(0, src_dir)
        try:
            from reno_structured_output._build_support import run_build_hook

            run_build_hook(
                root=root,
                target_name=self.target_name,
                version=version,
                build_data=build_data,
                output=OUTPUT_PATH,
            )
        finally:
            if added and src_dir in sys.path:
                sys.path.remove(src_dir)
