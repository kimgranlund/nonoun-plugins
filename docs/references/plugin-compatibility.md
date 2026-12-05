# Plugin compatibility and validation

Updated: 2026-12-02. Marketplace `nonoun` ships six plugins: `sdlc`, `context`, `design`, `dev-tools`, `brand-design`, and `rsi`; each plugin's manifest holds its version. The standard these follow is [the plugin card](../specs/doc-standards/plugins.md).

## Shipped scope

- `sdlc` executes roles natively through Codex or Claude. Codex uses generated agent configurations in `plugins/sdlc/adapters/codex/agents/`, the model and effort table in `adapters/codex/models.json`, and `codex exec`; no Claude installation is needed on that path. Claude agents are generated from `adapters/claude/levels.json`. See [native execution](codex-role-execution.md).
- `context` (formerly Progressive Context) is a skill set for intent, context navigation, routing, evidence, and qualified reuse.
- `design` holds UI construction, geometry, palette, inspector, wireframe, and critique skills.
- `dev-tools` holds machine, repo, and harness care skills, including `author-cross-harness-plugins`.
- `brand-design` holds brand strategy, identity and voice skills and a named-critic council; its eight agents are Claude Code only; its `brand-corpus` MCP runs under both hosts, from `.mcp.json` in Claude Code and from `.codex-mcp.json` in Codex (T-0903). See [its guidance](../../plugins/brand-design/AGENTS.md).
- `rsi` holds Council, verified multi-agent deliberation; its four agents and its hooks are Claude Code only. See [its guidance](../../plugins/rsi/AGENTS.md).

Both catalogs point to the same six roots under `./plugins/`. Every plugin has two manifests with the same identity, and each Codex manifest reads `./skills/`. Every SDLC skill routes Codex through the adapter before Claude-specific tool syntax. SDLC's Claude hooks are selected from `plugins/sdlc/adapters/claude/hooks.json`, outside Codex's hook discovery location. `rsi`'s Claude hooks are likewise at `plugins/rsi/adapters/claude/hooks.json`, named by its Claude manifest; Codex 0.166.0 lists no rsi hooks (T-0904). Codex discovers a plugin's `hooks/hooks.json` by convention, so no plugin keeps Claude hooks there. Host-only gaps are in `plugins/sdlc/HARNESS-NOTES.md` and `plugins/context/HARNESS-NOTES.md`, and for `brand-design` and `rsi` in their `AGENTS.md`.

## Validation evidence (2026-12-02, Codex live, rsi hooks, T-0904)

Codex CLI 0.166.0 and Claude Code 2.1.334, in a throwaway git project outside this repo. Codex setup: `codex plugin marketplace add <lane checkout>`, `codex plugin add rsi@nonoun-work`, both undone afterwards with `config.toml` byte-identical to its pre-run copy (`90-undo.log`). Logs are under `.sdlc/runtime/tasks/0904-rsi-hooks-codex/`.

Decision: Codex does not load rsi's hooks. They guard the Claude-only rsi agents, and the `PreToolUse` matchers name Claude tools (`SendMessage|TeamCreate`, `WebFetch`). The hooks file moved, unchanged, from `hooks/hooks.json` to `adapters/claude/hooks.json`, the SDLC layout; [rsi guidance](../../plugins/rsi/AGENTS.md) gives the manual Codex step for each hook.

