# Systems taxonomy: parts, arrangements, kits and instances

Vocabulary, 2026-12-02, recorded at the maintainer's request. Use these words when you design, review or place a skill, agent, script or plugin in this marketplace.

Skills and agents are parts: things a host loads or runs. A corpus workspace and a council are arrangements of parts. An arrangement answers two independent questions: how the actors coordinate, and where the results live. A third line separates what a plugin ships (the kit) from what running it creates in a user's project (the instance). Skills whose output is a system are authoring skills, and the general ones live in `context`.

## 1. Parts

A part is something a host loads or runs.

| Part | What it is | Examples |
|---|---|---|
| Skill | Knowledge or a procedure, loaded when needed | `design:ui-colors`, `design:ui-geometry`, `brand-design:brand-methodology-rules` |
| Agent | A seat: a role with tools, a model and a prompt, run as a session or dispatched | `sdlc:factory` (session), `brand-design:brand-judge` (dispatched critic) |
| Data | Content a part reads, never instructions | `roster.md` and the critic persona files in `brand-design`, color tokens, a brand corpus |
| Check | A script or hook that enforces a rule whatever the model decides | `roster_check.py`, `scripts/check-packaging.py`, `rsi`'s `deny_lateral.py` |
| Access | A server that serves data on request | the `brand-corpus` MCP |

A persona is data, not an agent: one shell agent runs every persona, so tools, model and rules stay in one place (`docs/specs/council/engine.md`, `brand-design`'s `check-brand-council`).

## 2. Arrangements

An arrangement composes parts. It answers two questions, and the answers are independent.

**How do the actors coordinate?**

| Pattern | Shape | Example |
|---|---|---|
| One session | A person and one agent, live | `sdlc:live`, most `design` and `context` skills |
| Gated pipeline | Steps with acceptance criteria, built by one role and checked by another | `sdlc`'s plan, build and verify chain |
| Council | Several seats judge or deliberate under a protocol: a roster, roles, rules for what each seat sees, convergence and dissent | critique: `brand-design`'s `check-brand-council`; deliberation: `rsi`'s Council |

**Where do the results live?**

| Home | Shape | Example |
|---|---|---|
| Nowhere durable | A chat answer | a one-critic read |
| Run records | Dated records of what ran and what it found | `.sdlc/` task folders, council run logs |
| Workspace | A folder tree with an entry file and contracts an agent can walk | an ICM workspace (`context:icm-architect`); a layered brand corpus (`00-sources` to `08`, in load order) |

Because the two questions are independent, a council may or may not produce a corpus, and a corpus may be built by one session, a pipeline or a council.

## 3. Kits and instances

| | Kit | Instance |
|---|---|---|
| What | What a plugin ships and versions: skills, agents, scripts, templates, data defaults | What running the kit creates in the user's project |
| Examples | `sdlc`'s `onboard.py` templates, `brand-design`'s persona files | a repo's `.sdlc/` and `docs/` tree, a brand corpus, a council roster, generated tokens |
| Changes through | A release | The project's own edits, and an explicit migrate or upgrade command |

Most hard design calls sit on this line: keeping personas as data, upgrading repos already onboarded with an older layout, and `brand-design`'s `file-brand`, which stamps a finished corpus (an instance) into a new plugin, skill or MCP (a new kit). A kit never deletes or rewrites an instance's hand-written content without an explicit command.

## 4. Authoring skills

An authoring skill produces a system rather than an answer: `context:icm-architect` (workspaces), `context:context-system` (entry files, manifests, registries, route tests), `context:generative-systems`, the planned `context:council-system` (T-0912), and `brand-design:make-council` for critique councils. General authoring skills belong in `context`; a domain plugin keeps only the authoring that is specific to its own kit.

## 5. The six plugins in this frame

| Plugin | Parts | Coordination | Results live in | Kit and instance |
|---|---|---|---|---|
| `sdlc` | skills, session and role agents, scripts, hooks | gated pipeline | run records in `.sdlc/` | ships the kit; creates `.sdlc/` and `docs/` in the user's repo |
| `design` | domain skills, director agents | one session | generated tokens and pages | ships the kit; creates design outputs |
| `brand-design` | skills, agents, persona data, MCP, scripts | makers plus a critique council | a layered corpus | ships the kit; creates a corpus, which `file-brand` can stamp into a new kit |
| `rsi` | skills, agents, scripts, hooks | a deliberation council | run records and a Minority Report | ships the kit; creates council runs |
| `context` | authoring skills | one session | whatever system it designs | ships the authoring skills |
| `dev-tools` | maintenance skills, validators | one session | reports | ships the kit only |

If a new plugin does not fit one row of this table, revisit the frame before forcing the plugin into it.
