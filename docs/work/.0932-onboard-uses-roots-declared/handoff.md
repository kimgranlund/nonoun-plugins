---
id: T-0932
title: "onboard.py reads the folder-contracts declaration through roots.py"
type: chore           # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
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
- (Replan 1, conductor, 2026-12-03: `roots.contracts_declared(top)` reads from disk, but `onboard.py` also tests layout text not yet written, `onboard.py:1866`.) `roots.py` has one text-level reader of the `## Folder contracts` section, `contracts_declared_text(text)`. `roots.contracts_declared(top)` reads the file and calls it, and `onboard.declared` calls it on the layout text. `onboard.py` keeps no parsing of that section's names of its own. `onboard.py selftest` and `roots.py selftest` exit 0, the existing negative for a `## Folder contracts` line naming another file still rejects, and a new `roots.py` selftest case shows that both entry points agree on 4 layouts (declared, undeclared, backticked, other file name).
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L1 · verdict: closed by reason (delivered by the solo agent (level L1); the ticket's own checks and the fanout gates passed; gate: full) · verifier: verifier-L1 (opus) · base: e9389cc97dfb
- Changed: see commits
- Commits: df4ea06 T-0932: onboard.py reads the folder-contracts declaration through roots.py; 475c61b T-0932: replan 1, one text-level declaration reader in roots.py; 2643fc0 T-0932: record lane T-0932-t0932
- Check: 1 one text-level reader `roots.contracts_declared_text(text)`; `contracts_declared(top)` and onboar...: pass
- Check: 2 `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `git diff --check` is clean: pass
- Follow-up: note: plugins/sdlc/scripts/onboard.py:391 declaredlayout still tests... -> notes.md
