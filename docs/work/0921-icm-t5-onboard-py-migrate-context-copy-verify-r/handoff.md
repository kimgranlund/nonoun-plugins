---
id: T-0921
title: "ICM T5: onboard.py migrate-context (copy, verify, remove)"
type: feature        # feature | bug | chore | spike | idea
status: claimed     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L3             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0917, T-0918, T-0919, T-0920, T-0929]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0921-t0921
worktree: ../sdlc-lite.worktrees/T-0921-t0921
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---


## Goal
Build row T5 of the Full ICM migration: `onboard.py migrate-context` (copy, verify, remove).

## Intent
- Do: implement exactly the scope of row T5 in `docs/specs/repo-onboarding/icm-layout.md` § Ticket split, following the sections it depends on (§ Decisions, § Readers and writers, § CONTEXT.md shapes, § Upgrade path, § Standing authorization).
- Scope (from the design): New subcommand, its gates, `rename_refs.py` reuse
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
- After `migrate-context --apply` completes, the repo is declared (`## Folder contracts` / `- CONTEXT.md` in `docs/layout.md`), the root block is the v2 set, and `onboard.py check` exits 0. A rerun after an interrupted run resumes to that state. A selftest stops the run after the `docs/` folder is removed and before the declaration is written, then shows that the rerun reaches the declared, `check`-clean state (found by T-0920's verifier: an undeclared root block links a removed `docs/AGENTS.md`).
- In an undeclared repo, `onboard.py check` prints one line `legacy layout: onboard.py migrate-context --dry-run shows the move` (design § Upgrade path), and a declared repo prints none. The hint ships with its command.
- A selftest covering each step of § Upgrade path item 4 (`migrate-context --apply`) in `docs/specs/repo-onboarding/icm-layout.md`. A hand-written line and an `sdlc-lite` block survive. A tampered copy stops with both files kept. Without `--apply` nothing is written
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean.
