---
id: T-0901
title: "Codex live check of brand-design and rsi"
type: chore           # feature | bug | chore | spike | idea
status: claimed     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0901-t0901
worktree: ../sdlc-lite.worktrees/T-0901-t0901
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
Live evidence of how Codex loads `brand-design` and `rsi` from this marketplace, recorded in `docs/references/plugin-compatibility.md`, with any defect filed as a follow-up rather than fixed here.

## Intent
- Do: in a throwaway project outside this repo, point Codex (`codex` 0.166.0 at `/Users/kimgranlund/.local/bin/codex`) at this checkout's marketplace (`.agents/plugins/marketplace.json`), enable `brand-design` and `rsi`, and run `codex exec` prompts that list available skills and invoke one model-invoked skill from each plugin (for example `brand-methodology-rules` and `council-protocol`). Check whether `rsi`'s `hooks/hooks.json` loads under Codex and whether the `brand-corpus` MCP from `.mcp.json` starts.
- Non-goals: changing either plugin; fixing a defect found here.
- Done when: every criterion below holds.

## Context
- `docs/references/plugin-compatibility.md` holds two `[U]` lines from T-0897 and T-0898: Codex discovery and MCP for `brand-design`, Codex discovery and hooks for `rsi`.
- `docs/references/codex-role-execution.md` and `plugins/dev-tools/skills/author-cross-harness-plugins/references/codex.md` describe how Codex discovers plugins and skills; read the parts you need.
- Codex runs need the network and a logged-in `codex`; if either is missing, stop and report it as `blocked` with the error text.
- Never write to `~/.codex` beyond what enabling a plugin for the throwaway run needs; record what you changed and undo it at the end.

## Constraints
- No edits under `plugins/`.
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `docs/references/plugin-compatibility.md` gains a "Validation evidence (<date>, Codex live, T-0901)" section with [V] or [U] lines for: `brand-design` skill discovery, one `brand-design` skill invoked, the `brand-corpus` MCP, `rsi` skill discovery, one `rsi` skill invoked, `rsi` hooks under Codex; each [V] line names the command and the log or output path under `.sdlc/runtime/tasks/0901-codex-live-new-plugins/`.
- The two `[U]` lines from T-0897 and T-0898 are updated to point at the new evidence.
- The result lists each defect found as a one-line follow-up with its evidence path.
- Any change to `~/.codex` is undone, and the result says what was changed and undone.
- `git diff --check` is clean.
