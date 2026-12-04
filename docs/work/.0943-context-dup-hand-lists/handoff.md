---
id: T-0943
title: "docs: drop hand lists the generated Contents now repeat"
type: chore           # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L1             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-04
claimed_by: nonoun-author 2026-12-04
branch: lane/T-0943-t0943
worktree: ../sdlc-lite.worktrees/T-0943-t0943
router: .sdlc/CONTEXT.md  # how to claim and close this ticket
---

## Goal
`docs/goals/CONTEXT.md`, `docs/kpi/CONTEXT.md` and `docs/other/CONTEXT.md` list their entries once: the generated Contents block, without the hand-written list above it that repeats it (T-0924 verifier note).

## Constraints
- Change only text outside the managed blocks; keep any hand line that says something the block does not. No CHANGELOG edits.

## Acceptance criteria
- In each of the three files, no entry is linked both in the hand text and in the managed Contents block.
- `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `python3 plugins/sdlc/scripts/onboard.py check | grep -E '^(stale|missing|broken-link)'` prints nothing; `git diff --check` is clean.

## Outcome

2026-12-04 · lane: solo L1 · verdict: closed by reason (delivered by the solo agent (level L1); the ticket's own checks and the fanout gates passed; gate: full) · verifier: verifier-L1 (opus) · base: ca2754080704
- Changed: see commits
- Commits: 3ccff17 T-0943: docs: drop hand lists the generated Contents now repeat; 60d6a66 T-0943: record lane T-0943-t0943
- Check: 1 No entry linked both in hand text and managed Contents block in the three files: pass
- Check: 2 docs_check 0 errors, onboard check grep empty, git diff --check clean: pass
- Follow-up: note: docs/other/CONTEXT.md:5 the removed block was a legacy... -> notes.md
