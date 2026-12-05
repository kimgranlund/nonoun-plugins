# Changelog

SDLC releases (named SDLC Lite before 1.0.0), newest first, in [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) form. Each entry is built from the `T-NNNN:` commit subjects since the previous tag (`git log --format=%s <last tag>..HEAD`); the dated release report in `docs/reports/` holds the upgrade notes and the verification record. Releases before 0.23.0 are recorded only in those reports. The context plugin (formerly Progressive Context) is versioned separately in [plugins/context/CHANGELOG.md](plugins/context/CHANGELOG.md).

## [Unreleased]

## [1.0.26] - 2026-12-05

Report: [docs/reports/2026-12-05-release-1-0-26.md](docs/reports/2026-12-05-release-1-0-26.md). Marketplace release: `sdlc` 1.5.0, `brand-design` 0.15.2 and `rsi` 0.2.10; `context` 0.9.0, `dev-tools` 0.1.3 and `design` 0.10.2 are unchanged.

Upgrade: the marketplace is now `nonoun-work`, served from `kimgranlund/nonoun-work` (the GitHub repo `kimgranlund/nonoun-plugins` was renamed and redirects). Install ids change from `<plugin>@nonoun` to `<plugin>@nonoun-work`, so each host removes the `nonoun` marketplace, adds `kimgranlund/nonoun-work`, and reinstalls its plugins; `enabledPlugins` entries naming `@nonoun` are replaced.

### Changed

- `sdlc`: the lane lifecycle reference and `sdlc-internals.md` describe the `finish` stray-root guards and `--allow-root` (T-0945).
- Marketplace renamed to `nonoun-work` and every live reference points at `kimgranlund/nonoun-work`; `sdlc` `plugin_min.py` reads the plugin cache at `cache/nonoun-work/sdlc` and falls back to `cache/nonoun/sdlc` while a host migrates (T-0946).

## [1.0.25] - 2026-12-04

Report: [docs/reports/2026-12-04-release-1-0-25.md](docs/reports/2026-12-04-release-1-0-25.md). Marketplace release: `sdlc` 1.4.1 and `brand-design` 0.15.1; `context` 0.9.0, `dev-tools` 0.1.3, `design` 0.10.2 and `rsi` 0.2.9 are unchanged.

### Changed

- This repository's `docs/` uses folder contracts: a `CONTEXT.md` per hub and working folder, declared in `docs/layout.md`, with the `.sdlc` router at `.sdlc/CONTEXT.md` (T-0924).
- This repository's `docs/goals`, `docs/kpi` and `docs/other` contracts list their entries once, in the generated block (T-0943).

### Added

- `sdlc`: `lanes.py finish --no-ticket` also stops on stray host-loaded root files; `--allow-root` lands them on purpose (T-0942).
- `brand-design`: `corpus_migrate.py` moves the `00-meta` corpus manifest between the flat and folder conventions and updates its `convention` field (T-0944).

## [1.0.24] - 2026-12-03

Report: [docs/reports/2026-12-03-release-1-0-24.md](docs/reports/2026-12-03-release-1-0-24.md). Marketplace release: `sdlc` 1.4.0 and `brand-design` 0.15.0; `context` 0.9.0, `dev-tools` 0.1.3, `design` 0.10.2 and `rsi` 0.2.9 are unchanged. Install on every host before any repo declares folder contracts.

### Added

- `sdlc`: in a repo whose `docs/layout.md` declares `## Folder contracts` with `CONTEXT.md`, `tickets.py` writes the work root's `CONTEXT.md` and leaves an existing `AGENTS.md` + `CLAUDE.md` pair in place; other repos are unchanged (T-0922).
- `sdlc`: `onboard.py` ships a v2 folder-contract template set. A repo whose `docs/layout.md` declares `## Folder contracts` gets a root block linking `docs/CONTEXT.md` and a `CONTEXT.md` per home, and `setup --init` declares new repos. An undeclared repo renders the 1.0.21 files byte for byte, even when it holds a `docs/CONTEXT.md` (T-0920).
- `sdlc`: in a declared repo the `.sdlc` router is `.sdlc/CONTEXT.md` and new tickets carry `router: .sdlc/CONTEXT.md`. A permanent forwarding `.sdlc/AGENTS.md` keeps old handoffs resolving, and they are never rewritten. `roots.py` holds the one reader of the declaration. Undeclared repos are unchanged. A host still on 1.0.23 that runs `tickets.py roadmap` in a declared repo rewrites the forwarder into a full router; `check` then reports it stale, and `tickets.py roadmap` on this release repairs it (T-0925).
- `sdlc`: a declared repo's `docs/CONTEXT.md` links each home's own `CONTEXT.md`, also when the home holds a `README.md`, so every folder contract is reached from its parent (T-0929).
- `sdlc`: in a declared repo the mailbox protocol and the supervisor's entry are `CONTEXT.md`. New messages record `protocol: .sdlc/messages/CONTEXT.md`, and old messages resolve through a forwarding `AGENTS.md` and are never rewritten. Every session that shares a declared mailbox needs this release: an older reader refuses a `CONTEXT.md`-stamped message (T-0926).
- `sdlc`: `onboard.py migrate-context` moves a repo to folder contracts. `--dry-run` prints the plan per folder. `--apply` copies each `AGENTS.md` into `CONTEXT.md`, verifies the carried bytes and links, removes the old pair only after that, and declares the layout last, so a stopped run resumes. `--rewrite-refs` updates Markdown referrers. `check` names the command in an undeclared repo (T-0921).
- `sdlc`: the onboard skill and the factory agent carry the folder-contract standing authorization: the factory keeps an onboarded repo's entries current, but never runs `migrate-context` itself: migration goes to the maintainer. The skill says what `setup --init` writes in a new repo (T-0923).
- `sdlc`: switching a repo to folder contracts carries hand-written text from `.sdlc/AGENTS.md` into `.sdlc/CONTEXT.md` byte for byte, reports legacy topic, mailbox and supervisor pairs, and stamps an expiry notice with the protocol file that exists. Shipped text names the file each layout uses (T-0930).
- `sdlc`: `migrate-context` refuses before writing anything when the root managed block was edited by hand and links a path the move removes, removes a `CLAUDE.md` symbolic link along with its pair, and reports each `CLAUDE.md` it keeps (T-0931).
- `sdlc`: `roots.py` holds the one reader of the `## Folder contracts` declaration, and `onboard.py` and `tickets.py` both use it (T-0932).
- `sdlc`: `migrate-context` names the real minimum: every host needs an sdlc plugin newer than 1.3.0, because 1.3.0 reads `CONTEXT.md` folders but rejects a declared `.sdlc` router and mailbox (T-0933).
- `brand-design` (breaking): every `file-brand` stamp records the corpus maturity stage, and a direct `brand_stamp.py` call without `--stage` now exits 2. `brand_stamp.py` takes a required `--stage 0..6`, which `file-brand` passes from its assessment, writes it as `corpus_stage` in `PROVENANCE.json`, and `verify` checks it (T-0934).
- `brand-design`: a corpus records its layout and kit version in `00-meta/corpus.json`, written by `brand_lint.py corpus-init` when a corpus is scaffolded and checked by `brand_lint.py` (T-0937).
- `brand-design`: critic name maps (`.name-map*`) and the `client-notes` layer never leave the maintainer face: `brand_stamp.py` skips them in every form, names each on stderr, and `verify` fails a stamp that holds one (T-0935).
- `brand-design`: the corpus MCP server never lists, searches or reads the private layers. The rule lives once in `brand_corpus_mcp.py`, and `brand_stamp.py` imports it (T-0939).
- `sdlc`: `lanes.py finish` stops before committing when a lane holds new or changed host-loaded files at the repo root (`.mcp.json`, `.claude/**`, `.agents/**`, `.codex/**`, root `AGENTS.md` or `CLAUDE.md`) that the ticket's handoff does not name, and it names each path (T-0938).
- `brand-design`: `scripts/corpus_upgrade.py` upgrades a corpus to the current layout from the version in its `00-meta/corpus.json` (none means the oldest). It is a dry run unless `--apply`, copies, verifies, then removes, writes the manifest last, and never touches the private layers. `corpus_migrate.py` names its own job (T-0936).
- `brand-design`: a removal that fails during `corpus_upgrade.py --apply` exits 1 naming the path, leaves the manifest on the old layout, and a rerun finishes (T-0940).
- `brand-design`: the private layers are `client-notes`, `private` and `notes` (with or without `NN-`) plus critic name maps; the bundled calibration corpus carries its version manifest; every documented `brand_stamp.py` call passes `--stage` (T-0941).

## [1.0.23] - 2026-12-03

Report: [docs/reports/2026-12-03-release-1-0-23.md](docs/reports/2026-12-03-release-1-0-23.md). Marketplace release: `sdlc` 1.3.0, `context` 0.9.0, `dev-tools` 0.1.3 and `brand-design` 0.14.0; `design` 0.10.2 and `rsi` 0.2.9 are unchanged.

### Added

- `brand-design`: every `file-brand` stamp (plugin, skill, mcp, project) writes `PROVENANCE.json`: `authored_by` (`brand-design` and its version), `stamped_with` (form and flags) and `stamped_at`. The stamp stays self-contained and otherwise byte-identical; `verify` requires a well-formed record (T-0915).
- `context`: new `council-system` skill for authoring a council system: intake, seats, the roster as data, protocols, convergence, dissent, the trust boundary, enforcement, calibration, hosts and workflows, with roster and council templates (T-0912).
- Design: `docs/specs/repo-onboarding/icm-layout.md` plans the move to Full ICM folder contracts (one root entry, `CONTEXT.md` per hub and working folder, plugin roots excepted) without breaking repos onboarded with 1.0.21 (T-0913).
- `context`: new `corpus-kit` kit-authoring skill for plugins that build, evaluate and export a managed corpus: intake, the corpus model, the kit's jobs, the result home, stamping with provenance, hosts, upgrades and a review checklist. Run over `brand-design` at `v1.0.20`, the checklist flags the four defects found by hand in T-0900, T-0903, T-0910 and T-0915 (T-0916).
- `context`: `context-system`'s `entry-files.md` states the Full ICM folder-contract rule once: one root entry, a `CONTEXT.md` per working and hub folder, no nested entry files except plugin roots, and a route row to every `CONTEXT.md`, since neither Claude Code nor Codex loads one on its own. `icm-architect` cites it (T-0914).
- `context` and `dev-tools`: the skill-internal notes of `context-fog-of-war` and `closed-loop-run` are `CONTEXT.md` files, so no shipped skill folder holds an `AGENTS.md` (T-0927).
- `context`: `context-fog-of-war` counts a `CONTEXT.md` folder contract as guidance in its static audit and its routing diagnostics (T-0928).
- `sdlc`: readers accept a `CONTEXT.md` folder contract beside the 1.0.21 `AGENTS.md` + `CLAUDE.md` pair, and nothing new is written yet: `docs_check.py` and the entry-name tuples in `inventory.py`, `reorg.py`, `evals.py` and `check_links.py` (T-0917), `onboard.py check` (T-0918), and skill routes, lane owners, Read first and lane guidance in `steps.py`, `dispatch.py` and the planner and ui-designer agents (T-0919). Repos on the old layout report the same findings as before.

## [1.0.22] - 2026-12-02

Report: [docs/reports/2026-12-02-release-1-0-22.md](docs/reports/2026-12-02-release-1-0-22.md). Marketplace release: `sdlc` 1.2.0, `dev-tools` 0.1.2 and `brand-design` 0.13.0; `context` 0.8.1, `design` 0.10.2 and `rsi` 0.2.9 are unchanged. Five tickets (T-0907 to T-0911).

