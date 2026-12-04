---
name: deep-research-skills
description: Structured two-phase research workflow. Phase 1 generates a YAML research outline for human review. Phase 2 deploys parallel sub-agents to search, verify sources, and write findings to local JSON files with mandatory citations.
license: MIT
compatibility: opencode
metadata:
  author: Weizhena
  type: research
---

## What I do
- Phase 1 (`/research`): Generate detailed YAML research outline from brief prompt
- Phase 2 (`/research-deep`): Deploy parallel sub-agents for each outline node
- Each sub-agent searches independently using EXA web search API (`OPENCODE_ENABLE_EXA=1`)
- Sources are verified and findings written to local JSON files
- Final report compiled in Markdown with minimum 3 verified citations per claim

## When to use me
Use this for framework evaluation, competitor analysis, security policy review, or academic feasibility studies. Always review and approve the Phase 1 outline before proceeding to Phase 2.

## Key principles
- Decouple research from single LLM call limits
- Parallelize information gathering — never sequential
- No terminal output during search — write directly to disk
- Every claim must cite 3+ independent sources
- Eliminate hallucination through source verification
