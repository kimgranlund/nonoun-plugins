---
id: T-0903
title: "brand-design: brand-corpus MCP does not start under Codex"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0903-t0903
worktree: ../sdlc-lite.worktrees/T-0903-t0903
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
The `brand-corpus` MCP in `plugins/brand-design/.mcp.json` starts under Codex as it does under Claude Code, or the plugin states plainly that it is Claude Code only and Codex does not try to start it.

## Repro
T-0901 installed `brand-design@nonoun` in Codex (`codex-cli` 0.166.0) and listed MCP servers. Evidence (main checkout, git-ignored): `.sdlc/runtime/tasks/0901-codex-live-new-plugins/13-mcp.stderr.log` and `14-appserver-hooks-mcp.json`.

## Expected
Codex launches `scripts/brand_corpus_mcp.py` from the installed plugin and the server answers `tools/list`.

## Actual
`MCP server stderr (python3): .../python3: can't open file '.../${CLAUDE_PLUGIN_ROOT}/scripts/brand_corpus_mcp.py'` (13-mcp.stderr.log): Codex passes `${CLAUDE_PLUGIN_ROOT}` through literally. The `${user_config.corpus_dir}` env value is Claude-only as well.

## Context
- `plugins/dev-tools/skills/author-cross-harness-plugins/references/codex.md` (lines ~13 and ~90-96): Codex manifests point at `./.mcp.json`; use commands Codex can resolve in the installed plugin, never `${CLAUDE_PLUGIN_ROOT}`. Read it for how Codex resolves plugin-relative paths and the working directory of a plugin MCP server, and check current Codex behaviour live before choosing.
- Options to weigh: a Codex-only MCP file referenced from `.codex-plugin/plugin.json` with a path Codex resolves; a small launcher that finds its own directory; or dropping `mcpServers` from the Codex manifest and documenting Claude-only. Prefer one `.mcp.json` for both hosts if Codex resolves a relative path; keep Claude Code behaviour unchanged.
- `BRAND_CORPUS_DIR` unset must still start the server (the script handles a missing corpus).
- Record the change under "differs from source" in `plugins/brand-design/AGENTS.md` and update its host-scope line and the T-0901 lines in `docs/references/plugin-compatibility.md`.

## Constraints
- Claude Code launch of `brand-corpus` unchanged (still `${CLAUDE_PLUGIN_ROOT}` and `${user_config.corpus_dir}` there).
- Undo any `~/.codex` change after live runs and say what was changed.
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- A live Codex run lists `brand-corpus` and its server answers (log path under `.sdlc/runtime/tasks/0903-brand-corpus-mcp-codex/`), or, if Claude-only is chosen, Codex no longer tries to start it (log) and the docs say so.
- `cd plugins/brand-design && python3 -I scripts/brand_corpus_mcp.py selftest` exits 0.
- `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.
- `plugins/brand-design/AGENTS.md` and `docs/references/plugin-compatibility.md` describe the result with [V] evidence.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: cf3afb2e256b
- Changed: see commits
- Commits: 099662b T-0903: brand-design: brand-corpus MCP does not start under Codex; c5d3290 T-0903: record lane T-0903-t0903
- Check: 1 Live Codex run lists `brand-corpus` and its server answers (log under the task dir): pass
- Check: 2 `cd plugins/brand-design && python3 -I scripts/brand_corpus_mcp.py selftest` exits 0: pass
- Check: 3 `python3 scripts/check-packaging.py` exits 0 and `git diff --check` is clean: pass
- Check: 4 `plugins/brand-design/AGENTS.md` and `docs/references/plugin-compatibility.md` describe the resul...: pass
- Follow-up: fix-now: T-0903-t0903:README.md:11 still says "the brand-corpus MCP Claude... -> notes.md
- Follow-up: note: T-0903-t0903:CHANGELOG.md:17 says the MCP is Claude Code only -> notes.md
- Follow-up: note: Whether Claude Code still launches the MCP is U, unchanged by... -> notes.md
- Follow-up: note: I read the live Codex logs but did not rerun Codex, to avoid... -> notes.md
