---
name: gh-release-and-ci
description: Automatically verify GitHub Actions CI after pushing code, inspect failed job logs, fix CI/build/test errors, and create tagged GitHub releases with generated notes. Use after pushing commits, opening PRs, debugging red CI checks, or cutting a release ("CI prüfen", "GitHub Actions", "Release erstellen", "Workflow reparieren"). Don't use for local git branch management, repo scaffolding, or CI workflows unrelated to GitHub Actions.
metadata:
  version: 1.1-DE
---
# GitHub Release & CI Pipeline

Ensure every push ends with green CI and clean releases without manual back-and-forth.

## Workflow

### 1. Monitor CI Immediately After Push
Run `gh run` to watch the latest workflow run and display failed step output if it fails:
```bash
BRANCH="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo main)"
RUN_ID="$(gh run list --branch "$BRANCH" --limit 1 --json databaseId --jq '.[0].databaseId // empty')"
if [ -n "$RUN_ID" ]; then
  gh run watch "$RUN_ID" --exit-status || gh run view "$RUN_ID" --log-failed
fi
```

### 2. Auto-Diagnose & Fix Red Builds
If `gh run watch` exits non-zero:
1. Inspect the failed output (`gh run view <run-id> --log-failed`).
2. Reproduce locally in the VM with the exact failing command (linter, typecheck, unit test, build).
3. Fix the root cause, re-run the check locally to confirm, commit, and push again.
4. Re-watch the new workflow run until green.

### 3. Create a Clean Release (When Requested)
1. Ensure working tree is clean and CI on `main` is passing.
2. Create an annotated tag or release with auto-generated release notes:
   ```bash
   gh release create v<semver> --generate-notes --title "v<semver>"
   ```
3. Return the release URL to the user (and bookmark with a `.url.json` artifact if actionable).