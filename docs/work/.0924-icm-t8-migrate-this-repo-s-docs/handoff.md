---
id: T-0924
title: "ICM T8: Migrate this repo's docs/"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0920, T-0921, T-0922, T-0923, T-0925, T-0926, T-0927, T-0914, T-0929, T-0930, T-0931]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-03
branch: lane/T-0924-t0924
worktree: ../sdlc-lite.worktrees/T-0924-t0924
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


## Scope notes
- Precondition met 2026-12-03: release 1.0.24 (sdlc 1.4.0) is installed on this host, and the maintainer confirmed every host that works this repo runs it.
- In scope besides `docs/`: the root `AGENTS.md` and `CLAUDE.md` managed blocks, `docs/layout.md` (the declaration), and the `.sdlc` router switch. After the migration, run `python3 plugins/sdlc/scripts/tickets.py --root .sdlc roadmap` so the router and the work root write their declared forms.

## Acceptance criteria
- (Replan 1.) Clean-ups from the verifier's notes: drop the stale hand line in `docs/specs/repo-onboarding/CONTEXT.md` about `icm-layout.md` being outside the generated list; point the root `AGENTS.md` router link at `.sdlc/CONTEXT.md`; remove the legacy `sdlc-lite:managed` block in `.sdlc/by-hand.md` that still points at `docs/AGENTS.md` and `router: .sdlc/AGENTS.md`; untrack the six legacy `.sdlc/messages/{new,read,done}/{AGENTS,CLAUDE}.md` files (their `CONTEXT.md` replacements stay ignored like the rest of the mailbox), so `tickets.py --root .sdlc check` prints no legacy-pair warning.
- `onboard.py check` reports no `stale`, `missing` or `broken-link` entry (labels that were already there at base, such as an unmanaged root `AGENTS.md`, may remain), `python3 plugins/sdlc/scripts/tickets.py --root .sdlc check` exits 0, and `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors on the migrated tree.
- The diff changes no released `CHANGELOG.md` section (only `## Unreleased` may change) and no sentence in `docs/specs/repo-onboarding/design.md` or `icm-layout.md` that describes the 1.0.21 layout as history; revert any such hunk `--rewrite-refs` made (T-0921's trial rewrote both). List every non-Markdown referrer the command reports and fix each by hand.
- The diff changes no closed `.NNNN-*` ticket folder and no report body under `docs/reports/` (only a home contract named with `--path`).
- (Replan 1, conductor, 2026-12-03, from the T8 verifier: the old line could not pass while the root `AGENTS.md` stays hand-written.) `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `python3 plugins/sdlc/scripts/onboard.py check | grep -x 'current docs/CONTEXT.md'` prints that line; `! python3 plugins/sdlc/scripts/onboard.py check | grep -v -E '^(current|present) |^unmanaged AGENTS\.md$|^other \.claude/settings\.json$'` exits 0; `git ls-files docs/AGENTS.md docs/CLAUDE.md 'docs/**/AGENTS.md' 'docs/**/CLAUDE.md'` prints only the two `supervisor-live-run` files.
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean.


## Outcome

2026-12-03 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L3 (fable) · base: b03c9c29a89b
- Changed: see commits
- Commits: 0a04d31 T-0924: ICM T8: Migrate this repo's docs/; 9b7b9b1 T-0924: replan 1 (criterion 4 swap, verifier clean-ups); 2f02ee7 T-0924: record lane T-0924-t0924
- Check: 1 (Replan 1) four clean-ups, so `tickets.py --root .sdlc check` prints no legacy-pair warning: pass
- Check: 2 `onboard.py check` reports no `stale`, `missing` or `broken-link` entry, `tickets.py --root .sdlc...: pass
- Check: 3 no released `CHANGELOG.md` section and no 1.0.21-history sentence in `design.md` or `icm-layout.m...: pass
- Check: 4 no closed `.NNNN-*` ticket folder and no report body under `docs/reports/` changes: pass
- Check: 5 (Replan 1) the four spans: pass
- Check: 6 `bash plugins/sdlc/scripts/check.sh --changed` exits 0, `python3 scripts/check-packaging.py` exit...: pass
- Follow-up: decide: docs/goals/CONTEXT.md:10 the v2 Contents block repeats the hand... -> notes.md
- Follow-up: decide: docs/work/CONTEXT.md:1 a legacy sdlc-lite:managed block lines 1 to... -> notes.md
- Follow-up: note: docs/specs/doc-standards/CONTEXT.md:6 the hand line for plugins.md... -> notes.md
- Follow-up: note: docs/work/0924-icm-t8-migrate-this-repo-s-docs/handoff.md:44 in the... -> notes.md
- Follow-up: note: docs/work/0924-icm-t8-migrate-this-repo-s-docs/handoff.md:1... -> notes.md
- Follow-up: decide: .sdlc/CONTEXT.md:74 the hand line names... -> notes.md
