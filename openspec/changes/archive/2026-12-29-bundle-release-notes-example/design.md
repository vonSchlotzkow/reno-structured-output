# Design

## Context

See [proposal.md](./proposal.md) for motivation and scope.

Current repository state relevant to this design:
- `pyproject.toml` targets Python `>=3.9`, uses `hatchling` + `hatch-vcs`, and enables strict Ruff rules (including `UP`, `S`, `TRY`, `I`, `F`, `E`).
- `.pytest.ini` runs `--mypy --mypy-ignore-missing-imports --cov --cov-branch`.
- `.github/workflows/run-nox-sessions.yml` dynamically executes every session returned by `nox --json -l`.
- `.github/workflows/publish-to-pypi.yml` runs `actions/checkout@v4` with default shallow depth (`fetch-depth: 1`).
- Uncommitted working-tree work started dogfooding with `hatch_build.py`, `src/reno_structured_output/resources/{.keep,relNo.json,relNo.md}`, commented-out `reno`/`reno-structured-output` in `[build-system].requires`, `[tool.hatch.build.targets.sdist.hooks.custom]`, a `build` nox session, and an additive `meta` block in `src/reno_structured_output/collect_notes.py`.

## Goals / Non-Goals

**Goals:**
- Provide a clean, idiomatic, Python `>=3.9`-compatible example under `examples/bundled-release-notes/` showing downstream consumption of `reno-structured-output` via Hatchling.
- Handle both standard two-stage builds (`sdist` -> gitless `wheel`, as performed by `python -m build` and `uv build`) and direct wheel builds (`--wheel`).
- Complete dogfooding in `reno-structured-output` itself without circular PyPI build dependencies or committed generated files.
- Keep verification automated, isolated (never polluting the parent git repo or leaving untracked generated files), and aligned with existing `nox`, `pytest`, `mypy`, and `ruff` checks.

**Non-Goals:**
- Supporting non-Hatchling build backends (e.g., `setuptools`, `flit`, `maturin`) in this change.
- Redesigning the existing `relnotes` schema produced by `collect_notes()` beyond keeping the additive `meta` block.
- Bundling rendered Markdown (`relNo.md`) via `reno report` as a required runtime artifact; only the structured JSON is needed for programmatic display. (See decision below.)

## Decisions

### 1. Standardized resource path and JSON-only bundling
- **Decision**: Bundle a single generated file named `release_notes.json` inside `<pkg>/resources/` (e.g., `src/demo_app/resources/release_notes.json` in the example and `src/reno_structured_output/resources/release_notes.json` in the root package). Drop the unfinished `relNo.md` / `relNo.json` naming and remove the uncommitted generated files, replacing them with `.gitignore` entries (while keeping `resources/.keep` or creating the directory on demand during build).
- **Rationale**: A descriptive filename (`release_notes.json`) is clearer for users reading the example. Keeping only the JSON output avoids coupling the runtime display to `reno report` / RST-to-Markdown tooling and keeps the build hook minimal.
- **Alternative considered**: Keep both `relNo.md` and `relNo.json` from the uncommitted draft. Rejected because `relNo.md` is not consumed by Python code and adds an extra unused `reno report` step.

### 2. Handling `sdist` -> `wheel` (gitless) and direct `--wheel` builds in Hatchling
- **Decision**: Register the custom build hook for **both** targets via `[tool.hatch.build.hooks.custom]` (not `sdist`-only), and list the generated JSON under `[tool.hatch.build] artifacts = ["src/<pkg>/resources/release_notes.json"]` so Hatchling includes it in both `sdist` and `wheel` even when `.gitignore`d.
  Inside `CustomBuildHook.initialize(self, version, build_data)`:
  1. Resolve `output_path = Path(self.root) / "src" / "<pkg>" / "resources" / "release_notes.json"`.
  2. For `self.target_name == "sdist"`: always generate fresh JSON from git/`reno` (fail loudly if generation fails).
  3. For `self.target_name == "wheel"`: if `output_path` already exists **and** `(Path(self.root) / ".git")` does not exist (building from unpacked sdist), reuse it; if `.git` exists, generate fresh JSON (so direct `python -m build --wheel` / `uv build --wheel` always produces up-to-date notes); if neither `.git` nor `output_path` exists, fail with a clear message explaining that release notes must be generated from a git checkout or sdist.
  4. Ensure parent directory exists and write UTF-8 JSON with `indent=2`.
  - For editable installs (`self.target_name == "wheel"` with `version == "editable"`), generate only if `.git` exists, otherwise skip gracefully so editable install doesn't break in gitless environments.
