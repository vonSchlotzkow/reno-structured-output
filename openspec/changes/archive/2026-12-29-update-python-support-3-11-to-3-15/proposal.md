# Proposal

## Why

Python 3.15 is now released and actively maintained, while Python 3.9 (EOL October 2025) and Python 3.10 (EOL October 2026) have reached end-of-life and upstream `reno` requires Python `>=3.11`. Updating `reno-structured-output` to support and test Python 3.11 through 3.15 keeps the package compatible with current Python releases while eliminating lockfile splits and outdated dev-tooling constraints caused by EOL interpreters.

## What Changes

- **BREAKING**: Raise the minimum supported Python version from `>=3.9` to `>=3.11` (dropping support for EOL Python 3.9 and 3.10) in package metadata (`pyproject.toml`) and the bundled consumer example (`examples/bundled-release-notes/pyproject.toml`).
- Add official Python 3.15 compatibility and update PyPI Trove classifiers to list Python `3.11` through `3.15`.
- Update the Nox test matrix (`noxfile.py`) from Python `3.9`–`3.14` to `3.11`–`3.15` and update `.python-version` from `3.9` to `3.11`.
- Refresh `uv.lock` for `requires-python = ">=3.11"` so dependency resolution removes 3.9/3.10 splits and pulls in Python 3.15-compatible wheels and tooling (such as newer `pyyaml`, `pytest`, and `mypy`).
- Verify and, if needed, update the GitHub Actions Nox workflow (`.github/workflows/run-nox-sessions.yml`) so Python `3.11`–`3.15` sessions run cleanly in CI.
- Add a `reno` release note documenting the addition of Python 3.15 support and the removal of Python 3.9 and 3.10.

## Capabilities

### New Capabilities
- `python-version-support`: Defines the supported Python interpreter window (`>=3.11`, covering Python 3.11–3.15) across package metadata, Trove classifiers, the consumer example, local/CI test matrices, and lockfile resolution.

### Modified Capabilities
<!-- No existing spec requirements change; `pypi-distribution-publishing` already requires Trove classifiers without pinning specific Python versions. -->

## Impact

- **Packaging metadata**: `pyproject.toml`, `examples/bundled-release-notes/pyproject.toml`, `.python-version`.
- **Testing & CI**: `noxfile.py`, `.github/workflows/run-nox-sessions.yml`.
- **Dependencies**: `uv.lock` refreshed for `>=3.11` (no breaking runtime API changes for users on Python 3.11+; users on Python 3.9 or 3.10 remain on prior `reno-structured-output` releases).
- **Release notes**: New YAML note under `releasenotes/notes/`.
