# bundled-release-notes-dogfooding Specification

## Purpose

Bundles `reno-structured-output`'s own structured release notes during packaging so users can inspect the tool's changelog directly from the installed package.

## Requirements

### Requirement: Self-bundling build without circular dependencies
Building `reno-structured-output` SHALL generate and bundle its own structured release notes JSON into both sdist and wheel archives without requiring a previously published version of `reno-structured-output` as a build dependency.

#### Scenario: Building sdist and wheel in an isolated build environment
- **WHEN** `python -m build` or `uv build` runs on the repository (including the `build` nox session)
- **THEN** the build completes using only external build dependencies and the local source tree
- **THEN** both the generated sdist and wheel include the bundled release notes JSON file containing repository release notes

#### Scenario: Building wheel from unpacked sdist without git
- **WHEN** a wheel is built from the generated sdist archive where no `.git` directory exists
- **THEN** the build succeeds by reusing the release notes JSON already included in the sdist

### Requirement: Generated release notes artifacts are not committed
Generated release notes files produced during local builds SHALL be ignored by version control while still being included in built distributions.

#### Scenario: Checking git status after building
- **WHEN** a developer builds `reno-structured-output` locally
- **THEN** generated resource files do not show up as untracked or modified changes in git status
- **THEN** the built wheel still contains those generated resource files

### Requirement: Runtime access to bundled package release notes
`reno-structured-output` SHALL provide a CLI flag and Python helper to load and display its own bundled release notes as YAML without requiring access to a git repository.

#### Scenario: Viewing package release notes via CLI
- **WHEN** a user runs `reno-structured-output --release-notes` from outside any git repository
- **THEN** the CLI prints the bundled release notes as YAML and exits with status 0 without scanning the current directory

#### Scenario: Bundled release notes unavailable at runtime
- **WHEN** `--release-notes` is invoked from an editable checkout where no generated JSON artifact exists
- **THEN** the CLI prints an actionable error message and exits with a non-zero status code
