# hatch-build-hook-plugin Specification

## Purpose

Distributes a reusable Hatchling build hook plugin from `reno-structured-output` so downstream packages can bundle structured release notes through configuration alone.

## Requirements

### Requirement: Hatchling plugin entry point with no hard hatchling dependency
`reno-structured-output` SHALL expose a Hatchling build hook plugin registered under `[project.entry-points.hatch]` as `reno-structured-output`, without adding `hatchling` to core runtime dependencies.

#### Scenario: Discovering plugin in Hatchling build environment
- **WHEN** a Hatchling project declares `reno-structured-output` in `[build-system].requires` and enables `[tool.hatch.build.hooks.reno-structured-output]`
- **THEN** Hatchling discovers and invokes the registered build hook automatically without requiring a local `hatch_build.py`

#### Scenario: Using CLI or library without Hatchling
- **WHEN** a user installs `reno-structured-output` without the optional `hatch` extra
- **THEN** `hatchling` is not installed as a dependency and CLI/library imports succeed normally

### Requirement: Configurable output path and optional generation settings
The plugin SHALL require a relative `output` path inside the project root and SHALL accept optional `rel-notes-dir` and `indent` settings under `[tool.hatch.build.hooks.reno-structured-output]`.

#### Scenario: Valid plugin configuration
- **WHEN** `output` is set to a relative path within the project root (with optional `rel-notes-dir` and `indent`)
- **THEN** the plugin writes formatted UTF-8 JSON to that path using the configured options

#### Scenario: Missing or escaping output path
- **WHEN** `output` is omitted, empty, absolute, or resolves outside the project root
- **THEN** the plugin raises a clear `ValueError` describing the invalid configuration

### Requirement: Automatic artifact inclusion across sdist and wheel
The plugin SHALL handle `sdist`, direct `wheel`, gitless unpacked-sdist `wheel`, and editable builds, and SHALL register the generated relative POSIX path in `build_data["artifacts"]` so consumers do not have to duplicate artifact configuration.

#### Scenario: Two-stage sdist to gitless wheel build
- **WHEN** a consumer builds with `python -m build` or `uv build` from a git repository
- **THEN** the `sdist` build generates the JSON and adds its relative POSIX path to `build_data["artifacts"]`
- **THEN** the subsequent `wheel` build from the unpacked gitless `sdist` reuses the existing JSON and adds its relative POSIX path to `build_data["artifacts"]`

#### Scenario: Direct wheel build from git checkout
- **WHEN** a consumer runs `python -m build --wheel` or `uv build --wheel` in a git checkout
- **THEN** the plugin generates fresh JSON and registers it in `build_data["artifacts"]`

#### Scenario: Editable install without git history
- **WHEN** an editable wheel build runs without a `.git` directory and without a pre-generated JSON file
- **THEN** the plugin returns without raising an error and does not register a missing file in `build_data["artifacts"]`

#### Scenario: Non-editable wheel without git or generated JSON
- **WHEN** a non-editable wheel build runs with neither `.git` nor an existing output JSON file
- **THEN** the plugin raises a `RuntimeError` explaining that either `.git` or a bundled JSON file is required

### Requirement: Consumer example uses distributed plugin
`examples/bundled-release-notes/` SHALL use the distributed `reno-structured-output` Hatchling plugin with no local `hatch_build.py`, and its README SHALL document the plugin configuration.

#### Scenario: Inspecting and building the simplified example
- **WHEN** `nox -s example` runs against `examples/bundled-release-notes/`
- **THEN** no `hatch_build.py` exists in the example directory
- **THEN** both `sdist` and `wheel` (and direct `--wheel`) contain `release_notes.json`, and `demo-app --release-notes` prints the bundled notes outside any git repository
