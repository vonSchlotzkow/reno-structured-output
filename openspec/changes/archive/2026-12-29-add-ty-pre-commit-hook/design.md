# Design

## Context

See [proposal.md](proposal.md) for motivation. Currently:
- `.pre-commit-config.yaml` configures `astral-sh/ruff-pre-commit` (`rev: v0.17.8` in the working tree) and `pre-commit/pre-commit-hooks` (`rev: v6.0.0`).
- `.github/dependabot.yml` already schedules weekly updates for both `uv` and `pre-commit` ecosystems.
- `pyproject.toml` declares `hatchling` under `[project.optional-dependencies].hatch` and `[build-system].requires` (not under `[dependency-groups].dev`), and enables `[tool.hatch.build.hooks.custom]` (`hatch_build.py`), which runs `reno` to generate `src/reno_structured_output/resources/release_notes.json` during builds.
- Static type checking currently runs only via `pytest-mypy` (`--mypy --mypy-ignore-missing-imports` in `.pytest.ini`), where `hatchling` is not installed in the `dev` group.
- Running `uv check --isolated --all-extras --no-install-project` with `ty 1.5.0` reports zero diagnostics in `src/` and `hatch_build.py`, and four diagnostics in `tests/test_hatch_plugin.py` (lines 183–184 and 206–214).

## Goals / Non-Goals

**Goals:**
- Run project-wide `ty` type checking in `pre-commit` using Astral's official `astral-sh/ty-pre-commit` repository, pinned to `v1.5.0` (so Dependabot automatically keeps it updated).
- Resolve optional `hatchling` types during `ty` checks without duplicating dependencies in `.pre-commit-config.yaml` or changing `pyproject.toml` dependency groups.
- Keep `pre-commit` invocations fast and side-effect-free (no mutation of `.venv` or `uv.lock`, and no custom Hatchling build execution on every commit).
- Resolve all existing `ty` diagnostics in `tests/test_hatch_plugin.py` without breaking `pytest`, `pytest-mypy`, or `ruff`.

**Non-Goals:**
- Removing or modifying `pytest-mypy` configuration in `.pytest.ini` or `pyproject.toml`.
- Adding a new `nox` session or changing GitHub Actions workflows.
- Adding a `[tool.ty]` configuration section in `pyproject.toml` unless required (none is needed right now because defaults work cleanly once `tests/test_hatch_plugin.py` is fixed).

## Decisions

### 1. Use `https://github.com/astral-sh/ty-pre-commit` (`rev: v1.5.0`, `id: ty`)
- **Decision**: Configure the official `astral-sh/ty-pre-commit` repository rather than a `repo: local` hook invoking `uvx ty check` or `ty check`.
- **Rationale**:
  - Matches the existing `astral-sh/ruff-pre-commit` setup in `.pre-commit-config.yaml`.
  - Integrates automatically with `.github/dependabot.yml`'s `package-ecosystem: "pre-commit"` schedule for version bumps.
  - Invokes `uv check --quiet --preview-features=check-command --ty-version=1.5.0` with `pass_filenames: false` and `always_run: true`, automatically resolving dependencies from `pyproject.toml`/`uv.lock` without maintaining `additional_dependencies` in `.pre-commit-config.yaml`.
- **Alternatives considered**:
  - `repo: local` running `ty check`: requires every developer to have `ty` and an up-to-date `.venv` installed locally (for instance, a stale Python 3.9 `.venv` fails immediately) and receives no Dependabot updates.
  - `repo: local` running `uvx ty check`: pins no version cleanly via Dependabot and still depends on local `.venv` discovery unless wrapped with `uv check`.

### 2. Pass `args: [--isolated, --all-extras, --no-install-project]` to the `ty` hook
- **Decision**: Configure the hook entry as:
  ```yaml
  - repo: https://github.com/astral-sh/ty-pre-commit
    rev: v1.5.0
    hooks:
      - id: ty
        args: [--isolated, --all-extras, --no-install-project]
  ```
