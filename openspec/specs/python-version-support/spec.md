# python-version-support Specification

## Purpose

Defines the supported Python version range (`>=3.11`, covering Python 3.11 through 3.15) for `reno-structured-output`, ensuring package metadata, the consumer example, dependency resolution, and automated tests stay consistent and verified across every supported interpreter.

## Requirements

### Requirement: Declared Python 3.11–3.15 package compatibility
The package configuration SHALL declare `requires-python = ">=3.11"` and list Python Trove classifiers for versions `3.11`, `3.12`, `3.13`, `3.14`, and `3.15`, excluding end-of-life versions (`3.9` and `3.10`).

#### Scenario: Inspecting built distribution Python compatibility metadata
- **WHEN** source (`sdist`) and wheel (`wheel`) distributions are built from the repository
- **THEN** both `PKG-INFO` and `METADATA` declare `Requires-Python: >=3.11`
- **THEN** the `Classifier` entries include `Programming Language :: Python :: 3.11` through `Programming Language :: Python :: 3.15` and do not include `3.9` or `3.10`

#### Scenario: Consumer example aligns with minimum supported Python
- **WHEN** inspecting `examples/bundled-release-notes/pyproject.toml`
- **THEN** the example package declares `requires-python = ">=3.11"`

### Requirement: Automated testing across Python 3.11–3.15
The project's automated test suite SHALL execute against Python `3.11`, `3.12`, `3.13`, `3.14`, and `3.15`, and SHALL NOT include end-of-life Python `3.9` or `3.10` sessions.

#### Scenario: Listing configured test sessions
- **WHEN** Nox sessions are discovered via `nox --json -l`
- **THEN** the `test` session matrix expands to Python `3.11`, `3.12`, `3.13`, `3.14`, and `3.15`
- **THEN** no test sessions are generated for Python `3.9` or `3.10`

#### Scenario: Running the test suite on Python 3.15 and supported versions
- **WHEN** the test, build, and example sessions run across the supported Python versions (including Python `3.15`)
- **THEN** unit tests, type checks (`mypy`), coverage checks, distribution validation, and the bundled release notes example all succeed

### Requirement: Lockfile and default interpreter consistency
The project's lockfile and default local interpreter configuration SHALL target Python `>=3.11` and resolve dependencies cleanly for all supported versions through Python `3.15`.

#### Scenario: Verifying lockfile consistency and Python 3.15 resolution
- **WHEN** dependency lock validation runs (`uv lock --check`)
- **THEN** `uv.lock` matches `pyproject.toml` with `requires-python = ">=3.11"` and contains no Python `3.9` or `3.10` resolution splits
- **THEN** environments for Python `3.11` through `3.15` install and resolve cleanly without requiring legacy 3.9/3.10 fallbacks

#### Scenario: Default project Python version
- **WHEN** tools read `.python-version` at the repository root
- **THEN** `.python-version` specifies a supported interpreter (`3.11`) matching the minimum supported Python version
