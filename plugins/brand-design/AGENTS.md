# Brand-design maintenance

Read [repository guidance](../../AGENTS.md) first. This plugin ships brand strategy, identity and voice skills and the `brand-corpus` MCP for Claude Code and Codex, and eight agents for Claude Code. It has no hooks, no model mapping and no SDLC dependency. Its [README](README.md) is the user guide.

## Source

Imported in T-0897 from `kimgranlund/claude-plugins` at `5f9819b86b4dc77934fd36226025cec2e2a88d81`, folder `brand-design`, version 0.11.9. This repository is canonical for the plugin since 2026-12-02: the upstream copy is frozen at that SHA, no sync runs in either direction, and edits land here only. `skills/`, `agents/`, `scripts/`, `.mcp.json` and `README.md` are identical to that source except as listed below; record every local change in the list below.

Differs from source:

- The generated overlays for other harnesses are left out: `plugin.yaml`, `__init__.py`, `hermes-mcp.yaml`, `package.json` and `HARNESS-NOTES.md`. Their generator (`harness_emit.py`) is not in this repository, they embed the version, and nothing in `skills/`, `agents/` or `scripts/` reads them.
- `.provenance/` (a dated evidence tree) is left out; no skill cites it. This section cites the source SHA instead. The verbatim `README.md` still lists three `.provenance/` entries in its file table and names the overlays in its version history; those files are not shipped here.
- `make-council` (step 9, Run modes, and both checker lines in `references/roster-and-chair-wiring.md`) and `make-critic` (step 7, Run modes), T-0900: when `harness` is not installed, the checker step dispatches an unnamed, fresh-context general sub-agent with a short check brief; self-review stays only for Project single-context mode. The `harness`-installed path is unchanged.
- `.codex-plugin/plugin.json` points `mcpServers` at a repo-only `.codex-mcp.json` instead of the shared `.mcp.json`, T-0903. Codex passes `${CLAUDE_PLUGIN_ROOT}` and `${user_config.corpus_dir}` through literally, so the shared file could not start under Codex. `.codex-mcp.json` runs `python3 scripts/brand_corpus_mcp.py` with `cwd: "."` (Codex resolves it to the installed plugin root) and passes `BRAND_CORPUS_DIR` from the Codex process environment through `env_vars`. Claude Code still reads the unchanged `.mcp.json`.
- `agents/brand-judge.md` frontmatter: `model: fable` and `effort: medium` (source: `sonnet` and `high`), matching the model tier its body already names. User decision, 2026-12-02 (T-0905).
- The 14 critic persona files in `skills/check-brand-council/references/critics/` and `skills/make-critic/references/persona-template.md` have no YAML front matter (source: `name`, `tools`, `description` naming the brand-council orchestrator), T-0909. The files are data inlined into one `brand-judge` dispatch, so that block enforced nothing and named an agent that no longer exists. Bodies are unchanged; `roster_check.py` matches files by name only.
- `check-brand-council` has a one-critic mode, T-0910: a roster handle (`luke-s`) or a persona's display name (`Luke S.`) in the request runs exactly one unnamed `brand-judge` dispatch with that persona inlined and returns its report verbatim, labelled as one critic's read. No vote, no synthesis, no verdict; `--deliberate` is refused for one seat; any `active` handle is legal, `creative` included. `argument-hint`, the description triggers, Run modes and Output name it. Sub-council, group, `creative` and `advisory` tokens behave as before.
- `scripts/brand_stamp.py` writes a provenance record, `PROVENANCE.json`, into every stamped output (all four forms; `project` puts it under `.claude/`), T-0915: `authored_by` (brand-design and its version from `.claude-plugin/plugin.json`), `stamped_with` (`file-brand`, form, flags), `stamped_at` (UTC date) and, T-0934, `corpus_stage` (the required `--stage 0..6` that `file-brand` assessed, with its stage-table name). `verify` fails a missing or malformed record, including a missing or wrong `corpus_stage` (shape only), and the selftest has negative controls for a removed record, a wrong `authored_by.version`, a removed or wrong `corpus_stage` per form, and a missing or out-of-range `--stage` (exit 2). The rest of each output is byte-identical to the source's; `skills/file-brand/SKILL.md` step 4 names the file and fields. T-0935: the stamp never copies a private layer (critic name maps, any `.name-map*` file, and the `client-notes`, `private` and `notes` layers, with or without `NN-`, folder or flat, T-0941); it names each skipped path on stderr, `verify` fails a stamp that holds one (`project`: under `.claude/` only), and the selftest builds its own fixture names, with planted-file negative controls per form; `skills/brand-corpus/references/stamping.md` § Private layers states the rule. T-0939: the rule lives once, as `_is_private` in `scripts/brand_corpus_mcp.py` (the single file that travels into stamps); `brand_stamp.py` imports it, and the server never lists, searches or reads a private path, with a selftest negative control that disables the rule.
- A corpus records its layout and kit version in a `00-meta` manifest (`00-meta/corpus.json`, flat `00-meta--corpus.json`: `layout_version`, `convention`, `kit`, `created`), T-0937. `scripts/brand_lint.py` gains `corpus-init <corpus> --convention {flat|folder}` (writes it, keeps an existing one) and `--corpus <corpus>` (a missing or malformed manifest is a finding, exit 1); its selftest covers present, missing and six malformed cases, with a negative control. `skills/file-brand-corpus/SKILL.md` step 3 runs both; `skills/brand-corpus/references/corpus-architecture.md` documents the manifest and its fields.
- `scripts/corpus_upgrade.py` upgrades a corpus on an older layout to the current one, T-0936. It reads the manifest's `layout_version` (no manifest is layout 0, whose step only writes the manifest), applies the `STEPS` table, and with `--apply` copies, verifies, removes, then writes the manifest last, adding `upgraded`; a failed removal (T-0940) exits 1 naming the path with the manifest still on the old layout, and a rerun resumes, treating a byte-identical existing destination as already copied; the default is a dry run. It imports `LAYOUT_VERSION`, `MANIFEST` and `lint_corpus` from `brand_lint.py`, `_is_private` from `brand_corpus_mcp.py` and `detect` from `corpus_migrate.py`, and never touches a private layer. Its selftest covers layouts 0 and 1 in both conventions, five refusals, and a test-only layout step, with negative controls for a failed verify, a failed removal and the private rule switched off. Raising `LAYOUT_VERSION` needs a step and a selftest case there. `corpus_migrate.py` gains `--help` and a `Job:` line saying it converts the convention only; the README rows for both scripts say which job each does (the source row called `corpus_migrate.py` a legacy-layout migrator).
- Both manifests: `author` is `{"name": "Kim Granlund"}`, as in the other plugins here (the source has a first name and an email). Everything else is as in the source, including the long `description`, which is not shortened: `check-packaging.py` passes, and its 1024-character limit applies to skill descriptions, not to the manifest.

