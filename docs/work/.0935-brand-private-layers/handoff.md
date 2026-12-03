---
id: T-0935
title: "brand-design: name the layers that never leave the maintainer face"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0934]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-03
branch: lane/T-0935-t0935
worktree: ../sdlc-lite.worktrees/T-0935-t0935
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
- (Maintainer decision 2026-12-03.) Critic name maps (`.name-map*` files) and the client-notes layer never leave the maintainer face: `brand_stamp.py` refuses to copy them into any form, names each skipped path on stderr, and `verify` fails a stamp that contains one. The selftest builds fixture files with those names (never reads real ones) and shows the refusal, with a negative control.
- `skills/brand-corpus/references/stamping.md` (or `corpus-architecture.md`) names the private layers and the rule.
- The changed script's own selftest exits 0; `python3 scripts/check-packaging.py` exits 0; `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `git diff --check` is clean.

## Outcome

2026-12-03 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: d1ac31d0f02b
- Changed: see commits
- Commits: f74fd40 T-0935: brand-design: name the layers that never leave the maintainer face; 636caf3 T-0935: record lane T-0935-t0935
- Check: 1 Private layers never leave the maintainer face (refuse, name on stderr, verify fails, fixture sel...: pass
- Check: 2 `stamping.md` names the private layers and the rule: pass
- Check: 3 Selftest exit 0; `check-packaging.py` exit 0; `check.sh --changed` exit 0; `git diff --check` clean: pass
- Follow-up: note: check.sh --changed selected no jobs, so exit 0 there is vacuous for... -> notes.md
