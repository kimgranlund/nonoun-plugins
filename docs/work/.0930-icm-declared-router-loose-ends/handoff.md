---
id: T-0930
title: "Declared repos: carry .sdlc router hand text, fix stale router mentions"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0925, T-0920, T-0921, T-0926]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0930-t0930
worktree: ../sdlc-lite.worktrees/T-0930-t0930
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
Close the loose ends T-0925's verifier found in a declared repo's `.sdlc`, so T8 can switch this repo without losing text or leaving stale pointers.

## Repro
Declare folder contracts in a repo whose `.sdlc/AGENTS.md` holds hand-written text outside the managed block (this repo), then run `tickets.py roadmap` and `tickets.py check`.

## Expected
The hand-written text is carried into `.sdlc/CONTEXT.md`, the forwarder holds only the forwarding block, and every shipped text that names the router names the file a declared repo actually uses.

## Actual
From `.sdlc/runtime/tasks/0925-icm-t9-rename-the-sdlc-router-to-sdlc-context-m/verifier-L3.md` § Notes (lane T-0925, 2026-12-02):
- `tickets.py:7075`: on the switch, hand-written text stays in the forwarder and is not carried into `.sdlc/CONTEXT.md`.
- `onboard.py:445`: the shipped root block says the `.sdlc/AGENTS.md` Folder layout lists what may sit at the top; in a declared repo that section lives in `.sdlc/CONTEXT.md`.
- `handoff-format/SKILL.md:104`: the front matter example names only `router: .sdlc/AGENTS.md` (the file is at 17999 of 18000 characters, so trim elsewhere).
- `tickets.py:3086`: under `layout: topics` in a declared repo the legacy `.sdlc/work/` and `.sdlc/notes/` pairs stay with old blocks and are no longer checked.
- `tickets.py:3269`: declaring makes `tickets.py check` exit 1 until one `tickets.py roadmap` refreshes the router; the check's message should name that command.
- `docs/references/sdlc-internals.md:196` and `wtroot.py:331` say roles read `.sdlc/AGENTS.md`.

- From T-0926's report (mailbox, lane T-0926): `tickets.py:2933` (router Mailbox line) and `:376` (docstring), `skills/agent/SKILL.md:31` and `docs/planning/watcher-design.md` D4 still name `.sdlc/messages/AGENTS.md`; after a switch the legacy mailbox stage pairs and the supervisor pair stay on disk unmanaged.
- From T-0926's verifier (`verifier-L3.md` § Notes, lane T-0926): `messages.py:876` `protocol_of` follows the declaration, not the files on disk, so in a repo declared after its mailbox exists an `expire` notice (`:1366`) is stamped `CONTEXT.md` before that file exists.

## Context
- Design and decisions: `docs/specs/repo-onboarding/icm-layout.md` § Decisions 2. Old handoffs and messages are never rewritten.

## Constraints
- Undeclared repos stay byte-identical (selftest with a negative control).
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- A `tickets.py selftest` case: a declared switch carries hand-written text from `.sdlc/AGENTS.md` into `.sdlc/CONTEXT.md` byte for byte, and the forwarder keeps none of it; a negative control fails when the text is dropped.
- The `layout: topics` case either migrates the legacy pairs the same way or reports them in `tickets.py check`; the selftest covers it.
- `tickets.py check` on a freshly declared repo names `tickets.py roadmap` as the fix in its message.
- The mailbox mentions above name the file each form uses, and the legacy mailbox and supervisor pairs are handled like the `layout: topics` pairs.
- `grep -n 'router: .sdlc/AGENTS.md' plugins/sdlc/skills/handoff-format/SKILL.md` shows the declared form beside it; `onboard.py` v2 root block names `.sdlc/CONTEXT.md` (v1 bytes unchanged, `legacy-bytes` gate green); `sdlc-internals.md` and `wtroot.py` say which file each form reads.
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 45df5aab0569
- Changed: see commits
- Commits: 45c7a2a T-0930: Declared repos: carry .sdlc router hand text, fix stale router mentions; 5771527 T-0930: record lane T-0930-t0930
- Check: 1 Selftest case: declared switch carries hand text byte for byte, forwarder keeps none, negative co...: pass
- Check: 2 `layout: topics` pairs reported in check, covered by selftest: pass
- Check: 3 `tickets.py check` on a freshly declared repo names `tickets.py roadmap`: pass
- Check: 4 Mailbox mentions name the file each form uses; legacy mailbox and supervisor pairs handled: pass
- Check: 5 handoff-format shows the declared form, onboard v2 root block names `.sdlc/CONTEXT.md`, v1 bytes ...: pass
- Check: 6 `check.sh --changed`, `check-packaging.py`, `git diff --check`: pass
- Follow-up: note: the handoff-format roadmap.md and notes.md lines lost "never... -> notes.md
