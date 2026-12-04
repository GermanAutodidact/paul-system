---
name: understand-anything
description: Graph-based code understanding for legacy and monolith systems. Transforms codebases into interactive knowledge graphs with structural nodes, dependency edges, and visual dashboards. Extracts relevant subgraphs via semantic filtering to minimize token costs.
license: MIT
compatibility: opencode
metadata:
  author: Egonex-AI
  type: code-analysis
---

## What I do
- Parse codebases into a knowledge graph stored in `.understand-anything/knowledge-graph.json`
- Map structural nodes (files, functions, classes) and dependency edges (imports, calls, data flow)
- Render interactive architecture dashboards for visual navigation
- Extract semantically relevant subgraphs for LLM context windows

## When to use me
Use this when you are working with large legacy codebases (>100k LOC), monoliths, or unfamiliar repositories. Ask clarifying questions about which subsystem or domain to analyze if the target is ambiguous.

## Key principles
- Never load raw source into context — always use the graph abstraction
- Prefer structural discovery over text search (grep)
- Use metadata tags to filter relevant subgraphs before passing to the agent
- Maintain the local dashboard at `localhost` for visual dependency navigation

## Output format
Generate responses as structured references to graph nodes and edges, not raw file paths.
