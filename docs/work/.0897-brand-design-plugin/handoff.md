---
id: T-0897
title: "Import brand-design 0.11.9 as the fifth plugin"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L3             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0897-t0897
worktree: ../sdlc-lite.worktrees/T-0897-t0897
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
`brand-design` 0.11.9 ships from this marketplace as its fifth plugin, on Claude Code and Codex, with its content identical to the source at `kimgranlund/claude-plugins@5f9819b86b4dc77934fd36226025cec2e2a88d81`.

## Intent
- Do: copy the plugin into `plugins/brand-design/`; register it in both catalogs and the packaging check; write its `AGENTS.md` and `CLAUDE.md`; update the docs and the agent definition that list the plugins.
- Non-goals: rewriting skills, personas or scripts; renaming skills; a release or version bump; a `check.sh` job for its selftests; the adia `rsi` plugin.
- Done when: every criterion below holds.

## Context
- The user asked on 2026-12-02: "import brand-design 0.11.9 as a fifth plugin".
- Source clone (read-only; never write inside it): `/private/tmp/claude-501/-Users-kimgranlund-Projects-nonoun-sdlc-lite/66c988ad-c130-4e4f-9955-2f1db3b3b83c/scratchpad/bd/src/brand-design` (sparse clone of `kimgranlund/claude-plugins` at `5f9819b8`, folder `brand-design`). Both repos are public.
- The plugin has 20 skills, 8 agents (`agents/*.md`, Claude Code only, keep their `model:` lines), 18 stdlib Python scripts under `scripts/` (15 have `selftest`, all pass from the clone), `.mcp.json` (the `brand-corpus` MCP, `${CLAUDE_PLUGIN_ROOT}` and `${user_config.corpus_dir}`), `userConfig.corpus_dir`, and both host manifests.
- Pinned decisions:
  1. Copy `skills/`, `agents/`, `scripts/`, `.mcp.json` and `README.md` verbatim.
  2. Leave out the generated overlays for other harnesses (`plugin.yaml`, `__init__.py`, `hermes-mcp.yaml`, `package.json`, `HARNESS-NOTES.md`): their generator `harness_emit.py` is not here, they embed the version and go stale on the first bump, and nothing in `skills/`, `agents/` or `scripts/` reads them.
  3. Leave out `.provenance/` (a dated evidence tree, 108 KB); no skill cites it. The plugin `AGENTS.md` cites the source SHA instead.
  4. Manifests: keep the source manifests except `author` becomes `{"name": "Kim Granlund"}` (as in the four existing plugins, no email) and `homepage` points at this repo (`https://github.com/kimgranlund/nonoun-plugins`; it already does, so check). Keep `version` 0.11.9. The marketplace entries get a short description of 300 characters or fewer; the manifest's long `description` stays as source unless `check-packaging.py` or the claude.ai 1024-character rule rejects it, in which case shorten it and list that under "differs from source".
  5. Do not rewrite mentions of skills in plugins this marketplace does not ship (`harness:*`, `teamwork:*`, `design-skills:brand-decomposer`) or the source repo's `#NNN` issue numbers. `make-council` step 98 dispatches `harness:skill-checker` and `harness:agent-checker`, and `make-critic` dispatches `harness:wording-checker`: record these as a known limitation in the plugin `AGENTS.md` (those steps need the `harness` plugin from `kimgranlund/claude-plugins`).
- Registration points found (grep for `dev-tools`; check each, and grep for "four" near plugin lists): `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`, `scripts/check-packaging.py` (lines ~13 `ENTRY_SKILL`, ~34 the catalog set, ~65 the per-plugin link scan), root `AGENTS.md` (opening sentence "four peer plugins", Purpose and ownership, the Read for the task table), `README.md`, `docs/README.md`, `docs/references/plugin-compatibility.md`, `.claude/agents/nonoun-author.md` (description and Read first list). `docs/specs/doc-standards/plugins.md` cites only the dev-tools skill: leave it.
- Plugin guidance pattern: follow `plugins/design/AGENTS.md` (source and SHA, "differs from source" list, checks). The plugin `CLAUDE.md` is one line `@AGENTS.md`, as in `plugins/dev-tools/CLAUDE.md`.
- Host scope: the 8 agents and the `brand-corpus` MCP are Claude Code only. The Codex manifest points at `.mcp.json`; mark Codex MCP behaviour unverified in the plugin `AGENTS.md`.
- Ownership line for root `AGENTS.md`: **brand-design** owns brand strategy, identity and voice work, and its named-critic council (`council-rules`, `check-brand-council`).

## Constraints
- No content edits inside `skills/`, `agents/`, `scripts/`, `.mcp.json` or `README.md`.
- No CHANGELOG edits, no version bumps of any plugin, no tag or push.
- Changing `check-packaging.py` is a changed gate: it needs an observed negative control.
- Model lines in the agents are user decisions; keep them.

## Acceptance criteria
- `diff -r <clone>/skills plugins/brand-design/skills`, and the same for `agents` and `scripts`, print nothing; `diff` of `.mcp.json` and `README.md` prints nothing.
- `plugins/brand-design/` holds none of `plugin.yaml`, `__init__.py`, `hermes-mcp.yaml`, `package.json`, `HARNESS-NOTES.md`, `.provenance`.
- `python3 scripts/check-packaging.py` exits 0 with `brand-design` in both catalogs; a negative control (remove `brand-design` from one catalog in a scratch copy, or in place and restored) exits 1, and the result names both runs.
- Each script with a `selftest` exits 0 from `plugins/brand-design` (`python3 -I scripts/<name>.py selftest`).
- `python3 plugins/dev-tools/skills/author-cross-harness-plugins/scripts/validate_cross_harness.py plugins/brand-design` runs; its findings are listed in the result, and any that are expected (Claude-only tokens) are named in the plugin `AGENTS.md`.
- `plugins/brand-design/AGENTS.md` names the source repo and SHA, the "differs from source" list (overlays, `.provenance`, `author`, any shortened description), the host scope, the known limitation, and its checks; `plugins/brand-design/CLAUDE.md` is `@AGENTS.md`.
- Root `AGENTS.md`, `README.md`, `docs/README.md`, `docs/references/plugin-compatibility.md` and `.claude/agents/nonoun-author.md` say five plugins and include `brand-design`; `git diff --check` is clean.
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0 in the lane.

## Outcome

2026-12-02 · lane: solo L3 · verdict: closed by reason (delivered by the solo agent (level L3); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 48b015a9bcdd
- Changed: see commits
- Commits: 78dbfa8 T-0897: Import brand-design 0.11.9 as the fifth plugin; ec96823 T-0897: record lane T-0897-t0897
- Check: 1 Verbatim copy: pass
- Check: 2 No overlays or provenance: pass
- Check: 3 check-packaging with negative control: pass
- Check: 4 Selftests: pass
- Check: 5 validate_cross_harness: pass
- Check: 6 Plugin AGENTS.md and CLAUDE.md: pass
- Check: 7 Five plugins in docs, diff --check: pass
- Check: 8 check.sh --changed: pass
- Follow-up: decide: plugins/brand-design/.gitattributes:2: note: unlisted repo-only... -> notes.md
- Follow-up: decide: docs/references/plugin-compatibility.md: note: the builder's... -> notes.md
