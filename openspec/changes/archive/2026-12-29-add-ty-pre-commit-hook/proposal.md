# Proposal

## Why

The repository already runs `ruff` formatting/linting and standard hygiene checks via `pre-commit`, while static type checking currently happens only through `pytest-mypy` (which passes `--mypy-ignore-missing-imports` and does not run against optional `hatchling` types during normal commits). Adding Astral's official `ty` pre-commit hook gives contributors fast, project-wide static type checking before every commit—consistent with the existing Astral toolchain (`uv` and `ruff-pre-commit`) and automatically maintained by the existing `pre-commit` Dependabot schedule.

## What Changes

- Add the official `https://github.com/astral-sh/ty-pre-commit` hook (`id: ty`, `rev: v1.5.0`) to `.pre-commit-config.yaml` with `uv check` arguments (`--isolated`, `--all-extras`, `--no-install-project`) so type checking resolves optional `hatchling` dependencies without mutating `.venv`, `uv.lock`, or invoking the project's custom build hook on commit.
- Fix the existing `ty` diagnostics in `tests/test_hatch_plugin.py` (dynamic module attribute assignment and `_FakeBuildHookInterface` constructor signature mismatch against `hatchling.builders.hooks.plugin.interface.BuildHookInterface`) so the new hook passes cleanly across the entire repository while remaining compatible with `pytest-mypy` and `ruff`.
- Out of scope: replacing or removing `pytest-mypy` from `.pytest.ini`/`pyproject.toml`, adding new Nox sessions, or modifying GitHub Actions workflows.

## Capabilities

### New Capabilities
- `pre-commit-type-checking`: Configures `pre-commit` to run project-wide static type checking with Astral's `ty` hook against the project's declared dependencies (including optional extras) without mutating workspace state, and ensures the repository passes `ty` cleanly.

### Modified Capabilities
<!-- None — no existing specification requirements are changing. -->

## Impact

- **Configuration**: `.pre-commit-config.yaml` (adds `astral-sh/ty-pre-commit` repo entry; preserves existing hooks and staged `ruff-pre-commit` update). Dependabot's existing `pre-commit` ecosystem in `.github/dependabot.yml` will automatically track `ty-pre-commit` releases.
- **Tests**: `tests/test_hatch_plugin.py` (updates fake module attribute injection and `_FakeBuildHookInterface` instantiation so both `ty` and `mypy` pass with zero diagnostics).
- **Runtime / Public API**: No changes to `src/reno_structured_output/` runtime behavior, public API, packaging metadata, or `uv.lock`.
