# Proposal

## Why

Users of `reno-structured-output` need a concrete, working reference showing how to turn `reno` release notes into bundled JSON during package builds and display them to end users at runtime. In addition, the repository contains unfinished uncommitted dogfooding work (`hatch_build.py`, `src/reno_structured_output/resources/`, `pyproject.toml`, `noxfile.py`, and `src/reno_structured_output/collect_notes.py`) that should be completed cleanly rather than left half-wired.

## What Changes

- **Standalone consumer example (`examples/bundled-release-notes/`)**: Add a self-contained Python package demonstrating how to:
  - Run `reno-structured-output` from a Hatchling custom build hook (`hatch_build.py`) to emit structured release notes JSON into package resources during build (handling both `sdist` -> `wheel` and direct wheel builds, plus gitless sdist unpacking).
  - Include the generated JSON artifact in both sdist and wheel distributions without requiring committed generated files (using gitignore + Hatchling artifact inclusion).
  - Load the bundled JSON at runtime using `importlib.resources` (Python `>=3.9`) and render human-readable release notes via a CLI flag/command and Python helper API.
  - Document the end-to-end workflow and build commands (`python -m build`, `uv build`, and local dev/unreleased testing).
- **Dogfooding in `reno-structured-output`**: Finish and clean up the in-progress dogfooding changes so `reno-structured-output` bundles its own release notes JSON (and optionally markdown if kept — see design) without a circular self-dependency in `[build-system].requires`:
  - Keep the additive `meta` section (`title`, `generated_by`) in `collect_notes()` output with safe handling if distribution metadata is unavailable.
  - Complete `hatch_build.py` and `pyproject.toml` so both `sdist` -> `wheel` (`python -m build` / `uv build`) and direct wheel builds work cleanly, and generated artifacts are packaged properly and not left dirtying git or tracked in source control.
  - Add a runtime helper and CLI option (e.g., `--release-notes`) to display the bundled release notes of `reno-structured-output` itself.
  - Ensure CI/release workflows fetch full git history where needed for `reno` and `hatch-vcs` (or document/configure `fetch-depth: 0`).
- **Automated verification**: Add a `nox` session and/or `pytest` verification test that builds the example package inside an isolated temporary git repository (preventing interference with the parent repo's git history/tags), installs or inspects the built wheel, and asserts that the bundled release notes JSON exists and renders correctly to the user. Also verify building `reno-structured-output` itself via the `build` nox session.

## Capabilities

### New Capabilities

- `release-notes-metadata`: `collect_notes()` and the CLI emit top-level `meta` metadata (`title`, `generated_by`) alongside `relnotes`.
- `bundled-release-notes-example`: A self-contained example package under `examples/bundled-release-notes/` showing Hatchling build-hook generation, sdist/wheel bundling, `importlib.resources` runtime loading, user-facing display, build documentation (`python -m build` / `uv build`), and automated isolated-git verification.
- `bundled-release-notes-dogfooding`: `reno-structured-output` generates and bundles its own structured release notes during packaging without circular build dependencies and exposes them to users at runtime.

### Modified Capabilities

<!-- None: no existing specs exist in openspec/specs/ yet. -->

## Impact

- New files under `examples/bundled-release-notes/` (example `pyproject.toml`, `hatch_build.py`, `releasenotes/notes/*.yaml`, `src/...`, `README.md`, `.gitignore`).
- Existing/in-progress root files updated: `hatch_build.py`, `pyproject.toml`, `noxfile.py`, `src/reno_structured_output/collect_notes.py`, `src/reno_structured_output/cli.py`, `src/reno_structured_output/__init__.py`, `src/reno_structured_output/resources/` (cleanup of generated files + `.gitignore`), `.gitignore`, and `tests/`.
- CI workflows: `.github/workflows/publish-to-pypi.yml` (full git history check for `reno` during release builds) and `.github/workflows/run-nox-sessions.yml` (automatically picks up any new nox session via `nox --json -l`).
- Compatibility: Python `>=3.9`, Hatchling build backend, additive JSON output key (`meta`) preserving existing `relnotes` structure.
- Existing test suite note: `.pytest.ini` runs `--mypy` and `--cov --cov-branch`, and `pyproject.toml` configures strict Ruff lint rules; new code must pass both.
