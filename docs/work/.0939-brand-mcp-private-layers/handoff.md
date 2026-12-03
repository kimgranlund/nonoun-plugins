---
id: T-0939
title: "brand-design: the corpus MCP never serves the private layers"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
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

## Outcome

2026-12-03 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 78cc33d8bc75
- Changed: see commits
- Commits: c499803 T-0939: brand-design: the corpus MCP never serves the private layers; 5b75454 T-0939: record lane T-0939-t0939
- Check: 1 Selftest case with fixture corpus (`.name-map.md`, client-notes layer), list/search/read never re...: pass
- Check: 2 Private-layer rule lives in one place that both scripts import: pass
- Check: 3 `python3 scripts/check-packaging.py` exits 0; `git diff --check` clean: pass
- Follow-up: note: brand_corpus_mcp.py _is_private now lowercases the name, so... -> notes.md
