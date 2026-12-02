---
id: T-0923
title: "ICM T7: Standing authorization and onboard skill text"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L1             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0919, T-0920, T-0921]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0923-t0923
worktree: ../sdlc-lite.worktrees/T-0923-t0923
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---


## Goal
Build row T7 of the Full ICM migration: Standing authorization and onboard skill text.

## Intent
- Do: implement exactly the scope of row T7 in `docs/specs/repo-onboarding/icm-layout.md` § Ticket split, following the sections it depends on (§ Decisions, § Readers and writers, § CONTEXT.md shapes, § Upgrade path, § Standing authorization).
- Scope (from the design): `onboard/SKILL.md`, `factory.md:28`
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
- The standing authorization text quoted in § Standing authorization of `docs/specs/repo-onboarding/icm-layout.md` is in place in `plugins/sdlc/skills/onboard/SKILL.md` and `plugins/sdlc/agents/factory.md` (line ~28); `check.py` passes
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L1 · verdict: closed by reason (delivered by the solo agent (level L1); the ticket's own checks and the fanout gates passed; gate: full) · verifier: verifier-L1 (opus) · base: 0fa94efab9d7
- Changed: see commits
- Commits: none
- Check: 1 Standing authorization text from icm-layout.md § Standing authorization is in place in onboard/SK...: pass
- Check: 2 check.sh --changed exits 0; check-packaging exits 0; docs_check 0 errors; git diff --check clean: pass
- Follow-up: note: plugins/sdlc/skills/onboard/SKILL.md:27 adds a bullet that... -> notes.md
- Follow-up: note: when the build is committed, check.sh --changed with no base checks... -> notes.md
