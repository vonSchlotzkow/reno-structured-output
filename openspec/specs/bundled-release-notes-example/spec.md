# bundled-release-notes-example Specification

## Purpose

Demonstrates to downstream package maintainers how to generate, bundle, load, and display structured release notes inside a Python package.

## Requirements

### Requirement: Self-contained consumer example package
The repository SHALL provide a standalone example Python package under `examples/bundled-release-notes/` containing its own packaging metadata, sample release notes, plugin configuration, runtime module, and documentation.

#### Scenario: Inspecting example layout
- **WHEN** a user opens `examples/bundled-release-notes/`
- **THEN** it contains a complete installable package with sample `reno` YAML notes, Hatchling plugin configuration, runtime display code, and a README explaining the build and usage workflow

### Requirement: Build-time generation and bundling across sdist and wheel
The example build process SHALL generate the structured release notes JSON during source distribution and wheel builds and bundle the JSON file into both distribution archives without requiring the generated file to be committed to git.

#### Scenario: Building sdist and then wheel from sdist
- **WHEN** a user builds the example with a standard two-step build (`python -m build` or `uv build`) inside a git repository containing sample release notes and tags
- **THEN** the source distribution contains the generated release notes JSON
- **THEN** the wheel built from that unpacked source distribution (which has no `.git` directory) succeeds and contains the same release notes JSON

#### Scenario: Building wheel directly from git checkout
- **WHEN** a user builds only a wheel directly from the example git checkout
- **THEN** the build hook generates the release notes JSON and bundles it into the wheel

### Requirement: Runtime loading and user-facing display
The installed example package SHALL load its bundled release notes from package resources at runtime (without requiring `git` or `reno` at runtime) and display them as YAML to the user.

#### Scenario: Displaying bundled release notes after installation
- **WHEN** the built wheel is installed into a clean environment outside any git repository and the user runs the example's release notes command or API
- **THEN** it prints the bundled release notes as YAML (`meta` and `relnotes` with versions, `released` status, categories, and note entries) without invoking `git` or `reno`

#### Scenario: Bundled artifact missing in an unbuilt editable checkout
- **WHEN** a user invokes the example's release notes display when no generated JSON file exists
- **THEN** it reports a clear, actionable message rather than crashing with an unhandled traceback

### Requirement: Build documentation for standard tools
The example README SHALL document how to build and run the example using both `python -m build` and `uv build`, including how to test against an unreleased local checkout of `reno-structured-output`.

#### Scenario: Following documented build commands
- **WHEN** a developer reads `examples/bundled-release-notes/README.md`
- **THEN** it shows exact commands for building with `python -m build` and `uv build`, explains why `sdist`-to-`wheel` builds must handle gitless unpacked sdists, and shows how to invoke the runtime display

### Requirement: Automated isolated-git verification
The project SHALL include an automated verification test or session that copies the example into an isolated temporary git repository, commits its sample notes and a version tag, builds the example distributions, and verifies the bundled release notes are present and displayable from the built package.

#### Scenario: Running automated example verification
- **WHEN** the verification check runs inside the project's test/nox workflow
- **THEN** it succeeds without modifying the parent repository's git history or leaving generated build artifacts behind
- **THEN** it asserts that the built wheel contains the expected versioned release notes JSON and that the runtime display outputs those notes