- **Rationale**:
  - `--all-extras`: installs `[project.optional-dependencies]` (specifically `hatch = ["hatchling"]`) in the check environment so `hatch_build.py` and `src/reno_structured_output/hatch_hooks.py` type-check against real `hatchling` types instead of failing with `import-not-found`. Using `--all-extras` (rather than hardcoding `--extra=hatch`) also covers any future extras automatically.
  - `--isolated`: uses a temporary uv virtual environment and leaves `.venv` and `uv.lock` untouched, preventing surprise working-tree changes or stale-venv issues during commits.
  - `--no-install-project`: skips building and installing `reno-structured-output` into the temporary environment, avoiding running `hatch_build.py` (which invokes `reno` against git history) on every commit while still checking `src/reno_structured_output` directly as first-party code.
- **Alternatives considered**:
  - Adding `hatchling` to `[dependency-groups].dev`: would alter `pyproject.toml`, `uv.lock`, and all Nox `test` environments (changing mypy's behavior under `--mypy` across Python 3.11–3.15) just to satisfy a pre-commit hook.
  - Omitting `--isolated`: risks mutating a contributor's `.venv` or `uv.lock` during `git commit`.
  - Omitting `--no-install-project`: triggers `Building reno-structured-output` (and custom Hatchling build hook execution) on hook runs, adding unnecessary overhead and side effects.

### 3. Fix existing `ty` diagnostics in `tests/test_hatch_plugin.py`
- **Decision**: Update `test_hatch_hooks_registration_and_initialize` in `tests/test_hatch_plugin.py`:
  1. Replace direct attribute assignments on `types.ModuleType` (`interface_mod.BuildHookInterface = ...` and `hatch_plugin_mod.hookimpl = ...` with `# type: ignore[attr-defined]`) with `setattr(...)`, eliminating both `ty`'s `missing-attribute` errors and the mypy-specific `# type: ignore[attr-defined]` comments.
  2. Align `_FakeBuildHookInterface.__init__` with Hatchling's actual `BuildHookInterface.__init__(self, root, config, build_config, metadata, directory, target_name, app=None)` parameter order, and pass typed placeholder arguments (`cast(Any, None)` for `build_config` and `metadata`) when instantiating `hook_cls(...)`.
- **Rationale**:
  - `ty` specializes `importlib.import_module("reno_structured_output.hatch_hooks")` and statically checks `hook_cls(...)` against `BuildHookInterface.__init__` from `hatchling`.
  - Matching Hatchling's real constructor parameter order resolves both `missing-argument` and `invalid-argument-type` diagnostics cleanly without `# type: ignore` suppressions, keeps the test faithful to Hatchling's real interface, and remains fully compatible with `pytest-mypy` and `ruff`.
- **Alternatives considered**:
  - Adding `# ty: ignore[...]` comments: leaves the test using a fake constructor signature that contradicts Hatchling's actual `BuildHookInterface.__init__` parameter order (`(root, target_name, config)` vs `(root, config, ..., target_name)`).
  - Excluding `tests/` from `ty`: sacrifices type checking across the test suite.

## Risks / Trade-offs

- **`uv check` experimental status** → `astral-sh/ty-pre-commit` pins a matched `ty` and `uv` pair per release (`--preview-features=check-command --ty-version=1.5.0`), insulating the repo from unpinned upstream CLI changes until Dependabot bumps `rev` in a PR.
- **First-run hook environment download** → The first `pre-commit run ty` invocation downloads the `ty-pre-commit` hook environment and caches wheels via `uv`; subsequent runs reuse `uv`'s global cache and complete in milliseconds.
- **Offline commits with `--isolated`** → Because `--isolated` installs into a temporary environment from `uv`'s cache, a contributor who has never populated the `uv` cache offline would need network access once to warm the cache (same as `pre-commit`'s initial hook installation).