- [V] The installed plugin holds `adapters/claude/hooks.json` and no `hooks/hooks.json` (`04-cache-layout.log`). App-server `hooks/list` for the project returns no hooks and no errors, and `skills/list` returns all six `rsi:*` skills (`05-appserver-hooks-skills.json`).
- [V] Control: with the same file copied back to `hooks/hooks.json` in the installed plugin, `hooks/list` returns the five rsi hooks, untrusted, with `${CLAUDE_PLUGIN_ROOT}` expanded to the cache path (`06-control-hooks-restored-in-cache.json`). Copied to the plugin root as `hooks.json` instead, it returns none (`07-control-root-hooks-json-in-cache.json`): Codex 0.166.0 does not discover a plugin's root `hooks.json`. Both copies were removed.
- [V] Claude Code is unchanged: `git` records the move as a 100% rename, `claude plugin validate plugins/rsi` passes (`08-claude-plugin-validate.log`), and a `claude -p --plugin-dir plugins/rsi` debug log shows `Read manifest hooks for plugin rsi (enabled=true): ./adapters/claude/hooks.json` and `Loading hooks from plugin: rsi` (`09-claude-live-hooks.log`).
- [V] `python3 scripts/check-packaging.py`: exit 0. It now also fails a plugin with `hooks/hooks.json` or a root `hooks.json`; negative controls on copied trees with either file restored exit 1 (`10-check-packaging-negative.log`).
- [V] The 12 rsi `selftest` runs: exit 0. `validate_cross_harness.py plugins/rsi`: unchanged, exit 1 with the same error and two warnings.
- [U] The rsi hooks firing under Codex was not run, by design: Codex no longer loads them.

## Validation evidence (2026-12-02, Codex live, brand-corpus MCP, T-0903)

Codex CLI 0.166.0 in a throwaway git project outside this repo, with `brand-design@nonoun-work` installed from the lane checkout (`01-marketplace-add.log`, `02-plugin-add.log`, config diff in `03-config-diff.log`). Logs are under `.sdlc/runtime/tasks/0903-brand-corpus-mcp-codex/`. The Codex manifest now names `./.codex-mcp.json`: `python3 scripts/brand_corpus_mcp.py`, `cwd: "."`, `env_vars: ["BRAND_CORPUS_DIR"]`.

- [V] Registration: `codex mcp list` shows `brand-corpus` with args `scripts/brand_corpus_mcp.py` and cwd resolved to the installed plugin root `~/.codex/plugins/cache/<marketplace>/brand-design/0.11.9/.` (the marketplace was named `nonoun` then) (`05-mcp-list.log`).
- [V] Startup with `BRAND_CORPUS_DIR` unset: app-server `mcpServerStatus/list` reports `serverInfo` `brand-corpus` 0.1.0, no `toolsError`, and the five tools `fetch_brand_section`, `get_brand_tokens`, `list_brand_documents`, `outline_brand_document`, `search_brand` (`06-appserver-mcp-status.json`).
- [V] Tool call with `BRAND_CORPUS_DIR` set in the environment: `codex exec` called `list_brand_documents` and got `strategy.md` from a one-file scratch corpus, with no shell command (`08-mcp-call-approved.last.txt`, `08-mcp-call-approved.jsonl`). Under `-s read-only` with approval `never` the same call was refused for approval (`07-mcp-call.last.txt`), which is Codex policy, not a startup failure.
- [V] Undo: plugin and marketplace removed, `config.toml` restored byte-identical to the pre-run copy (the bypass run had added a trusted-project entry for the throwaway project), empty `~/.codex/plugins/cache/nonoun` removed (`90-undo.log`).
- [U] Claude Code: `.mcp.json` and the Claude manifest are unchanged, so Claude Code launch is unchanged by construction; a fresh Claude session was not run.

## Validation evidence (2026-12-02, Codex live, T-0901)

Codex CLI 0.166.0, logged in, in a throwaway git project outside this repo. Setup: `codex plugin marketplace add <lane checkout>`, `codex plugin add brand-design@nonoun-work`, `codex plugin add rsi@nonoun-work` (`.sdlc/runtime/tasks/0901-codex-live-new-plugins/02-plugin-add.log`, config diff in `03-config-diff.log`); all three were undone afterwards (`90-undo.log`). Logs are under `.sdlc/runtime/tasks/0901-codex-live-new-plugins/`.

