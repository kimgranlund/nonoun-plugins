# Repository onboarding: entry files and docs layout

Status: implemented v0.7. Recorded: 2026-09-29. T-0160 implements it in `plugins/sdlc/scripts/onboard.py` and the `onboard` skill. Ticket: T-0160. Amended 2026-12-02 by T-0920 for folder contracts: a declared repo gets `CONTEXT.md` files from the v2 template set, and an undeclared repo keeps the 1.0.21 files as the frozen v1 set ([migration design](icm-layout.md)).

This document covers setup. [Document reorganization](../../planning/repo-onboarding/reorganization.md) covers moving existing files. Host loading behavior is described in the [layered context reference](../../references/layered-context-pattern.md). Evidence is in the [first review](../../reports/repo-onboarding-design-review.md), the [second review](../../reports/repo-onboarding-design-review-2.md), the [third review](../../reports/repo-onboarding-design-review-3.md), and the [loading probe](../../reports/nested-entry-file-loading.md).

## Problem

SDLC on Claude Code has no setup step. The runner and ticket scripts create `.sdlc/` when they first need it, and nothing else is prepared. Codex has an opt-in install (`codex_roles.py install`) that writes managed agent files with an ownership receipt, but it prepares agents and not project context. A repository that starts using SDLC therefore has:

- No guaranteed root entry file, so a role has no stated route into the project.
- No instructions explaining how `docs/` and `.sdlc/` are managed.
- No stated home per document type.

[Context system](../../../plugins/context/skills/context-system/SKILL.md) already defines the navigation model: small entry points that link to durable contracts and evidence. This proposal applies that model at the moment a repository adopts SDLC.

## Decisions

| Decision | Choice | Reason |
| --- | --- | --- |
| Owner | A new SDLC skill named `onboard` | Progressive Context is an authoring skill with no runtime and no prescribed folder tree. Setup is execution work. |
| Navigation model | Progressive Context, with ICM folder contracts under `docs/` in a declared repo | Progressive Context is this repository's own model. A folder contract (`CONTEXT.md`) is the ICM form of a folder's routing and rules file; [the migration design](icm-layout.md) moves `docs/` to it. ICM is not a dependency. |
| Entry file name | `AGENTS.md` at the root. Under `docs/`, `CONTEXT.md` in a declared repo, `AGENTS.md` beside a `CLAUDE.md` stub otherwise | Progressive Context names `AGENTS.md` as the root instruction and navigation entry point. No host loads a nested `CONTEXT.md`, so it needs no stub, and the root route reaches it on every host. |
| Declared repo | `docs/layout.md` lists `- CONTEXT.md` under `## Folder contracts`. `setup --init` writes that line into the layout it creates in a new repo | A repo onboarded with 1.0.21 keeps its layout and its files until the maintainer moves it. |
| Guidance for `.sdlc/` | In the root entry. No `.sdlc/AGENTS.md` | SDLC tells a project to ignore `.sdlc/` in Git by default, so a file there is local and a link to it breaks in a fresh clone. |
| Existing `README.md` indexes | Kept in place | The entry file links to an index that already owns the folder's contents. |
| Docs layout | Opinionated default that a repository can override | A default removes a decision for new repositories. An existing coherent layout is kept. |
| Layout location | Its own file, `docs/layout.md` | A script parses it, so it needs a strict format. Keeping it apart leaves the entry file short and lets setup create it when it is missing. |
| Number prefixes | Optional, order only | A number can order documents or stages. It never stores maturity. |
| Monorepos | Out of scope for version 1 | One root, one `docs/`, one `.sdlc/`. |
| How roles reach entries | The planner names them per step | The hosts load nested entries differently, so roles cannot depend on host loading. Ticket T-0162. |
| Who writes | One script, `scripts/onboard.py`, writes every file | All output is deterministic and testable. The model fills nothing in. |
| Git | Required | Setup stops outside a Git work tree, because tracked files and ignore rules define what it sees. |

## Files

