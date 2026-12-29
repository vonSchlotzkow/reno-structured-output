# Design

## Context

See [proposal.md](./proposal.md) for motivation. Currently:

- `README.md` exists at the repository root as a 0-byte file.
- `pyproject.toml` declares `readme = "README.md"` and `description = "Add your description here"`, without `[project.urls]`, `keywords`, or `classifiers`.
- `.github/workflows/publish-to-pypi.yml` already builds `sdist` and `wheel` on every `push` (`fetch-depth: 0`, `python3 -m build`), publishes to PyPI on tag pushes (`refs/tags/`) via OIDC Trusted Publishing (`pypa/gh-action-pypi-publish@release/v1`), and signs/attaches artifacts to a GitHub Release with Sigstore. However, it performs no pre-publish distribution or README rendering check.
- `noxfile.py` defines a `build` session (`uv_groups=["build"]`) that runs `python -m build` and is automatically discovered and executed on every push by `.github/workflows/run-nox-sessions.yml`.

## Goals / Non-Goals

**Goals:**

- Ensure `sdist` (`PKG-INFO`) and `wheel` (`METADATA`) distributions embed a complete, PyPI-valid Markdown `README.md` and accurate PyPI project metadata.
- Catch malformed Markdown or invalid package metadata early during both local `nox -s build` runs and GitHub Actions CI before artifacts can reach PyPI.
- Structure `README.md` so users landing on PyPI immediately find general-purpose CLI/API usage, backend-agnostic package resource bundling instructions, and dedicated Hatch/Hatchling plugin documentation.

**Non-Goals:**

- Changing the PyPI publication mechanism away from GitHub Actions tag-triggered Trusted Publishing, adding TestPyPI/manual triggers, or adding local upload commands.
- Adding a license file or `project.license` metadata (explicitly deferred).
- Changing the runtime CLI behavior, `collect_notes()` schema, or Hatchling build hook plugin API.

## Decisions

### 1. Explicit Markdown README declaration and PyPI metadata in `pyproject.toml`

- **Decision**: Replace `readme = "README.md"` with `readme = { file = "README.md", content-type = "text/markdown" }`, replace the placeholder `description`, and add `[project.urls]` (`Homepage`, `Repository`, `Issues`), `keywords`, and Trove `classifiers` (covering Python 3.9–3.14 matching `noxfile.py` and `Typing :: Typed` matching `py.typed`). Leave license metadata unset.
- **Rationale**: Making `content-type = "text/markdown"` explicit guarantees `Description-Content-Type: text/markdown` is emitted consistently across tools, and PyPI displays sidebar links and classifier badges directly from `[project.urls]` and `classifiers`.
- **Alternatives considered**:
  - Keeping implicit `readme = "README.md"` (relies on Hatchling's extension inference; explicit table is clearer and self-documenting).
  - Adding a `LICENSE` file now (deferred per scope decision so licensing is chosen deliberately).

### 2. Strict `twine check` gating in both CI and `nox -s build`

- **Decision**:
  - In `.github/workflows/publish-to-pypi.yml`, install `twine` alongside `build` in the `build` job and run `python3 -m twine check --strict dist/*` before `actions/upload-artifact`.
  - In `pyproject.toml`, add `twine` to `[dependency-groups].build` (updating `uv.lock`).
  - In `noxfile.py`, update `build` to build into an isolated temporary output directory (`Path(s.create_tmp()) / "dist"`) and run `twine check --strict` against only the freshly built archives.
- **Rationale**: `twine check --strict` invokes `readme_renderer` (the same rendering library used by PyPI) and treats Markdown/metadata warnings as hard errors. Using `python3 -m twine` in GitHub Actions avoids `--user` script `PATH` mismatches. Building into a clean temporary directory in `nox -s build` prevents stale files in `dist/` from being checked or masking failures.
- **Alternatives considered**:
  - Adding a separate `check-dist` workflow job (unnecessary extra checkout/artifact hop; validating inside `build` blocks both artifact upload and downstream `publish-to-pypi`).
  - Relying solely on `pypa/gh-action-pypi-publish` upload errors at release time (fails too late, only on tags, instead of on every branch push).
  - Adding bespoke unit or archive-inspection tests over `pyproject.toml` fields and `README.md` prose (brittle and largely redundant with `twine check --strict`, which already inspects both `sdist` and `wheel` metadata and renders the embedded Markdown via `readme_renderer`).

### 3. PyPI-safe Markdown architecture for `README.md`

- **Decision**: Author `README.md` using standard CommonMark / GitHub-Flavored Markdown (headings, fenced code blocks, tables, blockquotes) with zero relative links to repository files—every link to the repository or `examples/bundled-release-notes/` uses an absolute HTTPS GitHub URL (`https://github.com/vonSchlotzkow/reno-structured-output/tree/main/...`). Organize into clear top-level sections:
  1. Overview & Installation (`pip`/`uv`, plus optional `[hatch]` extra).
  2. General-Purpose CLI & Python API Usage (options, JSON output example showing `meta` + `relnotes`, `--release-notes`, and `collect_notes`/`Config`).
  3. Bundling Release Notes as a Package Resource (general, build-backend-agnostic workflow: build-time JSON generation, `.gitignore` + packaging into `sdist` and `wheel`, handling gitless `sdist`-to-`wheel` builds, and runtime loading with `importlib.resources` + `json` with zero runtime dependency on `git`/`reno`/`reno-structured-output`).
  4. Bundling with Hatch / Hatchling (dedicated guide for `[tool.hatch.build.hooks.reno-structured-output]`, `[build-system]` setup including `reno-structured-output[hatch]`, options table for `output`/`rel-notes-dir`/`indent`, automatic `build_data["artifacts"]` & `sdist`/`wheel`/editable behavior, `python -m build` / `uv build` commands, CI `fetch-depth: 0` requirement, and absolute link to `examples/bundled-release-notes/`).
- **Rationale**: Relative links work on GitHub but break on `pypi.org/project/reno-structured-output/`. Avoiding GitHub-only alert syntax (e.g., `> [!NOTE]`) ensures clean rendering on PyPI's `cmarkgfm` renderer. Keeping the general resource pattern distinct from the Hatch-specific section lets non-Hatch users apply the pattern immediately while giving Hatch users a copy-pasteable zero-code path.
- **Alternatives considered**:
  - Maintaining a separate PyPI README file (causes documentation drift between GitHub and PyPI).

## Risks / Trade-offs

- **Hardcoded `main` branch in absolute GitHub URLs** → Links to `examples/bundled-release-notes/` assume the default branch remains `main` and the directory path stays stable. Mitigation: this matches the repository's existing default branch and OpenSpec-governed example layout.
- **`twine` dependency added to `[dependency-groups].build`** → Slightly increases install time for `nox -s build` and updates `uv.lock`. Mitigation: `twine` is strictly confined to the `build` dependency group and never added to runtime dependencies.
- **Dual validation in `nox -s build` and `publish-to-pypi.yml`** → Both run `python -m build` and `twine check --strict` on push. Mitigation: the repository is very small so builds complete in a few seconds, and keeping validation inside `publish-to-pypi.yml` ensures the publishing workflow is self-protecting even if run independently.
