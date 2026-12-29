# release-notes-metadata Specification

## Purpose

Provides top-level provenance metadata alongside structured release notes so bundled artifacts identify their format and generator version.

## Requirements

### Requirement: Structured output includes top-level metadata
The structured release notes output SHALL include a top-level `meta` mapping alongside the existing `relnotes` mapping.

#### Scenario: Collecting notes from a repository
- **WHEN** structured release notes are collected via the library API or CLI
- **THEN** the returned mapping and JSON output contain both `meta` and `relnotes` top-level keys
- **THEN** `meta` contains a string `title` field and a string `generated_by` field naming the package and its version

### Requirement: Metadata generation degrades safely when uninstalled
The structured release notes generator SHALL still produce valid `meta` output if installed distribution version metadata cannot be resolved.

#### Scenario: Package metadata unavailable
- **WHEN** structured release notes are collected from a source tree where distribution metadata is not installed
- **THEN** the call succeeds instead of raising a package-not-found error
- **THEN** `meta.generated_by` names the package with a fallback version indicator such as `unknown`
