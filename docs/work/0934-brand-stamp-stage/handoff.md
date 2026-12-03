---
id: T-0934
title: "brand-design: a stamp records the corpus stage it was taken at"
type: bug             # feature | bug | chore | spike | idea
status: claimed     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0934-t0934
worktree: ../sdlc-lite.worktrees/T-0934-t0934
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
`file-brand` stamps record the corpus maturity stage, as `skills/brand-corpus/references/stamping.md:7` already promises ("the stamp should **name the stage**").

## Actual
`scripts/brand_stamp.py` writes `PROVENANCE.json` with `authored_by`, `stamped_with` and `stamped_at`, and no stage (checklist item K5.4).

## Context
- Found by `context:corpus-kit`'s review checklist run over `brand-design` at `v1.0.20` (`.sdlc/runtime/tasks/0916-corpus-kit-skill/retro-v1.0.20.md`, T-0916), rechecked at `497c7316` on 2026-12-03.
- Never open the private name-map files (`.name-map.md`, `.name-map-brand-forge.md.zip`).

## Constraints
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- (Replan 1, maintainer decision 2026-12-03: option A.) `brand_stamp.py` takes a required `--stage 0..6` for every form and writes it to `PROVENANCE.json` as `corpus_stage` (number and its name from `corpus-architecture.md`'s stage table); a missing or out-of-range `--stage` exits 2 with a message. `verify` checks the field's shape; the selftest covers all four forms with a negative control for a missing and for a wrong stage.
- `skills/file-brand/SKILL.md` step 2 passes the stage it assesses as `--stage`, and `skills/brand-corpus/references/stamping.md` says the stamp records it.
- `python3 plugins/brand-design/scripts/brand_stamp.py selftest` (or the changed script's own selftest) exits 0; `python3 scripts/check-packaging.py` exits 0; `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `git diff --check` is clean.
