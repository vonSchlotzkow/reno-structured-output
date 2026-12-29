# package-readme-documentation Specification

## Purpose

Defines the root README documentation that renders as the PyPI project page, guiding users through general-purpose CLI usage, bundling release notes as package resources, and integrating with Hatch/Hatchling.

## Requirements

### Requirement: PyPI-ready README overview and installation
The root `README.md` SHALL provide an overview of `reno-structured-output`, installation instructions (including the optional `[hatch]` extra), and PyPI-safe Markdown that renders cleanly without broken relative repository links.

#### Scenario: Viewing documentation on the PyPI project page
- **WHEN** the package's `README.md` is rendered on PyPI
- **THEN** all Markdown headings, code blocks, and tables render cleanly as GitHub-flavored / CommonMark Markdown
- **THEN** any links to repository files or examples use absolute HTTPS URLs rather than relative paths that fail on PyPI

### Requirement: General-purpose CLI and Python API documentation
The root `README.md` SHALL document general-purpose usage of the `reno-structured-output` CLI and Python API, including command-line options, the structured JSON output schema, and viewing the package's own bundled release notes.

#### Scenario: Using the CLI for general-purpose release note extraction
- **WHEN** a reader consults the general-purpose CLI section of `README.md`
- **THEN** it documents running `reno-structured-output` with optional `reporoot`, `-d`/`--rel-notes-dir`, `-p`/`--pretty`, `-v`/`-q`, and `--release-notes`
- **THEN** it shows an example of the structured JSON output containing top-level `meta` (`title`, `generated_by`) and `relnotes` (versions with `meta.released` and categorized `notes`)

#### Scenario: Using the Python library API
- **WHEN** a reader consults the Python API section of `README.md`
- **THEN** it shows how to import `Config` and `collect_notes` from `reno_structured_output` and retrieve structured release notes programmatically

### Requirement: General package resource bundling documentation
The root `README.md` SHALL explain how to include generated structured release notes as a resource inside any Python package regardless of build backend and how to read those bundled notes at runtime.

#### Scenario: Bundling release notes in a build-backend-agnostic workflow
- **WHEN** a package maintainer reads the package resource bundling section of `README.md`
- **THEN** it explains generating the JSON artifact at build time, keeping it untracked in `.gitignore` while including it in both `sdist` and `wheel`, and ensuring `sdist`-to-`wheel` builds reuse the packaged JSON when `.git` is absent
- **THEN** it provides a runtime loading example using `importlib.resources` and `json` that requires no runtime dependency on `git`, `reno`, or `reno-structured-output`

### Requirement: Hatch and Hatchling integration documentation
The root `README.md` SHALL include a dedicated section explaining how to bundle structured release notes with Hatch/Hatchling using the built-in `reno-structured-output` build hook plugin.

#### Scenario: Configuring the Hatchling build hook plugin
- **WHEN** a Hatch or Hatchling user reads the Hatch integration section of `README.md`
- **THEN** it provides copy-pasteable `pyproject.toml` snippets for `[build-system]` (`requires = ["hatchling", "reno-structured-output"]` and the `reno-structured-output[hatch]` alternative) and `[tool.hatch.build.hooks.reno-structured-output]`
- **THEN** it documents all plugin options (`output`, `rel-notes-dir`, `indent`) including defaults and whether each is required

#### Scenario: Understanding Hatchling build lifecycle and CI requirements
- **WHEN** a Hatch or Hatchling user reads the Hatch integration section of `README.md`
- **THEN** it explains automatic registration in `build_data["artifacts"]` and behavior across `sdist`, direct `wheel`, gitless unpacked-`sdist` `wheel`, and editable installs
- **THEN** it documents disabling shallow clones (`fetch-depth: 0`) in CI and links via an absolute repository URL to the standalone example under `examples/bundled-release-notes/`
