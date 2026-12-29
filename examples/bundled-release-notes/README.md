# Bundling `reno-structured-output` Release Notes into a Python Package

This standalone example (`demo-app`) demonstrates how a downstream Python package can:

1. Generate structured release notes JSON from `reno` YAML files at **build time** using the Hatchling build hook plugin distributed inside `reno-structured-output` (no `hatch_build.py` needed).
2. Bundle that generated JSON into both the `sdist` (`.tar.gz`) and `wheel` (`.whl`) without committing the generated file to git.
3. Load and display those release notes at **runtime** using `importlib.resources` + `json` and a simple `yaml.safe_dump`, with **zero runtime dependency** on `git`, `reno`, or `reno-structured-output`. *(If you want zero runtime dependencies altogether, replace `yaml.safe_dump` with stdlib `json.dumps`.)*

## Layout

```text
examples/bundled-release-notes/
├── .gitignore
├── README.md
├── pyproject.toml
├── releasenotes/
│   └── notes/
│       └── initial-release-1111111111111111.yaml
└── src/
    └── demo_app/
        ├── __init__.py
        ├── cli.py
        ├── release_notes.py
        └── resources/
            └── .keep
```

## How the Build Hook Plugin Works

`reno-structured-output` ships a Hatchling plugin registered under `[project.entry-points.hatch]`. Enable it with just configuration in `pyproject.toml`:

```toml
[build-system]
requires = ["hatchling", "reno-structured-output"]
build-backend = "hatchling.build"

[tool.hatch.build.hooks.reno-structured-output]
output = "src/demo_app/resources/release_notes.json"
```

*(You can also write `requires = ["reno-structured-output[hatch]"]` to pull in `hatchling` via the optional extra.)*

### Plugin Options

| Option | Required | Default | Description |
|---|---|---|---|
| `output` | Yes | — | Relative path inside the project root where the JSON file is written and bundled. |
| `rel-notes-dir` | No | `reno` default | Custom release notes directory forwarded to `reno.config.Config`. |
| `indent` | No | `2` | JSON indentation level (`false` produces compact single-line JSON). |

### Packaging Behavior

Two packaging details are handled automatically by the plugin:

1. **Ignoring generated files while still shipping them**: `src/demo_app/resources/release_notes.json` is listed in `.gitignore` so local builds do not dirty version control. The plugin appends the `output` path to `build_data["artifacts"]`, forcing Hatchling to include it in both `sdist` and `wheel` without repeating `[tool.hatch.build].artifacts`.
2. **Handling `sdist` → gitless `wheel` builds**: Standard two-stage builds (`python -m build` and `uv build`) first build an `sdist` from your git checkout, then unpack that `sdist` into a temporary directory **without `.git/`** and build the `wheel` from it. Because `reno` requires git history, the plugin handles each target explicitly:
   - `sdist`: always generates a fresh `release_notes.json` from git/`reno`.
   - `wheel` with `.git/`: generates a fresh `release_notes.json` (so direct `--wheel` builds work and stay up to date).
   - `wheel` without `.git/`: reuses the `release_notes.json` already packaged in the unpacked `sdist` (or skips gracefully for editable installs).

> **Note**: Non-Hatchling backends (or `reno-structured-output` itself, which cannot self-depend in `[build-system].requires`) can invoke the `reno-structured-output -p` CLI or `collect_notes()` directly.

## Building the Example

Because `reno` reads git history and tags, initialize a git repository in a copy of this directory (do not run `git init` inside the parent repository):

```bash
cp -r examples/bundled-release-notes /tmp/demo-app-example
cd /tmp/demo-app-example
git init
git add .
git commit -m "Initial commit"
git tag v0.1.0
```

### Option 1: Using `python -m build`

```bash
pip install build
python -m build
```

To build only a wheel directly from the git checkout:

```bash
python -m build --wheel
```

### Option 2: Using `uv build`

```bash
uv build
```

To build only a wheel:

```bash
uv build --wheel
```

### Testing Against an Unreleased Local Checkout of `reno-structured-output`

When developing against a local checkout instead of a PyPI release, pre-install the build dependencies into a virtual environment and pass `--no-isolation` / `--no-build-isolation`:

```bash
python -m venv .build-venv
.build-venv/bin/pip install build hatchling /path/to/reno-structured-output

# With python -m build
.build-venv/bin/python -m build --no-isolation

# Or with uv build
uv build --python .build-venv/bin/python --no-build-isolation
```

## CI Note: Shallow Git Clones

`reno` inspects git tags and commit history to group release notes by version. In CI workflows (for example GitHub Actions), make sure to disable shallow clones:

```yaml
- uses: actions/checkout@v4
  with:
    fetch-depth: 0
```

## Installing and Displaying Release Notes

Install the built wheel into a clean environment (outside any git repository) and run the CLI:

```bash
python -m venv /tmp/demo-app-run
/tmp/demo-app-run/bin/pip install dist/demo_app-0.1.0-py3-none-any.whl
cd /tmp
/tmp/demo-app-run/bin/demo-app --release-notes
```

Or use the Python API from your own package code:

```python
from demo_app import format_release_notes, load_release_notes

data = load_release_notes()
print(format_release_notes(data))
```

If invoked from an unbuilt editable checkout where `release_notes.json` has not been generated yet, `load_release_notes()` raises `FileNotFoundError` with an actionable message and `demo-app --release-notes` prints it to `stderr` and exits with status `1`.

## Automated Verification

From the repository root, run:

```bash
nox -s example
```

This session copies the example into a temporary directory, verifies it contains no `hatch_build.py`, initializes a fresh git repo with tags, builds both `sdist` and `wheel` (plus a direct `--wheel`) using the Hatchling entry-point plugin from the local `reno-structured-output` package, asserts `release_notes.json` is inside the archives, installs the built wheel into a separate clean venv, and verifies `demo-app --release-notes` displays the expected notes outside any git repository.
