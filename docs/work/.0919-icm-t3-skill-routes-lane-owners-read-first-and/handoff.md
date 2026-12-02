---
id: T-0919
title: "ICM T3: Skill routes, lane owners, Read first and lane guidance accept CONTEXT.md"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0919-t0919
worktree: ../sdlc-lite.worktrees/T-0919-t0919
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---


## Goal
Build row T3 of the Full ICM migration: Skill routes, lane owners, Read first and lane guidance accept `CONTEXT.md`.

## Intent
- Do: implement exactly the scope of row T3 in `docs/specs/repo-onboarding/icm-layout.md` § Ticket split, following the sections it depends on (§ Decisions, § Readers and writers, § CONTEXT.md shapes, § Upgrade path, § Standing authorization).
- Scope (from the design): `steps.py:1777`, `:4197`; `dispatch.py:787`; planner, ui-designer, handoff-format texts; regenerate agents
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
- `steps.py` and `dispatch.py` selftests cover a `CONTEXT.md` route and owner; `claude_roles.py` and `codex_roles.py` freshness checks pass
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 7080c4c0ee46
- Changed: see commits
- Commits: 053979c T-0919: record lane T-0919-t0919
- Check: 1 `steps.py` and `dispatch.py` selftests cover a `CONTEXT.md` route and owner; `claude_roles.py` an...: pass
- Check: 2 `check.sh --changed` exits 0; `check-packaging.py` exits 0; `docs_check.py` reports 0 errors; `gi...: pass
- Follow-up: note: git grep agents_files shows one dependent outside steps.py... -> notes.md
