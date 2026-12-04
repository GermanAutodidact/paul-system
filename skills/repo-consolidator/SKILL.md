---
name: repo-consolidator
description: Consolidate multiple Git repositories or GitHub repos into a single monorepo or unified repository, preserving commit history if desired, unifying configs and CI, and creating/pushing the new GitHub repository. Use whenever the user wants to merge, combine, or consolidate multiple repositories ("Repos zusammenführen", "Monorepo erstellen", "neues Repo aus mehreren bauen"). Don't use for single repository branch merges or routine git commits.
metadata:
  version: 1.1-DE
---
# Repository Consolidator

Merge multiple GitHub repositories into a clean, unified repository or monorepo.

## Workflow

### 1. Discover & Clone Source Repositories (Parent Agent)
- List repositories if exact `owner/repo` names are not provided:
  `gh repo list --limit 50 --json nameWithOwner,description,defaultBranchRef,isPrivate,primaryLanguage`
- Clone the selected repositories into a temporary staging folder (e.g. `/tmp/repo-import`) in the parent agent first (since `research` subagents do not have network access).
- Catalog each repo's tech stack (`package.json`, `pyproject.toml`, `requirements.txt`, `go.mod`, `Cargo.toml`), build/test scripts, and `.github/workflows/*`. If there are 4+ large repos, optionally use `research` subagents on the **local** staging directories (pass only folder paths, not file contents or `.env` files).

### 2. Confirm Structure & Merge Strategy
Clarify only what is ambiguous:
- **History mode**:
  - `subtree` (Recommended): Preserves full commit history of every imported repo inside its target subdirectory.
  - `snapshot`: Clean copy without old commit history.
- **Target layout**: e.g., `apps/<name>` and `packages/<name>`, or `<repo-name>/` at root.
- **Target GitHub repo**: Name, visibility (`private` or `public`), and owner/org.

### 3. Create Target Repository
- If inside an attached project, prefer `create_github_repository`.
- Otherwise use `gh repo create <owner/new-repo> --private|--public` or initialize locally with `git init -b main` and push once ready.

### 4. Import Each Repository Cleanly
Ensure the target repository has an initial commit on `main` (e.g. `README.md`), then import each cloned repository:
- **With history (`subtree`)**:
  ```bash
  git remote add import_<name> <local_clone_dir>
  git fetch import_<name> <default_branch> --tags
  git subtree add --prefix=<subdir> import_<name>/<default_branch> -m "feat(<subdir>): import <owner/repo> with history"
  git remote remove import_<name>
  ```
- **Without history (`snapshot`)**:
  ```bash
  mkdir -p <subdir>
  tar --exclude='.git' -cf - -C <local_clone_dir> . | tar -xf - -C <subdir>
  git add <subdir>
  git commit -m "feat(<subdir>): import <owner/repo> snapshot"
  ```

### 5. Unify Root Configs & Workspace
1. Merge `.gitignore` rules into a single root `.gitignore`.
2. Configure root workspace tooling if applicable:
   - **Node/TS**: Root `package.json` `"workspaces"` or `pnpm-workspace.yaml`.
   - **Python**: Root `pyproject.toml` `[tool.uv.workspace]` or unified `Makefile`.
3. Update `.github/workflows/*` with `working-directory:` or `paths:` filters for each subdirectory.
4. Write a concise root `README.md` documenting each module and setup/test commands.

### 6. Verify & Push
- Install dependencies and run lint/typecheck/tests (pair with `fast-env-bootstrap`).
- Commit unification changes and push `main` to `origin` (`git push -u origin main`), then verify CI via `gh-release-and-ci`.