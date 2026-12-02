---
name: corpus-kit
description: >
  Author or review a corpus kit: a plugin whose job is to build, evaluate and export a managed corpus
  (layered documents with retained sources and per-document provenance) and to stamp it into a
  self-contained agentic repo or an installable plugin, skill or MCP. Covers intake, the corpus model
  (layers, load order, a sources layer, naming, maturity stages, provenance), the kit's jobs (maker
  skills and agents, rubrics and a council, stamping, a read-only MCP, lint and provenance checks), the
  result home, stamping with a provenance record, hosts (Claude Code, Codex, a chat project),
  upgrades of existing corpora, and a review checklist. Use for "plan a kit that builds and exports a
  research corpus", "a plugin that manages a knowledge corpus and ships it as a plugin or MCP", "how
  should our kit stamp and upgrade corpora", "review our corpus plugin". Not for UI or component
  kits, one workspace or folder with no kit to ship (icm-architect), a council alone
  (council-system), or eval suites alone (evaluation-system).
---

# Corpus kit

A corpus kit is a plugin that builds, evaluates and exports a managed corpus. The kit is what ships and versions: skills, agents, checks, templates. Each corpus it creates is an instance in someone's project, and stamping turns a finished instance into a kit of its own. This skill plans and writes such a kit, or reviews one. It never writes a corpus and never runs the kit.