- **Rationale**: Using `[tool.hatch.build.targets.sdist.hooks.custom]` alone fails for direct wheel builds (`python -m build --wheel`, `uv build --wheel`, `pip wheel .`). Using an unconditional hook fails when `python -m build` unpacks the sdist (which has no `.git`) to build the wheel. Checking `target_name` + `.git` + existing artifact handles every build mode cleanly.
- **Alternative considered**: Commit `release_notes.json` to git. Rejected because committed generated files cause noisy diffs and stale notes between releases.

### 3. Avoiding circular build dependency in dogfooding vs. consumer example
- **Decision**:
  - In `examples/bundled-release-notes/pyproject.toml`: declare `[build-system].requires = ["hatchling", "reno", "reno-structured-output"]` because it represents a real downstream consumer. In its `README.md`, document how to build against an unreleased local checkout (e.g., `uv build --no-build-isolation` or installing the local wheel/editable package).
  - In root `pyproject.toml`: declare `[build-system].requires = ["hatchling", "hatch-vcs", "pyyaml", "reno"]` (no self-dependency on `reno-structured-output`!). In root `hatch_build.py`, invoke the local source tree directly by temporarily adding `src/` to `sys.path` and calling `reno_structured_output.collect_notes(Config(self.root))`, serializing with `json.dumps(..., indent=2)`.
- **Rationale**: Listing `reno-structured-output` in its own `[build-system].requires` creates a circular bootstrap problem: builds either pull an old published version from PyPI or fail offline/on unreleased changes. Calling the local source tree guarantees the package bundles notes using its own current code.
- **Alternative considered**: Shelling out to `reno-structured-output -p` in root `hatch_build.py`. Rejected because that binary does not exist in an isolated build environment unless self-listed as a build dependency.

### 4. Handling `meta.generated_by` when uninstalled
- **Decision**: In `src/reno_structured_output/collect_notes.py`, wrap `metadata.version(__package__)` in a `try ... except metadata.PackageNotFoundError` (and guard `__package__` being `None` for mypy) falling back to `"unknown"`.
- **Rationale**: When root `hatch_build.py` imports `reno_structured_output` directly from `src/` inside an isolated PEP 517 build environment, `reno-structured-output` is **not** installed as a distribution, so `metadata.version("reno_structured_output")` would raise `PackageNotFoundError`! Catching it makes the `collect_notes()` call reliable in build hooks, tests, and uninstalled checkouts.

### 5. Runtime loading and display API (Python `>=3.9`)
- **Decision**:
  - Use `importlib.resources.files("<pkg>.resources").joinpath("release_notes.json").read_text(encoding="utf-8")` (available since Python 3.9, matching `requires-python = ">=3.9"`).
  - Provide a small, reusable formatter function (e.g., `load_bundled_notes()` and `format_release_notes(data)`) in both the example package (`demo_app.release_notes`) and the root package (`reno_structured_output.bundled_notes`), raising `FileNotFoundError` with an actionable message if the resource is missing.
  - Note: in `demo_app` (the example), keep the code standalone with zero runtime dependency on `reno` or `reno-structured-output` — only stdlib (`importlib.resources`, `json`, `argparse`)! That is a key selling point to showcase to users.
  - In root `cli.py`, add `--release-notes` flag to display the bundled notes and return `0` without scanning `reporoot` (and print a clear message to `stderr` + return non-zero if unavailable).
  - In `demo_app`, provide a console script (e.g., `demo-app` with `--release-notes` or subcommand) so users can run `demo-app --release-notes` after installing the wheel.

