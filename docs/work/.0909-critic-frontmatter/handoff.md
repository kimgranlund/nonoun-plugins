---
id: T-0909
title: "brand-design: drop dead agent frontmatter from critic persona files and the persona template"
type: chore           # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L1             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0909-t0909
worktree: ../sdlc-lite.worktrees/T-0909-t0909
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
`brand-design`'s critic persona files and the template that mints them carry no agent frontmatter, because they are data pasted into `brand-judge`, not agents.

## Intent
- Do: remove the YAML front matter block (`name`, `tools`, `description` naming "the brand-council orchestrator") from the 14 files in `plugins/brand-design/skills/check-brand-council/references/critics/` and from `plugins/brand-design/skills/make-critic/references/persona-template.md`; keep each file's body, starting at its `# <Handle> — <lens>` heading, unchanged; fix any text in `make-critic`, `make-council`, `check-brand-council` or their references that tells the reader to write or read that front matter; record the change under "differs from source" in `plugins/brand-design/AGENTS.md`.
- Non-goals: rewording persona bodies; renaming files or handles; touching `brand-judge` or other agents.
- Done when: every criterion below holds.

## Context
- The personas were standalone agents in `brand-forge` 0.4.36 (`agents/critic-<handle>.md`, front matter and all). `brand-design` moved them into `references/critics/` and inlines each into one `brand-judge` dispatch (`agents/brand-judge.md` lines ~7 and ~15-29), so the front matter is dead: its `tools` line enforces nothing and the orchestrator it names no longer exists.
- `scripts/roster_check.py` checks the handle-to-file bijection by file name; confirm it and every calibration scorer (`scripts/calibration_check_*.py`, `calibration_replay.py`) does not parse the front matter before removing it.
- `make-council` may mint persona files for new councils from its own template; check `skills/make-council/references/` for the same front matter.
- This repo is canonical for `brand-design` (T-0905): edit here only.

## Constraints
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `head -1` of each of the 14 critic files and of `persona-template.md` is not `---`, and each critic file's body is unchanged (diff shows only the removed front matter lines and at most one blank line); `persona-template.md` may also gain a short note that persona files carry no front matter.
- `cd plugins/brand-design && python3 -I scripts/roster_check.py selftest` exits 0, and every `scripts/*.py` with a `selftest` exits 0.
- `grep -rn 'tools: Read, Grep, Glob' plugins/brand-design/skills/check-brand-council/references/critics plugins/brand-design/skills/make-critic` prints nothing. (Replan 1, conductor, 2026-12-02: narrowed from `plugins/brand-design/skills`; `make-council/references/roster-and-chair-wiring.md` correctly keeps the front matter of real agent files.)
- `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean; `plugins/brand-design/AGENTS.md` lists the change.

## Outcome

2026-12-02 · lane: solo L1 · verdict: closed by reason (delivered by the solo agent (level L1); the ticket's own checks and the fanout gates passed; gate: full) · verifier: verifier-L1 (opus) · base: 237d8c6ae44c
- Changed: see commits
- Commits: f8bd797 T-0909: brand-design: drop dead agent frontmatter from critic persona files and the persona template; cbb8fc6 T-0909: record lane T-0909-t0909
- Check: 1 head -1 of 14 critics and persona-template not `---`, bodies unchanged: pass
- Check: 2 roster_check selftest and every scripts/*.py selftest exit 0: pass
- Check: 3 grep for `tools: Read, Grep, Glob` in critics and make-critic prints nothing: pass
- Check: 4 check-packaging exits 0, git diff --check clean, AGENTS.md lists change: pass
- Follow-up: note: plugins/brand-design/skills/make-council/references/roster-and-chai... -> notes.md
