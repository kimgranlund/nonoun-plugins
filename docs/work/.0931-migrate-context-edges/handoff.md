---
id: T-0931
title: "migrate-context: edited root block, symlinked CLAUDE.md, kept-stub report"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0921, T-0930]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0931-t0931
worktree: ../sdlc-lite.worktrees/T-0931-t0931
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
`onboard.py migrate-context --apply` handles three edge cases T-0921's verifier observed, so no run ends declared but inconsistent.

## Repro and actual
From `.sdlc/runtime/tasks/0921-icm-t5-onboard-py-migrate-context-copy-verify-r/verifier-L3.md` § Notes (lane T-0921, 2026-12-02):
1. A hand-edited root managed block: `--apply` exits 0, declares the layout and removes `docs/AGENTS.md`, but leaves the v1 root block, which links the removed file (`onboard.py:1962`, stderr `edited AGENTS.md: the managed block was edited by ...`).
2. A `CLAUDE.md` that is a symbolic link to `AGENTS.md` is left dangling after the move, with no plan or stderr line, and `check` stops reporting it (`onboard.py:1825`).
3. The selftest asserts the kept text of a `CLAUDE.md` that holds other text, but not its stderr report line (`onboard.py:3389`; design § Upgrade path step 4 Remove says it "is reported").

## Expected
1. With an edited root block, `--apply` refuses before removing anything (exit 1, both files kept, the edited block named) unless the root block can be refreshed; the dry run shows the refusal.
2. A symlinked `CLAUDE.md` whose target is the moved `AGENTS.md` is removed with the pair (or repointed), and the plan lists it.
3. The selftest asserts the `kept <path>: ...` stderr line.

## Context
- Design: `docs/specs/repo-onboarding/icm-layout.md` § Upgrade path. This repo's root `AGENTS.md` is unmanaged (T-0921 report), so case 1 is the path T8 takes here.

## Constraints
- Never delete a consumer file without `--apply`; undeclared repos keep the 1.0.21 bytes (`legacy-bytes` gate).
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `onboard.py selftest` has a gate per case above, each with a negative control that fails on today's behaviour.
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 10b4f20288bf
- Changed: see commits
- Commits: 3c4312f T-0931: migrate-context: edited root block, symlinked CLAUDE.md, kept-stub report; de6ae0b T-0931: record lane T-0931-t0931
- Check: 1 `onboard.py selftest` has a gate per case, each with a negative control that fails on today's beh...: pass
- Check: 2 `bash plugins/sdlc/scripts/check.sh --changed` exits 0: pass
- Check: 3 `python3 scripts/check-packaging.py` exits 0: pass
- Check: 4 `git diff --check` is clean: pass
- Follow-up: note: the case 3 gate asserts the exact kept docs/guides/CLAUDE.md: .. -> notes.md
- Follow-up: note: the legacy-bytes and undeclared-repo gates still pass in the... -> notes.md
