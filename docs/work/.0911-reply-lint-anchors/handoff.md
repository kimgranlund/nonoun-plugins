---
id: T-0911
title: "sdlc: talk block restores two dropped rules; reply_lint.py reads its anchor set"
type: chore           # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0908]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0911-t0911
worktree: ../sdlc-lite.worktrees/T-0911-t0911
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
`plugins/sdlc/scripts/reply_lint.py` takes its anchor set from the talk block in `plugins/sdlc/output-styles/sdlc-feed.md` (T-0908), so the anchor list has one authority.

## Intent
- Do: replace the hard-coded `ANCHORS` tuple (line ~48) with a parse of the anchor list inside the `<!-- sdlc:talk:start -->` / `<!-- sdlc:talk:end -->` block of `sdlc-feed.md`, resolved relative to the script; fail with a clear error if the block or the list is missing; point the docstring (line ~17) at the shipped block instead of `docs/references/visual-anchors.md`. Keep `WORK_ANCHORS` as the script's own subset, and add a selftest case that every `WORK_ANCHORS` entry is in the parsed set.
- Also do: restore two rules T-0908 dropped (its verifier note, `.sdlc/runtime/tasks/0908-session-talk-format/verifier-L3.md` in the main checkout): extend rule 2 of the `sdlc-feed.md` talk block with "One status line per item." and add a rule "Never narrate what you are about to do, what you wait on beyond one line, or what you are not doing." Copy the changed block byte-identically into `plugins/sdlc/agents/factory.md`, `hybrid.md`, `live.md` and `.claude/agents/nonoun-author.md`, then regenerate the Codex agents (`python3 plugins/sdlc/scripts/codex_roles.py generate`).
- Non-goals: changing the scoring rules or the anchor set itself.
- Done when: every criterion below holds.

## Context
- T-0908 made the `sdlc-feed.md` block the single source of the talk rules and anchor set, copied into the factory, hybrid and live agents and checked by `check.py` (`talk_bad`). `reply_lint.py` still keeps its own 20-anchor tuple, a second authority.
- `check.sh` runs `reply_lint.py selftest` as a fast job (line ~100); `plugins/sdlc/AGENTS.md` line ~63 documents `reply_lint.py score`.

## Constraints
- Stdlib only. No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `grep -n "ANCHORS = ('" plugins/sdlc/scripts/reply_lint.py` prints nothing, and `python3 -I plugins/sdlc/scripts/reply_lint.py selftest` exits 0.
- A negative control: with one anchor removed from the block in a scratch copy of `sdlc-feed.md` (passed through a path override or a temp copy of the plugin), the new selftest case or the parse fails.
- `grep -c 'Never narrate what you are about to do' plugins/sdlc/output-styles/sdlc-feed.md plugins/sdlc/agents/factory.md plugins/sdlc/agents/hybrid.md plugins/sdlc/agents/live.md .claude/agents/nonoun-author.md` reports 1 for each; `python3 plugins/sdlc/scripts/check.py plugins/sdlc` passes (talk block copies identical) and `python3 plugins/sdlc/scripts/codex_roles.py generate --check` passes.
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 7955b7a6416c
- Changed: see commits
- Commits: 0ea71c4 T-0911: sdlc: talk block restores two dropped rules; reply_lint.py reads its anchor set; 1530800 T-0911: record lane T-0911-t0911
- Check: 1 hard-coded ANCHORS removed, selftest green: pass
- Check: 2 negative control: pass
- Check: 3 two rules restored and copies identical: pass
- Check: 4 check.sh --changed and diff hygiene: pass
- Follow-up: note: reply_lint.py exits 2 at import time when the talk block is... -> notes.md
