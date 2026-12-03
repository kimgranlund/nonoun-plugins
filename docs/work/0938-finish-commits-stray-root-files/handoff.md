---
id: T-0938
title: "lanes.py finish: refuse to land files outside the ticket's scope at the repo root"
type: bug             # feature | bug | chore | spike | idea
status: claimed     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-03
claimed_by: nonoun-author 2026-12-03
branch: lane/T-0938-t0938
worktree: ../sdlc-lite.worktrees/T-0938-t0938
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
A lane never lands generated files at the repo root that its ticket did not ask for.

## Repro
On 2026-12-03 a role ran `brand_stamp.py project` inside the T-0934 lane with the default target. `lanes.py finish T-0934-t0934` committed its output into main as part of `a2bd8db3`: `.mcp.json`, `.claude/skills/ask-brand`, `.claude/skills/smoke-facts`, `.claude/agents/brand-liaison.md`, `.claude/scripts/brand-corpus-mcp.py`. The new skill and agent loaded into the live session. The conductor removed them in `556d4194`.

## Expected
`finish` stops before committing when the lane holds new or changed host-loaded files the ticket's scope does not name (`.mcp.json`, `.claude/**`, `.agents/**`, `.codex/**`, root `AGENTS.md`/`CLAUDE.md`), naming each path, unless the handoff lists it.

## Actual
`finish` commits every change in the lane.

## Context
- `plugins/sdlc/scripts/lanes.py` finish's commit step; the handoff's scope lines.

## Constraints
- A ticket that does change those paths (for example `.claude/agents/nonoun-author.md`) still lands when its handoff names them.
- No CHANGELOG edits.

## Acceptance criteria
- A `lanes.py` selftest case: a lane with an unexpected `.mcp.json` stops `finish` with the path named; the same lane whose handoff names the file lands; a negative control shows today's behaviour committing it.
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `git diff --check` is clean.
