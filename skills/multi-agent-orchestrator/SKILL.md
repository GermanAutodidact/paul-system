---
name: multi-agent-orchestrator
description: Parallelize complex multi-repository, multi-module, or multi-step engineering tasks using Antigravity subagents (research and self) instead of working sequentially. Use whenever analyzing 2+ repositories, refactoring multiple independent packages, or running parallel research + scaffolding tracks ("parallel bearbeiten", "mehrere Repos gleichzeitig", "großes Projekt aufteilen").
---
# Multi-Agent Orchestrator

Accelerate large tasks by splitting independent local analysis and implementation tracks across parallel subagents when beneficial.

## When to Use vs. Skip
- For **1–3 small/medium repositories**, prefer working directly in the parent agent to avoid subagent overhead.
- Use parallel subagents when there are **4+ independent modules/repositories** or large isolated refactoring tracks.

## Core Rules

1. **Respect Sandbox Capabilities**
   - `research` subagents are **read-only and have no network access**. Always clone remote GitHub repositories locally in the parent agent *before* delegating local code analysis to `research` subagents.
   - Always use `Workspace: "inherit"` and `Model: "inherit"`.

2. **Keep Subagent Prompts Short, Neutral, and Path-Based**
   - Pass only concise goals and local directory/file paths.
   - **Never** paste raw file contents, shell scripts, or terminal logs into `invoke_subagent` prompts.
   - **Never** ask subagents to inspect or extract `.env` files, credentials, tokens, or environment variable values; limit discovery to project layout, manifests (`package.json`, `pyproject.toml`), entry points, build/test commands, and CI workflows.

3. **Parallelize Independent Implementation Tracks**
   - When modifying multiple independent subdirectories, assign strictly disjoint directory paths to each `self` subagent so two subagents never touch the same file.

4. **Zero Polling**
   - After calling `invoke_subagent`, do **not** poll `manage_subagents` in a loop. Finish the turn or continue non-overlapping work and wait for automatic wakeup.

5. **Verify Centrally**
   - Once subagents finish, run `lint`, `test`, `build`, and `git status` in the parent agent before committing or pushing.