### 6. Automated verification strategy
- **Decision**:
  - Add a `verify-example` session (or extend `noxfile.py` with `example` session) in `noxfile.py` that:
    1. Creates a temporary directory (`tempfile.TemporaryDirectory`).
    2. Copies `examples/bundled-release-notes/` into it (excluding any caches/build output).
    3. Initializes a fresh git repo (`git init`, sets dummy user name/email, commits all files, creates tag `v0.1.0`, optionally adds a second unreleased note or `v0.2.0` tag so both released and unreleased notes are demonstrated).
    4. Builds `sdist` and `wheel` for the root repo (or uses the local wheel) and builds the example with `python -m build --no-isolation` (inside a temp venv that has `hatchling`, `build`, `reno`, and the local `reno-structured-output` installed) — proving real PEP 517 hook execution against the current codebase!
    5. Verifies `release_notes.json` exists inside both the `.tar.gz` sdist and `.whl` wheel archives.
    6. Installs the built example wheel into a clean separate venv (without `reno`, `reno-structured-output`, or `git` usage) and runs `demo-app --release-notes` from a non-git directory, asserting expected version, category, and note text appear in stdout.
  - Keep the existing `test` nox session focused on unit tests + mypy + coverage (fast across Python 3.9–3.14), adding unit tests for:
    - `meta` block present in `collect_notes()` output and `PackageNotFoundError` fallback.
    - Bundled notes loader/formatter and `--release-notes` CLI behavior (both present and missing resource cases).
  - Update `.github/workflows/publish-to-pypi.yml` checkout step to include `fetch-depth: 0` so `reno` sees all release tags and note history when building release distributions in CI.
  - Keep `ruff` happy in `hatch_build.py` and example code (e.g., using `sys.executable` + checked args or in-process calls, explicit `encoding="utf-8"`, clean imports, no `print` debug clutter).

## Risks / Trade-offs

- **Shallow git clones in CI** → `reno` relies on full git commit and tag history. Mitigation: set `fetch-depth: 0` in `.github/workflows/publish-to-pypi.yml` (and document it in `examples/bundled-release-notes/README.md`).
- **Build-hook `release_notes.json` left on disk after local builds** → Because Hatchling runs hooks against the project directory, running `python -m build` leaves `src/<pkg>/resources/release_notes.json` on disk. Mitigation: add both `src/reno_structured_output/resources/release_notes.json` and `examples/bundled-release-notes/src/demo_app/resources/release_notes.json` to `.gitignore`, while explicitly including them via `[tool.hatch.build] artifacts`.
- **CI runtime with `example` nox session** → `.github/workflows/run-nox-sessions.yml` auto-discovers every nox session and runs each in parallel. Adding one `example` session (single default Python version or matrix) adds one parallel CI job, keeping `test` fast and unchanged.
- **Uncommitted local changes** → Root working tree currently has uncommitted edits in `noxfile.py`, `pyproject.toml`, `src/reno_structured_output/collect_notes.py`, untracked `hatch_build.py`, `src/reno_structured_output/resources/`, and staged `releasenotes/notes/dogfooding-71e99546f4dcb815.yaml`. During implementation, those files will be cleanly reconciled into the final design (and `relNo.json` / `relNo.md` removed).
- **Root `test_collect_notes_as_python_structure` and coverage/mypy checks** → `.pytest.ini` runs `--mypy` and `--cov --cov-branch` on every `pytest` run. All new modules in `src/` and `tests/` must be fully typed and covered; `examples/` should remain outside `testpaths` so parent pytest/mypy doesn't trip over the standalone example's package layout.
- **CLI backwards compatibility** → Wait: note that `cli.py` currently prints `args` to `stderr` (`print(args, file=sys.stderr)`). We should leave existing default CLI behavior unchanged unless `--release-notes` is passed.
