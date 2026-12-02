---
id: T-0918
title: "ICM T2: onboard check reads CONTEXT.md"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0918-t0918
worktree: ../sdlc-lite.worktrees/T-0918-t0918
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---


## Goal
Build row T2 of the Full ICM migration: onboard check reads `CONTEXT.md`.

## Intent
- Do: implement exactly the scope of row T2 in `docs/specs/repo-onboarding/icm-layout.md` § Ticket split, following the sections it depends on (§ Decisions, § Readers and writers, § CONTEXT.md shapes, § Upgrade path, § Standing authorization).
- Scope (from the design): `onboard.py` `NOT_DOCUMENTS`, `_entry_paths`, `resolve_entries`, `plan()` (a folder with a `CONTEXT.md` plans no pair and is `present`), `build_model` links an existing `CONTEXT.md`, selftest gates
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
- `onboard.py selftest` covers a `CONTEXT.md` folder reported `present` with exit 0; negative control: the same folder with neither file is `missing`
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: e3c7248604d1
- Changed: see commits
- Commits: 12b49e7 T-0918: ICM T2: onboard check reads CONTEXT.md; a194a83 T-0918: record lane T-0918-t0918
- Check: 1 `onboard.py selftest` covers a `CONTEXT.md` folder reported `present` with exit 0; negative contr...: pass
- Check: 2 `check.sh --changed` exits 0; `check-packaging.py` exits 0; `docs_check.py` 0 errors; `git diff -...: pass
- Follow-up: note: plugins/sdlc/scripts/onboard.py gate_entry_resolver good dict has... -> notes.md