Repo-only files: this `AGENTS.md`, `CLAUDE.md`, `.codex-mcp.json` (above), and `.gitattributes`, which turns off the whitespace check for one verbatim file whose table line ends in a space, so `git diff --check` stays clean without editing it.

## Contents

| Part | What |
|---|---|
| Procedures | `make-brand`, `make-brand-muse`, `make-brand-guidelines`, `make-brand-stack`, `make-critic`, `make-council`, `check-brand-orientation`, `check-brand-rubric`, `check-brand-council`, `file-brand`, `file-brand-corpus` |
| Knowledge skills | `brand-methodology-rules`, `brand-rubrics`, `brand-corpus`, `brand-guidelines`, `council-rules`, `brand-strategy-facts`, `brand-identity-facts`, `brand-voice-facts`, `brand-advertising-facts` |
| Agents (Claude Code only, `brand-design:<name>`) | `brand-writer` (`model: opus`), `brand-judge` (`model: fable`), `council-chair-agent`, `muse-agent`, `strategy-convener`, `design-convener`, `creative-convener`, `voice-convener` (`model: sonnet`) |
| Scripts | 16 standard-library Python scripts in `scripts/`, each with a `selftest`; six more `.py` helpers ship as skill assets (`check-brand-council/assets/calibration/`, `make-brand-guidelines/assets/calibration/`, `file-brand-corpus/assets/corpus-reader/`) |
| MCP | `brand-corpus`. Claude Code reads `.mcp.json`: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/brand_corpus_mcp.py`, with `BRAND_CORPUS_DIR` from the optional `userConfig.corpus_dir`. Codex reads `.codex-mcp.json`: `python3 scripts/brand_corpus_mcp.py` from the plugin root, with `BRAND_CORPUS_DIR` from the environment. Unset, the server still starts without a corpus |

The 20 skills all set `user-invocable: true`. The `model:` lines in the agents are user decisions; keep them.

## Host scope

- Claude Code: skills, agents and the `brand-corpus` MCP.
- Codex: skills through `skills: ./skills/` and the `brand-corpus` MCP through `.codex-mcp.json`. [V] Codex CLI 0.166.0 starts it from the installed plugin and it answers `tools/list` and a tool call (T-0903, evidence in [plugin compatibility](../../docs/references/plugin-compatibility.md)). To give it a corpus, set `BRAND_CORPUS_DIR` in the environment Codex starts from; Codex has no `userConfig` prompt. Codex has no brand-design agents.
- Skill bodies use `${CLAUDE_PLUGIN_ROOT}` for script paths and `$ARGUMENTS` for the invocation text. Both are Claude Code tokens; how Codex resolves them is unverified.

## Known limitation

The source names skills from plugins this marketplace does not ship, and the import keeps those names as they are:

- `make-council` names `harness:skill-checker` and `harness:agent-checker`, and `make-critic` names `harness:wording-checker`, as their first-choice checkers. Without the `harness` plugin both steps fall back to a fresh-context general sub-agent (T-0900), so they complete from this marketplace alone.
- Other `harness:*` names (`agent-writing-rules`, `make-agent`, `skill-checker`, `script-writing-rules`, `check-routing`, `write-handoff`), `teamwork:*` names (`fleet-rules`, `dispatch-ticket`, `fleet-marshal`) and `design-skills:brand-decomposer` are cited as references in skills and agents. The source repository's `#NNN` issue numbers are kept as written.

