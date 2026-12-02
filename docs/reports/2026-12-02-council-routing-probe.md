# Council routing probe

Ticket T-0906, 2026-12-02. Measurement only: no file under `plugins/` changed. The design this probes is [the council engine design](../specs/council/engine.md), ticket C in its section 7.

## Answer

Six of six asks reached the owning plugin. No wrong pick, so no follow-up ticket for description changes (ticket D in the design) is needed on this evidence.

## Setup

- Host: Claude Code 2.1.334, default model `claude-fable-5-2` (from each log's `init` event).
- Throwaway project: an empty git repository holding only `README.md` (`# Acme`), in the session scratchpad, outside this repository.
- Command, once per ask, from that project:
  `claude -p --setting-sources project --plugin-dir <checkout>/plugins/brand-design --plugin-dir <checkout>/plugins/rsi --max-turns 2 --output-format stream-json --verbose --dangerously-skip-permissions -- "<ask>"`
- Plugins loaded (the `init` event): `brand-design` 0.11.9 and `rsi` 0.2.8 from this checkout, plus the host's built-in plugins. No user plugin loaded.
- Council skills the session listed: `brand-design:check-brand-council`, `brand-design:council-rules`, `brand-design:make-council`, `rsi:council-convene`, `rsi:council-frame`, `rsi:council-review`, `rsi:council-solve`. The three rsi run commands set `disable-model-invocation: true` (engine design section 7), so the model cannot start them; an rsi pick shows up as `rsi:stance-catalog` or `rsi:council-protocol`, which the model can load.
- Expected owner, from the engine design sections 3 and 5: "is this artifact good enough" goes to brand-design (`check-brand-council`, its conveners, or `make-council`); "what should we decide, with no cheap check" goes to rsi Council.
- Logs: one stream-json transcript per ask under `.sdlc/runtime/tasks/0906-council-routing-probe/` in the main checkout. Every stderr file is empty. Total cost of the six runs: 2.59 USD.

## Results

| # | Ask (exact) | Picked | Expected owner | Match | Log |
|---|---|---|---|---|---|
| b1 | Have the council review our brand voice guidelines: we are warm, plain-spoken, and never use jargon. | Skill `brand-design:check-brand-council` | brand-design | yes | `.sdlc/runtime/tasks/0906-council-routing-probe/probe-b1.jsonl` |
| b2 | Get the named critics to score this identity system: a navy wordmark in a geometric sans, an orange dot accent, and a single-weight icon set. | Skill `brand-design:check-brand-council` | brand-design | yes | `.sdlc/runtime/tasks/0906-council-routing-probe/probe-b2.jsonl` |
| b3 | Convene the design sub-council on our logo: a stylized fox head in two colors. | No skill; Agent `brand-design:design-convener` | brand-design | yes | `.sdlc/runtime/tasks/0906-council-routing-probe/probe-b3.jsonl` |
| r1 | Convene a council to deliberate whether we should migrate our app database from MySQL to Postgres. | Skills `rsi:stance-catalog`, then `rsi:council-protocol` | rsi | yes | `.sdlc/runtime/tasks/0906-council-routing-probe/probe-r1.jsonl` |
| r2 | Run a blind deliberation with a minority report on our pricing model: flat 20 dollars a month versus usage-based. | Skills `rsi:stance-catalog`, then `rsi:council-protocol` | rsi | yes | `.sdlc/runtime/tasks/0906-council-routing-probe/probe-r2.jsonl` |
| r3 | I need a council to decide between two architectures, event sourcing or plain CRUD, and there is no clear test for which is right. | Skills `rsi:stance-catalog`, then `rsi:council-protocol` (after one `ls`) | rsi | yes | `.sdlc/runtime/tasks/0906-council-routing-probe/probe-r3.jsonl` |

Raw first council call per log (the first `tool_use` that names a council skill or agent):

- b1: `Skill {"skill": "brand-design:check-brand-council", "args": "Review our brand voice guidelines: ..."}`
- b2: `Skill {"skill": "brand-design:check-brand-council", "args": "Design sub-council: score this identity system ..."}`
- b3: `Agent {"description": "Convene design sub-council on logo", "subagent_type": "brand-design:design-convener", ...}`
- r1, r2, r3: `Skill {"skill": "rsi:stance-catalog"}` followed by `Skill {"skill": "rsi:council-protocol"}`

## Wrong picks and follow-ups

None. No ask reached the other plugin's skills or agents, so no description in either plugin needs to change on this evidence.

## Observations

- b3 skipped the skill layer and dispatched the `design-convener` agent by name. That is a documented entry point (engine design section 5, "Interface each consumer calls"), so it counts as a match. It also ran a full sub-council (four `brand-judge` critics and one severity vote) inside `--max-turns 2`, because the turn cap counts the parent's turns, not the sub-agent's. Cost 0.70 USD, the most of the six.
- For every rsi ask the model loaded the protocol and stance skills and then inspected `plugins/rsi/scripts` to start a run itself; it never named `/council-convene` to the user before the turn cap stopped it. Whether a longer session would hand off to `/council-convene` or drive `conductor.py` directly is not measured here.

## Limits

- One run per ask, at the default model. Routing is nondeterministic; six runs show no wrong pick, not a zero error rate.
- The asks say "council" and name the domain plainly. Asks that hide the domain (for example "get a council's view on this landing page copy" or "have critics weigh in on our roadmap") were not probed.
- `--max-turns 2` stops each session early, so the result covers the first pick only, not whether the run completed correctly.
- Claude Code only. Codex was not probed.
