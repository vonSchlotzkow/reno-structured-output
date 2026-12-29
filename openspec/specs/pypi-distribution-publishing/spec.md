# pypi-distribution-publishing Specification

## Purpose

Ensures built Python distributions carry complete PyPI metadata with a valid Markdown long description and are validated before automated publication to PyPI.

## Requirements

### Requirement: Complete PyPI package metadata
The package configuration SHALL declare a descriptive summary, an explicit Markdown README declaration referencing `README.md`, project URLs (Homepage, Repository, and Issues), relevant keywords, and Trove classifiers, without placeholder descriptions.

#### Scenario: Inspecting built wheel and sdist metadata
- **WHEN** source (`sdist`) and wheel (`wheel`) distributions are built from the repository
- **THEN** both `PKG-INFO` in the `sdist` and `METADATA` in the `wheel` contain a non-placeholder `Summary`, `Description-Content-Type: text/markdown`, `Project-URL` entries, `Keywords`, and `Classifier` fields
- **THEN** the embedded long description matches the repository root `README.md` and is non-empty

### Requirement: Pre-publish distribution rendering validation
The build and publishing workflows SHALL validate all built distributions for PyPI metadata and long-description rendering before artifacts are accepted or uploaded to PyPI.

#### Scenario: Validating distributions locally via build session
- **WHEN** the project's build verification session runs
- **THEN** it builds both `sdist` and `wheel` distributions and validates them with strict distribution metadata checks
- **THEN** the session fails if any distribution has malformed Markdown, missing long description, or invalid PyPI metadata

#### Scenario: Validating distributions in CI before PyPI publish
- **WHEN** the PyPI publishing workflow builds distribution artifacts in CI
- **THEN** strict distribution metadata and README rendering validation runs in the build job before artifacts are uploaded
- **THEN** a validation failure prevents the PyPI publishing job from running

### Requirement: Tag-triggered Trusted Publishing to PyPI
The CI publishing workflow SHALL retain tag-triggered publication to PyPI using OpenID Connect Trusted Publishing and subsequent signed GitHub Release creation using the validated build artifacts.

#### Scenario: Pushing a release tag
- **WHEN** a Git tag is pushed to the repository and the build and validation job succeeds
- **THEN** the publishing job uploads the validated distributions to PyPI via Trusted Publishing without requiring static API tokens
- **THEN** the release job signs the distributions with Sigstore and attaches them to a GitHub Release for that tag

#### Scenario: Pushing to a non-tag branch
- **WHEN** commits are pushed to a branch without a tag
- **THEN** the build and distribution validation job executes to catch packaging or README regressions early
- **THEN** the PyPI publishing and GitHub Release jobs do not execute
