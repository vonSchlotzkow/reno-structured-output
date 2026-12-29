# Tasks

## 1. PyPI Package Metadata & Build Dependencies

- [x] 1.1 Update `pyproject.toml` with a descriptive `description`, explicit `readme = { file = "README.md", content-type = "text/markdown" }`, `[project.urls]` (`Homepage`, `Repository`, `Issues`), `keywords`, and Trove `classifiers` (Python 3.9–3.14 and `Typing :: Typed`, leaving license metadata unchanged), add `twine` to `[dependency-groups].build`, and update `uv.lock`; verify with `uv lock --check`.

## 2. Root README Documentation for PyPI

- [x] 2.1 Author `README.md` using PyPI-safe Markdown (standard GFM/CommonMark, no GitHub-only alert syntax, and absolute HTTPS GitHub URLs for all repository links) covering: overview and installation (including `reno-structured-output[hatch]`); general-purpose CLI usage (`reporoot`, `-d`/`--rel-notes-dir`, `-p`/`--pretty`, `-v`/`-q`, `--release-notes`), JSON output example (`meta` and `relnotes`), and Python API (`Config`, `collect_notes`); build-backend-agnostic package resource bundling and runtime loading with `importlib.resources` + `json` (zero runtime dependency on `git`, `reno`, or `reno-structured-output`); and dedicated Hatch/Hatchling integration using `[tool.hatch.build.hooks.reno-structured-output]` (options table for `output`, `rel-notes-dir`, `indent`, automatic `build_data["artifacts"]` and `sdist`/gitless-`wheel`/editable lifecycle, `python -m build` / `uv build` commands, CI `fetch-depth: 0` guidance, and an absolute link to `examples/bundled-release-notes/`). Verify documented CLI flags and output structure match `reno-structured-output --help` and `reno-structured-output --pretty`, and confirm no relative Markdown links appear in `README.md`.

## 3. Publishing Workflow & Build Validation Hardening

- [x] 3.1 Update `.github/workflows/publish-to-pypi.yml` so the `build` job installs `twine` alongside `build` and executes `python3 -m twine check --strict dist/*` before `actions/upload-artifact` while preserving the tag-triggered Trusted Publishing (`pypa/gh-action-pypi-publish@release/v1`) and Sigstore GitHub Release jobs; verify the workflow YAML parses cleanly with `yaml.safe_load`.
- [x] 3.2 Update `noxfile.py`'s `build` session to build into an isolated temporary output directory (`Path(s.create_tmp()) / "dist"`) and validate all freshly built archives (`sdist` and `wheel`) with `twine check --strict`; verify `nox -s build` succeeds.

## 4. End-to-End Verification & Release Note

- [x] 4.1 Add a `reno` release note under `releasenotes/notes/` summarizing the PyPI documentation and pre-publish validation additions; verify `reno-structured-output --pretty` collects it cleanly.
- [x] 4.2 Run the full verification suite (`pytest`, `nox -s build`, `nox -s example`, and `ruff check` / `ruff format --check`) and verify all checks pass and `git status` shows no untracked generated build artifacts.
