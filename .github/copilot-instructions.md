<!--
  Auto-generated guidance for AI coding agents working in this repository.
  This file was created because there were no existing agent guidance files
  discovered in the workspace. Please review and edit if anything below is
  inaccurate for this project.
-->

# Copilot / AI agent instructions — repository bootstrapping

Summary
- The current workspace contains no discoverable source or config files (no
  README, package manifests, or source directories were found). Treat this as
  an empty or incoming project. Before making any code changes, follow the
  "Discovery checklist" below to detect the actual project layout and any
  build/test commands.

Discovery checklist (do these first)
1. List the top-level files and folders. If none exist, ask the user for the
   project files or repo URL.
2. Search for common manifest files and key locations (stop when you find one):
   - Node: `package.json` (look for `scripts`), `tsconfig.json`, `lerna.json`
   - Python: `pyproject.toml`, `requirements.txt`, `setup.py`, `Pipfile`
   - Java: `pom.xml`, `build.gradle`, `gradlew`
   - .NET: `*.csproj`, `global.json`, `dotnet` folders
   - Docker: `Dockerfile`, `docker-compose.yml`
   - CI: `.github/workflows/*.yml`
   - Infrastructure: `terraform/`, `infra/`, `deploy/`
   - Tests: `pytest.ini`, `tox.ini`, `tests/`, `spec/`
3. If you find a manifest, extract the canonical build/test commands and note
   them in this file. Example detection heuristics:
   - `package.json` → prefer `npm run <script>` (or `pnpm`/`yarn` if lockfile
     suggests it)
   - `pyproject.toml` → look for `tool.poetry` or `build-system` to infer
     install/build steps; prefer `python -m pytest` if `tests/` exists
   - `Makefile` → list common targets like `make test`, `make build`

Project-specific guidance (when files are present)
- If `src/` or `app/` exists, prefer editing code in those directories and
  search for an entrypoint file (Node: `src/index.ts` or `src/index.js`; Python:
  `src/main.py` or `app/__init__.py`). Cite exact file paths when suggesting
  edits.
- If `services/` or `packages/` exists, treat the repo as a multi-service or
  monorepo. Inspect each subpackage's manifest and run local tests per package
  instead of a single global command.

How to propose changes (minimal, safe edits)
- For an empty or unknown repo: create `README.md` describing the intended
  language and minimal steps you need (or ask the user). Do not create
  application code without user's explicit approval.
- When updating configuration or CI files, always add a brief comment in the
  file explaining why you added/changed it and include a rollback note.

Examples and snippets you may use
- If you detect `package.json` with a `test` script, run tests like:

  ```powershell
  npm install; npm run test
  ```

- If you detect `pyproject.toml` and `tests/` directory, run:

  ```powershell
  python -m pip install -r requirements.txt; python -m pytest -q
  ```

Repository conventions to surface to the user
- If the repo later contains `infra/terraform` or `deploy/` directories,
  prefer documenting infra changes separately and do not modify production
  deployment manifests without a PR and the user's explicit request.
- If a monorepo layout is detected (`packages/` or `services/`), list each
  package and its test/build command before making cross-package edits.

When to ask the user
- When the repository is empty or missing a clear manifest/README.
- When a proposed change touches infra, CI, or deployment pipelines.

If you are an AI agent reading this repository now
- This repo appears empty. Ask the user: "Please provide the project files or
  a link to the repository, or confirm that you want me to initialize a new
  project (specify language and tech stack)."

Feedback
- If this file is incomplete or the project has special conventions, add a
  short `CONTRIBUTING.md` or update this file and ping a human reviewer.

----
Small note: once the repository contains a `README.md`, `package.json`, or
`pyproject.toml`, prioritize merging concrete instructions from those files
into this document so future agents don't need to repeat discovery.
