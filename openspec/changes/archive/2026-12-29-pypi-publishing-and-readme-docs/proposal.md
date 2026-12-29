# Proposal

## Why

`README.md` is currently empty, `pyproject.toml` still contains placeholder package metadata (`description = "Add your description here"`, no project URLs, keywords, or classifiers), and the existing PyPI publishing workflow uploads distributions without validating that the long description and metadata render cleanly on PyPI. Completing the root documentation, PyPI metadata, and pre-publish validation ensures the PyPI project page serves as complete user documentation covering general-purpose CLI usage, bundling structured release notes as a package resource, and integrating with Hatch/Hatchling.

## What Changes

- Populate the root `README.md` so it renders cleanly on both PyPI and GitHub, documenting:
  - Package overview and installation (including the optional `[hatch]` extra).
  - General-purpose CLI usage (`reno-structured-output` arguments, JSON output structure with `meta` and `relnotes`, and `--release-notes` self-inspection) and Python library usage (`collect_notes`, `Config`).
  - How to include structured release notes as a package resource in general (build-backend-agnostic workflow: generating JSON at build time, bundling into `sdist` and `wheel` without committing generated files to git, handling gitless `sdist`-to-`wheel` builds, and loading/displaying at runtime via `importlib.resources` with no runtime dependency on `git`, `reno`, or `reno-structured-output`).
  - How to achieve resource bundling with Hatch/Hatchling in particular using the distributed `[tool.hatch.build.hooks.reno-structured-output]` build hook plugin, including all plugin options (`output`, `rel-notes-dir`, `indent`), automatic artifact registration and `sdist`/`wheel`/editable lifecycle handling, CI shallow-clone (`fetch-depth: 0`) guidance, and PyPI-safe links to the runnable `examples/bundled-release-notes/` package.
- Complete PyPI package metadata in `pyproject.toml`:
  - Replace the placeholder `description` with an accurate summary.
  - Explicitly configure `readme = { file = "README.md", content-type = "text/markdown" }`.
  - Add `[project.urls]` (`Homepage`, `Repository`, `Issues`), `keywords`, and `classifiers` (leaving license metadata unchanged for now).
- Harden the PyPI publishing and build verification mechanism:
  - Retain the existing tag-triggered GitHub Actions Trusted Publishing workflow (`.github/workflows/publish-to-pypi.yml`) and Sigstore-signed GitHub Release flow.
  - Add `twine check --strict dist/*` to the workflow's `build` job so broken Markdown or invalid package metadata blocks PyPI publication.
  - Add `twine` to `[dependency-groups].build` and run `twine check --strict` in `nox -s build` (using an isolated output directory).

## Capabilities

### New Capabilities
- `pypi-distribution-publishing`: PyPI package metadata configuration, pre-publish distribution and README rendering validation (`twine check --strict`), and the tag-triggered GitHub Actions Trusted Publishing workflow.
- `package-readme-documentation`: Root `README.md` documentation rendered as the PyPI project page covering general-purpose CLI/API usage, packaging structured release notes as package resources, and Hatch/Hatchling build hook integration.

### Modified Capabilities
<!-- No existing capability requirements change. -->

## Impact

- `README.md`: Authored as the primary project and PyPI documentation.
- `pyproject.toml` and `uv.lock`: Updated PyPI metadata fields and `twine` added to the `build` dependency group.
- `.github/workflows/publish-to-pypi.yml`: Adds distribution validation (`twine check --strict`) in the `build` job before artifact upload and PyPI publishing.
- `noxfile.py`: Updates the `build` session to validate built distributions with `twine check --strict`.
