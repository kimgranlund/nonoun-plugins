---
id: T-0941
title: "brand-design: private and notes layers stay private; calibration corpus has a manifest; --stage in examples"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L1             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0935, T-0937, T-0934, T-0939]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-03
claimed_by: nonoun-author 2026-12-03
branch: lane/T-0941-t0941
worktree: ../sdlc-lite.worktrees/T-0941-t0941
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
Finish three gaps found reviewing the landed brand-design tickets on 2026-12-03.

## Actual
1. The maintainer's choice for private layers was "Critic name maps and anything under a private/ or notes layer". `brand_corpus_mcp.py` `PRIVATE_LAYER` matches only `client-notes` (with or without `NN-`): `_is_private('private')`, `('04-private')`, `('notes')` and `('04-notes')` return False (conductor probe).
2. `brand_lint.py --corpus plugins/brand-design/skills/file-brand/assets/calibration/corpus` reports `CORPUS-MANIFEST-MISSING`: the kit ships a corpus that fails its own lint (T-0937).
3. `skills/brand-corpus/references/stamping.md:75` shows `brand_stamp.py plugin … --version 0.2.0` without the now-required `--stage` (T-0934).

## Context
- Never open the real name-map files; fixtures only. Run no live stamp in the lane tree.
- `corpus-architecture.md` defines no layer slug `private` or `notes`, so the rule widens without clashing with a documented layer.

## Constraints
- No CHANGELOG edits.

## Acceptance criteria
- `PRIVATE_LAYER` also matches `private` and `notes` (with or without `NN-`), the stamping reference names them, and the `brand_corpus_mcp.py` and `brand_stamp.py` selftests each gain fixture cases for them with a negative control.
- The calibration corpus holds the manifest (written by `brand_lint.py corpus-init` with its real convention), and `brand_lint.py --corpus` on it reports no manifest finding.
- Every `brand_stamp.py plugin|skill|mcp|project` invocation in `plugins/brand-design` docs passes `--stage`: `grep -rnE 'brand_stamp.py"? +(plugin|skill|mcp|project)' plugins/brand-design --include='*.md' | grep -v -- --stage` prints nothing.
- The three scripts' selftests exit 0; `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.

## Outcome

2026-12-03 · lane: solo L1 · verdict: closed by reason (delivered by the solo agent (level L1); the ticket's own checks and the fanout gates passed; gate: full) · verifier: verifier-L1 (opus) · base: b7c794515fe6
- Changed: see commits
- Commits: 09b6979 T-0941: brand-design: private and notes layers stay private; calibration corpus has a manifest; --stage in examples; 94ba0f9 T-0941: record lane T-0941-t0941
- Check: 1 PRIVATE_LAYER matches private and notes; stamping reference names them; both selftests gain fixtu...: pass
- Check: 2 Calibration corpus holds the manifest and --corpus reports no manifest finding: pass
- Check: 3 Every brand_stamp invocation in docs passes --stage: pass
- Check: 4 Selftests, packaging, diff --check: pass
