---
id: T-0917
title: "ICM T1: docs_check and entry tuples dual-read CONTEXT.md"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0917-t0917
worktree: ../sdlc-lite.worktrees/T-0917-t0917
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---


## Goal
Build row T1 of the Full ICM migration: docs_check and entry tuples dual-read `CONTEXT.md`.

## Intent
- Do: implement exactly the scope of row T1 in `docs/specs/repo-onboarding/icm-layout.md` § Ticket split, following the sections it depends on (§ Decisions, § Readers and writers, § CONTEXT.md shapes, § Upgrade path, § Standing authorization).
- Scope (from the design): `docs_check.py` (`:63`, `:84`, `:375`, `:440`, `:451`), `inventory.py:34`, `reorg.py:103`, `evals.py:87`, `check_links.py:15`, `verify_scope.py:414`, their selftests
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
- On a fixture built in the lane's scratch space that mirrors the design's probe fixture (three folders: a 1.0.21 `AGENTS.md` + `CLAUDE.md` pair, a `CONTEXT.md`-only folder `icm/`, an `AGENTS.md`-only folder; see § What stops loading; the original is `/Users/kimgranlund/Projects/nonoun/sdlc-lite/.sdlc/runtime/tasks/0913-icm-layout-design/probes/fx` in the main checkout, read it only, never copy its `.git`), D-12 on `icm/CONTEXT.md` and D-7 on `icm/` disappear, while D-7 on the contract-free `docs/specs/` stays (the negative control). A legacy fixture's findings are unchanged
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 036616bb6395
- Changed: see commits
- Commits: c88aa45 T-0917: ICM T1: docs_check and entry tuples dual-read CONTEXT.md; b1444f1 T-0917: record lane T-0917-t0917
- Check: 1 Probe fixture (icm/CONTEXT.md D-12 and D-7 gone, contract-free docs/specs/ D-7 stays, legacy unch...: pass
- Check: 2 Gates: pass
- Follow-up: note: plugins/sdlc/scripts/docs_check.py TOP_FILES is removed replaced by... -> notes.md
