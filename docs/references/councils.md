# Councils: which engine answers which ask

Maintainer reference. This repository ships two council engines in two plugins, and they stay separate. brand-design's council critiques an artifact that already exists. rsi Council deliberates an open problem. Neither plugin names, links or hands work to the other; this file and root [AGENTS.md](../../AGENTS.md) are the only places the two meet. Design and decisions: [council engine design](../specs/council/engine.md).

## Ask to council

| Ask | Council | Entry | Source |
|---|---|---|---|
| "Is this artifact good enough, and what should change?" for brand work | brand-design council | `check-brand-council [sub-council or group] [artifact] [--deliberate]` | `plugins/brand-design/skills/check-brand-council/SKILL.md:19-22`, `:39-45` |
| One brand lens from a fleet | brand-design council | `brand-design:strategy-convener` and its three sibling conveners, dispatched by name | `plugins/brand-design/skills/council-rules/references/role-agents.md:3-14` |
| A critique council for a new domain | brand-design council | `make-council` | `plugins/brand-design/skills/make-council/SKILL.md:1-26` |
| "What should we decide, when nothing can check the answer cheaply?" | rsi Council | `/council-convene`, or `/council-frame` then `/council-solve --brief <path>` | `plugins/rsi/docs/source/council-requirements.md:37-39`, `plugins/rsi/skills/council-convene/SKILL.md:20-22`, `plugins/rsi/skills/council-solve/SKILL.md:27-34` |
| Audit a finished deliberation | rsi Council | `council-review`, which runs `ledger.py audit` | `plugins/rsi/skills/council-review/SKILL.md:24-30` |

The three rsi run commands set `disable-model-invocation: true` (`plugins/rsi/skills/council-convene/SKILL.md:14`, `plugins/rsi/skills/council-frame/SKILL.md:13`, `plugins/rsi/skills/council-solve/SKILL.md:14`), so a user reaches them only by name.

## False friends

The two engines use the same words for different things.

| Word | brand-design council | rsi Council |
|---|---|---|
| Two phases | Phase 1 is a blind critique, phase 2 an optional deliberation round on the same artifact (`plugins/brand-design/skills/council-rules/references/two-phase-model.md:5-10`) | Framing produces a Brief, Solving solves it with a fresh team (`plugins/rsi/skills/council-convene/SKILL.md:20-22`, `:62-64`) |
| Moderator | The Chair, an LLM agent that routes, collects and rolls up (`plugins/brand-design/agents/council-chair-agent.md:23-26`) | The conductor, the skill body driving `conductor.py`, which authors no content (`plugins/rsi/skills/council-frame/SKILL.md:19-27`) |
| Severity | Four tiers on a finding: Critical, Major, Minor, Noise (`plugins/brand-design/skills/council-rules/references/severity-and-voting.md:5-10`) | Three levels on an objection: low, medium, high (`plugins/rsi/scripts/schema/position.json:112-115`) |
| Convergence | A synthesis prompt: which failure two or more critics named on their own (`plugins/brand-design/skills/council-rules/references/synthesis-shapes.md:8-13`) | A computed status from a script (`plugins/rsi/scripts/converge.py:17`) |

## Rules for maintainers

- No edit adds a cross-reference between the two plugins: not in a skill description, a skill body, an agent, a script or a README. The boundary lives here and in root `AGENTS.md`.
- Both plugins are canonical in this repository; their upstream copies are frozen at the import SHAs recorded in [brand-design guidance](../../plugins/brand-design/AGENTS.md) and [rsi guidance](../../plugins/rsi/AGENTS.md).
