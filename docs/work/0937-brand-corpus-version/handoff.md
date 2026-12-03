---
id: T-0937
title: "brand-design: a corpus records its layout and kit version"
type: feature        # feature | bug | chore | spike | idea
status: claimed     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-03
branch: lane/T-0937-t0937
worktree: ../sdlc-lite.worktrees/T-0937-t0937
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
a corpus records its layout and kit version.

## Actual
K7.3: stamps now record the kit version in `PROVENANCE.json` (T-0915), but the corpus itself records no layout or kit version.

## Context
- Found by `context:corpus-kit`'s review checklist run over `brand-design` at `v1.0.20` (`.sdlc/runtime/tasks/0916-corpus-kit-skill/retro-v1.0.20.md`, T-0916), rechecked at `497c7316` on 2026-12-03.
- Never open the private name-map files (`.name-map.md`, `.name-map-brand-forge.md.zip`).

## Constraints
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- (Maintainer decision 2026-12-03.) A corpus records its layout and kit version in one small JSON manifest in its `00-meta` layer, written when a corpus is created (the script or skill step that scaffolds a corpus) and checked by `brand_lint.py`: a corpus without it, or with a malformed one, gets a lint finding; the lint selftest covers present, missing and malformed, with a negative control.
- The corpus layout reference documents the manifest and its fields.
- The changed script's own selftest exits 0; `python3 scripts/check-packaging.py` exits 0; `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `git diff --check` is clean.
