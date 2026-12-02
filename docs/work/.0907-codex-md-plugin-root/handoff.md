---
id: T-0907
title: "dev-tools: codex.md says Codex cannot expand CLAUDE_PLUGIN_ROOT and discovers only root hooks.json"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L1             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0907-t0907
worktree: ../sdlc-lite.worktrees/T-0907-t0907
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
`author-cross-harness-plugins` states what Codex 0.166.0 actually does with plugin hooks and `${CLAUDE_PLUGIN_ROOT}`.

## Repro
Read `plugins/dev-tools/skills/author-cross-harness-plugins/references/codex.md` lines ~90-96 and the matching rule in `scripts/validate_cross_harness.py`.

## Expected
The reference matches live Codex 0.166.0: it discovers a plugin's `hooks/hooks.json` by convention (not a root `hooks.json`), and it expands `${CLAUDE_PLUGIN_ROOT}` in hook commands; MCP args were not expanded in T-0901's run (`can't open file`), and T-0903 used a plugin-relative command with `cwd`.

## Actual
"Keep Codex hooks at root `hooks.json` ... root hooks are discovered by convention. ... do not use `${CLAUDE_PLUGIN_ROOT}`."

## Context
- Live evidence (main checkout, git-ignored): `.sdlc/runtime/tasks/0904-rsi-hooks-codex/05-appserver-hooks-skills.json`, `06*` (hooks/hooks.json listed), `07*` (root hooks.json not listed), and T-0904's report; `.sdlc/runtime/tasks/0901-codex-live-new-plugins/13-mcp.stderr.log` and `.sdlc/runtime/tasks/0903-brand-corpus-mcp-codex/05-mcp-list.log` for MCP.
- Also `docs/specs/doc-standards/plugins.md` line ~21 names only sdlc's `adapters/claude/hooks.json`; add rsi's.
- State the Codex version the claims were observed on.

## Constraints
- No change to how this repo's plugins are packaged.
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `codex.md` hooks section and `validate_cross_harness.py`'s hook and plugin-root messages match the evidence above, citing Codex 0.166.0; the script's own selftest (if any) exits 0.
- `python3 plugins/dev-tools/skills/author-cross-harness-plugins/scripts/validate_cross_harness.py plugins/rsi` still runs.
- `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L1 · verdict: closed by reason (delivered by the solo agent (level L1); the ticket's own checks and the fanout gates passed; gate: full) · verifier: verifier-L1 (opus) · base: ed88791d650a
- Changed: see commits
- Commits: 28aa903 T-0907: dev-tools: codex.md says Codex cannot expand CLAUDE_PLUGIN_ROOT and discovers only root hooks.json; eb8c1cc T-0907: record lane T-0907-t0907
- Check: 1 codex.md hooks section and validate_cross_harness.py hook and plugin-root messages match the evid...: pass
- Check: 2 validate_cross_harness.py plugins/rsi still runs: pass
- Check: 3 check-packaging.py exits 0; git diff --check clean: pass
- Follow-up: note: --selftest is not accepted only bare selftest; pre-existing usage... -> notes.md
