# reno-structured-output

Extract [OpenStack `reno`](https://docs.openstack.org/reno/latest/) release notes as structured, machine-readable JSON — from the command line, from Python, or automatically at build time as a resource bundled inside your Python package (including first-class Hatch / Hatchling build hook support).

## Installation

Install from PyPI using `pip` or `uv`:

```bash
pip install reno-structured-output
```

```bash
uv tool install reno-structured-output
```

Or run directly without installing permanently:

```bash
uvx reno-structured-output --pretty
```

If you want `hatchling` pulled in alongside the package (for example in build environments), install the optional `hatch` extra:

```bash
pip install "reno-structured-output[hatch]"
```

## Command-Line Usage

Run `reno-structured-output` against any git repository that uses `reno`:

```bash
# Compact single-line JSON from the current git repository (default: ./)
reno-structured-output

# Pretty-printed JSON
reno-structured-output --pretty

# Point to another repository and/or custom release notes directory
reno-structured-output /path/to/repo --rel-notes-dir custom/releasenotes --pretty

# Redirect JSON output to a file (diagnostics go to stderr, JSON goes to stdout)
reno-structured-output --pretty > release_notes.json

# View reno-structured-output's own bundled release notes (works outside any git repo)
reno-structured-output --release-notes
```

### CLI Options

| Argument / Flag | Description |
| --- | --- |
| `reporoot` | Optional positional path to the root of the git repository (default: `./`). |
| `-d REL_NOTES_DIR`, `--rel-notes-dir REL_NOTES_DIR` | Location of `reno` release notes YAML files relative to `reporoot`. |
| `-p`, `--pretty` | Pretty-print JSON output with 2-space indentation instead of compact single-line JSON. |
| `--release-notes` | Display `reno-structured-output`'s own bundled release notes as YAML and exit (no git repository required). |
| `-v`, `--verbose` | Increase logging verbosity (repeatable). |
| `-q`, `--quieter` | Decrease logging verbosity (repeatable). |

### Structured JSON Output Format

`reno-structured-output` emits a JSON object with two top-level keys:

- `meta`: provenance metadata (`title` and `generated_by`).
- `relnotes`: a mapping from version string to version details, preserving `reno`'s version ordering. Each version contains:
  - `meta.released`: `true` if the version corresponds to a git tag, or `false` for unreleased notes.
  - `notes`: a mapping of `reno` note categories (for example `prelude`, `features`, `upgrade`, `fixes`) to lists of note strings.

Example output:

```json
{
  "meta": {
    "title": "structured release notes",
    "generated_by": "reno_structured_output version 0.7.0"
  },
  "relnotes": {
    "v0.7.0": {
      "meta": {
        "released": true
      },
      "notes": {
        "features": [
          "Use 'reno-structured-output' on itself during packaging to enable showing its own recent changes."
        ]
      }
    },
    "v0.6.0": {
      "meta": {
        "released": true
      },
      "notes": {
        "upgrade": [
          "Introduce additional sub-hierarchy in the output to allow future extensions.",
          "Add 'released' status to version metadata. It's 'True' for versions that correspond to a tag in git."
        ]
      }
    }
  }
}
```

## Python API Usage

You can also collect structured release notes directly from Python:

```python
from reno_structured_output import Config, collect_notes

# Scan the current repository using default reno settings
data = collect_notes()

# Or specify a repository root and custom release notes directory
config = Config("/path/to/repo", relnotesdir="releasenotes")
data = collect_notes(config)

for version, details in data["relnotes"].items():
    released = details["meta"]["released"]
    print(f"{version} (released={released}): {list(details['notes'])}")
```

## Including Release Notes as a Resource in a Python Package

`reno` needs access to `.git` history and release note YAML files to group notes by tag, neither of which exist once a built wheel is installed into an end user's environment. To let an installed CLI or library display its own release notes at runtime, generate the structured JSON at **build time** and bundle it as package data.

### General (Build-Backend-Agnostic) Workflow

This pattern works with any PEP 517 build backend (`setuptools`, `flit`, `pdm-backend`, `meson-python`, `hatchling`, etc.):

1. **Generate the JSON into a package resource directory at build time**:
   Run `reno-structured-output --pretty > src/my_pkg/resources/release_notes.json` (or invoke `collect_notes()` from a build script/hook) before packaging.
2. **Keep the generated file out of version control while shipping it in distributions**:
   Add `src/my_pkg/resources/release_notes.json` to `.gitignore` so local builds do not dirty git, and configure your build backend's package-data/artifact rules so the file is included in both the `sdist` (`.tar.gz`) and the `wheel` (`.whl`).
3. **Handle two-stage `sdist` -> gitless `wheel` builds**:
   Standard tools such as `python -m build` and `uv build` first create an `sdist` from your git checkout, then unpack that `sdist` into a temporary directory **without `.git/`** and build the `wheel` from it. Make sure your build step:
   - generates the JSON during `sdist` builds (and direct `--wheel` builds when `.git/` is present), and
   - reuses the already-packaged JSON file when building a `wheel` from an unpacked gitless `sdist`.
4. **Load the bundled JSON at runtime with `importlib.resources`**:
   Reading the resource with Python's standard library requires **zero runtime dependency** on `git`, `reno`, or `reno-structured-output`:

```python
from __future__ import annotations

import importlib.resources
import json
from typing import Any


def load_release_notes() -> dict[str, Any]:
    """Load structured release notes bundled inside the installed package."""
    resource = (
        importlib.resources.files(__package__ or "my_pkg")
        .joinpath("resources")
        .joinpath("release_notes.json")
    )
    try:
        raw_text = resource.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        msg = (
            "Bundled release notes are not available. "
            "Install a built distribution or run a package build to generate them."
        )
        raise FileNotFoundError(msg) from exc
    return json.loads(raw_text)
```

`reno-structured-output` uses this exact pattern on itself: running `reno-structured-output --release-notes` from an installed distribution displays its own bundled release notes outside any git repository.

## Bundling Release Notes with Hatch / Hatchling

`reno-structured-output` ships a built-in Hatchling build hook plugin registered under `[project.entry-points.hatch]`. If your project uses Hatch or Hatchling, you can bundle structured release notes through `pyproject.toml` configuration alone — **no `hatch_build.py` required**.

### 1. Configure `pyproject.toml`

Add `reno-structured-output` to `[build-system].requires` and enable the `reno-structured-output` build hook:

```toml
[build-system]
requires = ["hatchling", "reno-structured-output"]
build-backend = "hatchling.build"

[tool.hatch.build.hooks.reno-structured-output]
output = "src/my_pkg/resources/release_notes.json"
```

You can alternatively write `requires = ["reno-structured-output[hatch]"]` to pull in `hatchling` via the optional extra.

### 2. Ignore the Generated File in Git

Add the generated path to `.gitignore` (and optionally commit a `.keep` file inside `resources/` so the directory exists in fresh checkouts):

```gitignore
src/my_pkg/resources/release_notes.json
```

### Plugin Options

Configure options under `[tool.hatch.build.hooks.reno-structured-output]`:

| Option | Required | Default | Description |
| --- | --- | --- | --- |
| `output` | Yes | — | Relative path inside the project root where the structured JSON file is written and bundled. Must stay within the project root. |
| `rel-notes-dir` | No | `reno` default | Custom release notes directory forwarded to `reno.config.Config`. |
| `indent` | No | `2` | JSON indentation level (integer), or `false` for compact single-line JSON. |

### How the Plugin Handles Packaging Automatically

- **Artifact inclusion**: The plugin automatically registers `output` in `build_data["artifacts"]`. Hatchling includes the file in both `sdist` and `wheel` even though it is listed in `.gitignore`, without needing to duplicate it under `[tool.hatch.build].artifacts`.
- **Build target lifecycle**:
  - `sdist`: always generates a fresh JSON file from git history and `reno` YAML notes.
  - `wheel` with `.git/`: generates a fresh JSON file so direct wheel builds (`--wheel`) stay up to date.
  - `wheel` without `.git/`: reuses the JSON file already bundled inside the unpacked `sdist`.
  - Editable installs (`pip install -e .`) without `.git/` and without a pre-generated JSON file: skips gracefully without failing the install.
  - Non-editable `wheel` builds with neither `.git/` nor an existing JSON file: fails fast with a clear `RuntimeError`.

### Building Your Package

Both standard build frontends work out of the box:

```bash
# Two-stage sdist -> wheel build
python -m build
# or
uv build

# Direct wheel build from a git checkout
python -m build --wheel
# or
uv build --wheel
```

### CI Note: Disable Shallow Git Clones

`reno` inspects git tags and commit history to group release notes by version. In CI workflows such as GitHub Actions, fetch full git history before building:

```yaml
- uses: actions/checkout@v4
  with:
    fetch-depth: 0
```

### Complete Runnable Example

See the standalone consumer package in the repository for a full end-to-end Hatchling setup (including runtime CLI display and build instructions):

- [examples/bundled-release-notes](https://github.com/vonSchlotzkow/reno-structured-output/tree/main/examples/bundled-release-notes)
- [Source repository](https://github.com/vonSchlotzkow/reno-structured-output)
