---
id: T-0939
title: "brand-design: the corpus MCP never serves the private layers"
type: bug             # feature | bug | chore | spike | idea
status: claimed     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0935]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-03
claimed_by: nonoun-author 2026-12-03
branch: lane/T-0939-t0939
worktree: ../sdlc-lite.worktrees/T-0939-t0939
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
The maintainer's rule from T-0935 holds for every route out of the corpus: critic name maps (`.name-map*`) and the `client-notes` layer never leave the maintainer face, including through the corpus MCP server.

## Actual
T-0935's solo report: the linked plugin and mcp forms, and project linked mode, copy nothing, but `scripts/brand_corpus_mcp.py` serves the live corpus folder as it is, private layers included.

## Expected
`brand_corpus_mcp.py` lists, searches and reads nothing under the private layers, using the same `_is_private` rule as `brand_stamp.py` (one rule, not a copy).

## Context
- Maintainer decision 2026-12-03 (private layers). Never open the real name-map files; fixtures only.

## Constraints
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- A `brand_corpus_mcp.py` selftest case: a fixture corpus with a `.name-map.md` and a `client-notes` layer; list, search and read never return them; a negative control with the filter disabled returns them.
- The private-layer rule lives in one place that both scripts import.
- `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.