### Added

- `brand-design`: `check-brand-council` runs one named critic. "What would Luke S think?" or `/check-brand-council luke-s <artifact>` sends one `brand-judge` with that persona and returns its findings labelled as one critic's read, not a council verdict; `--deliberate` is refused for a single seat (T-0910).

### Changed

- `sdlc`: the `factory`, `hybrid` and `live` session agents talk in one format: the answer first, status in one or two lines, one emoji anchor per line from a closed set of 20 (at most 8 per reply), decisions through AskUserQuestion, short sentences with ids in backticks, and exactly one next action after 👉. The rules live once in the `sdlc-feed` output style, are copied into each agent and the Codex agents, and `check.py` fails on any drift. The style does not use `force-for-plugin`, so a user's own output style still wins (T-0908).
- `sdlc`: the talk block keeps "One status line per item" and "Never narrate what you are about to do, what you wait on beyond one line, or what you are not doing", which T-0908 had dropped; `reply_lint.py` reads its anchor set from the block, so the set has one authority (T-0911).

### Fixed

- `dev-tools`: `author-cross-harness-plugins` states what Codex 0.166.0 does with plugin hooks and paths: it discovers `hooks/hooks.json` (not a root `hooks.json`) and expands `${CLAUDE_PLUGIN_ROOT}` in hook commands, but not in MCP arguments, where a plugin-relative command with `cwd` works. `validate_cross_harness.py` reports a root `hooks.json` as an error (T-0907).
- `brand-design`: the 14 critic persona files and `make-critic`'s persona template no longer carry agent front matter. Personas are data pasted into one `brand-judge` dispatch, so the old `name`, `tools` and orchestrator description lines did nothing (T-0909).

## [1.0.21] - 2026-12-02

Report: [docs/reports/2026-12-02-release-1-0-21.md](docs/reports/2026-12-02-release-1-0-21.md). Marketplace release: `brand-design` 0.12.0 and `rsi` 0.2.9; `sdlc` 1.1.2, `context` 0.8.1, `design` 0.10.2 and `dev-tools` 0.1.1 are unchanged. Seven tickets (T-0900 to T-0906).

### Changed

- `brand-design` and `rsi` are edited only in this repository; their upstream copies stay frozen at the import commits. The two councils stay separate and never reference each other: `brand-design` critiques an existing artifact, `rsi` deliberates an open problem (`docs/specs/council/engine.md`, `docs/references/councils.md`). `brand-design`'s `brand-judge` agent runs on `fable` at `medium` effort, as its body already described (T-0902, T-0905).

### Fixed

- `brand-design`: `make-council` and `make-critic` keep an independent check without the `harness` plugin. When `harness:skill-checker`, `agent-checker` or `wording-checker` is missing, the step sends the files to a fresh sub-agent that did not write them; a self-review remains only in Project single-context mode (T-0900).
- `brand-design`: the `brand-corpus` MCP starts under Codex. Codex gets its own `.codex-mcp.json` (a plugin-relative command, `BRAND_CORPUS_DIR` passed through); Claude Code keeps `.mcp.json` unchanged. Codex evidence for both new plugins is in `docs/references/plugin-compatibility.md` (T-0901, T-0903).
- `rsi`: Codex no longer loads its Claude Code hooks. The hook file moved unchanged to `adapters/claude/hooks.json`, which the Claude manifest names; Codex scans `hooks/hooks.json` and a root `hooks.json`, and `check-packaging.py` now rejects a plugin hook file in either place. Codex still loads all six rsi skills (T-0904).

## [1.0.20] - 2026-12-02

Report: [docs/reports/2026-12-02-release-1-0-20.md](docs/reports/2026-12-02-release-1-0-20.md). Marketplace release: two new plugins, `brand-design` 0.11.9 and `rsi` 0.2.8; `sdlc` 1.1.2, `context` 0.8.1, `design` 0.10.2 and `dev-tools` 0.1.1 are unchanged. Three tickets (T-0897, T-0898, T-0899).

### Added

- `brand-design` 0.11.9 joins the marketplace as its fifth plugin, imported from `kimgranlund/claude-plugins@5f9819b8` with skills, agents, scripts and the `brand-corpus` MCP unchanged: a Muse, a maker and a 14-critic named council (`check-brand-council`, `council-rules`, `make-council`, `make-critic`). The agents and the MCP are Claude Code only (T-0897).
- `rsi` 0.2.8 joins the marketplace as its sixth plugin, imported from `adia-harness@d837f682` with skills, agents, prompts, scripts and hooks unchanged: Council, blind-relay deliberation among stance-diverse agents with convergence computed by script and dissent kept as a Minority Report. `check-packaging.py` now holds every plugin's hooks inside its own root (T-0898).

### Fixed

- `rsi`: the `SubagentStop` validate hook checks only council participants during a council run, reusing `deny_lateral.py`'s caller attribution and failing open, so sdlc roles and plain sub-agents return normally (21 blocked returns in the T-0898 live check, 0 after). The manifests show `RSI` and point at this repository (T-0899).

## [1.0.19] - 2026-11-28

Report: [docs/reports/2026-11-28-release-1-0-19.md](docs/reports/2026-11-28-release-1-0-19.md). Marketplace release: `design` 0.10.2; `sdlc` 1.1.2, `context` 0.8.1 and `dev-tools` 0.1.1 are unchanged. One ticket (T-0896).

### Added

- `design`: `ui-colors` `families.mjs` adds `steps` and `pairings` to `manifest.json`, with `USAGE.md` rendered from them (T-0896).

## [1.0.18] - 2026-11-27

Report: [docs/reports/2026-11-27-release-1-0-18.md](docs/reports/2026-11-27-release-1-0-18.md). Marketplace release: `sdlc` 1.1.2 and `design` 0.10.1; `context` 0.8.1 and `dev-tools` 0.1.1 are unchanged. Two tickets (T-0894, T-0895).

### Changed

- `sdlc`: `/ask` asks up to 20 open items in one turn, in up to 5 rounds of at most 4 questions, blockers and highest stakes first, skipping items an earlier answer settles (T-0895).

### Fixed

- `design`: `ui-colors` `pageTint` keeps `dim` distinct from `dark` under an `ink` anchor (T-0894).

## [1.0.17] - 2026-11-27

Report: [docs/reports/2026-11-27-release-1-0-17.md](docs/reports/2026-11-27-release-1-0-17.md). Marketplace release: `design` 0.10.0; `sdlc` 1.1.1, `context` 0.8.1 and `dev-tools` 0.1.1 are unchanged. One ticket (T-0893). Details are in [the design changelog](plugins/design/CHANGELOG.md).

### Added

- `design`: `ui-colors` `settings.pageTint` re-bases accent ramps on an anchored page colour, per mode, with a warning when an anchored page's tone and `toneMax` or `darkTone` disagree (T-0893).

## [1.0.16] - 2026-11-27

Report: [docs/reports/2026-11-27-release-1-0-16.md](docs/reports/2026-11-27-release-1-0-16.md). Marketplace release: `design` 0.9.0; `sdlc` 1.1.1, `context` 0.8.1 and `dev-tools` 0.1.1 are unchanged. One ticket (T-0892). Details are in [the design changelog](plugins/design/CHANGELOG.md).

### Added

- `design`: `ui-colors` named-color DTCG reference (`scripts/named.mjs`): the bundled CSS named colors by default, a saved file with `--from`, or the Encycolorpedia API with your own token into a local cache (T-0892).

## [1.0.15] - 2026-11-27

Report: [docs/reports/2026-11-27-release-1-0-15.md](docs/reports/2026-11-27-release-1-0-15.md). Marketplace release: `sdlc` 1.1.1, `context` 0.8.1 and `design` 0.8.1; `dev-tools` 0.1.1 is unchanged. One ticket (T-0891), which clears the 12 warnings the claude.ai marketplace sync showed for v1.0.14.

### Fixed

- `sdlc`: the `build`, `handoff-format`, `handoff` and `run-plan` skill descriptions name their placeholders without angle brackets, which claude.ai strips (T-0891).
- `context` and `design`: the `classify-and-resolve` and `explore-variants` skill descriptions fit the 1024 characters claude.ai keeps (T-0891).

### Added

- `scripts/check-packaging.py` fails a skill description over 1024 characters after YAML parsing or one holding a `<...>` tag, naming the skill and the limit (T-0891).

## [1.0.14] - 2026-11-26

Report: [docs/reports/2026-11-26-release-1-0-14.md](docs/reports/2026-11-26-release-1-0-14.md). Marketplace release: `design` 0.8.0; `sdlc` 1.1.0, `context` 0.8.0 and `dev-tools` 0.1.1 are unchanged. Eight tickets (T-0883 to T-0890); the T-0883 and T-0889 commits are also on PR #105. Details are in [the design changelog](plugins/design/CHANGELOG.md).

### Added

- `design`: five data-visualization director agents, Claude Code only, called as `design:<name>` (`amanda-cox`, `edward-tufte`, `jacques-bertin`, `mike-bostock`, `tamara-munzner`).
- `design`: `ui-colors` family anchors (`familyAnchors`), `scripts/families.mjs` per-family files with `light-dark()`, P3 anchors (`p3: "exact" | "relative" | "edge"`) with a P3 usage report, the bundled `@radix-ui/colors` 3.0.0 scales with `compare: "radix"`, and the opt-in `hoverMin` key (T-0883, T-0884, T-0885, T-0889).

### Fixed

- `design`: `ui-colors` rejects unknown role names (exit 2), judges `brightHues` once from the light mode, keeps a pinned step 9 nearest the pin in the contrast modes and records the move, and documents a "text looks brown" request (T-0883, T-0886, T-0890).
- `design`: `ui-geometry` notes a `--density` with no effect under a one-line inset, and an unknown `--preset` exits 2 with a hint (T-0887, T-0888).

## [1.0.13] - 2026-11-25

Report: [docs/reports/2026-11-25-release-1-0-13.md](docs/reports/2026-11-25-release-1-0-13.md). Marketplace release: `design` 0.7.2; `sdlc` 1.1.0, `context` 0.8.0 and `dev-tools` 0.1.1 are unchanged. No tickets.

### Changed

- `design` 0.7.2: `design:massimo-vignelli` runs on `model: opus` like the other eleven designer agents, synced from its source.

## [1.0.12] - 2026-11-24

Report: [docs/reports/2026-11-24-release-1-0-12.md](docs/reports/2026-11-24-release-1-0-12.md). Marketplace release: `design` 0.7.1; `sdlc` 1.1.0, `context` 0.8.0 and `dev-tools` 0.1.1 are unchanged. No tickets.

### Added

- `design` 0.7.1: a twelfth designer agent, `design:massimo-vignelli`, Claude Code only.

## [1.0.11] - 2026-11-24

Report: [docs/reports/2026-11-24-release-1-0-11.md](docs/reports/2026-11-24-release-1-0-11.md). Marketplace release: `design` 0.7.0; `sdlc` 1.1.0, `context` 0.8.0 and `dev-tools` 0.1.1 are unchanged. One ticket (T-0882) and PR #104. Details are in [the design changelog](plugins/design/CHANGELOG.md).

### Added