| File | Set | Managed block | Starter text |
| --- | --- | --- | --- |
| Root `AGENTS.md` | v1 or v2 | Link to `docs/AGENTS.md` (v1) or `docs/CONTEXT.md` (v2), the guidance for work records, and the rule that plan, build, and verify work runs through SDLC | Headings for project description, shared rules, and checks |
| Root `CLAUDE.md` | v1, every repo | `@AGENTS.md` | None |
| `docs/AGENTS.md` | v1 | How to add a document, and links to topics, homes, and loose documents | None |
| `docs/CLAUDE.md` | v1 | `@AGENTS.md` | None |
| `docs/CONTEXT.md` | v2 | The `docs/AGENTS.md` block, with step 3 naming the folder's `CONTEXT.md` | None |
| `docs/layout.md` | both | None. The repository owns the whole file. The upsert table does not apply to it | The default layout and frozen paths; in a new repo, also `## Folder contracts` |
| `docs/<topic>/AGENTS.md` | v1 | Link to each document in the topic | A placeholder line for what the topic covers |
| `docs/<topic>/CLAUDE.md` | v1 | `@AGENTS.md` | None |
| `docs/<folder>/CONTEXT.md`, hub | v2 | Link to each child folder's contract and each document | A placeholder line for what the folder holds and never holds |
| `docs/<folder>/CONTEXT.md`, working | v2 | Link to each document | One job, `## Reads`, `## Writes`, and `## Check` placeholders |

An undeclared repo gets the v1 rows, which are the 1.0.21 files byte for byte, stamps included. A declared repo gets the v2 rows and the root `CLAUDE.md`, and no stub under `docs/`. A folder is a hub when its Contents links a child folder's contract, and a working folder otherwise. The root block links `docs/CONTEXT.md`, stamped v2, in a declared repo only: an undeclared repo keeps the v1 root block even when it holds a `docs/CONTEXT.md`. A repo with no `docs/layout.md` is new, and `setup --init` declares it, unless it was set up with the v1 set (it has a `docs/AGENTS.md` or a v1 root block): that repo gets the undeclared layout back.

An entry file has up to two parts. The managed block belongs to the skill and is replaced on update. Starter text is written once when the skill creates the file. After that the repository owns it and the skill never changes it. The skill never adds starter text to a file that already exists.

