---
id: T-0904
title: "rsi: Codex loads hooks/hooks.json that the docs and check-packaging call Claude-only"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0904-t0904
worktree: ../sdlc-lite.worktrees/T-0904-t0904
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
Under Codex, `rsi`'s hooks either work as intended or are not loaded, and `plugins/rsi/AGENTS.md`, `docs/references/plugin-compatibility.md` and `scripts/check-packaging.py` describe what Codex really does.

## Repro
T-0901 installed `rsi@nonoun` in Codex (`codex-cli` 0.166.0) and read the app-server hook list. Evidence (main checkout, git-ignored): `.sdlc/runtime/tasks/0901-codex-live-new-plugins/14-appserver-hooks-mcp.json`.

## Expected
Docs say the hooks are Claude Code only, so Codex should not load them, or Codex should load hooks whose commands and matchers it can run.

## Actual
Codex discovers `plugins/rsi/hooks/hooks.json` by convention: 5 hooks (`preToolUse` x2 with matchers `SendMessage|TeamCreate` and `WebFetch`, `subagentStart`, `subagentStop`, `preCompact`), all `trustStatus: "untrusted"`. Their commands use `${CLAUDE_PLUGIN_ROOT}`, which Codex does not expand, and the matchers name Claude tools.

## Context
- `plugins/dev-tools/skills/author-cross-harness-plugins/references/codex.md` lines ~90-96: Codex keeps hooks at root `hooks.json`, discovers them by convention, rejects a `hooks` key in the Codex manifest, and cannot resolve `${CLAUDE_PLUGIN_ROOT}`; lines ~148+ require a README statement of agent and hook parity.
- The source plugin (`/Users/kimgranlund/Projects/adia/adia-harness/plugins/rsi`, read-only) had a root `hooks.json` with relative commands (`python3 scripts/validate.py hook` ...) that T-0898 left out as an overlay; it may have been the Codex hook file. Check it and Codex's discovery rules (root `hooks.json` versus `hooks/hooks.json`) live before deciding.
- `rsi`'s hook scripts are attribution-scoped and fail open (T-0899); a Codex event shape may differ from Claude's, so a Codex hook that runs must still fail open.
- `scripts/check-packaging.py` has `check_plugin_hooks` (T-0898) and the hook isolation check; its PASS text says hooks are Claude-scoped.

## Constraints
- Claude Code hook behaviour unchanged.
- Undo any `~/.codex` change after live runs and say what was changed.
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- A live Codex run shows the chosen outcome: no `rsi` hooks listed, or hooks listed whose commands resolve in the installed plugin (log path under `.sdlc/runtime/tasks/0904-rsi-hooks-codex/`).
- If hooks run under Codex: a Codex sub-agent outside a council is not blocked (log).
- All 12 rsi selftests exit 0; `python3 scripts/check-packaging.py` exits 0, and if the check changed, a negative control exits 1.
- `plugins/rsi/AGENTS.md` (including a hook parity statement), `plugins/rsi/README.md` only if parity needs it there (record under differs from source), and `docs/references/plugin-compatibility.md` match the live result; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: e3b0891c170f
- Changed: see commits
- Commits: f495c02 T-0904: rsi: Codex loads hooks/hooks.json that the docs and check-packaging call Claude-only
- Check: 1 Live Codex run shows the chosen outcome (no rsi hooks listed), log under the task dir: pass
- Check: 3 12 rsi selftests exit 0; check-packaging exits 0, with a negative control exit 1 if the check cha...: pass
- Check: 4 `plugins/rsi/AGENTS.md` (with hook parity statement), README only if needed, `docs/references/plu...: pass
- Follow-up: note: plugins/rsi/README.md:121 and plugins/rsi/README.md:157 and the... -> notes.md
- Follow-up: decide: the solo report names two follow-ups, dev-tools references/codex.md... -> notes.md
- Follow-up: note: the Claude hooks firing live was not exercised beyond manifest and... -> notes.md
