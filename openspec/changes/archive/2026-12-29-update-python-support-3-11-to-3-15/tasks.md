# Tasks

## 1. Python Version Metadata & Lockfile

- [x] 1.1 Update `pyproject.toml` to set `requires-python = ">=3.11"` and replace Trove Python classifiers `3.9`–`3.14` with `3.11`–`3.15`, update `examples/bundled-release-notes/pyproject.toml` to `requires-python = ">=3.11"`, and update `.python-version` to `3.11`; verify with `ruff check` and `ruff format --check` that all source and test files pass under Python `>=3.11`.
- [x] 1.2 Refresh `uv.lock` with `uv lock --upgrade` for `requires-python = ">=3.11"` (removing `<3.11` resolution splits and pulling Python 3.15-compatible wheels/tooling such as `pyyaml` with `cp315` wheels); verify `uv lock --check` passes and inspect `uv.lock` to confirm `requires-python = ">=3.11"` with no `3.9` or `3.10` markers.
- [x] 1.3 Add a `reno` release note under `releasenotes/notes/` documenting added Python 3.15 support (`features`) and dropped Python 3.9/3.10 support (`upgrade`); verify `uv run reno-structured-output --pretty` parses and includes the new note cleanly.

## 2. Nox Matrix & CI Workflow

- [x] 2.1 Update `noxfile.py` so the `test` session targets `python=["3.11", "3.12", "3.13", "3.14", "3.15"]`; verify `nox --json -l` lists `test-3.11` through `test-3.15` (plus `build` and `example`) and no `3.9` or `3.10` sessions.
- [x] 2.2 Review and update `.github/workflows/run-nox-sessions.yml` so both `generate-jobs` and `checks` can reliably discover and run all `nox-uv` sessions including `test-3.15` (ensuring `nox-uv` / `uv` provisioning works for Python 3.15 on GitHub Actions); verify the workflow YAML passes syntax validation (e.g., `python3 -c 'import yaml; yaml.safe_load(open(".github/workflows/run-nox-sessions.yml"))'`).

## 3. Cross-Version Verification

- [x] 3.1 Run the full Nox `test` matrix across Python `3.11`, `3.12`, `3.13`, `3.14`, and `3.15` (`nox -s test`), addressing any Python 3.15 compatibility issues if discovered; verify all unit tests, `mypy`, and branch coverage checks pass on every version.
- [x] 3.2 Run `nox -s build` and `nox -s example`, and inspect the built wheel/sdist metadata (`Requires-Python: >=3.11` and Python `3.11`–`3.15` classifiers with no `3.9`/`3.10`) plus `twine check --strict`; verify `git status` shows no untracked generated build artifacts.
