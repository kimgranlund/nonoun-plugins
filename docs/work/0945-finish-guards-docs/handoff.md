---
id: T-0945
title: "Document the finish stray-root guards"
type: chore           # feature | bug | chore | spike | idea
status: claimed        # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L1             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-04
claimed_by: nonoun-author 2026-12-04
branch: lane/T-0945-t0945
worktree: ../sdlc-lite.worktrees/T-0945-t0945
router: .sdlc/CONTEXT.md  # how to claim and close this ticket
---

## Goal
The lane docs describe the two `lanes.py finish` guards that stop a land on stray host-loaded root files (T-0938 ticket lanes, T-0942 `--no-ticket` lanes with `--allow-root`).

## Intent
- Do: add one short paragraph to `plugins/sdlc/skills/fanout/references/lane-lifecycle.md` under `## Stops and dirty trees`, and one or two sentences to the `lanes.py` section of `docs/references/sdlc-internals.md` (near line 145, the `finish <lane>` text). Say: what counts as a host-loaded root file (the `HOST_ROOT` pattern in `plugins/sdlc/scripts/lanes.py`: `.mcp.json`, `AGENTS.md`, `CLAUDE.md`, `.claude/**`, `.agents/**`, `.codex/**` at the tree root); that a ticket lane stops unless its handoff names the path; that a `--no-ticket` lane stops on any such new or changed path unless `--allow-root` is passed; that the stop leaves main and the lane branch unmoved.
- Non-goals: no code change, no changelog edit, no other doc.
- Done when: the criteria below pass.

## Context
- Code: `plugins/sdlc/scripts/lanes.py` (`HOST_ROOT`, `named_in`, `stray_root`, the `--allow-root` flag, the usage docstring lines 8 to 16 and around 251). Read the code for exact behavior and the exact stop message; do not guess.
- Why: T-0934 landed a stray brand stamp (`.mcp.json`, `.claude/...`) into main; T-0938 added the guard for ticket lanes, T-0942 extended it to ticketless lanes.

## Acceptance criteria
- `grep -q 'allow-root' plugins/sdlc/skills/fanout/references/lane-lifecycle.md && grep -q 'allow-root' docs/references/sdlc-internals.md`
- `grep -q 'T-0938' plugins/sdlc/skills/fanout/references/lane-lifecycle.md && grep -q 'T-0942' docs/references/sdlc-internals.md`
- `git diff --name-only $SDLC_BASE_SHA` lists only those two docs (plus the ticket's own files under `docs/work/0945-finish-guards-docs/`).
- `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors and `git diff --check` is clean.
- Every claim in the new text matches `lanes.py` (the verifier checks each against the code).

## Constraints
- No em dashes. Keep each addition under 120 words.
