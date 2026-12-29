# Proposal

## Why

Downstream Python packages using Hatchling currently have to copy a boilerplate `hatch_build.py` custom build hook (and duplicate `[tool.hatch.build].artifacts`) just to bundle `reno-structured-output`'s JSON output into their distributions. Distributing the hook directly through `reno-structured-output` as a Hatchling build hook plugin lets consumers enable release-notes bundling with a few lines of `pyproject.toml` configuration.

## What Changes

- **Hatchling build hook plugin**: Add a built-in Hatchling build hook plugin registered under `[project.entry-points.hatch]` as `reno-structured-output`:
  - Implemented via a thin Hatchling adapter module (`src/reno_structured_output/hatch_hooks.py`) delegating core generation and target-handling logic to a shared helper (`src/reno_structured_output/_build_support.py`) so `hatchling` stays out of core runtime dependencies.
  - Add an optional dependency group `[project.optional-dependencies] hatch = ["hatchling"]` for explicit opt-in / tooling while keeping CLI and library installs free of `hatchling`.
  - Configurable via `[tool.hatch.build.hooks.reno-structured-output]` with required `output` (relative path inside the project root) and optional `rel-notes-dir` and `indent` (default `2`).
  - Automatically registers the `output` relative POSIX path in `build_data["artifacts"]` so consumers do not need to duplicate `[tool.hatch.build].artifacts`.
  - Handles `sdist`, direct `wheel` with `.git`, gitless unpacked-sdist `wheel`, editable installs without `.git`, and clear error reporting for missing/invalid configuration or missing history + artifact.
- **Reuse shared helper in dogfooding**: Simplify root `hatch_build.py` to delegate to `_build_support.py` (still importing from local `src/` to avoid a circular self-dependency in `[build-system].requires`).
- **Simplify consumer example**: Remove `examples/bundled-release-notes/hatch_build.py`, switch `examples/bundled-release-notes/pyproject.toml` to `[tool.hatch.build.hooks.reno-structured-output]` (removing duplicated `reno` and `[tool.hatch.build].artifacts`), and update `examples/bundled-release-notes/README.md` to document the plugin workflow.
- **Tests and automated verification**:
  - Add unit tests for `_build_support.py` and the plugin wrapper (using mocked Hatchling hook metadata or optional test double so unit tests run cleanly without requiring `hatchling` in the core dev group).
  - Update `nox -s example` to verify real Hatchling entry-point plugin discovery (with no `hatch_build.py` in the example) across `sdist` → gitless `wheel`, direct `--wheel`, and clean runtime execution without `reno` or `reno-structured-output`.

## Capabilities

### New Capabilities

- `hatch-build-hook-plugin`: Built-in Hatchling build hook plugin distributed via `reno-structured-output`'s `[project.entry-points.hatch]` entry point, with TOML configuration, automatic artifact inclusion, and no hard runtime dependency on `hatchling`.

### Modified Capabilities

<!-- None: no archived specs exist in openspec/specs/ yet. (bundle-release-notes-example remains unarchived.) -->

## Impact

- New modules: `src/reno_structured_output/_build_support.py`, `src/reno_structured_output/hatch_hooks.py`, `tests/test_hatch_plugin.py`.
- Updated root files: `pyproject.toml` (`[project.entry-points.hatch]`, `[project.optional-dependencies].hatch`), `hatch_build.py` (delegates to `_build_support.py`), `noxfile.py` (`example` session verifies plugin discovery with no `hatch_build.py` and no redundant `reno` install step).
- Updated example files: delete `examples/bundled-release-notes/hatch_build.py`; update `examples/bundled-release-notes/pyproject.toml` and `examples/bundled-release-notes/README.md`.
- Compatibility: Python `>=3.9`; non-Hatchling users (CLI/library) do not pull in `hatchling`.