- `design`: eleven designer agents, Claude Code only, called as `design:<name>` (`dieter-rams`, `ive-newson`, `jan-tschichold`, `john-maeda`, `karl-gerstner`, `le-corbusier`, `max-bill`, `muller-brockmann`, `muriel-cooper`, `naoto-fukasawa`, `wim-crouwel`) (T-0882).
- `design`: `ui-geometry` gives each length as a line a·n + b in the font size, with exact presets, `derive.mjs --lines`, `--whole` and `--emit css|json`, `fit.mjs --lines`, and the generated `references/lines.md` (#104).

### Changed

- `design` 0.7.0: the `ui-geometry` default preset is `affine`, no longer `ladder`. `derive.mjs` with no `--preset` answers in px; pass `--preset ladder` for the earlier output (#104).

## [1.0.10] - 2026-11-22

Report: [docs/reports/2026-11-22-release-1-0-10.md](docs/reports/2026-11-22-release-1-0-10.md). Marketplace release: `design` 0.6.0; `sdlc` 1.1.0, `context` 0.8.0 and `dev-tools` 0.1.1 are unchanged. No tickets: PR #103. Details are in [the design changelog](plugins/design/CHANGELOG.md).

### Changed

- `design` 0.6.0: `ui-explore-variants` is renamed `explore-variants` and synced from its source at `8ab4c62`. It explores any open question with several answers, with one recipe per subject in `references/` (UI, architecture, strategy, creative, review). Call `/explore-variants` instead of `/ui-explore-variants` (#103).

### Fixed

- `design`: the `explore-variants` "Send feedback" block stays visible on the current round of a page with earlier rounds (#103).

## [1.0.9] - 2026-11-20

Report: [docs/reports/2026-11-20-release-1-0-9.md](docs/reports/2026-11-20-release-1-0-9.md). Marketplace release: `sdlc` 1.1.0 and `design` 0.5.1; `context` 0.8.0 and `dev-tools` 0.1.1 are unchanged. 25 tickets (T-0857 to T-0881), 17 of them from GitHub issues #85 to #102. Design details are in [the design changelog](plugins/design/CHANGELOG.md).

### Added

- `sdlc`: lanes can claim the paths they will create or change, so two lanes never plan the same file unseen. `lanes.py claim <lane> <glob>... [--append]` records the claims in `<lanes root>/claims.json` (shared by every worktree, written under the `lanes.lock` flock) and exits 1 naming the owner when a glob meets another open lane's claim by git `:(top,glob)` pathspec rules, a file not yet created included; two `--append` claims (a shared append-only path such as a CHANGELOG) warn instead. `claim --release <lane> [<glob>...]` drops claims, `owners [--json]` lists them and drops those of a gone lane, `list --overlap` adds `claimed <lane> <glob>` lines, `status` shows each lane's claims, and closing a lane releases its claims. `ready` and `finish` refuse a path another lane owns (T-0874, #102).
- `sdlc`: `lanes.py claims check [--staged]` refuses, in a lane tree, a changed path (or with `--staged` a staged one) that another open lane owns, printing `owned by <lane>: <path> (<glob>)` with exit 1; an append claim prints `append: <path> also claimed by <lane>` and exits 0, and outside a lane it prints `not in a lane`. `lanes.py ready` and both `lanes.py finish` forms run it first and stop with nothing pinned, committed or merged. No hook is installed; to refuse commits too, add `exec python3 <plugin>/scripts/lanes.py claims check --staged` to `.git/hooks/pre-commit` (T-0875, #102).
- `sdlc`: `lanes.py status [--json]` shows every plugin lane in one read-only table: ahead and behind its into, whether it merges cleanly, uncommitted files, last commit and last file change, its gate_lock job, and `overlaps <lane>` when two lanes touch one path (T-0873, #101).
- `sdlc`: opt-in `.sdlc/config` line `risky_paths: <glob> [<glob>...]` turns on the Claude-only PreToolUse(Bash) hook `hooks/warn-risky-change.sh`: a `git commit` or `git merge <ref>` in a session with no role whose paths match a glob gets one `additionalContext` reminder per change to offer `/sdlc:verify`; it never blocks, and a role or `SDLC_HEADLESS=1` session is silent (T-0876, #98).
- `check.sh --changed [<base>]` runs only the check jobs that cover the changed and untracked files, picked by the new `scripts/check_select.py` from `check.sh`'s own job list and the scripts' import lines (T-0858).
- `sdlc`: every full and `--fast` `check.sh` run writes the run record `.sdlc/runtime/check-last.json` (head sha, a tree hash of the tracked, dirty and untracked files, each job's exit code and seconds), and `check.sh --rerun` reruns only the jobs that failed plus the ones `check_select.py` picks for the paths changed since that run, printing `rerun: <k> of <N> jobs; <m> passed earlier at <sha>` or `nothing to rerun`; it refuses with no record or a record whose commit is not an ancestor of `HEAD`. A release is green when the record has tier `full` and shows every job ok for the release tree (T-0861).
- `sdlc`: `messages.py findings [--receiver NAME]` lists cross-session findings as `<id>\t<where>\t<blocking>\t<state>\t<sender>`, state `open`, `fixed-in <sha>`, `wontfix` or `worked-around` from the receiver's reply. A finding is an ordinary message with topic `finding <id>` and a body that opens with `finding:`, `where:`, `repro:`, `worked-around:` and `blocking:` lines; a reply opens with `fixed-in: <sha>`, `wontfix: <reason>` or `worked-around: <how>`. No new kind, and the command never claims, moves or prints prose (T-0868, issue #96).

- `sdlc`: `lanes.py finish <lane> --no-ticket` never lands a conflict marker: a `<<<<<<< ` or `>>>>>>> ` line added by the staged lane change, or by any lane commit since into (a merge included), stops it with nothing committed or merged and names the path. New `.sdlc/config` lines: `lane_generated: <glob>...` with `lane_regenerate: <cmd>` resolve a merge conflict confined to generated paths by taking into's side and regenerating, and `lane_after_land: <cmd>` (repeatable) runs after the fast-forward in the tree holding into, a failure exiting 1 with the landing kept. A live lane opened `--into <branch>` now lands into that branch (T-0872) (#92).

### Changed

- `sdlc`: `gate_lock.py` derives its default compute capacity from the host, `max(6, min(CPUs // 2, RAM GB // 4))`, so a host with at most 13 CPUs or under 28 GB keeps 6 and 18 CPUs with 64 GB gets 9; a configured `compute_units` wins, then `SDLC_GATE_CAPACITY`, and `status` starts with `capacity: N (derived from <cpus> CPUs, <ram> GB)` or `(configured)`, and the capacity hint names how the value was set (T-0880) (#90).
- `sdlc`: `gate_lock.py run --expect <duration>` (`90s`, `3m`, `1h`) declares a job's run time, and one default need of compute room (3 units) is kept for jobs that expect at most 5 minutes (policy key `short_max_s`), so a short gate no longer waits behind hour-long ones: a job with no `--expect` counts as long and never takes that room, a short job may pass a long one that waits for the unreserved room, a capacity under two default needs reserves nothing, and `status` shows a `reserved:` row and each job's declared time, with `overran` past twice it (nothing is killed). Undeclared gates lose one default need of room on every host (one at a time instead of two on the floor capacity of 6), and `fanout.py` cheap gates pass `--expect 2m` (T-0881) (#94).
- `sdlc`: `gate_lock.py status` shows each admitted and queued job's `head` (the short commit it tests), `cwd` and owning `session` (also in `--json`), and ends a row `(behind <branch> by N)` when the job's commit is more than 20 commits behind its branch; entries from older plugin versions still render, and `status` stops nothing: the owner stops its own job (T-0865, issue #93).
- `sdlc`: `gate_lock.py run` ends its first waiting line, once per run, with `hint: capacity compute_units=<C> is full while load <x> is under <max_load>; an operator can raise it: gate_lock.py policy set compute_units=<N>` when the queue waits on capacity at a quiet load, and `status` ends with the same `hint:` row (`hint` in `--json`, only then); the wait timeout line ends `; command not run`; the docstring and `run-operations.md` show a function for batching named gated runs that zsh does not word-split (T-0864, issues #90, #99).
- `sdlc`: `onboard.py setup --init` in a new repo with no `.sdlc/config` now writes `work_root: docs/tickets`, so tickets live in `docs/tickets/` and the docs layout names the work home `tickets/` (T-0857). An existing `.sdlc/config` is never changed; a bare `tickets.py new` in a repo never onboarded still records `ticket_root: tickets`.
- `sdlc`: `specgate.py check` flags a `duplicate span` only when a criterion repeats inside one step; a later step may re-run an earlier step's check, in either order (T-0879) (#87).
- Builders, solos and verifiers run the check a criterion names, or `check.sh --changed $SDLC_BASE_SHA` in the sdlc repository, once after the change and again only after a fix; the full `check.sh` belongs to the land gate and a release, never to a role mid-ticket (T-0859).
- `sdlc`: the full `check.sh` runs the `fanout.py`, `dispatch.py` and `lanes.py` selftests as 4, 3 and 2 shard jobs (`selftest --shard i/n`), so its wall time is no longer set by one 600 s selftest. Each script names its cases; `shards.py` packs them by weight, every case in exactly one shard, and a plain `selftest` still runs every case. A new fast `shards-closure` job (`shards.py check`) fails when a shard job line is missing or a case is in no shard or in two (T-0860).

### Fixed

- `sdlc`: a session agent calling `lanes.py`, `tickets.py`, `steps.py` or `messages.py` from an older install folder in the plugin cache, beside a newer one, is refused with exit 2 and told to restart the session to load the newer version; the read-only subcommands `list`, `who`, `status`, `blockers` and `check` only warn, `SDLC_ALLOW_STALE_PLUGIN=1` runs with the warning, and a source checkout never refuses (T-0877) (#91).
- `sdlc`: closing an integration tree whose landed host agent worktree the harness still has locked prints `host-owned <path> landed in <b>; locked by the harness (<reason>), which releases it when its agent ends; once that agent has ended: git worktree unlock <path> && git worktree remove <path>` instead of a remove command that refuses; the docs name the harness as the lock's owner and no `lanes.py` command removes such a tree (T-0871) (#97).
- `sdlc`: live mode's lane flow works without a ticket: `lanes.py open live-<slug> --kind live [--into <branch>]` opens a ticket-free lane (`lane/<slug>`, locked by the session, no ticket line, claim ref or main commit) that `list --overlap` and `list --json` show and `who` does not count; `ready` on it pins `refs/sdlc/ready/<slug>` with no criteria test, `list --ready` shows it, and `finish <lane> --no-ticket` lands it. Kind live refuses `--ticket` and `--claim`; fanout and solo still need `--ticket`. `agents/live.md` names the new command (T-0870, issue #100).
- `dispatch.py prepare verifier` in a lane that merged its integration branch keeps that branch's other tickets out of the Base sha diff: the lane fork floor is taken against the lane record's `into` branch when it resolves, before the main checkout HEAD (T-0869, issue #86).
- `sdlc`: the `/sdlc:ask` ticket step treats a `not a ticket root` refusal from `tickets.py blockers` as `no tickets` and goes on with the rest of the sweep, instead of starting with an error in a repo that uses live mode without tickets; the root guard in `tickets.py` is unchanged (T-0866, issue #95).
- `sdlc`: `fanout.py land`'s close commit keeps a `skips.md` the lane committed tracked in the closed ticket folder, as `tickets.py close` does since T-0797; an untracked one still moves to the runtime records dir (T-0878, #85).
- `sdlc`: `steps.py split --supersede` folds the plan-review notes into each step before it rewrites links to the superseded step, so a folded `### Notes` line that cites the old step's report points at the `step-N.superseded-M` folder (T-0867, #88).
- `design` 0.5.1: `ui-frameworks` `scripts/tokens.mjs` and `scripts/panda.mjs` find `ui-colors`, `ui-geometry` and `ui-materials` inside the plugin's own `skills/` folder (T-0862); `AGENTS.md` names the Playwright scratch project for the two browser checks (T-0863).

## [1.0.8] - 2026-11-19

Report: [docs/reports/2026-11-19-release-1-0-8.md](docs/reports/2026-11-19-release-1-0-8.md). Marketplace release: `design` 0.5.0; `sdlc` 1.0.3, `context` 0.8.0 and `dev-tools` 0.1.1 are unchanged. 2 tickets (T-0855, T-0856). Details are in [the design changelog](plugins/design/CHANGELOG.md).

### Changed

- `design` 0.5.0: `ui-geometry`, `ui-frameworks`, `ui-explore-variants`, `ui-interaction-dev`, `ui-materials` and `ui-content` are synced from their sources (T-0855, T-0856). `ui-geometry` makes the ladder preset the default (30px controls at n = 14); `ui-frameworks` adds components; `ui-content` and `ui-explore-variants` gain their own checks.

## [1.0.7] - 2026-11-15

Report: [docs/reports/2026-11-15-release-1-0-7.md](docs/reports/2026-11-15-release-1-0-7.md). Marketplace release: `context` 0.8.0, `design` 0.4.0 and `dev-tools` 0.1.1 and `sdlc` 1.0.3. 9 tickets (T-0846 to T-0854). Details are in [the context changelog](plugins/context/CHANGELOG.md) and [the design changelog](plugins/design/CHANGELOG.md).

### Added

- `context` 0.8.0: `context-system`, one skill for vocabulary, domain modeling, manifests and profiles, entry files and routing, fresh-agent route review and controlled statements (T-0849, updated in T-0854).
- `design` 0.4.0: six skills, `ui-materials`, `ui-content`, `ui-interaction-dev`, `ui-frameworks`, `ui-explore-variants` and `ui-showcase-bento` (T-0853).

### Changed

- `design`: `hct-palettes` is renamed `ui-colors` (T-0848); `ui-geometry` and `ui-colors` are updated from their sources, and the built-in geometry preset `massimo` is now `standard` (T-0852); the `component-variants` select caret is styled (T-0846).
- `context`: `decision-questions`, `evaluation-system` and `classify-and-resolve` point at `context-system` for vocabulary and statement checks (T-0851, T-0854).
- `dev-tools` 0.1.1: `skill-report-card` no longer names removed design skills (T-0847).

### Fixed

- `sdlc` 1.0.3: the broken-link scan no longer reads a `[label]:` line followed by a table as a link definition (`rename_refs.py` `LINK` matches a definition on one line only).

### Removed

- `context`: `progressive-context`, `knowledge-modeling` and `context-routing-review` (T-0850), and `knowledge-organization-system` and `controlled-natural-language` (T-0851); `context-system` replaces all five.

## [1.0.6] - 2026-11-12

Report: [docs/reports/2026-11-12-release-1-0-6.md](docs/reports/2026-11-12-release-1-0-6.md). Marketplace release: `context` 0.7.0 and `design` 0.3.0; `sdlc` 1.0.2 and `dev-tools` 0.1.0 are unchanged. 10 tickets (T-0836 to T-0845). Details are in [the context changelog](plugins/context/CHANGELOG.md) and [the design changelog](plugins/design/CHANGELOG.md).

### Added

- `context` 0.7.0: `decision-questions` designs bounded questions for a decision model and acts on the answers only as far as evidence allows (T-0839).
- `design` 0.3.0: `ui-geometry` derives every UI length from a root font size and one unit, in four tiers, and fits an existing project to the nearest system (T-0841).

### Changed

- `context`: `knowledge-organization-system` concepts take `excludes` (T-0836); `controlled-natural-language` governs a decision-question doc type (T-0837); `evaluation-system` gold has provenance, calibration and target-pinned gates (T-0838); `classify-and-resolve` cascades take observed evidence and question sets (T-0840).
- `design`: `hct-palettes` gains a light/dark system generator, presets and its own check (T-0841). `component-variants`, `wireframe-review` and the `ui-kit-inspector` example own trimmed kits and take geometry from `ui-geometry` (T-0842 to T-0844).

### Removed

- `design`: the `base-ui` and `mathematical-design-system` skills (T-0845); `ui-geometry` and the skills' own trimmed kits replace them.

## [1.0.5] - 2026-11-01

Report: [docs/reports/2026-11-01-release-1-0-5.md](docs/reports/2026-11-01-release-1-0-5.md). Marketplace release: `context` 0.6.0; `sdlc` 1.0.2, `design` 0.2.0 and `dev-tools` 0.1.0 are unchanged. 5 tickets (T-0831 to T-0835).

### Added

- `context` 0.6.0: four skills built from the briefs in `docs/specs/new-skills/`. `knowledge-organization-system` keeps a corpus vocabulary consistent (T-0831). `controlled-natural-language` lints sentence patterns in high-stakes docs (T-0832). `evaluation-system` owns cases, graders, suites, runs and gates (T-0833). `classify-and-resolve` designs classify-and-dispatch workflows (T-0835). Each ships a validator, tests and `evals/trigger-activation.suite.yaml` (T-0834).

## [1.0.4] - 2026-10-31

Report: [docs/reports/2026-10-31-release-1-0-4.md](docs/reports/2026-10-31-release-1-0-4.md). Marketplace release: `context` 0.5.1; `sdlc` 1.0.2, `design` 0.2.0 and `dev-tools` 0.1.0 are unchanged. 1 ticket (T-0830).

### Changed

- `context` 0.5.1: `progressive-context` reads less. It starts from the task and its authoritative context, opens a reference only for an unresolved context mechanism, and treats evaluation, semantic handoff and the gap-analysis template as optional when local checks or formats suffice (T-0830).

Report: [docs/reports/2026-10-31-release-1-0-3.md](docs/reports/2026-10-31-release-1-0-3.md). Marketplace release: `context` 0.5.0; `sdlc` stays 1.0.2, `design` 0.2.0 and `dev-tools` 0.1.0 are unchanged. 2 tickets (T-0828, T-0829).

### Added

- `context` 0.5.0: the `knowledge-modeling` skill (T-0828).

### Changed

- `context` 0.5.0: `progressive-context` is the rewrite for designing context systems (traversal, tier model, review rubric, semantic handoff, evaluation, schemas, scripts and tests); the earlier capability-contract guide and six other references stay linked (T-0829). Details in `plugins/context/CHANGELOG.md`.

Report: [docs/reports/2026-10-30-release-1-0-2.md](docs/reports/2026-10-30-release-1-0-2.md). `sdlc` 1.0.2; `context`, `design` and `dev-tools` are unchanged. 1 ticket (T-0827).

### Changed

- The live session agent picks a branch and a checkout when it is alone in a repository: it works on `live/<slug>` when the repository lands through pull requests (main tracks a remote and `.sdlc/config` has no `lane_landing: local`) or the user asks, gives a second parallel task its own lane, and closes a merged branch or lane. Its gate rule now names `${CLAUDE_PLUGIN_ROOT}/scripts/gate_lock.py` (T-0827).

Report: [docs/reports/2026-10-30-release-1-0-1.md](docs/reports/2026-10-30-release-1-0-1.md). `sdlc` 1.0.1, `context` 0.4.0, `design` 0.2.0; `dev-tools` is unchanged. 4 tickets: a cross-harness plugin standard (T-0823) and three skill imports from the MacBook working copies (T-0824 to T-0826).

### Added

- A document standard for plugins that ship to both Claude Code and Codex: the card `docs/specs/doc-standards/plugins.md` and its registry row, enforced by `scripts/check-packaging.py`; `docs/references/plugin-compatibility.md` describes the four plugins as shipped (T-0823).
- `context` 0.4.0: delivery diagnostics in `context-fog-of-war` (T-0824; details in `plugins/context/CHANGELOG.md`).
- `design` 0.2.0: `base-ui` routes to the consuming project's UI kit first and adds a governed-project checkpoint (T-0825); `mathematical-design-system` adds a three-way choice of authority, a conflict and contract-gap rule, and scoped-route, installed-package and composition checks (T-0826). Maison-specific material from the working copies stays out.

### Changed

- `sdlc` 1.0.1: repository links point at `kimgranlund/nonoun-plugins`, and the maintainer agent is `nonoun-author`. No behavior change.

Report: [docs/reports/2026-10-30-release-1-0-0.md](docs/reports/2026-10-30-release-1-0-0.md). 10 tickets, T-0813 to T-0822: three session modes (factory, hybrid, live), the onboarding defaults that select them, and the rename to `sdlc` in marketplace `nonoun` in one clean break (T-0819). No aliases: the old names stop working.

### Added

- Session modes beside the factory: `sdlc:live` (the session edits live, no tickets or handoffs; sub-agents only for search, research, history and an offered independent check) and `sdlc:hybrid` (small asks live, large ones through ticketed lanes with one verifier) (T-0815, T-0820). Tests pin that the factory spawn gate stays silent in both and that role runs inside them stay guarded (T-0818).
- `onboard.py setup --init` declares the session agent in `.claude/settings.json` (`--local`: `settings.local.json`), keeping any agent a repository already set; `--mode factory|hybrid|live` picks it; `check` reports it (T-0813, T-0816).
- A new repository keeps its tickets in `.sdlc/tickets/`: the first `tickets.py new` or `onboard.py setup --init` writes `ticket_root: tickets`. Existing repositories are unchanged (T-0814).
- A `SessionEnd` hook appends one row per session to `.sdlc/runtime/sessions.jsonl` (mode, cost, commits, checks), and `fleet_collect.py` totals them by mode (T-0817).
- Live beside a factory: `lanes.py who` names an active factory session, `lanes.py list --overlap <path>` names open lanes touching a path, and `lanes.py finish --no-ticket` lands a ticketless live lane behind the land gate; the live and factory agents follow these steps (T-0821, T-0822).

### Changed

- The plugin `sdlc-lite` is now `sdlc` (folder `plugins/sdlc/`, agent and skill prefix `sdlc:`), version 1.0.0. The marketplace `sdlc-lite` is now `nonoun`: install `sdlc@nonoun`, `context@nonoun`, `design@nonoun` and `dev-tools@nonoun`.
- The session agent `conductor` is now `factory` (`sdlc:factory`) and `direct` is now `live` (`sdlc:live`); `hybrid` keeps its name (`sdlc:hybrid`). The Codex agents follow: `sdlc-factory-l1` and `sdlc-live-l1`.

### Upgrade

1. Claude Code: `/plugin uninstall sdlc-lite@sdlc-lite`, then `/plugin marketplace add <this repository>` (it registers as `nonoun`), then `/plugin install sdlc@nonoun`. Codex: remove the `sdlc-lite` marketplace and add this repository again as `nonoun`.
2. In each repository's `.claude/settings.json`, change `"agent": "sdlc-lite:conductor"` to `"agent": "sdlc:factory"` (`sdlc-lite:direct` to `sdlc:live`, `sdlc-lite:hybrid` to `sdlc:hybrid`), then start a fresh session.
3. Re-resolve helper script paths: the install folder moves from `~/.claude/plugins/cache/sdlc-lite/sdlc-lite/<version>` to `~/.claude/plugins/cache/nonoun/sdlc/<version>`, so a pinned scripts path or `SDLC_PLUGIN_CACHE` value must change.
4. Run `onboard.py setup --force` once per repository: the managed block markers are now `<!-- sdlc:managed:start ... -->`, and a block under the old marker is no longer recognized.
5. Codex: rerun `codex_roles.py install <project>` to replace the generated agents; a project that opted in with `--conductor` reruns it with `--factory` (`conductor-off` is now `factory-off`), since the old instruction block is no longer detected.
6. `fleet.json`: rename each repo's `conductor` key to `factory`. A blocked ticket's `owner: conductor` line now reads `owner: factory`.
7. State folders move with the name: `~/.local/state/sdlc/gate-lock`, `$TMPDIR/sdlc` and `~/.cache/sdlc` replace the `sdlc-lite` ones. A machine that still runs a 0.41 install beside 1.0.0 has two separate gate-lock queues until the old install is gone.

## [0.41.0] - 2026-10-29

Report: [docs/reports/2026-10-29-release-0-41-0.md](docs/reports/2026-10-29-release-0-41-0.md). 8 tickets filed from the [2026-10-29 fleet retro](docs/reports/2026-10-29-fleet-retro.md) and the [MacBook retro](docs/reports/2026-10-29-sdlc-retro-macbook-pro.md): 6 changes (T-0805, T-0808 to T-0812) and 2 closed as already fixed (T-0806, T-0807).

### Changed

- A script run from an older install folder in the plugin cache, while a newer version is installed, exits 2 after the version warning; `SDLC_ALLOW_STALE_PLUGIN=1` keeps the warning only, and a source checkout only warns. Covers `dispatch.py`, `fanout.py` and `solo_run.py` (T-0808).
- `tickets.py claim` (and `lanes.py open --claim`) refuses only on the claimed ticket's own problems; other tickets' problems print as warnings (T-0805).
- The diff-scoped verifier brief is off by default; `verifier_scope: diff` in `.sdlc/config` turns it on. Measured diff scope cost no less and took longer than full scope (T-0812).
- `dispatch.py advance` on an `already fixed` solo prints the close line with a reason and prepares no verifier (T-0810).

### Fixed

- `fleet_collect.py` counts an orphaned attempt exactly as `dispatch.py status` does, including a running attempt on a done or dropped ticket (T-0809).
- `dispatch.py status`, `recover` and `fleet_collect.py` report completed attempts that ran past their role's time budget, not only running ones (T-0811).

## [0.40.0] - 2026-10-28

Report: [docs/reports/2026-10-28-release-0-40-0.md](docs/reports/2026-10-28-release-0-40-0.md). 6 tickets from the speed work: a diff-scoped verifier brief (T-0799), one-command lanes (T-0800, T-0802, T-0804), a stricter verifier verdict (T-0803), and the [speed experiment](docs/reports/2026-10-28-speed-experiment.md) (T-0801).

### Added

- `dispatch.py prepare verifier` adds a `Scope: diff` line for a solo ticket at L1 or L2 whose criteria are all commands: the verifier runs the criteria, reads only the diff, confirms one failing-first claim, and answers `escalate: full` when the diff leaves the ticket's scope, which makes the next prepare give the full brief (T-0799).
- `lanes.py open --claim [--by]` claims and opens a lane in one call; `lanes.py finish --verifier-agent-id` and `--solo-agent-id` record those runs from their transcripts and prune them before landing (T-0800).
- `.sdlc/config` key `lane_landing: local` for a repository that lands lanes into main itself while main tracks an upstream: `open` then commits the claim and its branch and worktree record; without it a PR repository is unchanged (T-0804).

### Changed

- `lanes.py finish --backup` pushes in the background and logs to `<git common dir>/sdlc-backup.log` (T-0800); the next `finish` reports a failed push as `backup: previous push failed (exit N)` and exits nonzero (T-0802).
- The verifier contract: a criterion that passes on a build contradicting the handoff Goal is vacuous, and the verdict is `fail` with a `plan defect:` line, never `pass` with a `fix-now` note (T-0803).

## [0.39.0] - 2026-10-28

Report: [docs/reports/2026-10-28-release-0-39-0.md](docs/reports/2026-10-28-release-0-39-0.md). 5 tickets: fixes from the [2026-10-28 fleet retro](docs/reports/2026-10-28-fleet-retro.md) and GitHub #83 and #84 (T-0796 to T-0798), the last 0.37.0 follow-up (T-0788), and an inner-link check fix (T-0795).

### Changed

- `fleet_detect.py` rule `stall_attempts` also fires when interrupted attempts lost more than 120 minutes (`stall_lost_min`), and `dispatch.py status` and `recover` read a running attempt whose ticket is done or dropped as orphaned (T-0796).
- `dispatch.py advance` on a solo reruns the pre-verify review after a verifier fail only when `pre_verify_paths` content changed since the last passing review (T-0788).
- The `steps.py lint` refusal `cited path does not exist` names the `[creates: <path>]` marker and the `Outputs:` line as the fix (T-0798, #84).

### Fixed

- `tickets.py close` keeps a committed `skips.md` in the closed ticket folder instead of deleting it; an untracked one still moves to the records dir (T-0797, #83).
- `check.py` item 42 accepts a `../` link that resolves inside its skill folder and still rejects one that leaves it (T-0795).

## [0.38.0] - 2026-10-26

Report: [docs/reports/2026-10-26-release-0-38-0.md](docs/reports/2026-10-26-release-0-38-0.md). 6 tickets: the repository now ships four peer plugins (T-0789 to T-0793) and one dispatch gate fix (T-0794). SDLC Lite behavior changes only in the gate fix.

### Added

- Two new peer plugins in the same marketplace: `design` 0.1.0 with 8 UI, geometry, palette and design review skills (T-0791), and `dev-tools` 0.1.0 with 7 machine, repo and harness care skills (T-0792). The repository charter names four plugins (T-0789).
- The `context` plugin 0.3.0 adds `context-fog-of-war`, `context-routing-review`, `generative-systems`, `system-atlas` and `icm-architect` (T-0790); see [plugins/context/CHANGELOG.md](plugins/context/CHANGELOG.md).

### Changed

- The `progressive-context` plugin is renamed `context` (install id `context@sdlc-lite`) and lives in `plugins/context/`; its skill keeps the name `progressive-context` (T-0793).
- `scripts/check-packaging.py` checks all four plugins in both catalogs, and the links and names in the context, design and dev-tools skills (T-0790 to T-0793).

### Fixed

- `dispatch.py prepare` no longer refuses a lane whose own commits since its base renamed or deleted a guidance file the handoff names; a lane that merely lacks the file still refuses (T-0794).

## [0.37.0] - 2026-10-25

Report: [docs/reports/2026-10-25-release-0-37-0.md](docs/reports/2026-10-25-release-0-37-0.md). 4 tickets: a pre-verify review role (T-0732, #61), `dispatch.py wait` (T-0733, #63), and the two owner-tree follow-ups 0.36.0 left open (T-0786, T-0787, #80).

### Added

- Opt-in pre-verify review: `.sdlc/config` lines `pre_verify_role: <role> L<n>` and `pre_verify_paths: <glob>...` make `steps.py next` print `review L<n>` before `verify` when a build touches a glob, and `dispatch.py advance` prepares that review for a step build or an L2 or L3 solo; a `changes-required` review sends the step back with its findings (T-0732, #61).
- `dispatch.py wait [--timeout S] <dispatch.json>` blocks until a role's result lands or its attempt leaves running; the conductor starts it in the background after an interactive spawn (T-0733, #63).

### Changed

- `steps.py lane` run from the main checkout on a lane's ticket writes `skips.md` in the lane's tree, through one `steps.skips_path` helper and a `skips` row in the Owner trees table, so main stays clean and the next land does not refuse (T-0787, #80).
- `record` and `advance` copy a solo's dispatch record into the tree that owns the solo's other records, and `steps.py` picks the newest solo record by its `runs.jsonl` row instead of file time (T-0786).

## [0.36.0] - 2026-10-25

Report: [docs/reports/2026-10-25-release-0-36-0.md](docs/reports/2026-10-25-release-0-36-0.md). 38 tickets: one rule for which checkout owns each record (T-0749 to T-0752, T-0755), the run.sh-era assumption audit and the vacuous base-sha pass (T-0735, T-0753, T-0754), Claude Code sub-agent lanes found by four live rehearsals (T-0756 to T-0764, T-0775 to T-0779, T-0783 to T-0785), GitHub issues #73 to #82 (T-0765 to T-0774), and follow-ups (T-0780 to T-0782).

### Changed

- One owner-tree rule: `wtroot.owner_tree` and the Owner trees table in `docs/references/sdlc-internals.md` say which checkout owns each kind of record; `dispatch.py`, `fanout.py`, `lanes.py` and `steps.py` read and write through it, so a writer and its reader no longer pick different checkouts (T-0749 to T-0752, T-0755, T-0763, T-0769; #46, #47, #49, #55, #57, #58, #59, #77).
- Roles launched by `dispatch.py prepare` get the base sha as an export step in every brief, and `steps.py lint` refuses a criterion that reads `$SDLC_BASE_SHA` without a top-level guard, so such a criterion can no longer pass with the variable unset (T-0735, T-0753, T-0754).
- Sub-agent (host worktree) lanes: `prep` refuses a base the remote default branch lacks and the solo brief asks for no git; the verifier diffs against the host cut point; the printed land command works as is; one report path; a blocked solo stops; settle keeps no removed host lane open and prints the push and `git branch -d` lines; host records are rebound to `agent-<id>` at record/advance; a criterion the sandbox blocks is reported `not run (host sandbox)` and gets a verifier at any level; `steps.py next` and `dispatch.py status` from main read the lane's records (T-0756 to T-0763, T-0776 to T-0779, T-0783 to T-0785).
- Landing a lane merges its `runs.jsonl` rows instead of overwriting main's (T-0775).
- GitHub #73 to #82: `amend`/`swap` can retag a red-at-base criterion to `(guard)` after running it at base (T-0765); an inherited red from an earlier lane step reads `lane red` (T-0766); `close` keeps no absolute path outside the repo (T-0767); a land `red:` line names the gate log and failing line (T-0768); land reads the ticket status where it closed it (T-0769); `settle` exits 0 when it advanced main with lanes still open (T-0770); the board renders a done ticket as closed (T-0771); land commits regenerated bookkeeping instead of refusing (T-0772); lane commits never add a `node_modules` symlink (T-0773); `dispatch.py record` never blocks on stdin (T-0774).
- The sweep lists only this repo's unmarked folders (T-0764); the `block-disk-scan` hook ignores heredoc bodies (T-0782); the fanout skill has room again (T-0780).

## [0.35.0] - 2026-10-22

Report: [docs/reports/2026-10-22-release-0-35-0.md](docs/reports/2026-10-22-release-0-35-0.md). Addresses GitHub issues #68 to #72 (T-0740 to T-0746) and follow-ups T-0747 and T-0748.

### Changed

- Solo lanes in Claude Code host worktrees (`isolation: worktree`) no longer run git or write outside their worktree: the brief has the solo leave its change uncommitted and write its report inside the worktree, `fanout.py land` commits a dirty host lane as `<id>: <title>`, and `dispatch.py record` copies the report from the agent worktree. The refusals were Claude Code's own sandbox, not a plugin hook (T-0740, #68).
- `fanout.py prep` ends with one `no lane: <ticket> (<reason>)` line per ticket a cap leaves out (T-0741, #69).
- A light merge in a Node repo runs the full set's install-only gates first when the gate worktree has no `node_modules`; `prep` warns when a light gate runs an npm script and no install-only gate runs first (T-0742, #70).
- A clean host-owned agent worktree whose branch is merged into the integration branch no longer holds the integration tree open; settle prints the `git worktree remove` line for it (T-0743, #71).
- `fanout.py prep` writes a full solo dispatch file, so `dispatch.py advance` and `record` accept it and L1 solo lanes get a cost row (T-0744, #72); for an L2 or L3 prep solo, advance prepares the verifier on the lane worktree it resolves at advance time (including `agent-<id>`), with the level from main's handoff (T-0747).
- `dispatch.py prepare verifier` prints no `nothing recorded for this step` line when a lane record (fanout, lanes.py or host) names the lane start (T-0745, #72), and after a lane merges main its default base is the merge point with main, never HEAD or the merge commit (T-0748).
- `dispatch.py prune` notes that a `No task found` failure from TaskStop is safe to ignore for a solo that already finished as a background agent (T-0746, #72).

## [0.34.0] - 2026-10-22

Report: [docs/reports/2026-10-22-release-0-34-0.md](docs/reports/2026-10-22-release-0-34-0.md). Addresses GitHub issues #49 to #67 (bugs; #61 and #63 are filed as proposed features T-0732 and T-0733): T-0717 to T-0731 and follow-ups T-0736 to T-0739.

### Added

- `gate_lock.py status` (and a waiting `run`) shows how long the queue has waited on the load cap and the top 3 non-gate CPU consumers; `status --json` carries `stall`. The report fails open (T-0731, #67).

### Changed

- `dispatch.py prepare` reads a `base:` line and `base-sha` from the lane's own copy of the handoff and records, and a named base wins over the ready snapshot's `Lane-Base:` (T-0717, #49).
- `dispatch.py advance` prepares a reverify at the failing verifier's level (T-0718, #52).
- `dispatch.py record --no-result` closes a stalled solo as failed and clears its live marker (T-0719, #54).
- `fanout.py land` finds a verifier result that `prepare --tree` recorded in the main checkout (T-0720, #55).
- `fanout.py land` closes a second lane ticket whose commits an earlier merge carried, only when a carried commit names the ticket (T-0721, T-0737, #56).
- `fanout.py land` reads `merge_gate` and `light_scope` from the integration tree it merges into (T-0722, #58).
- Merges drop a lane's stale open copy of a ticket closed on the target when it adds nothing a committed version lacks, and refuse naming the files otherwise (T-0723, T-0738, T-0739, #59).
- `lanes.py open` excludes `.claude/settings.local.json` in the lane (T-0724, #60) and takes the merge lock before committing to an integration branch (T-0725, #65).
- `steps.py split --only` runs guard and red spans with a fresh `SDLC_TMP_WORKTREES` (T-0726, #50) and reports missing dependencies as an environment error (exit 2) instead of a plan defect, only when the tree declares dependencies or workspaces it has not installed (T-0727, T-0736, #51).
- The planner reruns every new-behavior criterion at base as its last action (T-0728, #62); the builder records its red run before editing, a declared `tests:` file excepted (T-0729, #64).
- `traces.py detect` skips evidence logs, fanout lane branches and worktrees marked `.sdlc-keep`; land writes sub-agent lanes as regular lanes in report.md (T-0730, #53, #66).

## [0.33.0] - 2026-10-22

Report: [docs/reports/2026-10-22-release-0-33-0.md](docs/reports/2026-10-22-release-0-33-0.md). From CPU diagnostics on a second fleet machine (T-0716).

### Added

- `gate_lock.py run` samples the total RSS of the gate's process tree every 2 s and stops a tree over `max_rss_mb` (SIGTERM, then SIGKILL; descendants that left the group are killed before the drain), releases the grant, prints `gate_lock: stopped <name>: process tree RSS <x> MB over max_rss_mb <N>` and exits 137. `max_rss_mb` defaults to 25% of physical RAM; `policy set max_rss_mb=0` turns it off (T-0716).

## [0.32.0] - 2026-10-22

Report: [docs/reports/2026-10-22-release-0-32-0.md](docs/reports/2026-10-22-release-0-32-0.md). Addresses GitHub issues #46, #47 and #48 (T-0713 to T-0715).

### Added

- `dispatch.py record --update <dispatch>` re-records a completed attempt after a review-fix resume: it restores the report header, validates the report, and for a builder moves end-sha so the verifier's Diff range covers the fix; it adds no runs.jsonl line. `advance` and the conductor's review relay name it (T-0714, #47).

### Changed

- A lane close clears the ticket's `branch:`/`worktree:` record in the integration tree first and leaves main untouched when the integration branch carries the clear, so `git merge --ff-only` of the integration branch no longer refuses; a clear that must land in main when the target is not main is committed there (T-0713, #46).
- `steps.py review` prints repo-relative `reason:` and `read:` paths, and every line `steps.py` appends under `## Plan review` strips the repo prefix; `/chain` says to write the replan result path repo-relative (T-0715, #48).

## [0.31.0] - 2026-10-22

Report: [docs/reports/2026-10-22-release-0-31-0.md](docs/reports/2026-10-22-release-0-31-0.md). Fixes found in an agent-ui planner run and by verifiers: T-0706 to T-0712.

### Changed

- `block-role-write.sh` lets a read-only role Write under this repo's scratch root, the parent of the brief's `Scratch files ... only under` dir, compared as real paths; Edit, NotebookEdit and every other Write stay blocked, and the hook fails closed without `python3` or `wtroot.py` (T-0706).
- Prepared briefs say to write each worktree and rm path literally under the brief's prefix, never through `$T`, `$S` or `$SDLC_TMP_WORKTREES` (T-0707).
- `block-role-rm.sh` and `block-stray-worktree.sh` map `$SDLC_TMP_WORKTREES` to the prefix only when the variable is set in the hook's environment; unset, the path is refused, since the shell would run it at `/` (T-0708).
- Builder, verifier, planner and plan-reviewer definitions show `"<throwaway prefix>/base"` instead of the variable form (T-0709).
- `run.sh` prompts, Claude and Codex, name the throwaway prefix as a literal path (T-0711).
- Briefs and the builder definition say the runner removes the throwaway prefix and scratch dir after the run, so roles no longer `rm -rf` them (T-0712).
- The gate_lock `case_rr` load-cap cases now fail when the cap check is removed; three docs corrected (T-0710).

## [0.30.0] - 2026-10-22

Report: [docs/reports/2026-10-22-release-0-30-0.md](docs/reports/2026-10-22-release-0-30-0.md). Addresses GitHub issue #44 (machine-wide concurrency): T-0697 to T-0703, plus follow-ups T-0704 and T-0705.

### Added

- `fanout.py prep` warns when a `--gate` runs `node --test`, `vitest`, `playwright` or `jest` with no worker cap; `skills/fanout/references/land.md` lists each runner's flag for `$SDLC_GATE_WORKERS` (T-0699).
- `fanout.py prep` prints the live gate-lock holders from other repos and, when the load is over `max_load`, opens 1 lane with `prep: load <x> over <max>: opening 1 of <n> lanes`; `prep --force` opens every lane (T-0700).
- `dispatch.py status` flags `report-unrecorded` for a report newer than its unrecorded attempt, including interrupted and limit-stopped ones; the resume message tells the agent to `SendMessage` "main" when done (T-0703).
- Every brief carries a search-scope line: search only inside Tree and the Artifacts dir (T-0702).

### Changed

- `gate_lock.py` caps admission at `0.8 x` the CPU count when `policy.json` sets no `max_load`; `max_load=0` turns it off. The cap applies only while a grant is held, so outside load never starves the queue (T-0697).
- Builder, solo and verifier run full test suites, browser tests and `check.sh` through `gate_lock.py run --need compute_units=N --nice` (T-0698).
- `settle --forward --gate` runs its gates at the integration tip when main is already in the integration branch, unless the ledger already holds a pass there (T-0701).
- Role hooks resolve a named teammate's role from its real agent type (`customAgentType` in the sub-agent meta file), falling back to the spawn name; before this, every role hook skipped named teammates (T-0702, T-0704).
- `block-disk-scan` also blocks `mdfind` with no `-onlyin` below the blocked roots (T-0702).
- `report-written-unrecorded` is merged into `report-unrecorded`; `status` prints one token (T-0705).

## [0.29.0] - 2026-10-21

Report: [docs/reports/2026-10-21-release-0-29-0.md](docs/reports/2026-10-21-release-0-29-0.md). Addresses GitHub issues #32 to #43 and the reopened #10, #11 and #22, from the ui-kit 0.27 vs 0.28 measurement.

### Added

- `steps.py routes [<path>...]` prints the resolved repo skill routes; `onboard.py check` warns when an AGENTS.md names `.agents/skills/*/SKILL.md` but resolves no route (T-0677, #11).
- `fanout.py settle <integration> --catch-up` merges main into an integration branch, regenerating the roadmap, router and notes files, and stops (T-0681, #34).
- `.sdlc/config` `merge_union: <globs>` and `merge_union_gate: <cmd>`: land union-merges those paths and runs the gate before committing the merge (T-0683, #38).
- `dispatch.py settle-held <verifier result> --by conductor --evidence <path>` settles a `deferred: conductor` held criterion, which steps, close and land then read as pass; a result with any unparsed criteria line never reads as settled (T-0684, T-0696, #35).
- `fanout.py queue` prints the land holding `merge.lock` and the lands waiting on it (T-0687, #37).
- `--tickets T-1,T-2` on `lanes.py open` and `tickets.py claim` (T-0691, #43).
- `lanes.py ready --notify-cmd <cmd>` runs a command when a ready is pinned (T-0694, #39).
- Briefs carry `Ports: SDLC_LANE_PORT=<n>` when the lane holds a port (T-0693, #41).

### Changed

- Skill routing reads markdown links to a SKILL.md and cued prose lines in a nested AGENTS.md, so repos that route skills that way get `Read first:` lint and the `Repo skills for this step:` brief line (T-0676, #11).
- `prepare` stamps `plugin_version` on the dispatch and attempt; `record` accepts a result prepared under another version that fails the current format as `legacy-format`, instead of failing a pass (T-0678, #33).
- `dispatch.py`, `solo_run.py` and `fanout.py` print one stderr line when a newer plugin version is in the cache; `conductor.md` says to re-resolve the scripts path after `/reload-plugins` (T-0679, #33).
- `lanes.py open --into <integration>` records the claim and lane in the integration tree, not on main, and `lanes.py close` clears it there (T-0680, T-0695, #34).
- Solo briefs from `solo_run.py` and `fanout.py prep` carry `Report file:` and a one-line pointer, and `record` reads the solo report file (T-0682, #10).
- `record --agent-id` ignores stdin under 40 characters with no heading when the transcript holds a complete result (T-0685, #36).
- `record` prints a repo-relative `- Review record:` line for ui-designer reviews; `steps.py lint` warns on an absolute home path in a criterion (T-0686, #22).
- `dispatch.py advance` also handles solo, ticket verifier and review completions (T-0688, #32).
- `fanout.py prep` and `land` reuse an integration branch checked out in another worktree (T-0689, #42).
- `dispatch.py status` lists `step-*/` attempts and says where to look when it finds none (T-0690, #40).
- `lane_setup:` runs every config line in order and prints `setup: ok` or the failing command (T-0692, #41).
- `lanes.py ready` prints the missing-mailbox warning once per session (T-0694, #39).

## [0.28.1] - 2026-10-20

Report: [docs/reports/2026-10-20-release-0-28-1.md](docs/reports/2026-10-20-release-0-28-1.md).

### Fixed

- `tickets.py close` no longer drops a follow-up as a duplicate because it starts with the same file path as a filed ticket: the slug key skips leading path-like words, and a same-title follow-up is still a duplicate (T-0675, reported by agent-ui).

## [0.28.0] - 2026-10-20

Report: [docs/reports/2026-10-20-release-0-28-0.md](docs/reports/2026-10-20-release-0-28-0.md). All 23 open GitHub issues (#9 to #31, a context-routing audit of a ui-kit-neue session) are addressed.

### Added

- `dispatch.py advance`: record, prune, `steps.py next` and the next `prepare` in one call per role completion; it prints the TaskStop id and the next Agent JSON (T-0645, #9).
- Every role writes its result to the `Report file:` its brief names and ends with one line `<role> <status> <path>`; `record` reads the file (T-0646, #10).
- Plan steps carry routed repo skills under `### Read first`, and `steps.py lint` refuses a step that edits a routed path without its skill; a list item routes only with a cue such as `->`, read, use or follow (T-0647, T-0672, #11).
- `prepare` adds `Repo skills for this step:` to builder and solo briefs from the repo's skill routing (T-0648, #11).
- ui-designer review writes `## Verdict pass | pass-with-notes | changes-required`, marks each finding blocking or advisory with `Rule: <skill>#<section>` or `Rule: gap`, and lists `## Guidance gaps`; `results.py` refuses a pass beside a blocking finding (T-0649, #12).
- `traces` finding `guidance-gap`: a proposed rule recurring in 3 or more tickets, offered by `/review-traces` as a chore ticket (T-0650, #12).
- `tickets.py close --lessons TEXT` writes `- Lessons:` lines; the roadmap lists unrouted `decide:` and `source-fix:` NOTES.md items under `## Open follow-ups`, and `check` counts them (T-0652, T-0653, #13).
- `fanout.py sync <lane>` merges the integration branch into a running lane, takes generated and hash-bound files from it, and `--paths` copies guidance only (T-0654, #14).
- `prepare` warns when a lane's AGENTS.md or CLAUDE.md differs from main, and refuses (exit 5) a named guidance path present on main or the integration branch but missing in the lane (T-0655, T-0674, #15).
- `steps.py review` runs each `(red)` criterion at the base commit and reports one already green as a plan defect (T-0657, #17).
- A verifier brief carries `Diff range: <base>..<end>` from the `end-sha` that `record` writes after a build (T-0661, #21).
- A write-once `designs/` docs home for grill output with `supersedes:`; docs_check D-15 flags a missing superseded file (T-0664, #24).

### Changed

- A `--reason` close files follow-ups like a verified close, and refuses a reason that names a different lane from the recorded one (T-0651, T-0670, #13, #30).
- `settle --forward` refuses while a role runs against the integration branch; `--force` skips the check (T-0656, #16).
- `redck` ignores the ticket folder under the work root when judging the tree dirty (T-0658, #18).
- Every SKILL.md stays under 18,000 characters, with detail moved word for word into `references/`; `check-packaging.py` fails a larger one (T-0659, #19).
- Plan lint flags an every, all or each criterion with no command, and `git stash` or `--autostash` in Do text; the verifier answers a quantified criterion as k of N (T-0660, T-0666, #20, #26).
- NOTES.md, the Outcome and the gate ledger hold repo- or lane-relative paths; `check` warns on an absolute machine path in a tracked record (T-0662, #22).
- Conductor guidance and every skill say `record --agent-id <id>` finds the transcript, with nothing on stdin; `check.py` item 41 now forbids `--transcript` in skill record calls (T-0667, T-0673, #27).
- The ui-designer reads a repo skill's SKILL.md first and opens a reference only when its cue matches (T-0668, #28).
- Solo dispatch records go to the records dir; close moves leftover untracked files out of the ticket folder, and `check` warns on an undotted folder with no handoff (T-0669, #29).
- Onboard's AGENTS.md block says `.sdlc/` holds tickets and their task plans, plan docs under review go to `docs/planning/`, and `docs/work/AGENTS.md` shows the stage counts; `docs/AGENTS.md` links a frozen home's router only when it exists (T-0663, T-0671, #23, #31).
- Each generated level-variant agent carries a one-line description, `<role> at level <Ln>: <model> <effort>. Same role as the <role> agent.`; the longest drops from 408 to 81 characters (T-0665, #25).

### Removed

- The `plan-goal`, `plan-campaign`, `plan-doc` and `plan-fanout` redirect stubs and `check.py` item 58; run `/sdlc-lite:plan <kind>` (T-0665, #25).

## [0.27.0] - 2026-10-19

Report: [docs/reports/2026-10-19-release-0-27-0.md](docs/reports/2026-10-19-release-0-27-0.md).

### Added

- `tickets.py inventory [--into BRANCH]... [--days N] [--json]`: a read-only row per open or recently closed ticket and branch with its landed state (`ancestor`, `pr merged`, `patch`, `content`, `not landed`, `cannot decide`) and its newest verifier verdict. `lanes.patch_landed` holds the `git cherry` test that `orphans` and `inventory` share; `lanes.landed` checks it only when called with `patch=True` (T-0644, design T-0584).
- `traces` finding `idle-wakes`: conductor turns fired by a loop or cron that changed nothing; `traces.py ingest --conductor-transcript` feeds it (T-0643).

### Changed

- `plan_check.py loop` fails a fixed-interval status loop with `status-polls-running-work`. `plan-loop` no longer offers status loops, and `run-plan` names the interval-free driver turn: run `plan_done.py`, dispatch the first open item in the background, end the turn (T-0643, design T-0583).

### Fixed

- `--rewrite-refs` on `close`, `archive`, `number` and `migrate-layout` leaves files under the `docs/layout.md` Frozen paths (and `rewrite_skip:` globs in `.sdlc/config`) unchanged and lists each as `kept frozen:`. The `onboard.py` refusal for a malformed Frozen paths list names the one-backticked-glob-per-line form (T-0577).

## [0.26.0] - 2026-10-19

Report: [docs/reports/2026-10-19-release-0-26-0.md](docs/reports/2026-10-19-release-0-26-0.md).

### Added

- `.sdlc/by-hand.md`, generated by `tickets.py roadmap` beside the router: how to create, claim, release and close a ticket with git and a POSIX shell when the plugin is not installed, plus the rules the plugin's hooks enforce. The router links it in one line; a close by hand writes `verdict: closed by hand (unverified)` and `tickets.py check` warns on each one (T-0641).

### Fixed

- The onboard-generated "Adding a document" steps in `docs/AGENTS.md` name the numbered form and how to reserve a number (`docs_check.py next`, or by hand with a create-only `refs/sdlc/doc-ids/` ref), and say to add the index link outside the managed block (T-0642).

## [0.25.1] - 2026-10-19

Report: [docs/reports/2026-10-19-release-0-25-1.md](docs/reports/2026-10-19-release-0-25-1.md).

### Fixed

- `/sdlc-lite:onboard` outside a Git work tree asks one question (run `git init` here, use another folder, or stop) instead of ending with advice; it runs `git init` only on that choice and then continues with `--init` (T-0640).

## [0.25.0] - 2026-10-19

Report: [docs/reports/2026-10-19-release-0-25-0.md](docs/reports/2026-10-19-release-0-25-0.md).

### Added

- Opt-in work root: one `.sdlc/config` line, `work_root: docs/work`, moves tracked work records (tickets, closed tickets, `ROADMAP.md`, `NOTES.md`, evals, proposals, `fleet.json`) into `docs/work/`, while `.sdlc/` keeps config, `runtime/`, `messages/` and the generated router. With no line every path is unchanged (T-0618, T-0621 to T-0634, T-0637).
- `scripts/roots.py`, the one resolver for every root path, replacing five separate `.sdlc` walkers (T-0621).
- `tickets.py migrate-work-root --to docs/work [--rewrite-refs] [--dry-run]` moves a flat, nested or topics `.sdlc` into one `docs/work` shape; closed tickets move unchanged (T-0635). This repository now runs on it (T-0636).
- `work/` is a first-class docs home in the onboard layout (T-0634).
- Docs naming: each folder's index is the onboard-generated `## Contents` list in its `AGENTS.md`; a Kinds row can declare a numbered form for new files, with `docs_check.py next <folder>` reserving numbers through a git ref; UPPERCASE names only for ecosystem files and declared singletons; `## Levels`, `## Grandfathered` and `## Caps` sections in `docs/layout.md` (T-0620).
- `docs_check` D-13 (a document not listed in its folder's `AGENTS.md`) and D-14 (more than 12 documents directly in a folder), as warnings by default (T-0619).

### Fixed

- `steps.py lint` refuses a criterion that runs a git command the verifier may not run (`stash`, `checkout`, `reset`, `restore`, `commit`); `planner.md` names them (T-0617).
- `results.py` and `plan_check.py` selftests no longer depend on the live repository layout (T-0638).
- `lanes.py close` carries lane records into the main checkout under a work root (T-0639).

## [0.24.5] - 2026-10-18

Report: [docs/reports/2026-10-18-release-0-24-5.md](docs/reports/2026-10-18-release-0-24-5.md).

### Fixed

- The `traces` detector `wrong-resume-order` stays quiet when a completed planner run lies between a blocked step and a later build, and reports once per blocked step instead of once per step pair; on ui-kit-maison its live rows fell from 120 to 15 (T-0614).
- The `traces` detector `replan-loop` counts only completed planner attempts, so cancelled launches are no longer reported as replans (T-0615).

## [0.24.4] - 2026-10-17

Report: [docs/reports/2026-10-17-release-0-24-4.md](docs/reports/2026-10-17-release-0-24-4.md).

### Fixed

- `messages.py send` with an absolute `--root` writes the mailbox entry files exactly as a relative root does, so a peer's reply no longer rewrites the receiving repo's tracked `.sdlc/messages/*AGENTS.md` with absolute paths (T-0612).
- `steps.py lint` and `plan_check.py` no longer report "reads this step's own verifier result" for a verifier file at an absolute path in another repository (T-0613).
- `solo_run.py run --worktree` without `--cwd` records the session checkout's base (T-0587).
- The `gate_lock.py` selftest status checks run again; they compared a label to the real value and passed vacuously (T-0603).

### Changed

- `builder.md` no longer says a second `redck` record is only a base control, stale since T-0473 (T-0605).

## [0.24.3] - 2026-10-17

Report: [docs/reports/2026-10-17-release-0-24-3.md](docs/reports/2026-10-17-release-0-24-3.md).

### Changed

- `roadmap.md` lists only open tickets and ends with one `Closed: <n> done, <m> dropped` line, so it stays small and rarely conflicts on merge (T-0572).
- `close --reason` writes the `## Skipped` lines a lane needs instead of refusing (T-0581).

### Added

- `tickets.py close <slug> --preflight`: read-only, prints `ready` or one line per item close will demand. Closes take a lock (`.sdlc/runtime/close.lock`) and run one at a time (T-0581).
- The plan reviewer replays each criterion's check on current main; a `criterion-only` finding is applied as a logged amend at split and does not spend the replan. The design-replan cap is unchanged (T-0582).

### Maintenance

- This repo's closed ticket folders keep only `handoff.md` (and the newest verifier result where no `## Outcome` exists); 4638 run-record files left the tree, still at `51cbf1ba` (T-0571). The tests-gate pilot ended.

## [0.24.2] - 2026-10-15

Report: [docs/reports/2026-10-15-release-0-24-2.md](docs/reports/2026-10-15-release-0-24-2.md).

### Fixed

- `lanes.py open` makes no commit on a main that tracks an upstream, so PR repos keep local main fast-forwardable to origin; with no upstream it commits the record as before (T-0609).
- `lanes.py ready` warns and exits 0 when no conductor mailbox is registered and the ref is pinned (T-0610).

### Added

- `lanes.py ready` pins the lane's review state as `refs/sdlc/ready/<id>` (uncommitted work becomes a snapshot commit; stash and index untouched), unlocks the lane and messages the conductor; `list --ready` shows each pin and marks it stale once the lane moves. `dispatch.py prepare verifier` adds `Review sha:` and warns when the tree moved (T-0590).
- The multi-host rule for Claude Code, Codex and Pi in one repo lives in the plugin `AGENTS.md` Lanes section; `conductor.md` and the onboarding block link to it. Prepared verifier briefs now carry the run rules (uncommitted build, foreground only, no full check.sh, no git stash) (T-0591).
- A live two-host rehearsal (Claude Code and Codex) passed: one claim winner, both tickets done ([report](docs/reports/2026-10-15-two-host-rehearsal.md), T-0592).

## [0.24.1] - 2026-10-15

Report: [docs/reports/2026-10-15-release-0-24-1.md](docs/reports/2026-10-15-release-0-24-1.md).

### Fixed

- `onboard.py setup` only refreshes managed blocks a repo already has; creating a root block, `docs/` entry stubs or `docs/layout.md` needs `--init` (T-0608).
- The root `AGENTS.md` block states the repo's real lane root (`wtroot.py root`, so `<bare parent>/lanes/` in a bare clone), its ticket root, and says SDLC Lite is not set up when there is no `.sdlc/`; the mailbox line is advice (T-0607).
- Topic-layout repos: `tidy` uses the same allowed names as `check`, still honours `top_level_allow:`, and the router names `work/archive/` (T-0586).
- `dispatch.py prune` queues the agent's real spawn name, lists only this session's entries, and `--forget-stale` drops the rest (T-0601).
- `check.py` anchors the spec-gate order check on the `specgate.py check` command, not the header comment (T-0602).
- `close --ticket N` reserves the follow-up's id ref (T-0606).

### Added

- Claims and new ticket ids are reserved as git refs (`refs/sdlc/claims/<id>`, `refs/sdlc/ids/<id>`), so two hosts or worktrees cannot take the same ticket or id; `check` warns when front matter and refs disagree (T-0588).
- `lanes.py open` locks the lane with its owner; `list` shows it `running (<owner> <ticket>)`, sweeps keep it, and close unlocks it (T-0589).

## [0.24.0] - 2026-10-15

Report: [docs/reports/2026-10-15-release-0-24-0.md](docs/reports/2026-10-15-release-0-24-0.md).

### Changed

- Worktrees move out of the repo to the sibling `<main checkout parent>/<repo>.worktrees/` on Claude Code and Codex alike (`wtroot.py root`); `.claude/worktrees/` and `.worktrees/` are read as legacy for one release, and `scripts/migrate-worktrees.sh` (dry run, then `--apply`) moves them, judging landed against the default branch and rewriting each moved ticket's `worktree:` line (T-0563, T-0569, T-0575). `migrate-0.23.sh` now calls it.
- Root `AGENTS.md` and the onboarding block name the worktree root and say that under Codex every lane step needs full access, not `workspace-write` (T-0564, T-0570).
- `lanes.py open` commits the ticket's `branch:` and `worktree:` record in main and never sweeps in a path that was already dirty (T-0599), and installs the Codex agents in a new lane when the main checkout has them (T-0598).

### Added

- `lanes.py finish <lane>`: record, verdict, commit, land, settle, close, lane removal and an optional `--backup` push in one rerunnable command (T-0594, T-0595).
- `plugin_min: X.Y.Z` in `.sdlc/config`: `dispatch.py prepare`, `run.sh`, `solo_run.py run` and `lanes.py open` refuse an older running plugin or an older installed hook plugin, naming the update command (T-0593, T-0596).
- `wtroot.py evidence <ticket>`: a user-cache folder for screenshots and other binaries; `tickets.py check` warns on tracked binaries under `.sdlc/` (T-0568).
- `lanes.py orphans` lists snapshot refs and dangling commits that hold unique work; `claim --handover` pins the branch as `refs/archive/<date>/<branch>` first (T-0580).

### Fixed

- Lane merges through `fanout.py land` resolve and regenerate `.sdlc/AGENTS.md`, `roadmap.md`, `notes.md` and the mailbox routers instead of stopping, and stage tracked files under an ignored mailbox (T-0565, T-0597).
- `fanout.py land` and `lanes.py close` carry the lane's `.sdlc/runtime/tasks/<ticket>/` records into main without overwriting newer ones (T-0566).
- `dispatch.py prepare --tree` no longer takes a lane's base from a solo record made in another tree (T-0578).
- `tickets.py close --reason` refuses a "landed" or "on main" claim that names no commit on the default branch; appended verifier notes are exempt (T-0579).
- Topic-layout repos: the onboarding block names `.sdlc/notes/notes.md` and `.sdlc/work/archive/`, and `tidy` archives there (T-0576, T-0585).
- Codex docs name the records dir for request files (T-0600).
- Sweeps and stray reports skip Codex and Claude Code host-owned worktrees (T-0564).

## [0.23.1] - 2026-10-15

Report: [docs/reports/2026-10-15-release-0-23-1.md](docs/reports/2026-10-15-release-0-23-1.md).

### Fixed

- Bare-clone repos (lanes beside a bare git dir, as in gen-ui-kit): the worktree root is `<bare parent>/lanes`, or a `worktree_root:` line in `.sdlc/config`, for `wtroot.py`, `lanes.py`, `fanout.py`, the tmp reaper and both role hooks, so nothing nests inside a lane; `migrate-0.23.sh` prints the root and "nothing to move" there (T-0561).
- Role sub-agents can no longer run Bash in the background or use Monitor, so they cannot go idle waiting for a notification that never reaches them; the main session and the conductor are unaffected (T-0562).
- A fanout close writes the real `base:` and `Commits:` into `## Outcome` for solo lanes, from the solo dispatch's `base_sha` (T-0559).
- `tickets.py close` moves `skips.md` into the records dir, so a closed ticket tracks only `handoff.md` (T-0560).
- `dispatch.py selftest` uses a private `TMPDIR`, so another run's scratch under `$TMPDIR/sdlc-lite/` cannot fail it (T-0558).
- Release CI uses actions/checkout and setup-node v7 (Node 24) and pins `ubuntu-24.04`.

## [0.23.0] - 2026-10-14

Report: [docs/reports/2026-10-14-release-0-23-0.md](docs/reports/2026-10-14-release-0-23-0.md).

### Added

- Records dir: role results, step dirs, attempts, dispatch files, `runs.jsonl`, `base-sha`, `red-checkpoint.jsonl` and `budget-ack.md` go to `.sdlc/runtime/tasks/<folder>/`, local and ignored; `order.py records-dir <task dir>` prints it (T-0540).
- `tickets.py close` appends a `## Outcome` (lane, verdict, verifier, base, changed, commits, checks, deviations, follow-ups) and gates on the newest verifier verdict; `--changed "<line>"` fills the changed line (T-0543).
- `tickets.py tidy [--apply]` moves loose top-level `.sdlc/` entries into `archive/`; `check` warns on them; `top_level_allow:` and `citation_skip:` config lines (T-0544, T-0535).
- `tickets.py claim <id> --by <agent>` and `release <id>`, with claim lint (T-0526); a `successor:` field, for which `check` prints the ready `close --reason` line once the successor is done (T-0528).
- `branch:` and `worktree:` ticket fields, written by `lanes.py open` and `tickets.py branch`, removed by `lanes.py close`; `lanes.py list --all` shows the newest verdict of verified, unmerged work (T-0530, T-0550).
- `scripts/migrate-0.23.sh`: a per-repo dry run, then `--apply`, that moves `.worktrees/` lanes to `.claude/worktrees/` and runs `tickets.py tidy` (T-0550).
- Hard gates: a third planner run on a ticket, and a plan with more steps than its level allows (L1 and L2 3, L3 6, L4 10, L5 15), stop until `--approved "<who: why>"` (T-0553).
- Wall-clock budgets per role level and per ticket in `dispatch.py`: `status` and `recover` flag a role past its budget, and `prepare` refuses the next role on a ticket past its budget until `--approved` (T-0555).
- `/sdlc-lite:fleet-doctor`: why runs are slow or stuck, with ranked resolutions carried out only on a yes (T-0552).
- `dispatch.py resume --limit <name>` for a sub-agent stopped by a spend or session limit; `prepare` prints a line when a role's model or effort changed since the last attempt (T-0537).
- Builder amend route: `steps.py amend` changes one criterion of an unbuilt step after a builder-reported plan defect; lint catches a criterion that needs a later step (T-0536).
- `check.sh --fast`, a quick tier for builders and CI; the full suite runs its selftests in parallel (T-0557).
- Release-only CI: `.github/workflows/release-check.yml` runs the fast tier and the packaging check on `v*` tags and manual dispatch only (T-0554).
- Writing rules for the handoff and its Outcome: `skills/handoff-format/references/writing-rules.md` (T-0529, T-0545).

### Changed

- A closed ticket's committed record is its `handoff.md` with the Outcome. The filer runs only when asked (`/file`, `close --filer`); `## Closed` is no longer written. Fanout carries records between worktrees by copy, and its close commit keeps only `handoff.md` in the closed folder (T-0539, T-0541, T-0542, T-0543).
- Cost, board, fleet, traces and budget readers read the records dir, and still read legacy in-folder records (T-0541).
- Every worktree lives under `<main checkout>/.claude/worktrees/`, role scratch under `$TMPDIR/sdlc-lite/`, each with an `.owner.json`; `lanes.py sweep` removes a dead owner's folder (T-0550).
- Builders run their step's own checks and the narrow suites they touch, not the full `check.sh` when a land gate runs it (T-0551).
- Heavy checks a role runs inside its lane go through `gate_lock.py` (T-0556).
- Role guidance: run each check as a plain command, never a built string through `bash -c`, `sh -c` or `eval` (T-0549); the solo brief needs the `Tree:` line and leaves the verifier to the parent (T-0550).
- A role's result header is added at record time, and cleanup under the role's tmp prefix is allowed (T-0538).
- Run records: a retry is named `-2` like the host names it, a filer with follow-ups is pruned, and an empty solo result is a failed run (T-0531).
- `prices.json` recalibrated for the model rows changed in 0.22.7 (T-0521).
- Live host check of the new model rows: `effort:` in agent front matter applies to sub-agent spawns and is ignored for a session agent (`--agent`), so the conductor and messenger `effort:` lines have no effect there (T-0522).

### Fixed

- The build base is taken from the tree the role builds in, also for `solo_run --cwd` and resumed lanes (T-0546).
- A role's Bash call that reads stdin no longer hangs the run: a hook closes stdin for role calls (T-0548).
- `check.sh` stays green inside a role run with in-flight attempt records under `.sdlc/runtime/tasks/` (T-0547).
- `steps.py split` lints each step alone, so a path an earlier step creates (`[creates: ...]`) is no plan defect (T-0533).
- Step tooling for long suites, close references and router links, the launcher and its root guard (T-0532, T-0527).

### Removed

- Side files in task folders: `process-deviations.md` (deviations are audit rows and Outcome lines), `refusals.jsonl` (a `## Plan review` line), and per-ticket dated reports (T-0543, T-0545).