- [V] `brand-design` skill discovery: `codex exec --json -s read-only` asked to list brand-design and rsi skills; all 20 `brand-design:*` skills listed (`10-list-skills.last.txt`, `10-list-skills.jsonl`).
- [V] One `brand-design` skill invoked: `codex exec` with a brand-methodology prompt chose `brand-design:brand-methodology-rules`, ran `cat` on its `SKILL.md` in the Codex plugin cache, and quoted its heading `# Brand Methodology` (`11-brand-skill.last.txt`, `11-brand-skill.jsonl`).
- [V] `brand-corpus` MCP: registered under Codex (`codex mcp list`, `05-mcp-list.log`) but fails to start. `codex exec` with `RUST_LOG` debug logging shows `python3` launched with the literal path `${CLAUDE_PLUGIN_ROOT}/scripts/brand_corpus_mcp.py` (`13-mcp.stderr.log`); app-server `mcpServerStatus/list` reports `MCP startup failed: handshaking with MCP server failed` (`14-appserver-hooks-mcp.json`), and the model found no brand-corpus tool (`13-mcp.last.txt`). Fixed in T-0903, below.
- [V] `rsi` skill discovery: the same listing run showed `rsi:council-protocol`, `rsi:council-review`, and `rsi:stance-catalog` (`10-list-skills.last.txt`). The other three (`council-convene`, `council-frame`, `council-solve`) set `allow_implicit_invocation: false` in `agents/openai.yaml`, so they are absent from implicit discovery by design; explicit `$` invocation was not run.
- [V] One `rsi` skill invoked: `codex exec` with a participant-gates prompt chose `rsi:council-protocol`, ran `cat` on its `SKILL.md`, quoted `# council-protocol`, and returned the three hard gates (`12-rsi-skill.last.txt`, `12-rsi-skill.jsonl`).
- [V] `rsi` hooks under Codex: app-server `hooks/list` for the throwaway project (driver `appserver_probe.py`, output `14-appserver-hooks-mcp.json`) returns all five `hooks/hooks.json` hooks with `source: plugin`, `pluginId: rsi@nonoun-work`, `${CLAUDE_PLUGIN_ROOT}` expanded to the cache path, `enabled: true`, and `trustStatus: untrusted`. Codex loads the file by convention even though the Codex manifest names no hooks. Fixed in T-0904, below.
- [U] Whether the `rsi` hooks fire under Codex once trusted was not run: trusting them would write further user config, and the `PreToolUse` matchers name Claude tools (`SendMessage|TeamCreate`, `WebFetch`).

## Validation evidence (2026-12-02, rsi import, T-0898)

- [V] `python3 scripts/check-packaging.py`: exit 0 with `rsi` in both catalogs, in the link scan (no rsi skill has a relative link today; a broken link added to `council-review` gave exit 1) and in the hook isolation check. Negative controls on a copied tree (`--root`): exit 1 with `rsi` removed from the Codex catalog, exit 1 with one hook command pointed outside the plugin root, exit 1 with `hooks` added to the Codex manifest.
- [V] The 12 `selftest` runs in `plugins/rsi` (8 scripts, 4 hooks): exit 0.
- [V] `validate_cross_harness.py plugins/rsi`: exit 1, one error (hooks configured for Claude only) and two warnings (model-only `council-protocol` and `stance-catalog`).
- [V] Live hook check, Claude Code `claude -p` in a throwaway project with only `rsi` and `sdlc` loaded: `SendMessage` and an `Agent` spawn from the main session were allowed (`deny_lateral.py` fails open outside a council run), and `spawn_log.py` fired on `SubagentStart`. The same run showed the `SubagentStop` hook blocking a non-council sub-agent's return 21 times (12 on the spawn, 9 after a `SendMessage` resume) until it returned a Position record; see the known limitation in [rsi guidance](../../plugins/rsi/AGENTS.md).
- [U] Codex discovery of `rsi` skills and of `hooks/hooks.json` was not run here; superseded by the T-0901 Codex live section above.

## Validation evidence (2026-12-02, brand-design import, T-0897)

