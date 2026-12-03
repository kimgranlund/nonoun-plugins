---
id: T-0936
title: "brand-design: an upgrade command for a corpus on an older layout"
type: feature        # feature | bug | chore | spike | idea
status: claimed     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L3             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0937, T-0935, T-0939]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-03
branch: lane/T-0936-t0936
worktree: ../sdlc-lite.worktrees/T-0936-t0936
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
an upgrade command for a corpus on an older layout.

## Actual
K7.1: only `corpus_migrate.py` (flat to folder convention); no upgrade command for a newer layout.

## Context
- Found by `context:corpus-kit`'s review checklist run over `brand-design` at `v1.0.20` (`.sdlc/runtime/tasks/0916-corpus-kit-skill/retro-v1.0.20.md`, T-0916), rechecked at `497c7316` on 2026-12-03.
- Never open the private name-map files (`.name-map.md`, `.name-map-brand-forge.md.zip`).

## Constraints
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- (Maintainer decision 2026-12-03.) `scripts/corpus_upgrade.py` upgrades a corpus from an older layout to the current one, reading the `00-meta` version manifest from T-0937 (a corpus without one is treated as the oldest known layout). `--dry-run` prints the plan and writes nothing; the real run copies, verifies, then removes, and updates the manifest last; it never touches the private layers from T-0935. A selftest per supported layout version, with a negative control.
- `corpus_migrate.py` and `corpus_upgrade.py` each say in their help which job they do.
- The changed script's own selftest exits 0; `python3 scripts/check-packaging.py` exits 0; `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `git diff --check` is clean.
