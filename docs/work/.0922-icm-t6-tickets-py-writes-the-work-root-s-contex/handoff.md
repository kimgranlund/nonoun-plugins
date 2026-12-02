---
id: T-0922
title: "ICM T6: tickets.py writes the work root's CONTEXT.md when declared"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0917, T-0918, T-0919]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0922-t0922
worktree: ../sdlc-lite.worktrees/T-0922-t0922
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---


## Goal
Build row T6 of the Full ICM migration: tickets.py writes the work root's `CONTEXT.md` when declared.

## Intent
- Do: implement exactly the scope of row T6 in `docs/specs/repo-onboarding/icm-layout.md` § Ticket split, following the sections it depends on (§ Decisions, § Readers and writers, § CONTEXT.md shapes, § Upgrade path, § Standing authorization).
- Scope (from the design): `tickets.py:2973`, `:3012`, `:3145`, `:3174`, `:2902`
- Non-goals: any other row; changing the design (a conflict between the design and the code stops the ticket as `blocked` with the conflicting lines).
- Done when: every criterion below holds.

## Context
- Design: `docs/specs/repo-onboarding/icm-layout.md` (T-0913, verified). Read § Decisions first: plugin roots keep `AGENTS.md` (the one exception); `.sdlc` router, mailbox and skill-internal notes move to `CONTEXT.md` with forwarders where records cite the old path.
- Vocabulary: `docs/specs/systems/taxonomy.md` (in-repo workspace; run records are write-once; a kit never rewrites an instance's hand-written content without an explicit command).
- Order: rows T1 to T3 ship in one release (dual-read only, nothing new written); T4 to T7 and T9 to T11 in a later release; T8 runs after that release is installed here.

## Constraints
- Repos onboarded with the 1.0.21 layout keep working: dual-read, never delete a consumer's entry file without an explicit command.
- A changed check or gate needs an observed negative control.
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `tickets.py selftest` covers both forms. `router_problems` raises no `no @AGENTS.md import` for a declared work root
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 49905fbc2890
- Changed: see commits
- Commits: a6fdc0c T-0922: ICM T6: tickets.py writes the work root's CONTEXT.md when declared; 0eaefb0 T-0922: record lane T-0922-t0922
- Check: 1 `tickets.py selftest` covers both forms; `router_problems` raises no `no @AGENTS.md import` for a...: pass
- Check: 2 `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exit...: pass
- Follow-up: note: plugins/sdlc/scripts/tickets.py:3209 the router_problems docstring... -> notes.md
- Follow-up: note: a second mutation removing the if name == 'AGENTS.md' stub guard... -> notes.md
