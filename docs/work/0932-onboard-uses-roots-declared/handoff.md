---
id: T-0932
title: "onboard.py reads the folder-contracts declaration through roots.py"
type: chore           # feature | bug | chore | spike | idea
status: claimed     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L1             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0931]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0932-t0932
worktree: ../sdlc-lite.worktrees/T-0932-t0932
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
One reader of the `## Folder contracts` declaration: `onboard.py` calls `roots.contracts_declared` (T-0925) instead of its own parser (T-0920), so the two cannot drift.

## Context
- `plugins/sdlc/scripts/roots.py` `contracts_declared(top)`; `plugins/sdlc/scripts/onboard.py` `declared()` and its `## Folder contracts` parser (T-0920).
- `onboard.py` must still parse the layout's other sections; only the declaration test moves.

## Constraints
- Behaviour unchanged: same accepted shapes (`- CONTEXT.md`, backticks allowed) and same rejection of other file names. No CHANGELOG edits.

## Acceptance criteria
- `grep -n 'def declared' plugins/sdlc/scripts/onboard.py` shows it delegates to `roots.contracts_declared`; `onboard.py selftest` and `roots.py selftest` exit 0, and the existing negative for a `## Folder contracts` line naming another file still rejects.
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `git diff --check` is clean.
