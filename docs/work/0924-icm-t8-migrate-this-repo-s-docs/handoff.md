---
id: T-0924
title: "ICM T8: Migrate this repo's docs/"
type: feature        # feature | bug | chore | spike | idea
status: proposed     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0920, T-0921, T-0922, T-0923, T-0925, T-0926, T-0927, T-0914, T-0929, T-0930, T-0931]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---


## Goal
Build row T8 of the Full ICM migration: Migrate this repo's `docs/`.

## Intent
- Do: implement exactly the scope of row T8 in `docs/specs/repo-onboarding/icm-layout.md` § Ticket split, following the sections it depends on (§ Decisions, § Readers and writers, § CONTEXT.md shapes, § Upgrade path, § Standing authorization).
- Scope (from the design): `migrate-context --apply --rewrite-refs` over `docs/` (`docs/work/evals/` and `docs/work/proposals/` included), then once more with `--path docs/reports/AGENTS.md` for the frozen home's contract; referrers in `plugins/sdlc/AGENTS.md:61`, `.sdlc/AGENTS.md` hand text, `docs/planning/docs-schema/design.md:144`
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
- The diff changes no released `CHANGELOG.md` section (only `## Unreleased` may change) and no sentence in `docs/specs/repo-onboarding/design.md` or `icm-layout.md` that describes the 1.0.21 layout as history; revert any such hunk `--rewrite-refs` made (T-0921's trial rewrote both). List every non-Markdown referrer the command reports and fix each by hand.
- The diff changes no closed `.NNNN-*` ticket folder and no report body under `docs/reports/` (only a home contract named with `--path`).
- `docs_check.py` 0 errors, `onboard.py check` all current or present, `tickets.py check` clean. `git ls-files docs/AGENTS.md docs/CLAUDE.md 'docs/**/AGENTS.md' 'docs/**/CLAUDE.md'` prints only the two files in `docs/reports/supervisor-live-run/`
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean.

## Deferred
Parked 2026-12-02 by the conductor (overnight run): the design runs T8 only after the writer release (T-0920 to T-0931) is released and installed here. The installed plugin (`~/.claude/plugins/cache/nonoun/sdlc/`) has no `CONTEXT.md` support in `docs_check.py`, `onboard.py` or `tickets.py`, so migrating now breaks every session's docs checks. Needs the maintainer: cut the release, install it, then run this ticket.

Dry run 2026-12-03 on a throwaway clone at `a49e6c19` (after T-0931): `migrate-context --dry-run --rewrite-refs` exit 0, no refusal, 17 folder moves, 16 Markdown referrers marked `rewrite` (including `CHANGELOG.md`, `docs/specs/repo-onboarding/design.md` and `icm-layout.md`, which the history-prose criterion must revert), 4 non-Markdown referrers (`docs_check.py`, `reorg.py`, `tickets.py`, `verify_scope.py`) to check by hand. It prints the minimum: every host on an sdlc plugin newer than 1.2.0 (corrected by T-0933: newer than 1.3.0).
