# Design

## Context

See `proposal.md` for motivation. Currently, the repository pins Python `>=3.9` across `pyproject.toml`, `examples/bundled-release-notes/pyproject.toml`, `.python-version` (`3.9`), and `noxfile.py` (`3.9`–`3.14`). `uv.lock` carries six resolution-marker splits and ~20 duplicated packages to accommodate `<3.10` and `3.10.*`, holds back dev dependencies such as `mypy` (`1.15.0`) and `pytest` (`8.4.2`), and pins `pyyaml 6.0.3` which lacks `cp315` wheels.

The test suite runs `pytest` with `--mypy --mypy-ignore-missing-imports --cov --cov-branch` via `nox-uv` (`options.default_venv_backend = "uv"`), and CI discovers and runs Nox sessions dynamically in `.github/workflows/run-nox-sessions.yml`. Ruff (`UP` enabled) infers its target Python version from `requires-python`, and a dry-run check with `--target-version py311` already passes with no code changes required.

## Goals / Non-Goals

**Goals:**
- Declare and verify Python `3.11`–`3.15` support consistently across packaging metadata, the consumer example, `.python-version`, `noxfile.py`, and `uv.lock`.
- Ensure all Nox sessions (`test` across `3.11`–`3.15`, `build`, and `example`) pass locally and remain compatible with GitHub Actions CI.
- Document the breaking Python version floor change and Python 3.15 addition in a `reno` release note.

**Non-Goals:**
- Refactoring existing source code to adopt Python 3.11-only syntax or stdlib APIs unless required for Python 3.15 compatibility or lint compliance.
- Changing public CLI/API behavior or Hatchling plugin semantics.
- Supporting Python 3.16 pre-releases (development branch).

## Decisions

### 1. Raise minimum version to `>=3.11` (`3.11`–`3.15`)
- **Decision**: Drop Python `3.9` and `3.10` and set `requires-python = ">=3.11"` with Trove classifiers and Nox test matrix `3.11`–`3.15`.
- **Rationale**: Both 3.9 (Oct 2025) and 3.10 (Oct 2026) are EOL, and upstream `reno` requires `>=3.11`. Dropping both at once keeps the CI matrix compact (5 versions) and removes all `<3.11` lockfile splits in one clean pre-1.0 change.
- **Alternatives considered**:
  - *Drop only 3.9 (`>=3.10`)*: Still tests an EOL Python release and retains `3.10.*` lockfile splits.
  - *Keep `>=3.9`*: Maintains 7 matrix jobs including two EOL versions and risks tooling conflicts with Python 3.15.

### 2. Set `.python-version` to `3.11`
- **Decision**: Update `.python-version` from `3.9` to `3.11`.
- **Rationale**: Mirrors the existing repository convention of pinning `.python-version` to the minimum supported Python version so default local development catches accidental reliance on newer Python features early.
- **Alternatives considered**: Setting `.python-version` to `3.15` (would make it easier to miss 3.11 incompatibilities during everyday local runs).

### 3. Refresh and upgrade `uv.lock` for `>=3.11` and Python 3.15
- **Decision**: Re-lock with `uv lock --upgrade` after updating `pyproject.toml` so `pyyaml` (which added `cp315` wheels in `6.0.4+`), `pytest`, `mypy`, and build/test tooling resolve cleanly on Python `3.11`–`3.15` without `<3.11` marker splits.
- **Rationale**: `pyyaml 6.0.3` has no `cp315` wheels and older `mypy`/`pytest` versions can fail or warn under Python 3.15. Upgrading the lockfile resolves both at once while keeping `pyproject.toml` dependency lower bounds minimal unless a newer floor is genuinely required for Python 3.15.
- **Alternatives considered**: Locking without `--upgrade` (would keep `pyyaml 6.0.3` and force C-extension source builds on 3.15, and could leave older `mypy`/`pytest` incompatible with 3.15).

### 4. Verify CI provisioning for Python 3.15 in `run-nox-sessions.yml`
- **Decision**: Inspect and, if needed, update `.github/workflows/run-nox-sessions.yml` so both `generate-jobs` and `checks` reliably have `nox-uv` / `uv` available to provision Python `3.11`–`3.15` (since `noxfile.py` sets `options.default_venv_backend = "uv"`, `uv` can automatically download Python 3.15 even if `wntrblm/nox` does not pre-install it).
- **Rationale**: Relying solely on `wntrblm/nox@main` for newly released Python 3.15 can fail if the runner toolcache lags behind `uv`'s managed Python builds; additionally, the `checks` job should ensure `nox-uv` is installed consistently with `generate-jobs`.

### 5. Document breaking floor bump via `reno` release note
- **Decision**: Add a YAML note under `releasenotes/notes/` with an `upgrade` entry for dropping Python 3.9/3.10 and a `features` entry for adding Python 3.15 support.
- **Rationale**: This package bundles and publishes its own `reno` release notes; documenting the `requires-python` bump gives users clear upgrade guidance.

## Risks / Trade-offs

- **[Risk] Dependency or test failure on Python 3.15** (e.g., `reno`, `dulwich`, `pytest-mypy`, or `mypy` incompatibilities on 3.15) → Mitigation: Run `nox -s test-3.15`, `nox -s build`, and `nox -s example` locally on `cpython-3.15.2` during implementation and adjust dependency lower bounds or compatibility fixes if any surface.
- **[Risk] Users on EOL Python 3.9 or 3.10 cannot install newer releases** → Mitigation: Declare `requires-python = ">=3.11"` so `pip`/`uv` automatically select the last compatible `0.7.x` release, and document the change clearly in `releasenotes/notes/`.
- **[Risk] GitHub Actions CI lacks pre-installed Python 3.15 or `nox-uv` in `checks`** → Mitigation: Ensure `.github/workflows/run-nox-sessions.yml` installs `nox-uv` (which provides `uv` backend integration) and allows `uv` to manage Python interpreters for the discovered sessions.