The template text is in [Templates](#templates).

### Definitions

- A home is a folder that `docs/layout.md` lists under `## Homes`.
- A topic is a folder directly under `docs/` that is not a home and is not matched by a frozen path.
- A document is a tracked Markdown file other than `AGENTS.md`, `CLAUDE.md`, `CONTEXT.md`, `README.md`, and `docs/layout.md`.
- A loose document is a document directly in `docs/`.
- A topic's documents are counted through all its subfolders. A topic gets an entry once it holds two or more documents: an entry file and a stub, or a `CONTEXT.md` in a declared repo. A topic with one document is linked from the docs entry directly.
- When a topic has a `README.md`, the topic entry links to it first.
- A home, and a topic folder directly under a home, gets an entry once it holds two or more documents (T-0242; the homes are the nine of [the docs schema](../../planning/docs-schema/design.md) plus `goals/` and `kpi/` from [goals and KPIs](goals-and-kpi.md), and `work/` from T-0634). The `work/` home never gets one from setup: `tickets.py` writes its entry. The docs entry links to the home's `README.md` when it exists, to its entry when it has one, and names the folder otherwise. A report's evidence folder never gets one. A home entry lists at most 20 documents and then counts the rest.
- Setup writes nothing inside a folder that a frozen path matches.
- Setup never deletes a file. An entry stays when its topic later falls to one document.
- Setup creates no empty folders.

### Rules

- A parent entry links each child entry with an ordinary Markdown link. A link to a folder under `docs/` names the file that exists or that setup writes: `CONTEXT.md` in a declared repo or where one exists, `AGENTS.md` otherwise. The root block's link to the docs entry follows the declaration alone.
- The only `@` import is `@AGENTS.md` for the file in the same folder. A parent never imports a child, because the import loads at once and pulls every child into context. Nothing imports a `CONTEXT.md`, and no stub sits beside one.
- In a `CONTEXT.md` the managed Contents block sits last. Every hand-written section sits above it.
- Nested entries narrow the root rules and never contradict them. How a host settles a conflict is untested.
- Size targets are 60 lines for the root entry and the docs entry (`docs/AGENTS.md` or `docs/CONTEXT.md`) and 30 lines for a nested one. The skill reports a file over target and never trims it. These are starting values. This repository's own root entry is 70 lines.

### How roles reach an entry

Claude Code loads a nested `AGENTS.md` only through an `@` import in a `CLAUDE.md` that is itself loaded. Codex loads entries from the repository root down to its working directory, and SDLC roles start at the root. Host loading therefore cannot be the mechanism for roles.

- For each plan step, the planner names the nearest entry file above each file the step changes. The list reaches the step handoff, and the role reads those files. Details are in ticket T-0162, and the [entry files live run](../../reports/entry-files-live-run.md) shows it on both hosts.
- In an undeclared repo, a Claude Code role that reads a file in a `docs/` folder also gets that folder's entry through the stub. The entry is then in context twice. The cost is accepted. In the probe, a run with two 25-line entries used about 1,600 more input tokens on Claude Code and about 1,800 more on Codex. The probe report notes that the difference is not purely the entry files, which by size alone are about 430 tokens each.
- In an undeclared repo, the stubs in `docs/` serve interactive sessions, which have no handoff.
- No host loads a `CONTEXT.md` on a read beside it, and Codex injects neither `CLAUDE.md` nor `CONTEXT.md` (probes in [the migration design](icm-layout.md#what-stops-loading)). In a declared repo a folder contract reaches an agent three ways, all host-neutral: the root block's route to `docs/CONTEXT.md`, each hub's Contents linking its children, and the planner's `### Read first`. An interactive session loses the auto-load of the folder's entry that the stub gave.

## Commands

| Command | Effect |
| --- | --- |
| `onboard.py setup --dry-run` | Prints the diff of every change and writes nothing. |
| `onboard.py setup [--force]` | Writes the changes. Without `--init` it refreshes only the managed blocks files already hold (rows 4 with `--force` and 6) and lists on stderr each file `--init` would create or append to. |
| `onboard.py setup --init [--force] [--local] [--mode factory\|hybrid\|live]` | Also creates missing files (row 1, `docs/layout.md`, which in a new repo declares `## Folder contracts`, so the v2 set is written; T-0920) and appends to unmanaged ones (row 8), creates `.sdlc/config` as `work_root: docs/tickets` in a new repo with no config file (T-0857, was `ticket_root: tickets` under T-0814; `tickets.new_repo`), so the root block names `docs/tickets/` and `docs/layout.md` and the docs entry name the work home `tickets/` (an existing `.sdlc/config` is never changed), and declares `"agent": "sdlc:factory"` in `.claude/settings.json` (`--local`: `.claude/settings.local.json`), keeping every other key and any `agent` value already set (T-0813). `--mode hybrid` or `--mode live` declares `sdlc:hybrid` or `sdlc:live` instead; an unknown mode is refused before any write, and a kept agent's line says `--mode` did not apply (T-0816). `check` reports the declaration as `current` (any of the three, naming the mode on stderr), `other`, `malformed` or `missing` without changing its exit code. |
| `onboard.py check` | Reports the state of each file and writes nothing. |

The skill runs the dry run, shows the diff, asks the user once, and then runs setup.

Setup and check parse `docs/layout.md` when it exists, to tell topics from homes, to find frozen paths, and to see whether the repo is declared. On a parse error they stop, name the file and line number, and write nothing.

## Upsert behavior

The script decides per file, in this order. The first row that matches applies. `docs/layout.md` is outside this table: setup with `--init` creates it when it is missing and never touches it otherwise. Rows 1 and 8 apply only with `--init`.

| # | State | Action |
| --- | --- | --- |
| 1 | File missing | Create it with the managed block and the starter text. |
| 2 | Markers are malformed | Write nothing to this file and report it. |
| 3 | Block present, version newer than the plugin's | No change. Report it. |
| 4 | Block present, text edited by hand | No change. Report it. `--force` replaces it. |
| 5 | Block present, text equals the current template | No change. |
| 6 | Block present, anything else | Replace the text between the markers with the current template. |
| 7 | No block, template is the import only, file already has the import | No change. |
| 8 | No block | Append the full managed block. Existing content stays byte-identical. |

Definitions for the table:

- A marker is a whole line outside any code fence. A marker line inside a code fence is ordinary text.
- Markers are malformed when a start marker has no end marker after it, an end marker has no start marker before it, or the file has more than one block.
- The start marker is `<!-- sdlc:managed:start v<N> sha256:<H> -->` and the end marker is `<!-- sdlc:managed:end -->`.
- `<N>` is the version of the template set the file belongs to. The v1 set is the 1.0.21 set, frozen; `tickets.py` also stamps its router blocks v1. The v2 set is the folder-contract set: the root block linking `docs/CONTEXT.md` and the `CONTEXT.md` shapes. A later change bumps only the set it changes. Row 3 compares a block's version with the version of the template the file renders, so a host on an older plugin leaves a v2 block alone.
- The block text is the bytes strictly between the two marker lines, with line endings normalized to LF. The marker lines are not part of it, so the hash is computed before the start marker is written.
- `<H>` is the first 12 hex characters of the SHA-256 of the block text as the skill wrote it.
- A block is edited by hand when the hash of its current text differs from `<H>`.
- A file has the import when a line outside any code fence, with trailing whitespace removed, is exactly `@AGENTS.md` or `@./AGENTS.md`.
- Row 8 can repeat a link the file already has elsewhere. That is accepted, because detecting an equivalent link in free text is unreliable.

Every change is shown as a diff before it is written. A second run in a row matches row 5 or row 7 for every file and changes nothing.

Check mode writes nothing. It reports each file as current (rows 5 and 7), stale (row 6), edited (row 4), newer (row 3), malformed (row 2), missing (row 1), or unmanaged (row 8). For `docs/layout.md` it reports only present or missing. It exits nonzero when any file is not current or present. The markers and the hash are the ownership record. There is no separate receipt file.

## Default docs layout

In a declared repo each `AGENTS.md` below becomes a `CONTEXT.md` and no `CLAUDE.md` is written.

```text
docs/
  AGENTS.md        entry: how to add a document, links to topics
  CLAUDE.md        @AGENTS.md
  layout.md        homes and frozen paths, parsed by the script
  <topic>/         one folder per concept the project reasons about
    AGENTS.md      entry, once the topic has two or more documents
    CLAUDE.md      @AGENTS.md
    design.md      approach, interfaces, rejected alternatives
    decisions/     one file per decision
  guides/          how to operate, release, and repair
  references/      stable lookup material
  reports/         dated evidence: benchmarks, validation runs, assessments
```

| Document type | Home |
| --- | --- |
| Design or specification | `docs/<topic>/` |
| Decision record | `docs/<topic>/decisions/` |
| Operating procedure | `docs/guides/` |
| Lookup material | `docs/references/` |
| Dated result or assessment | `docs/reports/` for new records, unless it sits beside the contract it assesses |
| Capability contract | Wherever its owner keeps it, often beside the implementation. The topic entry links to it. |

The `docs/reports/` home is a default of this skill. Progressive Context does not require it and allows a directory to hold a contract, its implementation, and its evidence together. What Progressive Context does require is one authoritative location per fact, so a record has one home and other places link to it.

A contract is not required per topic. One capability can span several topics and one topic can hold several capabilities. A contract keeps a stable ID, so its path is a locator and not its identity.

### Override

The layout a repository uses is whatever its `docs/layout.md` says. The repository edits that file freely, and the skill never changes it after creating it.

### Layout file

`docs/layout.md` has two sections that the script parses. Inside a section, a line is a list line when its first character after optional spaces is `-`, `*`, or `+`. Every list line must fit one of the forms below. Any other line is ignored, so the file can hold explanatory text.

```text
## Homes
- `<home>/`
- `<home>/` takes `<glob>`, `<glob>`

## Frozen paths
- `<glob>`

## Folder contracts
- CONTEXT.md
```

`## Folder contracts` is optional. Its one valid line is `- CONTEXT.md`, with or without backticks, and it makes the repo declared. An older parser skips the section.

| Element | Meaning |
| --- | --- |
| `<home>/` | A folder path relative to `docs/`, ending in a slash. |
| `<glob>` under Homes | A pattern matched against a document's path relative to `docs/`. `*` matches within one path segment and `**` matches across segments. A pattern without a slash matches the file name in any folder. Setup ignores these globs. They are for document reorganization. |
| `<glob>` under Frozen paths | A pattern matched against a path relative to the repository root. A pattern ending in a slash matches everything under that folder. |

The script stops, writing nothing, and names the file and line number when:

- Either section heading is missing or appears twice.
- A list line does not fit the forms above, including a `## Folder contracts` line that names another file.
- The same home is listed twice.

An empty section is valid.

### Number prefixes

An `NN-` prefix is optional and expresses order only. It may be used for:

- Documents in a topic that have a real reading order, as in `docs/specs/generative-constructs/`.
- Stage folders in a reusable workflow definition, following the optional [workflow stage guidance](../../../plugins/context/skills/context-system/references/routing/earlier/workflow-stages.md).

A number never expresses maturity or status. Whether a capability is intended, implemented, or accepted is derived from its contract and evidence, and a folder name that stored that claim would go stale when the code or criteria change. A document does not move between numbered folders as its state changes. The one status-triggered move the docs schema allows is a planning document that has been superseded, which moves to `archive/` ([docs schema](../../planning/docs-schema/design.md), Planning versus specs).

Inserting an item into a numbered sequence renames the items after it. That is a move, so it follows [document reorganization](../../planning/repo-onboarding/reorganization.md).

## Relationship to Progressive Context

Progressive Context stays domain-neutral and keeps its rule against a prescribed folder tree. The default layout belongs to the SDLC skill.

T-0160 adds one sentence to the Progressive Context SDLC integration reference. The sentence names the `onboard` skill. It does not link to it by path, because an installed plugin may not have its peer at a known relative path.

The skill creates routes and homes for documents. It creates no contracts, assessments, or lifecycle states.

## Role routing

A consumer factory on 0.18.0 replaced SDLC roles with other plugins' agents for a full day (ticket T-0165). The factory contract now forbids that. A session that is not the factory has no such contract, so the root managed block carries the same rule to every session in the repository.

## Validation required before shipping

Existing checks to run, which carry their own controls: the packaging check, the role and skill contract check, generated Codex agent parity, and the Progressive Context skill validation for the one-sentence edit.

New gates. Each tests the skill's own output and needs a positive case and an observed negative control in the script's selftest, except the live run.

| Gate | Positive case | Negative control |
| --- | --- | --- |
| Create | In an empty fixture, every file in the Files table that applies is created with its block and starter text. | A fixture where `docs/` is a regular file makes the run exit nonzero and leaves the fixture unchanged. |
| Preserve | A file with user content gains a block, and the bytes outside the markers are identical. | A template variant that writes outside the markers makes the selftest fail. |
| Idempotence | A second run produces no diff. | A template variant that embeds a run counter makes the selftest fail. |
| Row order | One fixture per row of the upsert table produces that row's action. | A script variant with rows 4 and 6 swapped makes the selftest fail. |
| Import detection | `@AGENTS.md` and `@./AGENTS.md` lines count as the import, and an import inside a code fence does not. | A script variant that skips the code fence rule makes the selftest fail. |
| Layout parsing | A valid file parses into homes and frozen patterns. | A list line without backticks, a duplicate heading, and a home listed twice each stop the script with the line number. |
| Malformed markers | A well-formed block is replaced. | A start marker with no end marker leaves the file byte-identical and is reported. |
| Check mode | A current fixture exits zero. | A stale, an edited, a missing, and an unmanaged fixture each exit nonzero with the matching label. |
| Live run | In a throwaway project on Claude Code and on Codex, after setup, a session started at the root with tools disabled reports the visible marker line of the root managed block. | The same project with the root managed block deleted does not report it. |

The live run reads a visible line and not the marker comments, because Claude Code removes HTML comments from entry files before the model sees them. Codex does not. The Codex live run is a plain session, so it needs only a model the account accepts.

## Unverified assumptions

- The token cost of nested entries in a real role run, which has more turns than the probe.
- An installed plugin can read its own template version at run time on both hosts.
- How either host settles a conflict between a nested rule and a root rule.
- Whether Claude Code removes a duplicate when the same file is imported twice.

## Templates

Text in angle brackets is filled in by the script. Everything outside the markers is starter text. `<N>` and `<H>` are defined under Upsert behavior.

Root `AGENTS.md`:

```markdown
# <repository folder name>

## What this repository is

## Shared rules

## Checks

<!-- sdlc:managed:start v<N> sha256:<H> -->
## Documents

Read [the docs entry](docs/AGENTS.md) before adding or moving a document.

Managed by SDLC onboard, template <N>.

## Work records

`.sdlc/` holds SDLC tickets, plans, and run records.

- Pick the lane first with `steps.py lane <task dir>` (in the plugin's `scripts/` folder): `solo` is the default for ticket levels L1 and L2, `/sdlc:fix` runs only when asked or when the lane script prints `fix`, and the full chain (`/sdlc:chain`) needs a stated reason (an L4 or L5 step, a merge step, or cross-cutting scope). Roles launch with `run.sh`. Do not spawn another plugin's builder, planner, or reviewer agent in their place.
- Worktrees: lanes live in `../<repo>.worktrees/` (`wtroot.py root`, in the plugin's `scripts/` folder). Lane open, the solo and verifier runs in a lane, land and close write `.git` or the lane tree outside the checkout, so under Codex run them with full access, not the `workspace-write` sandbox.
- Several hosts in one repo (Claude Code, Codex, Pi): one factory writes main; a worker writes only its locked lane, commits nothing, and runs `lanes.py ready` when done (the Lanes section of the plugin's `AGENTS.md`).
- Handoff files follow the `sdlc:handoff-format` skill.
- Tickets are created, closed, and archived through the `sdlc:ticket` skill.
- `.sdlc/roadmap.md` is generated. Do not edit it by hand.
- `.sdlc/messages/` is a local mailbox. Never commit it; a `.gitignore` line for it is advised.
- Do not move or rewrite a finished run record.
<!-- sdlc:managed:end -->
```

`CLAUDE.md`, at the root, in `docs/`, and in a topic that has an entry:

```markdown
<!-- sdlc:managed:start v<N> sha256:<H> -->
@AGENTS.md
<!-- sdlc:managed:end -->
```

`docs/AGENTS.md` and `docs/layout.md`: since T-0242 the text is `DOCS_AGENTS_TEMPLATE` and `LAYOUT_TEMPLATE` in `plugins/sdlc/scripts/onboard.py`, defined by [the docs schema](../../planning/docs-schema/design.md) (`work/`, the nine homes, `goals/` and `kpi/`, the decision list, `## Kinds`, `## Decide`, and an empty `## Legacy`). The `docs/AGENTS.md` block ends with the same `## Contents` placeholders as before; `docs/layout.md` is written only when the file is missing.

The `work/` home (T-0634) holds work records, not documents: ticket and task folders (`NNNN-slug/handoff.md`, dot-renamed in place on close) and the UPPERCASE singletons `ROADMAP.md` and `NOTES.md`, all written by `tickets.py`. It is the first home in the `docs/AGENTS.md` table and the first line of Which home and `## Decide`, and its Kinds row names `tickets.py` as writer and owner. It is used when `.sdlc/config` sets `work_root: docs/work`; without that line the records stay in `.sdlc/`. `docs_check.py` skips D-7, D-9, D-12 and B-1a there and applies the record rule B-2a instead, so a ticket folder, a role-result retry file and the two singletons pass and any other loose file is flagged. Under that line `tickets.py roadmap` (and every command that regenerates the roadmap) also writes the work root's own entry pair: `docs/work/AGENTS.md`, a managed block saying the folder is the work root, naming `ROADMAP.md` and `NOTES.md`, and linking `.sdlc/AGENTS.md` for how to create, claim, and close a ticket, and `docs/work/CLAUDE.md`, which is `@AGENTS.md` (T-0625). The router `.sdlc/AGENTS.md` stays in `.sdlc/` and names `docs/work/` as the ticket folder home.

`docs/<topic>/AGENTS.md`:

This `## Contents` list is the folder's index (T-0620): onboard writes and refreshes it, and there is no separate master file beside `AGENTS.md`.

```markdown
# <topic folder name>

Describe what this topic covers.

<!-- sdlc:managed:start v<N> sha256:<H> -->
## Contents

<a link to README.md when it exists, then one link per document>
<!-- sdlc:managed:end -->
```

### v2 folder-contract set (T-0920)

A declared repo renders these. Root `AGENTS.md` is the v1 root template with one line changed:

```markdown
Read [the docs contract](docs/CONTEXT.md) before adding or moving a document.
```

`docs/CONTEXT.md` is `DOCS_CONTEXT_TEMPLATE` in `onboard.py`: the `docs/AGENTS.md` block with step 3 reading "When its folder has a `CONTEXT.md`, add a link to it there, outside the generated managed block, since a hand edit inside the block fails its stamp. When the folder has none, the onboard setup lists it in the Contents of `docs/CONTEXT.md`."

Hub `docs/<folder>/CONTEXT.md`, for a folder whose Contents links a child folder's contract (the links list child contracts first, then documents):

```markdown
# <folder name>

Say what this folder holds and what it never holds.

<!-- sdlc:managed:start v<N> sha256:<H> -->
## Contents

<a link to README.md when it exists, then one link per document>
<!-- sdlc:managed:end -->
```

Working `docs/<folder>/CONTEXT.md`, for every other folder with an entry:

```markdown
# <folder name>

One job: say in one sentence the subject these documents specify.

## Reads

- Name the contracts a change here follows, as paths.

## Writes

- Name the documents that belong here and their naming, and where other documents go.

## Check

- `python3 <plugin-root>/scripts/docs_check.py`

<!-- sdlc:managed:start v<N> sha256:<H> -->
## Contents

<a link to README.md when it exists, then one link per document>
<!-- sdlc:managed:end -->
```

The text above the block is starter text, written once on create. `<plugin-root>` stays as written for the repository to fill in.
