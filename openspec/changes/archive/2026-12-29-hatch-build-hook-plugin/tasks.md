# Tasks

## 1. Shared Build Support & Hatchling Plugin

- [x] 1.1 Create `src/reno_structured_output/_build_support.py` implementing `resolve_output_path()`, `generate_release_notes_json()`, and `run_build_hook()` (handling `sdist`, direct `wheel` with `.git`, gitless unpacked-sdist `wheel`, editable install without `.git`, error when neither `.git` nor artifact exists, `rel_notes_dir`, `indent` with `false` -> `None`, and appending to `build_data["artifacts"]` without duplicates); verify Python `>=3.9` compatibility and clean typing.
- [x] 1.2 Create `src/reno_structured_output/hatch_hooks.py` registering `RenoStructuredOutputBuildHook` (`PLUGIN_NAME = "reno-structured-output"`) via `@hookimpl def hatch_register_build_hook()` delegating to `run_build_hook()`, and wire `[project.optional-dependencies].hatch` and `[project.entry-points.hatch]` in `pyproject.toml`; verify `hatchling` is NOT added to core `[project].dependencies`.
- [x] 1.3 Add `tests/test_hatch_plugin.py` covering `resolve_output_path()` validation (missing, empty, absolute, escaping root), `run_build_hook()` across all target/git/editable/error branches, `indent` handling, `rel_notes_dir` forwarding, `build_data["artifacts"]` deduplication, and `hatch_hooks.py` plugin registration/invocation; verify `pytest tests/test_hatch_plugin.py` passes with mypy and branch coverage.

## 2. Dogfooding & Consumer Example Simplification

- [x] 2.1 Simplify root `hatch_build.py` to delegate to `reno_structured_output._build_support.run_build_hook()` (keeping the temporary `src/` import to avoid circular self-dependency); verify `uv build` succeeds and bundles `release_notes.json` into both `.tar.gz` and `.whl`.
- [x] 2.2 Remove `examples/bundled-release-notes/hatch_build.py`, update `examples/bundled-release-notes/pyproject.toml` to use `[build-system].requires = ["hatchling", "reno-structured-output"]` and `[tool.hatch.build.hooks.reno-structured-output]` (removing duplicated `reno` and `[tool.hatch.build].artifacts`), and update `examples/bundled-release-notes/README.md` to document the plugin configuration (plus brief note on dogfooding / non-Hatchling alternatives); verify no dead references to the deleted example `hatch_build.py` remain.

## 3. Verification

- [x] 3.1 Update `noxfile.py` `example` session to assert `hatch_build.py` does NOT exist in `examples/bundled-release-notes/` and install only `"build", "hatchling", "."` (letting `reno` come transitively from `reno-structured-output` and proving Hatchling discovers the entry-point plugin); verify `nox -s example` passes.
- [x] 3.2 Run full checks: `ruff check`, `ruff format --check`, `.venv/bin/pytest` (with mypy and branch coverage), `nox -s build`, and verify `demo-app` and `reno-structured-output --release-notes` both work from built wheels on Python 3.9 outside any git repo; verify `git status` shows no leftover generated artifacts.
