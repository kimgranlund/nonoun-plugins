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
- Every stamp form's `PROVENANCE.json` carries the stage as `corpus-architecture.md` defines it, and `brand_stamp.py` verify checks it; the selftest covers all four forms, with a negative control where a missing or wrong stage is rejected. If the stage cannot be derived from the corpus deterministically, stop as `blocked` and name the choice.
- `python3 plugins/brand-design/scripts/brand_stamp.py selftest` (or the script's own test entry) exits 0; `python3 scripts/check-packaging.py` exits 0; `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `git diff --check` is clean.

## Deferred
Parked 2026-12-03: the solo (`.sdlc/runtime/tasks/0934-brand-stamp-stage/0934-solo-L2.md`) found no deterministic stage rule; every row of `corpus-architecture.md:105-115` is a judgment. Open choice for the maintainer: (A) a required `--stage 0..6` that `file-brand` step 2 passes from its existing assessment (verify checks the shape), (B) a structural lower bound from which layers exist, which can overstate a corpus over an undecided `01` (the cardinal anti-pattern at `corpus-architecture.md:117`), or (C) A with B as a sanity floor.
