# Tasks

## 1. Fix Existing `ty` Diagnostics in Tests

- [x] 1.1 Update `test_hatch_hooks_registration_and_initialize` in `tests/test_hatch_plugin.py` to use `setattr` for fake `hatchling` module attributes (removing the `# type: ignore[attr-defined]` comments) and align `_FakeBuildHookInterface.__init__` and the `hook_cls(...)` call with Hatchling's `BuildHookInterface.__init__(self, root, config, build_config, metadata, directory, target_name, app=None)` signature; verify with `uv check --isolated --all-extras --no-install-project` exiting `0` and `uv run --group dev pytest tests/test_hatch_plugin.py` passing (including `--mypy`).

## 2. Configure `ty` Pre-Commit Hook

- [x] 2.1 Add `https://github.com/astral-sh/ty-pre-commit` (`rev: v1.5.0`, hook `id: ty` with `args: [--isolated, --all-extras, --no-install-project]`) to `.pre-commit-config.yaml` while preserving all existing hooks and the staged `ruff-pre-commit` revision; verify with `pre-commit validate-config` exiting `0`.

## 3. End-to-End Verification

- [x] 3.1 Run `pre-commit run ty --all-files` and verify it exits `0` with zero diagnostics and leaves `uv.lock` and tracked files unmodified (`git diff -- uv.lock` is empty).
- [x] 3.2 Run all configured pre-commit hooks (`pre-commit run --all-files`) and the full test suite (`uv run --group dev pytest`) to confirm `ruff`, `ruff-format`, `pre-commit-hooks`, `ty`, unit tests, and `pytest-mypy` all pass without regressions.