- [V] `python3 scripts/check-packaging.py`: exit 0 with `brand-design` in both catalogs and in the link scan; exit 1 with it removed from the Codex catalog, and exit 1 with a broken link added to a brand-design skill (both restored).
- [V] The 15 `scripts/*.py selftest` runs in `plugins/brand-design`: exit 0.
- [V] `validate_cross_harness.py plugins/brand-design`: exit 1, 36 errors, all Claude-only tokens (21 `${CLAUDE_PLUGIN_ROOT}` and 14 `$ARGUMENTS` in shared skills, one for `.mcp.json`).
- [U] Live discovery and the `brand-corpus` MCP in a fresh Codex or Claude session were not run here; Codex is covered by the T-0901 Codex live section above, a fresh Claude session is still unverified.

## Validation evidence (2026-10-30)

- [V] `python3 scripts/check-packaging.py`: exit 0, PASS on catalog parity, identity, skill routes and sizes, hook isolation, links, and CI triggers.
- [V] `validate_cross_harness.py` per plugin: `context` and `dev-tools` clean. `sdlc` fails on `${CLAUDE_PLUGIN_ROOT}` in shared skills, the pattern its Codex adapter translates. `design` fails on `$ARGUMENTS` in `make-figma-agent-connector`.
- [U] Live discovery in a fresh Codex or Claude session was not rerun for the 1.0.0 layout.

## Validation evidence (2026-09-27)

Packaging then: Progressive Context 0.1.0 and SDLC 0.16.0, two plugin roots.

- Codex plugin-creator validator: both manifests and their discovered skill metadata pass.
- Claude plugin validator: both plugins and the repository marketplace pass.
- Codex CLI 0.155.0 app-server `plugin/read`, using the repository marketplace path: discovers Progressive Context's one skill and all 24 SDLC skills. Both return zero Codex hooks. No installation or user configuration changes were required.
- New entry-point skills pass `quick_validate.py`. Progressive Context passes the cross-harness validator.
- `scripts/check-packaging.py` checks catalog membership/source paths, manifest identity parity, required entry points, skill description limits (at most 1024 characters after YAML parsing, no `<...>` tag), Codex routing, hook separation, and Progressive Context reference links. A copied marketplace with a wrong/missing plugin path was rejected as a negative control.
- `bash plugins/sdlc/scripts/check.sh`: exit 0. Role-table checks, decomposition, tickets, board, steps, ordering, fanout, runner, hooks, offline live-probe selftests, shellcheck, and Claude validation all pass. The metadata/role consistency check was rerun after the final skill edits and also passed.

These checks demonstrate packaging, discovery, and the covered script behavior. They do not demonstrate model adherence to every workflow, installed-session implicit routing, browser portability, or comparative effectiveness against ICM Architect.

## Retired skill names (T-0467, T-0468, T-0665)

Changelog: `plan-goal`, `plan-campaign`, `plan-doc`, and `plan-fanout` are merged into `/sdlc:plan <kind>` (kinds `steps`, `doc`, `goal`, `campaign`, `fanout`). For one release each old name stayed as a redirect stub; T-0665 deleted the stubs and `scripts/check.py` item 58, so a typed old name no longer resolves and the old trigger phrases route to `plan`. `plan-loop`, `plan-verification`, and `run-plan` keep their names. Codex reads the same skill folders (`skills: ./skills/`), so no Codex manifest change is needed.

## Remaining behavioral qualification

Before claiming full end-to-end host parity, run fresh installed sessions in each host: a should-trigger case, a near miss, explicit invocation, and a real completion case. For Progressive Context include an intent-only non-code artifact, failed/stale evidence, and an independent reuse exercise. The original package-discovery checks are supplemented by native Codex runner and agent tests in the execution report. Broader benchmark parity across hosts remains unmeasured.

## Maintenance

Run `python3 scripts/check-packaging.py` and `bash plugins/sdlc/scripts/check.sh`. Repeat Codex native discovery after changing skill paths or hook wiring. Regenerate agents with `claude_roles.py generate` and `codex_roles.py generate` after a role or level change. The two catalogs use different schemas; do not copy one over the other. The supported compatibility manifest layout is documented in [OpenAI's plugin packaging guide](https://developers.openai.com/plugins/build/plugins).
