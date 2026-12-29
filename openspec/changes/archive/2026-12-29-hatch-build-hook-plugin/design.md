# Design

## Context

See [proposal.md](./proposal.md) for motivation and scope.

Current state:
- `pyproject.toml` targets Python `>=3.9`, uses Hatchling + `hatch-vcs`, enables strict Ruff rules (including `UP`, `S`, `TRY`, `I`, `F`, `E`), and runs `pytest` with `--mypy --mypy-ignore-missing-imports --cov --cov-branch`.
- Core `dev` dependency group does not include `hatchling`.
- Both root `hatch_build.py` and `examples/bundled-release-notes/hatch_build.py` currently duplicate the exact same `sdist` / `wheel` / `.git` / editable / JSON-generation logic.

## Goals / Non-Goals

**Goals:**
- Ship a reusable Hatchling build hook plugin inside `reno-structured-output` so consumers need only `pyproject.toml` config (no `hatch_build.py`, no duplicated `[tool.hatch.build].artifacts`, and no separate `reno` entry in `[build-system].requires` since `reno` is already a dependency of `reno-structured-output`).
- Keep `hatchling` out of core runtime dependencies.
- Reuse one shared build-support helper for both the plugin and root dogfooding `hatch_build.py`.
- Verify real Hatchling plugin entry-point loading end-to-end in `nox -s example`.

**Non-Goals:**
- Publishing a separate `hatch-reno-structured-output` package (single distribution is simpler for this repository's size).
- Removing root `hatch_build.py` (dogfooding cannot list `reno-structured-output` in its own `[build-system].requires` due to circular bootstrapping).
- Adding non-Hatchling build-backend plugins in this change.

## Decisions

### 1. Split pure build logic from Hatchling adapter
- **Decision**:
  - `src/reno_structured_output/_build_support.py`: pure helper module using only stdlib + `reno_structured_output.collect_notes`. Exposes:
    - `resolve_output_path(root: Path, output: object) -> tuple[Path, str]` — validates `output` is a non-empty relative path string, resolves it, confirms it stays within `root.resolve()`, and returns `(abs_path, rel_posix_path)`.
    - `generate_release_notes_json(root: Path, output_path: Path, *, rel_notes_dir: str | None = None, indent: int | None = 2) -> None` — calls `collect_notes(Config(str(root), relnotesdir=rel_notes_dir))` and writes UTF-8 JSON with trailing newline.
    - `run_build_hook(root: Path, target_name: str, version: str, build_data: dict[str, Any], *, output: object, rel_notes_dir: str | None = None, indent: int | None = 2) -> None` — implements the target/git/editable decision matrix and appends `rel_posix_path` to `build_data["artifacts"]` (if not already present) whenever the output file is produced or reused.
  - `src/reno_structured_output/hatch_hooks.py`: thin Hatchling plugin registering `RenoStructuredOutputBuildHook` (`PLUGIN_NAME = "reno-structured-output"`) via `@hookimpl def hatch_register_build_hook()`.
- **Rationale**: Keeps `hatchling` completely out of core imports and allows `pytest` (with `mypy` + branch coverage) to test every single branch of the build logic directly without adding `hatchling` to core dependencies.
- **Alternative considered**: Put everything inside `hatch_hooks.py`. Rejected because importing it during tests without `hatchling` installed would fail with `ModuleNotFoundError`.

### 2. Optional `hatch` extra + entry point in `pyproject.toml`
- **Decision**:
  - Add `[project.optional-dependencies]` with `hatch = ["hatchling"]`.
  - Add `[project.entry-points.hatch]` with `reno-structured-output = "reno_structured_output.hatch_hooks"`.
- **Rationale**: Hatchling only loads `[project.entry-points.hatch]` when Hatchling itself is executing, so `hatchling` is guaranteed present at plugin-load time. Consumers can write either `requires = ["hatchling", "reno-structured-output"]` or `requires = ["reno-structured-output[hatch]"]`.
- **Alternative considered**: Put `hatchling` in core `dependencies`. Rejected because CLI and library users shouldn't pull in a build backend they don't use.

### 3. Plugin configuration options
- **Decision**: Under `[tool.hatch.build.hooks.reno-structured-output]`:
  - `output` (required `str`): relative path within project root, e.g. `"src/demo_app/resources/release_notes.json"`.
  - `rel-notes-dir` (optional `str`): forwarded to `Config(..., relnotesdir=...)`.
  - `indent` (optional `int | bool`, default `2`): JSON indentation; `false` maps to `None` (compact single-line JSON), `int` passed directly to `json.dumps`. Reject invalid types (e.g. strings/floats/non-false bools) with `ValueError`.
- **Rationale**: TOML has no `null` literal, so `indent = false` is the cleanest way to opt into compact JSON.

### 4. Root `hatch_build.py` delegates to `_build_support.py`
- **Decision**: Root `hatch_build.py` still temporarily prepends `src/` to `sys.path` (avoiding self-dependency), imports `run_build_hook` from `reno_structured_output._build_support`, and calls it with `output="src/reno_structured_output/resources/release_notes.json"`.
- **Rationale**: Single source of truth for the `sdist` / `wheel` / `.git` / editable behavior while preserving self-contained dogfooding builds.

### 5. `build_data["artifacts"]` safety
- **Decision**: Use `artifacts = build_data.setdefault("artifacts", [])` and append `rel_posix_path` only if it is not already in `artifacts`.
- **Rationale**: Avoids duplicate entries when consumers also list the path in static `[tool.hatch.build].artifacts`, and works even when unit tests pass `{}` as `build_data`.

## Risks / Trade-offs

- **Entry-point discovery requires package installation** → An uninstalled source checkout won't expose `[project.entry-points.hatch]`. Mitigation: `nox -s example` installs `"."` into the session venv, and root dogfooding continues to use `hatch_build.py`.
- **`hatch_hooks.py` coverage in `pytest`** → Because `hatchling` isn't in `dev`, `hatch_hooks.py` can be tested with lightweight stub modules or kept thin enough that `nox -s example` exercises the real Hatchling integration end-to-end. Adding a `hatch_hooks.py` unit test using `monkeypatch.setitem(sys.modules, ...)` is clean, zero-dependency, and guarantees 100% coverage without pulling `hatchling` into `dev`.
