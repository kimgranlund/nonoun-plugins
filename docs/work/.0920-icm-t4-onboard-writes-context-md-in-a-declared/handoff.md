---
id: T-0920
title: "ICM T4: onboard writes CONTEXT.md in a declared repo; v2 folder-contract template set"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L3             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0917, T-0918, T-0919]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0920-t0920
worktree: ../sdlc-lite.worktrees/T-0920-t0920
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---


## Goal
Build row T4 of the Full ICM migration: onboard writes `CONTEXT.md` in a declared repo; v2 folder-contract template set.

## Intent
- Do: implement exactly the scope of row T4 in `docs/specs/repo-onboarding/icm-layout.md` § Ticket split, following the sections it depends on (§ Decisions, § Readers and writers, § CONTEXT.md shapes, § Upgrade path, § Standing authorization).
- Scope (from the design): `onboard.py` templates, `render_templates`, `_size_note`, layout `## Folder contracts`, `setup --init` declares new repos; `design.md` and `layered-context-pattern.md` rewritten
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
- Selftest: an undeclared repo renders the 1.0.21 files byte for byte, stamps included. A declared repo renders both shapes and no stub
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L3 · verdict: closed by reason (delivered by the solo agent (level L3); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L3 (fable) · base: 498b98aa4f38
- Changed: see commits
- Commits: a2679a3 T-0920: ICM T4: onboard writes CONTEXT.md in a declared repo; v2 folder-contract template set; 43c1c3f T-0920: record lane T-0920-t0920
- Check: 1 Selftest: an undeclared repo renders the 1.0.21 files byte for byte, stamps included. A declared ...: pass
- Check: 2 `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exit...: pass
- Follow-up: decide: plugins/sdlc/scripts/onboard.py:810 in a declared repo... -> notes.md
- Follow-up: note: plugins/sdlc/scripts/onboard.py:1308 a 1.0.21 tree whose... -> notes.md
- Follow-up: note: docs/references/sdlc-internals.md:119 still says onboard.py check... -> notes.md
