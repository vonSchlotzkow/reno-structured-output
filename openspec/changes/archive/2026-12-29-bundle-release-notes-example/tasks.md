# Tasks

## 1. Release Notes Metadata (`collect_notes`)

- [x] 1.1 Update `src/reno_structured_output/collect_notes.py` so `collect_notes()` returns `{"meta": {"title": ..., "generated_by": ...}, "relnotes": ...}` and catches `metadata.PackageNotFoundError` (guarding `__package__` being `None` for mypy) with an `"unknown"` fallback version; verify `collect_notes()` works when imported directly from `src/`.
- [x] 1.2 Add unit tests in `tests/test_collecting_release_notes.py` covering `meta.title`, `meta.generated_by`, and the `PackageNotFoundError` fallback; verify `pytest tests/test_collecting_release_notes.py` passes with mypy and branch coverage.

## 2. Dogfooding Bundled Release Notes in `reno-structured-output`

- [x] 2.1 Remove obsolete uncommitted files `src/reno_structured_output/resources/relNo.json` and `src/reno_structured_output/resources/relNo.md`, and add `src/reno_structured_output/resources/release_notes.json` to `.gitignore`; verify `git status` does not show generated resource files after building.
- [x] 2.2 Implement `src/reno_structured_output/bundled_notes.py` using `importlib.resources` (Python `>=3.9`) to load `release_notes.json` and format release notes for display, raising `FileNotFoundError` with an actionable message when missing, and export it from `src/reno_structured_output/__init__.py` as appropriate; verify via unit tests covering loaded data, formatting, and missing-file handling.
- [x] 2.3 Add `--release-notes` to `src/reno_structured_output/cli.py` so running `reno-structured-output --release-notes` prints the bundled notes and exits `0` without scanning `reporoot` (and prints an error to `stderr` with non-zero exit code if unavailable); verify with CLI unit tests covering both present and missing resource cases.
- [x] 2.4 Update root `hatch_build.py` to generate `src/reno_structured_output/resources/release_notes.json` by importing `src/` in-process (no circular self-dependency) and handling `sdist` builds, gitless unpacked-sdist `wheel` builds, direct `wheel` builds, and editable installs gracefully; update `pyproject.toml` with `[build-system].requires = ["hatchling", "hatch-vcs", "pyyaml", "reno"]`, `[tool.hatch.build.hooks.custom]`, and `[tool.hatch.build] artifacts = ["src/reno_structured_output/resources/release_notes.json"]`; verify `python -m build` produces both `.tar.gz` and `.whl` containing `release_notes.json`.
- [x] 2.5 Update `.github/workflows/publish-to-pypi.yml` checkout step to pass `fetch-depth: 0` so `reno` sees full tag and note history during release builds; verify YAML syntax is valid.

## 3. Standalone Consumer Example (`examples/bundled-release-notes/`)

- [x] 3.1 Create `examples/bundled-release-notes/` package skeleton (`pyproject.toml`, `.gitignore`, `hatch_build.py`, `releasenotes/notes/*.yaml`, `src/demo_app/__init__.py`, `src/demo_app/release_notes.py`, `src/demo_app/cli.py`, `src/demo_app/resources/.keep`) following the Hatchling custom build hook design (supporting `sdist` -> gitless `wheel`, direct `wheel`, and editable installs) with `[build-system].requires = ["hatchling", "reno", "reno-structured-output"]` and zero runtime dependency on `reno` or `reno-structured-output`; verify all files match Python `>=3.9` and project formatting conventions.
- [x] 3.2 Write `examples/bundled-release-notes/README.md` documenting the build hook pattern, why `sdist` -> `wheel` must handle gitless unpacked sdists, exact build commands for both `python -m build` and `uv build` (including testing against an unreleased local checkout with `--no-build-isolation`), shallow-clone CI caveat (`fetch-depth: 0`), and runtime display usage (`demo-app --release-notes`); verify every documented command matches the example's actual scripts and flags.

## 4. Automated Verification & Integration Checks

- [x] 4.1 Add an `example` session (and confirm the `build` session) in `noxfile.py` that copies `examples/bundled-release-notes/` into a temporary directory, initializes a fresh git repo with committed sample notes and a version tag, builds the example against the local `reno-structured-output` package, asserts `release_notes.json` exists in both `.tar.gz` and `.whl`, installs the built wheel into a clean venv without `reno` or `reno-structured-output`, and runs `demo-app --release-notes` from a non-git directory verifying expected output; verify `nox -s example` passes and leaves the repository clean.
- [x] 4.2 Run full checks: `nox -s build`, `pytest` (including mypy and coverage), `ruff check` / `ruff format --check` (if installed in the environment), and test the built `reno-structured-output` wheel's `--release-notes` flag from outside a git repo; verify all checks pass and `git status` contains no leftover generated build/resource artifacts.
