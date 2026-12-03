---
id: T-0940
title: "corpus_upgrade.py: a failed removal stops cleanly and a rerun resumes"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L1             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0936]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-03
claimed_by: nonoun-author 2026-12-03
branch: lane/T-0940-t0940
worktree: ../sdlc-lite.worktrees/T-0940-t0940
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
A removal that fails during `corpus_upgrade.py --apply` ends with a clear message and exit 1, never a traceback, and a rerun completes the upgrade.

## Actual
T-0936's verifier (`.sdlc/runtime/tasks/0936-brand-corpus-upgrade/verifier-L3.md` § Notes): `plugins/brand-design/scripts/corpus_upgrade.py:228` does not catch an `os.remove` failure; the run ends in a traceback with some originals removed and the manifest still on the old layout.

## Constraints
- No CHANGELOG edits. Never open the real name-map files; run no live upgrade in the lane tree.

## Acceptance criteria
- A selftest case makes one removal fail (a fixture file the test makes unremovable): the run exits 1 with a message naming the path and no traceback, the manifest keeps the old layout, and a rerun after the cause is cleared reaches the new layout; a negative control without the handling shows the traceback.
- `python3 plugins/brand-design/scripts/corpus_upgrade.py selftest` exits 0; `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.

## Outcome

2026-12-03 · lane: solo L1 · verdict: closed by reason (delivered by the solo agent (level L1); the ticket's own checks and the fanout gates passed; gate: full) · verifier: verifier-L1 (opus) · base: bc53f23eb132
- Changed: see commits
- Commits: 734b3ae T-0940: corpus_upgrade.py: a failed removal stops cleanly and a rerun resumes; bc545c1 T-0940: record lane T-0940-t0940
- Check: 1 A selftest case makes one removal fail: exit 1 naming the path, no traceback, manifest on old lay...: pass
- Check: 2 selftest exits 0; check-packaging exits 0; git diff --check clean: pass
- Follow-up: note: plugins/brand-design/scripts/corpus_upgrade.py:154 the resume rule... -> notes.md
