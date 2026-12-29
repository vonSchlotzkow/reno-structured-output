"""Commandline interface for demo-app."""

import argparse
import sys

from demo_app.release_notes import format_release_notes, load_release_notes

parser = argparse.ArgumentParser(
    prog="demo-app",
    description="Example app displaying bundled release notes.",
)
parser.add_argument(
    "--release-notes",
    action="store_true",
    help="display bundled release notes for demo-app",
)


def main() -> int:
    args = parser.parse_args()
    if args.release_notes:
        try:
            notes = load_release_notes()
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        print(format_release_notes(notes))
        return 0

    print("demo-app is installed. Run 'demo-app --release-notes' to see what changed.")
    return 0
