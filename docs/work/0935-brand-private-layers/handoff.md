---
id: T-0935
title: "brand-design: name the layers that never leave the maintainer face"
type: feature        # feature | bug | chore | spike | idea
status: proposed     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
name the layers that never leave the maintainer face.

## Actual
K1.2: no statement of which corpus layers stay private; `file-brand` stamps on request but private material is not named.

## Context
- Found by `context:corpus-kit`'s review checklist run over `brand-design` at `v1.0.20` (`.sdlc/runtime/tasks/0916-corpus-kit-skill/retro-v1.0.20.md`, T-0916), rechecked at `497c7316` on 2026-12-03.
- Never open the private name-map files (`.name-map.md`, `.name-map-brand-forge.md.zip`).

## Constraints
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- Set once the maintainer decides the open choice below.

## Deferred
Parked 2026-12-03 by the conductor: needs a product choice from the maintainer. Open choice: Which layers are private (for example critic name maps, client notes), and whether a stamp refuses or strips them.
