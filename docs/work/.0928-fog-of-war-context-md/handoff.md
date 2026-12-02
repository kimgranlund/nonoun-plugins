---
id: T-0928
title: "context-fog-of-war: audit and diagnostics treat CONTEXT.md as a guide"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L1             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0928-t0928
worktree: ../sdlc-lite.worktrees/T-0928-t0928
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
`context-fog-of-war` counts a `CONTEXT.md` folder contract as guidance, the same way it counts `AGENTS.md` and `CLAUDE.md`, now that the Full ICM rule puts scoped guidance in `CONTEXT.md`.

## Repro
Audit or diagnose a corpus whose folder guidance lives in `CONTEXT.md` files (this repo after T-0927, or any repo after the ICM migration).

## Expected
`audit.py` discovers `**/CONTEXT.md` in its `guide` class, and `diagnostics.py` treats a read of a `CONTEXT.md` as a guidance read.

## Actual
- `plugins/context/skills/context-fog-of-war/scripts/audit.py` line ~26: `('guide', ['**/AGENTS.md', '**/CLAUDE.md'])`.
- `plugins/context/skills/context-fog-of-war/scripts/diagnostics.py` line ~201: `if name in ('SKILL.md','AGENTS.md','CLAUDE.md','README.md'):`.
Both miss `CONTEXT.md` (found by T-0927's solo, 2026-12-02; listed in `docs/specs/repo-onboarding/icm-layout.md` as a reader T-0914 excluded).

## Context
- Rule: `plugins/context/skills/context-system/references/routing/entry-files.md` § Folder contracts (T-0914).
- Record the local change against the skill's upstream source notes in `plugins/context/AGENTS.md` (the `context-fog-of-war` row) and its `updates-log/`.

## Constraints
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- Both scripts include `CONTEXT.md`; each script's existing selftest or unittest exits 0 and gains a case where a `CONTEXT.md` is classified as guidance, with a negative control (the case fails with `CONTEXT.md` removed from the tuple).
- `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L1 · verdict: closed by reason (delivered by the solo agent (level L1); the ticket's own checks and the fanout gates passed; gate: full) · verifier: verifier-L1 (opus) · base: 574e88529b9f
- Changed: see commits
- Commits: b6aa208 T-0928: context-fog-of-war: audit and diagnostics treat CONTEXT.md as a guide; 052d31e T-0928: record lane T-0928-t0928
- Check: 1 Both scripts include `CONTEXT.md`; each selftest/unittest exits 0 and gains a CONTEXT.md-as-guida...: pass
- Check: 2 `python3 scripts/check-packaging.py` exits 0; `git diff --check` clean: pass
