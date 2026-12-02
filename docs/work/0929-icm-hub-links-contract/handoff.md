---
id: T-0929
title: "onboard: a declared docs/CONTEXT.md links each home's CONTEXT.md, not its README"
type: bug             # feature | bug | chore | spike | idea
status: claimed     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0920]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0929-t0929
worktree: ../sdlc-lite.worktrees/T-0929-t0929
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
In a declared repo (`## Folder contracts` / `- CONTEXT.md` in `docs/layout.md`), the `docs/CONTEXT.md` hub links each home's own `CONTEXT.md`, so every folder contract is reached by a link from its parent.

## Repro
On T-0920's code, run `onboard.py setup --init` in a declared fixture whose `docs/guides/` holds a `README.md`.

## Expected
`docs/CONTEXT.md` Contents has `- [guides/](guides/CONTEXT.md)`.

## Actual
`- [guides/](guides/README.md)`, so `docs/guides/CONTEXT.md` has no link from the top hub (found by T-0920's verifier, `onboard.py:810` on lane T-0920; the v1 logic carried into the v2 set). `docs/references/layered-context-pattern.md:55` documents the current behaviour after T-0920.

## Context
- Design: `docs/specs/repo-onboarding/icm-layout.md` (Decisions; every `CONTEXT.md` is reached by a route row or a parent link, since neither host loads one on its own).
- An undeclared repo keeps the 1.0.21 bytes exactly (T-0920's `legacy-bytes` gate); this change is to the v2 set only.

## Constraints
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `onboard.py selftest` has a gate where a declared fixture with a `README.md` home links that home's `CONTEXT.md` from `docs/CONTEXT.md`, with a negative control (the old README link is rejected), and the `legacy-bytes` gate still passes.
- `docs/references/layered-context-pattern.md` states the new behaviour.
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.
