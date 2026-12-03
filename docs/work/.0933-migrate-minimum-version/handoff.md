---
id: T-0933
title: "migrate-context minimum names the writer release, not 1.2.0"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L1             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0921, T-0926]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0933-t0933
worktree: ../sdlc-lite.worktrees/T-0933-t0933
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
`onboard.py migrate-context` names the right minimum plugin version: a host must run the writer release, not merely anything newer than 1.2.0.

## Repro
Declare a fixture repo, send one message with main's `messages.py` (it records `protocol: .sdlc/messages/CONTEXT.md`), then run `messages.py list` from `git archive v1.0.23 plugins/sdlc/scripts`.

## Expected
`migrate-context` warns that every host needs an sdlc plugin newer than 1.3.0, since 1.3.0 (release 1.0.23) reads `CONTEXT.md` files but not a declared `.sdlc` router or mailbox.

## Actual
`onboard.py:1518` `DUAL_READ_AFTER = '1.2.0'`, so the plan prints "newer than 1.2.0". Observed 2026-12-03: v1.0.23's `messages.py list` exits with `messages.py: invalid message .../new/b/...` on a declared mailbox (conductor probe in the session scratchpad; T-0926's verifier saw the same on its base).

## Context
- Release 1.0.23 shipped sdlc 1.3.0 (dual-read only). The writer half (T-0920 to T-0932) ships next.

## Constraints
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `grep -n "DUAL_READ_AFTER = '1.3.0'" plugins/sdlc/scripts/onboard.py` matches, and its comment says why (1.3.0 reads `CONTEXT.md` folders but not a declared router or mailbox).
- `onboard.py selftest` exits 0, and a selftest case checks that the dry-run `minimum:` line names 1.3.0.
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L1 · verdict: closed by reason (delivered by the solo agent (level L1); the ticket's own checks and the fanout gates passed; gate: full) · verifier: verifier-L1 (opus) · base: a49a67641772
- Changed: see commits
- Commits: 3201d10 T-0933: migrate-context minimum names the writer release, not 1.2.0; a66e92c T-0933: record lane T-0933-t0933
- Check: 1 `grep -n "DUAL_READ_AFTER = '1.3.0'" plugins/sdlc/scripts/onboard.py` matches, with a why comment: pass
- Check: 2 `onboard.py selftest` exits 0 and a case checks the dry-run `minimum:` line names 1.3.0: pass
- Check: 3 `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `git diff --check` clean: pass
- Follow-up: note: plugins/sdlc/scripts/onboard.py:1522 MIN_VERSION_LINE still says... -> notes.md
