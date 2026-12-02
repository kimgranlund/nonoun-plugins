---
id: T-0898
title: "Import rsi 0.2.8 from adia-harness as the sixth plugin"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L3             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0897]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0898-t0898
worktree: ../sdlc-lite.worktrees/T-0898-t0898
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
`rsi` 0.2.8 (the Council deliberation framework) ships from this marketplace as its sixth plugin, on Claude Code and Codex, with its content identical to the source at `adiahealth/adia-harness@d837f682`, folder `plugins/rsi`, except for the listed packaging changes.

## Intent
- Do: copy the plugin into `plugins/rsi/`; register it in both catalogs and the packaging check; write its `AGENTS.md` and `CLAUDE.md`; update the docs and the agent definition that list the plugins (five becomes six).
- Non-goals: merging Council with `brand-design`'s `council-rules`; rewriting skills, prompts, scripts or hooks; renaming skills; a release or version bump.
- Done when: every criterion below holds.

## Context
- The user asked on 2026-12-02 to bring the adia `rsi` plugin over, and confirmed they hold the rights to publish it in this public repo ("I own it, import now").
- Runs after `T-0897` (brand-design, the fifth plugin) lands: it touches the same catalogs, `check-packaging.py` and plugin lists. Build on main with `brand-design` present.
- Source (read-only; never write inside it): `/Users/kimgranlund/Projects/adia/adia-harness/plugins/rsi` at `d837f682`. Its folders: `skills/` (6: council-convene, council-frame, council-protocol, council-review, council-solve, stance-catalog), `agents/` (4: framer-deep, framer-fast, researcher-deep, researcher-fast), `prompts/` (3), `scripts/` (with `data/`, `fixtures/`, `schema/`), `hooks/` (4 hook scripts plus `hooks/hooks.json`, every command through `${CLAUDE_PLUGIN_ROOT}`), `docs/`, both host manifests. 12 scripts and hooks have `selftest`.
- Pinned decisions:
  1. Copy `skills/`, `agents/`, `prompts/`, `scripts/`, `hooks/` and `README.md` verbatim.
  2. Keep `docs/` inside the plugin: skills cite `../../docs/rsi-framework.md` and `docs/source/council-requirements.md`. Leave out `docs/council/run-*.md` (a dated run report; `docs/council/` is where a consumer's runs write).
  3. Leave out the other-harness overlays: root `hooks.json` (relative paths, superseded by `hooks/hooks.json`), `plugin.yaml`, `__init__.py`, `package.json`, `HARNESS-NOTES.md`, and `.release-gate-g8-allow.json`. Grep first that nothing in the copied folders reads them.
  4. Manifests: `author` becomes `{"name": "Kim Granlund"}`; drop `license: UNLICENSED` (the four existing plugins carry no license field); drop the `adia` keyword; the `description` drops "Adia's" and stays otherwise as source unless `check-packaging.py` or the claude.ai 1024-character rule rejects it. Keep `version` 0.2.8. Marketplace entries get a short description of 300 characters or fewer.
  5. Leave the remaining `adia` mentions inside copied files as they are (they are provenance and issue numbers), and list the count in the plugin `AGENTS.md`.
- Hooks: `rsi` is the second plugin here with hooks (after `sdlc`). `deny_lateral.py` denies `SendMessage` and `TeamCreate` only for callers it can attribute to a council participant (source ticket `#529` fixed a session-wide deny that blocked the sdlc conductor). `check-packaging.py` has a hook isolation check: extend it to `rsi` so its hooks stay inside its own plugin root.
- Registration points: the ones `T-0897` touched for `brand-design` (both catalogs, `scripts/check-packaging.py`, root `AGENTS.md`, `README.md`, `docs/README.md`, `docs/references/plugin-compatibility.md`, `.claude/agents/nonoun-author.md`). Ownership line for root `AGENTS.md`: **rsi** owns verified multi-agent deliberation for problems with no cheap verifier (Council: blind relay, scripted convergence, Minority Report).
- Plugin guidance pattern: `plugins/brand-design/AGENTS.md` once `T-0897` lands (source and SHA, "differs from source", host scope, checks). `CLAUDE.md` is `@AGENTS.md`.

## Constraints
- No content edits inside `skills/`, `agents/`, `prompts/`, `scripts/`, `hooks/` or `README.md`.
- No CHANGELOG edits, no version bumps, no tag or push.
- Changing `check-packaging.py` is a changed gate: it needs an observed negative control.
- Agent model lines are user decisions; keep them.

## Acceptance criteria
- `diff -r <source>/<dir> plugins/rsi/<dir>` prints nothing for `skills`, `agents`, `prompts`, `scripts` and `hooks`; `diff` of `README.md` prints nothing; `diff -r <source>/docs plugins/rsi/docs` lists only the left-out `docs/council/run-*.md`.
- `plugins/rsi/` holds none of the left-out files in decision 3, and neither manifest says `UNLICENSED`, `adia.ai` or "Adia's".
- `python3 scripts/check-packaging.py` exits 0 with `rsi` in both catalogs; a negative control (drop `rsi` from one catalog) exits 1; the result names both runs.
- Each script and hook with a `selftest` exits 0 from `plugins/rsi` (`python3 -I <file> selftest`).
- A live hook check in a throwaway project with only `rsi` and `sdlc` enabled: the main session's `SendMessage` and an `Agent` spawn are not denied outside a council run (record the session log path), or the result marks it unverified with the reason.
- `python3 plugins/dev-tools/skills/author-cross-harness-plugins/scripts/validate_cross_harness.py plugins/rsi` runs; its findings are listed, and the expected ones are named in the plugin `AGENTS.md`.
- Root `AGENTS.md`, `README.md`, `docs/README.md`, `docs/references/plugin-compatibility.md` and `.claude/agents/nonoun-author.md` say six plugins and include `rsi`; `git diff --check` is clean.
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0 in the lane.

## Outcome

2026-12-02 · lane: solo L3 · verdict: closed by reason (delivered by the solo agent (level L3); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 1c49ec8389d3
- Changed: see commits
- Commits: c263547 T-0898: Import rsi 0.2.8 from adia-harness as the sixth plugin; 9e678f2 T-0898: record lane T-0898-t0898
- Check: 1 Verbatim copy: pass
- Check: 2 Left-out files and manifest strings: pass
- Check: 3 check-packaging with rsi in both catalogs plus negative control: pass
- Check: 4 Selftests: pass
- Check: 5 Live hook check: pass
- Check: 6 Cross-harness validator and named expected findings: pass
- Check: 7 Six-plugin docs and diff check: pass
- Check: 8 check.sh --changed: pass
- Follow-up: note: plugins/rsi/.claude-plugin/plugin.json:3 and... -> notes.md
- Follow-up: decide: the SubagentStop hook plugins/rsi/scripts/validate.py hook blocks... -> notes.md
