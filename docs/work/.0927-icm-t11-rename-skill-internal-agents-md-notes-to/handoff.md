---
id: T-0927
title: "ICM T11: Rename skill-internal AGENTS.md notes to CONTEXT.md"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L1             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0927-t0927
worktree: ../sdlc-lite.worktrees/T-0927-t0927
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---


## Goal
Build row T11 of the Full ICM migration: Rename skill-internal `AGENTS.md` notes to `CONTEXT.md`.

## Intent
- Do: implement exactly the scope of row T11 in `docs/specs/repo-onboarding/icm-layout.md` § Ticket split, following the sections it depends on (§ Decisions, § Readers and writers, § CONTEXT.md shapes, § Upgrade path, § Standing authorization).
- Scope (from the design): `plugins/context/skills/context-fog-of-war/AGENTS.md` and `updates-log/AGENTS.md`, `plugins/dev-tools/skills/closed-loop-run/updates-log/AGENTS.md`, and their referrers (including `context-fog-of-war` `audit.py:26`, `diagnostics.py:201` if they look for these names); record each against its upstream source notes in the plugin `AGENTS.md`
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
- No `AGENTS.md` remains under any `skills/` folder; `check-packaging.py` passes; links resolve
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L1 · verdict: closed by reason (delivered by the solo agent (level L1); the ticket's own checks and the fanout gates passed; gate: full) · verifier: verifier-L1 (opus) · base: a02f1f141630
- Changed: see commits
- Commits: c46595a T-0927: ICM T11: Rename skill-internal AGENTS.md notes to CONTEXT.md; 3a271c9 T-0927: record lane T-0927-t0927
- Check: 1 No `AGENTS.md` remains under any `skills/` folder; `check-packaging.py` passes; links resolve: pass
- Check: 2 `check.sh --changed` exits 0; `check-packaging.py` exits 0; `docs_check.py` 0 errors; `git diff -...: pass
- Follow-up: note: plugins/sdlc/scripts/check.sh --changed printed "nothing to check... -> notes.md
- Follow-up: note: plugins/context/skills/context-fog-of-war/updates-log/20261016-open... -> notes.md
