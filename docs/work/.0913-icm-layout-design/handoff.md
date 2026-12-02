---
id: T-0913
title: "Design the Full ICM folder-context migration: readers, writers, CONTEXT.md shape, upgrade path, ticket split"
type: spike           # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L3             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0913-t0913
worktree: ../sdlc-lite.worktrees/T-0913-t0913
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Question
How do the sdlc generator (`onboard.py`), its checks and this repo's `docs/` move from a nested `AGENTS.md` + `CLAUDE.md` pair in every docs folder to Full ICM (one root entry; a `CONTEXT.md` contract per working and hub folder; no nested `AGENTS.md`), without breaking repos already onboarded with the 1.0.21 layout?

## Goal
A design document, `docs/specs/repo-onboarding/icm-layout.md`, that a later set of build tickets can follow. No code changes.

## Context
User decisions, 2026-12-02: rule "Full ICM" (root `CLAUDE.md`/`AGENTS.md` only; every working and hub folder gets a `CONTEXT.md`; no nested `AGENTS.md` anywhere); "Both in one wave" (align the two context skills and migrate this repo's `docs/` plus `onboard.py` together).
- ICM source: `plugins/context/skills/icm-architect/SKILL.md` (principles 1, 2, 4; steps 4 and 6, "copy, verify, then remove") and `assets/templates/` (`CONTEXT.md` and `stage-CONTEXT.md` starters).
- Current rule: `plugins/context/skills/context-system/references/routing/entry-files.md` lines ~45 and ~57.
- Generator: `plugins/sdlc/scripts/onboard.py` (2,492 lines): `IMPORTS`, entry-file checks (~335-390), templates (~420-445), managed-block placement (~490), the docs layout builder (~580-725), `setup`, `--dry-run`.
- The design must name every reader and writer of nested `AGENTS.md`/`CLAUDE.md` by file and line, found by search, not from this list alone: at least `docs_check.py` (D-13 "not listed in <folder>/AGENTS.md", D-14), `tickets.py roadmap` (writes `docs/work/AGENTS.md` and `.sdlc/AGENTS.md`), `plugins/sdlc/scripts/check.py`, `scripts/check-packaging.py`, the onboard skill (`plugins/sdlc/skills/onboard/`), `plugins/sdlc/agents/factory.md` line ~28 (standing authorization to refresh managed blocks), templates, selftest fixtures, `docs/specs/doc-standards/`, and the conductor's pre-finish `git checkout -- .sdlc/AGENTS.md docs/work/AGENTS.md docs/work/ROADMAP.md` habit.
- Scope the user named: the two context skills, this repo's `docs/`, and `onboard.py`. Nested entries the user did not name: six `plugins/*/AGENTS.md`, `.sdlc/AGENTS.md` (every ticket's `router:` line cites it), `.sdlc/messages/*`, and skill-internal ones (`context-fog-of-war`, `closed-loop-run/updates-log`). Cost each one and list it as an open question; do not include them in the plan by default. `icm-architect/assets/templates/CLAUDE.md` is a shipped starter, not a live entry.
- Vocabulary: `docs/specs/systems/taxonomy.md` (recorded 2026-12-02): an in-repo workspace (this case) versus an agentic repo, run records as a write-once kind of in-repo workspace (a migration never rewrites them), and the rule that a kit never rewrites an instance's hand-written content without an explicit command.

## Constraints
- Write only `docs/specs/repo-onboarding/icm-layout.md` and the index line(s) `docs_check.py` requires. No code, skill or plugin edits.
- No CHANGELOG edits.

## Acceptance criteria
- The doc opens with a one-paragraph answer, then has: a table of every reader and writer of nested `AGENTS.md`/`CLAUDE.md` with file:line citations; the `CONTEXT.md` shape for a hub folder and for a working folder (sections, where the generated Contents list goes, how a hand-written line survives regeneration); what stops loading automatically on Claude Code and on Codex once nested entries go (each claim marked [V] with a live probe log path under `.sdlc/runtime/tasks/0913-icm-layout-design/`, or [U]); the upgrade path for an already-onboarded repo (dual-read in `docs_check.py` or one migrate line, a migrate command that copies, verifies, then removes and keeps hand-written text, never deleting a consumer's entry file without an explicit command); the rewritten standing authorization for `factory.md` and the onboard skill; and a ticket split of L3 or smaller tickets in order, with dual-read scripts first and this repo's own `docs/` migration last.
- An open-questions section costs each unnamed nested entry above.
- `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean; a sample of three file:line citations checks out.

## Outcome

2026-12-02 · lane: solo L3 · verdict: closed by reason (delivered by the solo agent (level L3); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: ea7b82e7c752
- Changed: see commits
- Commits: b9ce7c1 T-0913: Design the Full ICM folder-context migration: readers, writers, CONTEXT.md shape, upgrade path, ticket split; d24fae2 T-0913: record lane T-0913-t0913
- Check: 1 Doc `docs/specs/repo-onboarding/icm-layout.md` opens with a one-paragraph answer, then has the re...: pass
- Check: 2 Open-questions section costs each unnamed nested entry: pass
- Check: 3 `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` clean: pass
- Check: 4 A sample of three file:line citations checks out: pass
- Follow-up: note: docs/specs/repo-onboarding/icm-layout.md:203 says .sdlc/messages/... -> notes.md
- Follow-up: note: docs/specs/repo-onboarding/icm-layout.md:202 says 725 tracked... -> notes.md
- Follow-up: note: The probe fixture sits in the main checkout's git-ignored runtime... -> notes.md