## Rules

- This repository is canonical and the upstream copy is frozen. Edit `skills/`, `agents/`, `scripts/`, `.mcp.json` or `README.md` here only, and record each change in the "Differs from source" list (a server change in `.mcp.json` needs the same change in `.codex-mcp.json`).
- This plugin is strictly separate from the other council plugin in this marketplace. No shipped file names it, links it, or hands work to it, and its routing descriptions stay unaware of it; the repo-level split lives in [councils](../../docs/references/councils.md).
- A skill in another plugin is named, never linked.
- Dated evidence trees stay out of the plugin; record new evidence in `docs/reports/`.

## Checks

From the repository root: `python3 scripts/check-packaging.py` (catalogs, manifests, skill sizes and descriptions, and the links inside `skills/`). Inside `plugins/brand-design`: `python3 -I scripts/<name>.py selftest` for each of the 16 scripts; `check.sh` runs no job for them.

`python3 plugins/dev-tools/skills/author-cross-harness-plugins/scripts/validate_cross_harness.py plugins/brand-design` exits 1 with 37 expected errors, all Claude-only tokens: 23 `${CLAUDE_PLUGIN_ROOT}` and 14 `$ARGUMENTS` in shared `SKILL.md` files. The Codex manifest reads `.codex-mcp.json`, which has no Claude-only token. A new finding of another kind is a regression.

Run `git diff --check` for doc edits.