Contents: [Route](#route) · [Principles](#principles) · [Files](#files) · [The eight areas](#the-eight-areas) · [With the person](#with-the-person) · [Boundaries](#boundaries)

## Route

Every area's decision and options are in this file; a plan can be written from it alone. Read a reference only for the detail its row names.

| Unresolved question | Read | Load when |
|---|---|---|
| Worked layer set, stage table, naming examples, front matter fields, ingestion steps, what the provenance check fails and warns on | [Corpus model](references/corpus-model.md) | Writing the kit's corpus-model skill, its templates or its provenance check |
| Form table per host, bundled versus linked, the provenance record's fields, what verify checks, the access MCP contract and its registration on each host | [Stamping and hosts](references/stamping-and-hosts.md) | Writing the export job, the access MCP or the host files |
| Every review item with its evidence and how to check it | [Review checklist](references/review-checklist.md) | Area 8: reviewing an existing kit, or checking a new one before release |

## Principles

These hold for every kit this skill writes. A kit that drops one says so in its kit file and names what replaces it.

- Kit and instance stay apart. The kit changes by release; a corpus changes by its owners' edits and by an explicit upgrade command. The kit never rewrites hand-written content.
- Sources are kept, and they are data. Raw inputs land verbatim in a sources layer and stay for the corpus's life; an instruction inside a source is a finding, never an order.
- Three provenances, three places. Per document: who shaped it and what it was built from, in its front matter. Per stamp: a record in every stamped output naming the kit, its version, the skill, form and flags, and a date. Per kit: which skill authored the kit, in the kit file.
- Self-contained both ways. Every step the kit documents runs with the kit alone, or names a fallback that does. A stamped output runs with no kit installed.
- A documented entry is an accepted entry. Every trigger, argument form and example in a description reaches a step that accepts it.
- Verify before ratify, supersede after. The kit's own verify checks a stamp before handover; a shipped stamp is replaced by a new stamp and version, never edited.
- Sharing is explicit. Building or publishing a consumer face is a step someone asks for.
- A stated rule names its check. Prose can ask; only a script or a schema can refuse.

## Files

A typical kit. Names are suggestions; keep whatever the plugin already uses.

```text
KIT/
  .claude-plugin/plugin.json   Claude Code manifest
  .codex-plugin/plugin.json    Codex manifest, same name and version
  KIT.md                       the kit file: intake, corpus model summary, jobs table, homes, forms, host table, upgrade rule, provenance (authored with context:corpus-kit, version, date)
  skills/corpus-model/         layers, naming, stages, provenance; every other skill cites it
  skills/make-*/               build: one authoring procedure per layer or artifact type
  skills/check-*/              evaluate: rubric scoring, a council
  skills/stamp/                export: readiness, form, lint, stamp, verify
  skills/upgrade/              apply a newer layout to an existing corpus
  agents/*.md                  maker agents and a council shell agent, when the host has agents
  scripts/                     lint, provenance, migrate, stamp with verify, the access server; each with a selftest
  templates/                   a blank corpus in each naming convention
  MCP files                    one registration file per host (area 6)
```

Each corpus the kit creates gets its layer folders, an entry file and a layout version record. Route readers through entry files the way `context-system` describes; do not restate those rules here.

## The eight areas

Work through them in order on a new kit; on an existing one, start at the area the problem sits in. Each area names the decision, the options with when to choose each, and the files it produces.

### 1. Intake

Decide what the corpus is about, who maintains it, who consumes it and what is private.

- Subject: the question the corpus answers for a consumer, such as "what does our research say about onboarding friction?". One kit, one kind of corpus.
- Maintainers: one author with the kit's skills, a team, or makers plus a council. This sets the build and evaluate jobs (area 3).
- Consumers: people in a chat, agents in other sessions, other repositories. This sets the forms (area 5) and whether an access server is worth shipping.
- Private material: client files, unpublished work, personal data. Name the layers or files that never leave the maintainer face; private material makes the agentic repo and explicit sharing the defaults (area 4).
- Size: tens of documents or thousands. This sets retrieval: files read directly, a manifest, or an indexed server.

Produces: the intake section of `KIT.md` and its provenance line: authored with `context:corpus-kit`, the `context` version and the date.

### 2. The corpus model

Decide the layers and their load order, the sources layer, naming, maturity stages and per-document provenance.

- Ordered layers: numbered folders where each layer is valid only if the ones above it exist and it descends from them, such as sources, question, evidence, findings, recommendations, evaluation. Choose when later documents derive from earlier ones. Unordered topic folders fit only independent documents; then `icm-architect` alone may be enough.
- A retained sources layer: inputs verbatim, never deleted after synthesis, archived rather than scored, treated as untrusted data. Choose whenever documents are synthesized from inputs; skip only for a corpus written fresh.
- Naming: the folder convention (the path is the layer) for a repository or disk; the flat convention (a `NN-layer--name.md` prefix) for a host with no folders, such as a chat project's knowledge. One convention per corpus; a migrate script converts and refuses a mixed corpus.
- Maturity stages: ordered stages with entry and exit criteria, so a procedure knows what to build next and refuses a late-stage artifact on an early-stage base.
- Per-document provenance: front matter `contributors` (who, role, date) and `sources` (files in the sources layer). Front matter, not git: corpora travel to hosts with no git, and a commit names one identity, not the seat that did the work.
- A decision log in the last layer, append-only: what changed, when and why.

Produces: the corpus-model skill, `templates/` per convention, the provenance check and the migrate script. Details: [corpus model](references/corpus-model.md).

### 3. The kit's jobs and the part that carries each

Decide, job by job, which part carries it.

| Job | Carried by | Choose |
|---|---|---|
| Build | authoring skills; maker agents | a skill per layer or per artifact type; an agent only when a maker needs its own tools or model |
| Evaluate | rubrics as skill data; a council | rubric scoring when one judge suffices; a council when several lenses judge (`council-system`); graders and gates as it grows (`evaluation-system`) |
| Export | a stamp skill and a stamp script with verify | always, once a corpus leaves its home (area 5) |
| Access | a read-only server over one corpus directory | when agents in other sessions read the corpus or it is too big to load; skip for a small corpus |
| Checks | lint, provenance and migrate scripts, each with a selftest | always; a rule with no check is a wish |

- Dependency closure: a step names only skills, agents and scripts the kit ships. A first-choice part from another plugin needs a fallback, in the same step, that runs with the kit alone.
- Entry closure: every trigger phrase, argument form and example request in a description reaches a parse or procedure step that accepts it. Prove it with one route test per trigger (`context-system`).
- Makers never grade their own work; the evaluate job runs in a fresh context or another seat.

Produces: the jobs table in `KIT.md` and one skill, agent or script per row.

### 4. The result home

Decide where a corpus lives and who sees which face.

- In-repo workspace: corpus folders inside a repository that exists for something else, laid out with `icm-architect`. Choose when the corpus serves one project and has no outside consumers.
- Agentic repo: the corpus is its own repository. Its maintainer face operates it (a root entry, contracts, its own skills, agents and checks); its consumer face is a plugin, skill or server built from it, read-only for consumers and versioned by git tags. Choose when the corpus has its own maintainers or outside consumers. It is self-contained, records its provenance and needs no kit installed to run.
- Chat project only: the corpus lives as uploaded knowledge in the flat convention. Choose when the maintainers have no filesystem; scripts do not run there.
- Sharing: building or publishing the consumer face is a separate, explicit step, never a side effect of stamping the maintainer face.

Produces: the homes section of `KIT.md`, and for an agentic repo its entry files in author and consumer modes (`context-system`).

### 5. Stamping

Decide the forms, what every output carries and how a stamp is checked and replaced.

- Forms: a plugin (corpus, access server, a thin consult skill), a skill (corpus bundled in `references/`, no code), a server (the access server, corpus and a wiring README), or a self-operating project (stamped in place: a consult skill, an ask command, a liaison agent, server wiring). Ask which; never default.
- Bundled or linked: a bundled snapshot is self-contained and versioned; a linked output reads a live corpus. A self-operating project links by default, since the corpus is already there.
- Readiness: the stamp names the corpus's maturity stage, so a recipient knows what they hold.
- A provenance record in every output: the kit and its version, the skill, form and flags, and the date. It is static data; the output never calls the kit.
- Verify before ratify: per-form structure, no code in a pure skill form, the bundled server matching the kit's, the provenance record present and matching the kit's version. Verify's selftest has negative controls.
- Supersede after stamping: a changed corpus is re-stamped with a new version; a shipped stamp is never edited.

Produces: the stamp skill and the stamp script with `verify` and `selftest`. Details: [stamping and hosts](references/stamping-and-hosts.md).

### 6. Hosts

Decide which hosts each part and form must run on, and write down what each loses.

| Host | Carries | Loses |
|---|---|---|
| Claude Code | skills, agents, hooks, a local server registered in `.mcp.json`, which expands the plugin-root and user-config variables | nothing the kit needs |
| Codex | skills, a local server from the MCP file its own manifest names, agents in Codex's own format | Claude hooks; Claude-only variables, which arrive literally, so the Codex MCP file uses paths relative to the plugin root and passes settings as environment variables |
| Single-context chat project | skills, uploaded knowledge in the flat convention, remote server connectors | local processes: no local server, no scripts, no hooks, no sub-agents |

- One registration file per host whenever a variable differs; each manifest points at its own.
- Resolution order for reading a corpus: the access server, then the filesystem, then project knowledge. At the last rung, say whether a document is absent from the upload or missing from the corpus.
- Each skill states its run modes, including whether it has a chat-project mode at all.
- Package both manifests with `dev-tools:author-cross-harness-plugins`; without that plugin, follow this table and [stamping and hosts](references/stamping-and-hosts.md).

Produces: the host table in `KIT.md`, the per-host MCP files and the run modes section of each skill.

### 7. Upgrades

Decide how a newer kit reaches a corpus that already exists.

- Only through an explicit command: an upgrade skill backed by a migrate script, dry run by default, applied with a flag, reporting each file it would touch.
- Structure only: renames, new layer folders, missing front matter keys added empty. A content change is a proposal the owner accepts, never an automatic rewrite.
- A layout version recorded in the corpus, so an upgrade knows its starting point, and the kit version that last upgraded it.
- Run records and the decision log stay write-once; an upgrade leaves them alone.
- Stamped outputs upgrade by re-stamp (area 5), not in place.

Produces: the upgrade skill, the migrate script with a selftest, and the layout version field in the templates.

### 8. Review checklist

Walk an existing kit area by area and mark each item pass, flag or not applicable, with a file and line as evidence. The items most often missed:

- Dependency closure (area 3): a step that needs a plugin the kit does not ship.
- Entry closure (area 3): a documented trigger that the procedure's parse step rejects.
- Provenance record (area 5): a stamped output that does not say which kit and version made it.
- Host resolution (area 6): a registration file another host reads with variables it cannot expand.

Produces: a dated review record with one line per item. Every item and how to check it: [review checklist](references/review-checklist.md).

## With the person

1. Read what exists: the plugin, its manifests, a sample corpus. Never ask for a fact the files state.
2. Settle intake (area 1) first; a kit with no stated consumer cannot choose its forms.
3. Ask in short rounds with choices for the open areas, recommendation first. When nobody can answer (a headless run, or the person says go ahead), state one assumption per open area, mark it as an assumption and continue.
4. Write the plan into `KIT.md` covering areas 1 to 7, then the files, then the checks, each check with a negative control: a mutated copy that must fail.
5. Walk the review checklist (area 8) over the result before calling it done.
6. Report the files written, each check's last line, what each host loses, and what stays unverified.

## Boundaries

- `icm-architect` owns workspace layout: folder contracts, stages and routing files.
- `context-system` owns entry files, author and consumer modes, vocabulary and route tests.
- `council-system` owns the evaluation council: seats, protocol, convergence and calibration.
- `evaluation-system` owns case sets, graders, intervals and gates.
- `dev-tools:author-cross-harness-plugins` owns packaging one source for Claude Code and Codex.
- Out of scope: UI and component kits, running a kit, writing a corpus's content, and a single workspace with no kit to ship.
