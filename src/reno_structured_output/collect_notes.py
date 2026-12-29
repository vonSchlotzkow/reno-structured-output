from __future__ import annotations

from collections import defaultdict
from importlib import metadata
from pathlib import Path

import yaml
from reno.config import Config
from reno.scanner import Scanner


def _get_package_version(package_name: str) -> str:
    try:
        return metadata.version(package_name)
    except metadata.PackageNotFoundError:
        return "unknown"


def collect_notes(conf: Config | None = None) -> dict:
    conf = conf or Config("./")
    with Scanner(conf) as scnr:
        relnotes = scnr.get_notes_by_version()
        # unfortunately the date is a naive timestamp without timezone info
        versions_to_dates = scnr.get_version_dates()
    reporoot = Path(conf.reporoot)

    relnotes_content: dict = defaultdict(lambda: defaultdict(list))
    for version, version_details in relnotes.items():
        relnotes_content[version]["meta"] = {
            "released": version in versions_to_dates,
        }
        relnotes_content[version]["notes"] = defaultdict(list)
        version_files = [x[0] for x in version_details]
        for f in version_files:
            version_file_content = yaml.load(
                (reporoot / f).read_text(encoding="utf-8"), Loader=yaml.SafeLoader
            )
            for category, notes in version_file_content.items():
                if isinstance(notes, str):
                    relnotes_content[version]["notes"][category].append(notes)
                else:
                    relnotes_content[version]["notes"][category].extend(notes)

    package_name = __package__ or "reno_structured_output"
    package_version = _get_package_version(package_name)
    return {
        "meta": {
            "title": "structured release notes",
            "generated_by": f"{package_name} version {package_version}",
        },
        "relnotes": relnotes_content,
    }
