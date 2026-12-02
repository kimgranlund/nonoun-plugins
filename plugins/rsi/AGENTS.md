# RSI maintenance

Read [repository guidance](../../AGENTS.md) first. This plugin ships Council, the first member of the RSI framework: verified multi-agent deliberation for problems with no cheap formal verifier (blind relay among stance-diverse agents, a non-participating conductor, convergence computed by script, dissent kept as a Minority Report). Skills run on Claude Code and Codex; the four agents and the hooks are Claude Code only. It has no model mapping and no SDLC dependency. Its [README](README.md) is the user guide; [docs/rsi-framework.md](docs/rsi-framework.md) is the framework the skills cite.

## Source

Imported in T-0898 from `adiahealth/adia-harness` at `d837f682`, folder `plugins/rsi`, version 0.2.8. This repository is canonical for the plugin since 2026-12-02: the upstream copy is frozen at that SHA, no sync runs in either direction, and edits land here only. `skills/`, `agents/`, `prompts/`, the four `hooks/*.py` scripts and `README.md` are identical to that source; `scripts/` and `docs/` are identical except for the items below. Record every local change in the list below.

Differs from source:

- `docs/council/run-20260904043805-00e8d1.md` (a dated run report) is left out. `docs/council/` is where a consumer's council runs write their Reports.
- `hooks/hooks.json` is moved, unchanged, to `adapters/claude/hooks.json`, and the Claude manifest's `hooks` names the new path (T-0904). Codex discovers a plugin's `hooks/hooks.json` by convention and would list the Claude hooks there. On the next sync, copy the source `hooks/hooks.json` to `adapters/claude/hooks.json`. The verbatim `README.md`, `council-protocol`, the hook script docstrings and `docs/` still name `hooks/hooks.json`; read it as `adapters/claude/hooks.json`.
- The overlays for other harnesses are left out: the root `hooks.json` (relative paths, superseded by `hooks/hooks.json`), `plugin.yaml`, `__init__.py`, `package.json` and `HARNESS-NOTES.md`, and the source repository's `.release-gate-g8-allow.json`. Nothing in the copied folders reads them. The verbatim `README.md` and `council-frame` (skill and prompt) still cite a `HARNESS-NOTES.md`; this file's "Host scope" section carries what it said.
- Both manifests: `author` is `{"name": "Kim Granlund"}`, `license: UNLICENSED` and the `adia` keyword are dropped, and the `description` (and the Codex `interface.shortDescription`) no longer starts with "Adia's". The `displayName` is `RSI` and the Claude manifest's `repository` is `https://github.com/kimgranlund/nonoun-plugins` (T-0899).
- `scripts/validate.py` (T-0899): the `SubagentStop` hook validates only a council participant's return. It attributes the caller with `hooks/deny_lateral.py`'s `determine_caller_kind` (source `#529`'s signals) and allows any return it cannot attribute, so plain sub-agents and sdlc roles stop normally. The selftest gains four `hook-scope` cases.

25 `adia` mentions remain inside the copied files and are kept as provenance: 4 in `README.md` (its install lines name the source marketplace, `rsi@adia`; install from this repository as the root [README](../../README.md) says), 14 in `docs/` (source repository and sibling plugin names), and 7 `$id` values (`adia-rsi`) in `scripts/schema/*.json`. The source repository's `#NNN` issue numbers are kept as written.

Repo-only files: this `AGENTS.md` and `CLAUDE.md`.

## Contents

| Part | What |
|---|---|
| Commands (user-invoked only, `disable-model-invocation: true`) | `council-convene`, `council-frame`, `council-solve`; `prompts/` holds the same three bodies as prompt templates |
| Other skills | `council-review` (user-invocable), `council-protocol` and `stance-catalog` (model-only, `user-invocable: false`) |
| Agents (Claude Code only, `rsi:<name>`) | `framer-deep` and `researcher-deep` (`model: opus`), `framer-fast` and `researcher-fast` (`model: sonnet`) |
| Scripts | `conductor.py`, `relay.py`, `converge.py`, `stances.py`, `ledger.py`, `validate.py`, `run_dir.py`, `acc2_live_probe_scoring.py`, with `data/`, `fixtures/` and `schema/` |
| Hooks (Claude Code only) | `adapters/claude/hooks.json` (scripts in `hooks/`): `SubagentStop` runs `scripts/validate.py hook`; `PreToolUse` runs `deny_lateral.py` on `SendMessage|TeamCreate` and `deny_framer_fetch.py` on `WebFetch`; `PreCompact` runs `checkpoint.py`; `SubagentStart` runs `spawn_log.py`. Every command goes through `${CLAUDE_PLUGIN_ROOT}`. |

The `model:` lines in the agents are user decisions; keep them. Run state lives under `${CLAUDE_PLUGIN_DATA}/runs/<run-id>/`.

## Host scope

- Claude Code: skills, agents and hooks. The Claude manifest names `adapters/claude/hooks.json`.
- Codex: skills through `skills: ./skills/`. Codex has no rsi agents and no hooks; the Codex manifest names none. The three commands are plain skills there, kept off implicit routing by each skill's `agents/openai.yaml` (`allow_implicit_invocation: false`). `council-protocol` and `stance-catalog` are model-only on Claude Code and have no exact Codex equivalent. Codex 0.166.0 loads no rsi hooks: its app-server `hooks/list` is empty with the hooks file at `adapters/claude/hooks.json`, and lists all five as untrusted when a `hooks/hooks.json` is present (T-0904, [plugin compatibility](../../docs/references/plugin-compatibility.md)). Codex does expand `${CLAUDE_PLUGIN_ROOT}` in those commands, but the hooks are left out because the `PreToolUse` matchers name Claude tools and the sub-agent hooks scope to the Claude-only rsi agents.

Hook parity on Codex, one manual step per Claude hook:

| Claude hook | On Codex |
|---|---|
| `SubagentStop` `validate.py hook` | The conductor saves each participant's return and runs `python3 scripts/validate.py position <file>`; a return with findings goes back to that participant before the relay. |
| `PreToolUse` `deny_lateral.py` (`SendMessage|TeamCreate`) | Participants never message each other or create teams; every exchange goes through the conductor's relay. |
| `PreToolUse` `deny_framer_fetch.py` (`WebFetch`) | A framer opens only the URLs the Problem names; the conductor drops any other fetched source from the framer's Position. |
| `PreCompact` `checkpoint.py` | None needed: the run's `run.json` is the state a resume reads; the conductor finishes or records the round before a long pause. |
| `SubagentStart` `spawn_log.py` | The conductor appends each spawn (phase, round, participant) to the run's `spawns.log` by hand. |

## Rules

- This repository is canonical and the upstream copy is frozen. Edit `skills/`, `agents/`, `prompts/`, `scripts/`, `hooks/`, `docs/` or `README.md` here only, and record each change in the "Differs from source" list.
- This plugin is strictly separate from the other council plugin in this marketplace. No shipped file names it, links it, or hands work to it, and its routing descriptions stay unaware of it; the repo-level split lives in [councils](../../docs/references/councils.md).
- Hook commands stay inside this plugin through `${CLAUDE_PLUGIN_ROOT}`, the Codex manifest names no hooks, and the plugin has no `hooks/hooks.json` or root `hooks.json`; `check-packaging.py` enforces all three.
- Dated run reports stay out of the plugin; record new evidence in `docs/reports/`.

## Checks

From the repository root: `python3 scripts/check-packaging.py` (catalogs, manifests, skill sizes and descriptions, the links inside `skills/`, and the hook isolation above). Inside `plugins/rsi`: `python3 -I <file> selftest` for each of the 12 files with a selftest (`scripts/` `acc2_live_probe_scoring.py`, `conductor.py`, `converge.py`, `ledger.py`, `relay.py`, `run_dir.py`, `stances.py`, `validate.py`; `hooks/` `checkpoint.py`, `deny_framer_fetch.py`, `deny_lateral.py`, `spawn_log.py`); `check.sh` runs no job for them.

`python3 plugins/dev-tools/skills/author-cross-harness-plugins/scripts/validate_cross_harness.py plugins/rsi` exits 1 with one expected error, `hooks are configured for Claude but not both harnesses`, and two expected warnings, model-only visibility for `council-protocol` and `stance-catalog`. A new finding of another kind is a regression.

Run `git diff --check` for doc edits.
