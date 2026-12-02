---
id: T-0900
title: "brand-design: make-council and make-critic checker steps work without the harness plugin"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0900-t0900
worktree: ../sdlc-lite.worktrees/T-0900-t0900
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
`make-council` and `make-critic` in `brand-design` keep their independent fresh-context check when the `harness` plugin is not installed, so both procedures complete from this marketplace alone.

## Repro
1. Install `brand-design@nonoun` without `harness` (this marketplace does not ship it).
2. Run `/make-council`: step 9 says "Dispatch `harness:skill-checker` for the skill and `harness:agent-checker` once per new agent file" with no fallback, so the step cannot complete.

## Expected
When `harness` is installed, the steps dispatch its checkers as today. When it is not, the step dispatches an unnamed, fresh-context general sub-agent (the host's default `Agent` sub-agent) sealed with a short check brief and the file texts, so the check stays independent; only Project single-context mode falls back to a disclosed self-review.

## Actual
- `plugins/brand-design/skills/make-council/SKILL.md` step 9 (lines ~96-99): `harness:skill-checker` and `harness:agent-checker`, no fallback.
- `plugins/brand-design/skills/make-council/references/roster-and-chair-wiring.md` lines ~53 and ~96 repeat "Dispatch `harness:agent-checker` on the new file before it seats (main procedure step 9)".
- `plugins/brand-design/skills/make-critic/SKILL.md` step 7 (lines ~98-104): falls back to "disclose a self-review in its place explicitly as non-independent", which loses independence although an `Agent` tool is available in Full mode.

## Context
- Both skills were imported verbatim in T-0897; this is the first edit to them. Record it under "differs from source" in `plugins/brand-design/AGENTS.md` and remove or narrow the matching known limitation there.
- Keep the brief short and in the skill (what the checker reads and returns: pass or fail with findings tied to lines). Do not copy the harness checkers' full contracts.
- `make-critic` "Run modes" (lines ~108-114) and `make-council` step 8 state the two run modes; keep them consistent with the new fallback.

## Constraints
- No change to the `harness`-installed path.
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `make-council` step 9, both `roster-and-chair-wiring.md` steps and `make-critic` step 7 name the `harness` checkers first and the fresh-context general sub-agent fallback second; the self-review appears only for Project single-context mode.
- `python3 scripts/check-packaging.py` exits 0 and `git diff --check` is clean.
- `cd plugins/brand-design && python3 -I scripts/check_concepts.py selftest` and `python3 -I scripts/roster_check.py selftest` exit 0.
- `plugins/brand-design/AGENTS.md` lists both skills under "differs from source" with T-0900, and its known-limitation text no longer says these steps need `harness`.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 5f031961494b
- Changed: see commits
- Commits: 4d88876 T-0900: brand-design: make-council and make-critic checker steps work without the harness plugin; dfc3fc6 T-0900: record lane T-0900-t0900
- Check: 1 Checker steps name `harness` first, fresh-context general sub-agent second, self-review only in P...: pass
- Check: 2 `python3 scripts/check-packaging.py` exits 0 and `git diff --check` clean: pass
- Check: 3 `check_concepts.py selftest` and `roster_check.py selftest` exit 0: pass
- Check: 4 `plugins/brand-design/AGENTS.md` lists both skills under "differs from source" with T-0900 and th...: pass
- Follow-up: note: plugins/brand-design/skills/make-critic/SKILL.md:116 is now a long... -> notes.md
