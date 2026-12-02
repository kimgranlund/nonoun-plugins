---
id: T-0914
title: "context: context-system and icm-architect state one Full ICM folder-context rule"
type: chore           # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0914-t0914
worktree: ../sdlc-lite.worktrees/T-0914-t0914
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
`context-system` and `icm-architect` state the same Full ICM folder-context rule, with one authority: one root entry file, a `CONTEXT.md` contract per working and hub folder, no nested `AGENTS.md`.

## Intent
- Do: rewrite `plugins/context/skills/context-system/references/routing/entry-files.md` (lines ~45 and ~57, and any other line that prescribes nested entries) to the Full ICM rule, including how a host loads (or does not load) a nested `CONTEXT.md` and why route rows must point to it; make it the authority, and make `icm-architect/SKILL.md` cite it for the rule instead of restating it, keeping its own procedure; check both skills' other references and templates for nested-`AGENTS.md` advice and align them; record the `icm-architect` edit as a local change against its upstream `SOURCE` (see `plugins/context/AGENTS.md`, `icm-architect` row).
- Non-goals: `onboard.py`, `docs_check.py` or this repo's `docs/` (T-0913 designs those); `context-fog-of-war`'s own entry files.
- Done when: every criterion below holds.

## Context
- User decision, 2026-12-02: "Full ICM" (root `CLAUDE.md`/`AGENTS.md` only; every working and hub folder gets a `CONTEXT.md`; no nested `AGENTS.md` anywhere).
- `icm-architect/SKILL.md` principles 1, 2 and 4 already describe root entry plus per-folder `CONTEXT.md`; `context-system`'s `entry-files.md` line ~45 ("A nested entry covers its own scope and links up to the root") is the conflicting text.
- Do not run in parallel with T-0912, which also edits `plugins/context`.
- Design and decisions: `docs/specs/repo-onboarding/icm-layout.md` (T-0913) § Decisions: plugin roots keep `AGENTS.md` as the one exception to "no nested `AGENTS.md`"; state that exception in the rule. Host loading facts (live, 2026-12-02): Claude Code never loads a nested `CONTEXT.md` on its own; Codex loads only the root-to-cwd `AGENTS.md` chain and never reads `CLAUDE.md` or `CONTEXT.md`; so every `CONTEXT.md` must be reached by a route row.

## Constraints
- Domain-neutral text; no CHANGELOG edits, no version bumps.

## Acceptance criteria
- `grep -rniE 'nested (entry|AGENTS)' plugins/context/skills/context-system plugins/context/skills/icm-architect` shows only text stating the Full ICM rule (list each hit in the result).
- `icm-architect/SKILL.md` links `context-system`'s `entry-files.md` for the rule; the local change is recorded where `plugins/context/AGENTS.md` keeps source notes.
- `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 5411366b1296
- Changed: see commits
- Commits: a1373d1 T-0914: context: context-system and icm-architect state one Full ICM folder-context rule; 95bc308 T-0914: record lane T-0914-t0914
- Check: 1 grep for nested entry/AGENTS text shows only Full ICM rule statements: pass
- Check: 2 icm-architect/SKILL.md links entry-files.md for the rule; local change recorded: pass
- Check: 3 check-packaging exits 0 and `git diff --check` is clean: pass
- Follow-up: note: redck.py deviations printed no process deviation lines. -> notes.md
- Follow-up: note: The Full ICM text covers all required points: one root entry, a... -> notes.md
- Follow-up: note: The em dashes in the diff's added lines icm-architect SKILL.md... -> notes.md
