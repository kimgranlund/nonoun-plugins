---
id: T-0942
title: "lanes.py finish --no-ticket: guard stray host-loaded root files too"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L1             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-04
claimed_by: nonoun-author 2026-12-04
branch: lane/T-0942-t0942
worktree: ../sdlc-lite.worktrees/T-0942-t0942
router: .sdlc/CONTEXT.md  # how to claim and close this ticket
---

## Goal
A ticketless lane (`lanes.py finish --no-ticket`) also stops before committing new or changed host-loaded root files (`.mcp.json`, `.claude/**`, `.agents/**`, `.codex/**`, root `AGENTS.md`/`CLAUDE.md`), since it has no handoff that could name them; an explicit flag lets a maintainer land them on purpose.

## Context
- T-0938 added the guard for ticketed lanes (`HOST_ROOT`, `stray_root` in `plugins/sdlc/scripts/lanes.py`); its solo left `--no-ticket` unguarded.

## Constraints
- No CHANGELOG edits.

## Acceptance criteria
- A `lanes.py` selftest case: a `--no-ticket` lane with a stray `.mcp.json` stops naming it; with the new explicit flag it lands; a negative control shows today's behaviour committing it.
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `git diff --check` is clean.

## Outcome

2026-12-04 · lane: solo L1 · verdict: closed by reason (delivered by the solo agent (level L1); the ticket's own checks and the fanout gates passed; gate: full) · verifier: verifier-L1 (opus) · base: dd5f980ebfb4
- Changed: see commits
- Commits: ead4f11 T-0942: lanes.py finish --no-ticket: guard stray host-loaded root files too; 6f709ef T-0942: record lane T-0942-t0942
- Check: 1 A lanes.py selftest case: a --no-ticket lane with a stray .mcp.json stops naming it; with the new...: pass
- Check: 2 bash plugins/sdlc/scripts/check.sh --changed exits 0; git diff --check is clean: pass
