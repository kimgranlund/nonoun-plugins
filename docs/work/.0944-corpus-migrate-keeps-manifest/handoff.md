---
id: T-0944
title: "brand-design: corpus_migrate.py carries the 00-meta manifest across conventions"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L1             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-04
claimed_by: nonoun-author 2026-12-04
branch: lane/T-0944-t0944
worktree: ../sdlc-lite.worktrees/T-0944-t0944
router: .sdlc/CONTEXT.md  # how to claim and close this ticket
---

## Goal
`plugins/brand-design/scripts/corpus_migrate.py` moves the corpus version manifest when it converts a corpus between the flat and folder conventions (`00-meta--corpus.json` and `00-meta/corpus.json`), updating its `convention` field, instead of leaving it behind (T-0937 solo note; today its help says to re-create it).

## Constraints
- Never open the real name-map files; fixtures only; run no live migration in the lane tree. No CHANGELOG edits.

## Acceptance criteria
- A `corpus_migrate.py` selftest case per direction: after migration the manifest sits at the new convention's path with `convention` updated and `brand_lint.py --corpus` reports no manifest finding; a negative control without the move shows the missing-manifest finding.
- The help text no longer tells the user to re-create the manifest.
- `python3 plugins/brand-design/scripts/corpus_migrate.py selftest` exits 0; `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.

## Outcome

2026-12-04 · lane: solo L1 · verdict: closed by reason (delivered by the solo agent (level L1); the ticket's own checks and the fanout gates passed; gate: full) · verifier: verifier-L1 (opus) · base: 1f6cbbe571d3
- Changed: see commits
- Commits: d9d41cb T-0944: brand-design: corpus_migrate.py carries the 00-meta manifest across conventions; 3484843 T-0944: record lane T-0944-t0944
- Check: 1 selftest case per direction (manifest at new path, convention updated, lint clean; negative contr...: pass
- Check: 2 help text no longer says to re-create the manifest: pass
- Check: 3 selftest exits 0, check-packaging exits 0, git diff --check clean: pass
