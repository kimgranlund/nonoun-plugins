# SDLC, Context, Design, Dev Tools, Brand Design and RSI plugins

Six independently installable plugins, with Codex and Claude Code manifests and marketplace catalogs.

| Plugin | Purpose | Codex invocation |
|---|---|---|
| Context (formerly Progressive Context) | Durable capability contracts, selective context loading, evidence and reuse qualification, context-routing diagnosis, system atlases and ICM workspaces | `$context-system` and the other skills in [its guidance](plugins/context/AGENTS.md) |
| SDLC | Tickets, plans, execution, verification and work closure | `$sdlc` |
| Design | UI construction, UI geometry, UI colors, UI materials, content, interactions, UI kits, variant exploration, bento showcases, inspector jigs, wireframes, design critique, twelve designer agents and five data-visualization director agents (Claude Code only) | `$ui-geometry`, `$wireframe-review`, and the other skills and agents in [its guidance](plugins/design/AGENTS.md) |
| Dev Tools | Machine, repo and harness care: verification loops, flaky gates, port zombies, bare repos, cross-harness plugins, skill report cards | `$closed-loop-run` and the other skill names |
| Brand Design | Brand strategy, identity and voice: a Muse, a maker and a named-critic council, brand guidelines, corpus tools, eight agents and the `brand-corpus` MCP (Claude Code only) | `$make-brand`, `$check-brand-council`, and the other skills in [its guidance](plugins/brand-design/AGENTS.md) |
| RSI | Council: verified multi-agent deliberation for problems with no cheap verifier, with blind relay among stance-diverse agents, convergence computed by script and dissent kept as a Minority Report; four framer and researcher agents and its hooks (Claude Code only) | `$council-convene`, `$council-solve`, and the other skills in [its guidance](plugins/rsi/AGENTS.md) |

Context works directly in either host. SDLC supports native Codex execution and Claude execution, selected with `SDLC_BACKEND=codex|claude`. Its project setup installs predefined Codex subagents. See [compatibility and validation](docs/references/plugin-compatibility.md).

## Install

Codex: add this repository as a marketplace with `codex plugin marketplace add /absolute/path/to/sdlc-lite`, then select the plugins in the app. The catalog is `.agents/plugins/marketplace.json`.

Claude Code: `/plugin marketplace add /absolute/path/to/sdlc-lite`, then install any of `context@nonoun-work`, `sdlc@nonoun-work`, `design@nonoun-work`, `dev-tools@nonoun-work`, `brand-design@nonoun-work` and `rsi@nonoun-work`. Its catalog is `.claude-plugin/marketplace.json`.

Start a fresh chat after installation. No plugin installs itself or modifies your user configuration.

## Development

- Run `bash plugins/sdlc/scripts/check.sh` for the SDLC regression suite, or `check.sh --fast` for its quick tier.
- Run `python3 scripts/check-packaging.py` for both catalogs, manifest parity, skill discovery and local links.
- Read [specifications](docs/README.md) for design scope and deferred runtime work.

Native setup, model mappings, and examples: [Codex role execution](docs/references/codex-role-execution.md).
