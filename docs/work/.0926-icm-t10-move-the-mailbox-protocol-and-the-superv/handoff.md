---
id: T-0926
title: "ICM T10: Move the mailbox protocol and the supervisor pair to CONTEXT.md with a forwarder"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L3             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0919, T-0922, T-0925]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0926-t0926
worktree: ../sdlc-lite.worktrees/T-0926-t0926
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---


## Goal
Build row T10 of the Full ICM migration: Move the mailbox protocol and the supervisor pair to `CONTEXT.md` with a forwarder.

## Intent
- Do: implement exactly the scope of row T10 in `docs/specs/repo-onboarding/icm-layout.md` § Ticket split, following the sections it depends on (§ Decisions, § Readers and writers, § CONTEXT.md shapes, § Upgrade path, § Standing authorization).
- Scope (from the design): `messages.py:316`, `:848`, `supervisor.py:378`, `:748`, `check.py:792`, `agents/messenger.md`, selftests; a forwarding `.sdlc/messages/AGENTS.md` for old messages, which are run records and are never rewritten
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
- New messages record `protocol: .sdlc/messages/CONTEXT.md`; old messages are untouched and resolve through the forwarder; `messages.py` and `supervisor.py` selftests and `check.py` pass
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L3 · verdict: closed by reason (delivered by the solo agent (level L3); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L3 (fable) · base: 249242a1abca
- Changed: see commits
- Commits: f59d713 T-0926: ICM T10: Move the mailbox protocol and the supervisor pair to CONTEXT.md with a forwarder; d04c86f T-0926: record lane T-0926-t0926
- Check: 1 New messages record `protocol: .sdlc/messages/CONTEXT.md`; old messages are untouched and resolve...: pass
- Check: 2 `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exit...: pass
- Follow-up: decide: plugins/sdlc/scripts/messages.py:876 protocol_of follows the... -> notes.md
- Follow-up: decide: plugins/sdlc/scripts/messages.py:621 a reader one release back... -> notes.md
- Follow-up: note: plugins/sdlc/skills/agent/SKILL.md:31 and... -> notes.md
- Follow-up: note: plugins/sdlc/scripts/supervisor.py:384 a legacy .sdlc/supervisor/... -> notes.md
- Follow-up: note: .sdlc/runtime/tasks/0926-icm-t10-move-the-mailbox-protocol-and-the-... -> notes.md
