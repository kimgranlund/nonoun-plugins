---
id: T-0925
title: "ICM T9: Rename the .sdlc router to .sdlc/CONTEXT.md with a forwarding AGENTS.md"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L3             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0922]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0925-t0925
worktree: ../sdlc-lite.worktrees/T-0925-t0925
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---


## Goal
Build row T9 of the Full ICM migration: Rename the `.sdlc` router to `.sdlc/CONTEXT.md` with a forwarding `AGENTS.md`.

## Intent
- Do: implement exactly the scope of row T9 in `docs/specs/repo-onboarding/icm-layout.md` § Ticket split, following the sections it depends on (§ Decisions, § Readers and writers, § CONTEXT.md shapes, § Upgrade path, § Standing authorization).
- Scope (from the design): `tickets.py` (router stamp ~3252, sub-routers ~3023, allow lists), `roots.py:158`, templates, `check.py`, selftests; a permanent forwarding `.sdlc/AGENTS.md` that points to `CONTEXT.md` for the write-once handoffs citing `router: .sdlc/AGENTS.md`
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
- New tickets carry `router: .sdlc/CONTEXT.md`; old handoffs are untouched and still resolve through the forwarder; `tickets.py selftest` covers both; a negative control shows a missing forwarder is reported
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L3 · verdict: closed by reason (delivered by the solo agent (level L3); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L3 (fable) · base: 8d134caa0178
- Changed: see commits
- Commits: 8aeab99 T-0925: ICM T9: Rename the .sdlc router to .sdlc/CONTEXT.md with a forwarding AGENTS.md; 324a6a4 T-0925: record lane T-0925-t0925
- Check: 1 New tickets carry `router: .sdlc/CONTEXT.md`; old handoffs are untouched and still resolve throug...: pass
- Check: 2 `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exit...: pass
- Follow-up: fix-now: plugins/sdlc/skills/handoff-format/SKILL.md:104 the front matter... -> notes.md
- Follow-up: decide: plugins/sdlc/scripts/onboard.py:445 the shipped root block says... -> notes.md
- Follow-up: decide: plugins/sdlc/scripts/tickets.py:7075 on the switch to declared... -> notes.md
- Follow-up: note: plugins/sdlc/scripts/tickets.py:3269 declaring folder contracts... -> notes.md
- Follow-up: decide: plugins/sdlc/scripts/tickets.py:3086 under layout: topics in a... -> notes.md
- Follow-up: note: plugins/sdlc/scripts/tickets.py:964 CONTEXT.md is now allowed at... -> notes.md
- Follow-up: note: docs/references/sdlc-internals.md:196 and... -> notes.md
