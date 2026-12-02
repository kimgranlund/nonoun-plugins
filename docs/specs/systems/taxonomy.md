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

**Where do the results live?** Three homes (maintainer decision, 2026-12-02).

| Home | Shape | Example |
|---|---|---|
| Chat session | Only in the conversation; nothing durable | a one-critic read, an answer |
| In-repo workspace | Structured folders inside a repository that exists for something else, laid out with ICM contracts | `docs/*`; `.sdlc/` |
| Agentic repo | Its own repository, structured with ICM, that operates itself in an agent session and ships as an installable kit | a brand corpus repository |

- **Run records** are a kind of in-repo workspace with a stricter rule: write-once and dated. A workspace is edited in place; a run record is never rewritten, and a migration or cleanup leaves it alone. Examples: `.sdlc/` task folders, council run logs.
- **An agentic repo has two faces.** The maintainer face operates the repository: a root entry, `CONTEXT.md` contracts, its own skills, agents and checks (what `brand-design`'s `file-brand` writes in its `project` form). The consumer face is what others install: a plugin, skill or MCP built from the repository, read-only for them and versioned by git tags (`file-brand`'s plugin, skill and MCP forms). Each face has its own reader and its own rules, the author and consumer modes `context:context-system` names.
- **An agentic repo is self-contained.** It is a net-new system, not a copy of the kit that authored it. It records its provenance (the authoring plugin and version, and the skills that produced it) and carries only what it needs to operate itself: its content, its contracts, and the skills, agents and checks generated for it. It does not vendor the authoring plugin's machinery and needs no authoring plugin installed to run. A newer authoring kit reaches it only through an explicit re-stamp or upgrade, never on its own.
- **Sharing is explicit.** An agentic repo may hold private material, such as client or unpublished brand content. Building or publishing its consumer face is a separate step someone asks for, never a default.

Because the two questions are independent, a council may or may not produce a corpus, and a corpus may be built by one session, a pipeline or a council.

## 3. Kits and instances

| | Kit | Instance |
|---|---|---|
| What | What a plugin ships and versions: skills, agents, scripts, templates, data defaults | What running the kit creates in the user's project |
| Examples | `sdlc`'s `onboard.py` templates, `brand-design`'s persona files | a repo's `.sdlc/` and `docs/` tree, a brand corpus, a council roster, generated tokens |
| Changes through | A release | The project's own edits, and an explicit migrate or upgrade command |

Most hard design calls sit on this line: keeping personas as data, upgrading repos already onboarded with an older layout, and `brand-design`'s `file-brand`, which stamps a finished corpus (an instance) into a new plugin, skill or MCP (a new kit). A kit never deletes or rewrites an instance's hand-written content without an explicit command.

An agentic repo is the case where the line folds: the kit that created it is its provenance, not its runtime, and its consumer face is a kit of its own. Version it like any kit, with git tags, and keep its maintainer face out of what consumers install.

## 4. Skill levels

Skills sit at three levels, by what they produce (maintainer naming, 2026-12-02). A knowledge skill can still write files; what makes a skill a system skill is that later agents operate its output through contracts.

| Level | Name | Produces | Usual home | Examples |
|---|---|---|---|---|
| 1 | Knowledge skill | An answer or a one-off artifact | chat session, or files | `design:ui-colors`, `brand-design:brand-methodology-rules` |
| 2 | System skill | A structure with contracts that later agents operate: a workspace, a council, a pipeline, a corpus | in-repo workspace | `context:icm-architect` (workspaces), `context:context-system` (entry files, manifests, registries, route tests), `context:generative-systems`, `context:council-system` (T-0912), `brand-design:make-council` (critique councils) |
| 3 | Kit-authoring skill | A self-contained agentic system packaged as a plugin with its own skills, agents, hooks and resources, such as a kit that builds and manages a corpus | agentic repo | `context:corpus-kit` (corpus kits, T-0916); `brand-design` is a corpus kit built by hand before it, and `dev-tools:author-cross-harness-plugins` covers packaging only |

General system and kit-authoring skills belong in `context`; a domain plugin keeps only the authoring that is specific to its own kit.

**Stamping** is an operation, not a level: it turns a finished instance into a kit of its own, the consumer face of an agentic repo, and records its provenance. `brand-design:file-brand` stamps a corpus into a plugin, skill, MCP or a self-operating project and writes `PROVENANCE.json` (T-0915). A kit-authoring skill usually includes a stamp step.

Names to avoid for these: "factory" (it already means `sdlc:factory` and the `nonoun-factory` marketplace), "meta-skill" (it says nothing about the output), and "generator" (`context:generative-systems` uses it for kit-grounded generation, a level-2 concern).

## 5. The six plugins in this frame

| Plugin | Parts | Coordination | Results live in | Kit and instance |
|---|---|---|---|---|
| `sdlc` | skills, session and role agents, scripts, hooks | gated pipeline | run records in `.sdlc/` | ships the kit; creates `.sdlc/` and `docs/` in the user's repo |
| `design` | domain skills, director agents | one session | generated tokens and pages | ships the kit; creates design outputs |
| `brand-design` | skills, agents, persona data, MCP, scripts | makers plus a critique council | a layered corpus, in-repo or as an agentic repo | ships the kit; creates a corpus, which `file-brand` can stamp into a new kit |
| `rsi` | skills, agents, scripts, hooks | a deliberation council | run records and a Minority Report | ships the kit; creates council runs |
| `context` | authoring skills | one session | whatever system it designs | ships the authoring skills |
| `dev-tools` | maintenance skills, validators | one session | reports | ships the kit only |

If a new plugin does not fit one row of this table, revisit the frame before forcing the plugin into it.
