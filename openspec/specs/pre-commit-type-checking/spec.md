# pre-commit-type-checking Specification

## Purpose

Configures `pre-commit` to run project-wide static type checking with `ty` against the repository's declared dependencies without mutating workspace state, ensuring type errors are caught before commit.

## Requirements

### Requirement: Pre-commit configuration includes the official `ty` hook
The repository's `.pre-commit-config.yaml` SHALL configure the official `https://github.com/astral-sh/ty-pre-commit` repository with a pinned release tag (`rev`) and enable the `ty` hook alongside the existing hooks.

#### Scenario: Inspecting `.pre-commit-config.yaml`
- **WHEN** a contributor or pre-commit runner reads `.pre-commit-config.yaml`
- **THEN** a repository entry for `https://github.com/astral-sh/ty-pre-commit` with a pinned release `rev` and hook `id: ty` is present
- **THEN** all existing `ruff`, `ruff-format`, and `pre-commit-hooks` entries remain intact

#### Scenario: Validating pre-commit configuration syntax
- **WHEN** `pre-commit validate-config` runs against the repository
- **THEN** the configuration validates without errors

### Requirement: Hook resolves optional project dependencies without mutating workspace state
The `ty` pre-commit hook SHALL pass arguments that resolve the project's optional extras (including `hatchling`), isolate its checking environment so local virtual environments and `uv.lock` are not mutated, and avoid building/installing the project package during commits.

#### Scenario: Running the `ty` hook in an isolated environment
- **WHEN** `pre-commit run ty --all-files` executes on a clean repository checkout
- **THEN** optional dependencies declared in `pyproject.toml` (such as `hatchling` from the `hatch` extra) are resolved during type checking so Hatchling hook modules type-check cleanly
- **THEN** `git status` shows no modifications to `uv.lock` or tracked files, and no local `.venv` mutation or build-hook execution is required

### Requirement: Repository passes `ty` type checking without diagnostics
The repository's Python sources, build scripts, and tests SHALL pass the `ty` pre-commit hook with zero diagnostics while preserving compatibility with existing `pytest` (including `pytest-mypy`) and `ruff` checks.

#### Scenario: Running the `ty` pre-commit hook across all files
- **WHEN** `pre-commit run ty --all-files` runs against the repository
- **THEN** the hook exits with status `0` and reports zero diagnostics

#### Scenario: Existing test, mypy, and pre-commit checks remain green
- **WHEN** the existing `pytest` suite (including `--mypy`) and all other configured `pre-commit` hooks run
- **THEN** all tests, `mypy` checks, and hooks continue to pass without regressions
