---
name: session-handoff
description: Serialize session state into structured handoff documents. Preserves conversation history, git status, open tasks, and crucially — negative knowledge (rejected approaches). Enables chained sessions with staleness indicators.
license: MIT
compatibility: opencode
metadata:
  author: REMvisual / entireio
  type: workflow
---

## What I do
- Analyze conversation history, git status, and pending tasks
- Generate structured handoff artifacts with staleness indicators (FRESH, SLIGHTLY_STALE, STALE, VERY_STALE)
- Document rejected approaches (negative knowledge) to prevent repeat exploration
- Support `--continues-from` parameter for chained session history

## Staleness levels
- **FRESH**: No code changes since last handoff — resume immediately
- **SLIGHTLY_STALE**: Moderate changes, few new commits — review git diffs first
- **STALE**: Significant structural changes — verify assumptions before continuing
- **VERY_STALE**: Divergent branches or massively changed reference files — manual intervention required

## When to use me
Use this when context windows are nearing exhaustion, when ending a work session, or when handing off to another developer or agent. Always include the full chain of `--continues-from` references for traceability.
