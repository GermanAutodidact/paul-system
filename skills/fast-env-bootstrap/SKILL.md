---
name: fast-env-bootstrap
description: Bootstrap new or consolidated repositories with production-ready defaults (universal .gitignore, .editorconfig, Node.js/TypeScript or Python uv workspace setup, linting, and CI workflow configurations) and verify everything runs cleanly. Use when starting a new repo, standardizing project tooling, or setting up CI/CD ("Projekt aufsetzen", "Standard-Setup", "CI einrichten", "Tech-Stack starten"). Nutzen wenn ein neues Repo standardisiert oder CI eingerichtet werden soll. Don't use for existing, already configured projects with working CI.
metadata:
  version: 1.1-DE
---
# Fast Environment Bootstrap

Rapidly standardize any new or newly consolidated repository with clean defaults, reproducible dependency management, and automated CI.

## Workflow

1. **Detect Project Stack**
   - Inspect root and subdirectories for `package.json`, `pnpm-lock.yaml`, `pyproject.toml`, `requirements.txt`, `Dockerfile`, or `Makefile`.
   - For mixed monorepos, set up per-app/per-package CI jobs or `paths:` filters.

2. **Apply Baseline Files (Non-Destructive)**
   - Add or merge `.gitignore` (preserve existing project-specific ignore rules; cover OS files, `.env` / `.env.*` excluding `.env.example`, `node_modules/`, `dist/`, `.next/`, `__pycache__/`, `.venv/`, `.pytest_cache/`, `*.log`).
   - Add `.editorconfig` if missing (`utf-8`, `lf`, `indent_size = 2`, `4` for `*.py`, `tab` for `Makefile`).
   - Ensure `.env.example` documents required configuration placeholders without real values.

3. **Configure Toolchain in Cloud VM**
   - **Node/TS**: Prefer `pnpm` or `npm ci` / `npm install`. Verify `lint`, `typecheck`, `test`, `build` scripts.
   - **Python**: Prefer `uv venv` + `uv sync` (or `uv pip install -r requirements.txt`). Verify `pytest` and `ruff`.

4. **Add GitHub Actions CI**
   - Create `.github/workflows/ci.yml` adapted to the repo's exact package manager and directory layout:
     - **Node.js 24**: `actions/checkout@v4`, `actions/setup-node@v4` (`node-version: '24'`), `npm ci`, `npm run lint --if-present`, `npm test --if-present`, `npm run build --if-present`.
     - **Python (`uv`)**: `actions/checkout@v4`, `astral-sh/setup-uv@v5`, `uv sync --all-extras --dev`, `uv run ruff check . || true`, `uv run pytest`.

5. **Run Smoke Verification**
   - Execute install + lint + test + build locally in the VM before committing/pushing.
   - If the project should persist its VM setup across sessions, pair with the `env-setup` skill to update `.agents/environment.json` or the setup script (e.g. `~/env-setup.sh`).