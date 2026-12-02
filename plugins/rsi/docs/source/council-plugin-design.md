---
doc-type: source
id: source-council-plugin-design
status: vendored
date: 2026-09-03
owner: Kim
scope: app
audience: human, planner, builder
provenance: vendored verbatim from /Users/kimba/Downloads/research-council/council-plugin-design.md on 2026-09-03; body unchanged below the horizontal rule
---

<!--
This file is vendored verbatim from the source path and date named in the provenance line above.
Only this frontmatter block was added; every byte below the horizontal rule is the original
document unchanged, including its own em dashes, headings, and internal numbering. Do not edit
the body directly, edit the source and re-vendor, or supersede via a new dated record per
CLAUDE.md's append-only convention for decision records (this is reference material, not a
decision record, but the same discipline applies: a correction is a new vendoring pass, never a
silent edit).
-->

---

# Council — blind-relay deliberation as a Claude Code plugin

Design spec, v0.1. Conductor + n stance-seeded agents, two phases (frame → solve), agents blind to each other, consensus computed rather than declared.

---

## 0. Where this sits in the RSI framework

This is an **Apprentice with a jury**: reflective critique where judge diversity comes from n stance-seeded agents instead of one self-critic. Its rate limiter is the Apprentice's — correlated blind spots (same model, same training), no ground truth unless verification is forced, and a relay that can homogenize. Three design moves compensate:

- A **verification quota** embeds a Ratchet in every round: claims get tested, not just argued.
- **Stance diversity plus model mixing** is a small Cartographer over the position space: it keeps stepping stones alive long enough to be tested.
- The **conductor is a protocol, not a participant**: anonymization, deduplication, and convergence are computed by scripts. The conductor LLM's judgment is confined to a closed list — interpreting the principal's replies and handling runtime errors. Stance composition, selection, question wording, and Report prose are machine outputs or participant text rendered verbatim (requirements corpus §4 S1.1, ACC-14).

Debate theory (Irving et al.) says honest strategies win only if the judge can verify the final claims. That is why the verification quota is load-bearing, not decorative.

---

## 1. Load-bearing decisions

| # | Decision | Why |
|---|---|---|
| 1 | Conductor runs in the **main session** as the body of a Command skill | Subagent nesting is unreliable (§14). Fan-out from the top level always works. |
| 2 | Conductor **never relays prose**. Returns → `relay.py` → anonymized `field.json` | An LLM relay is an n+1th debater with disproportionate influence and a leak surface. Code strips identity deterministically. |
| 3 | **Blindness by construction**: the packet is the prompt, the Position is the return string. Master state lives in `${CLAUDE_PLUGIN_DATA}`, never in a path agents are told about | Nothing to read means nothing to leak. `disallowedTools: SendMessage, TeamCreate` removes lateral channels. |
| 4 | **Typed records** everywhere; free text hard-capped | Convergence must be computable; style leakage shrinks with less prose. |
| 5 | **Convergence is computed**: agreement vector over shared claim IDs × verification status × stability across rounds | "They all agree" is a feeling. Agreement without verification is groupthink with extra steps. |
| 6 | **Consensus is not mandatory.** `R_max` reached → majority solution + Minority Report | Forced unanimity produces false consensus. Preserved dissent is the honest output. |
| 7 | **Stance = prior + evidence standard**, never a conclusion. Agents are scored on evidence-linked movement, not on winning | Assigned stances otherwise degrade into role-play. |
| 8 | **Two teams, hard retirement.** Phase-1 state is archived and never shown to phase 2 | The solving team should meet the Brief cold. No anchoring on framing fights. |
| 9 | **Model mixing** across stances (e.g. opus/sonnet split) | Prompt-level diversity is shallow. Different weights is the cheapest real diversity available. |
| 10 | "Never reveal sources" = **never reveal attribution or stance**. External evidence citations are preserved | Without evidence pointers, verification is impossible and the Ratchet is gone. *Assumption — confirm.* |

---

## 2. Roles

| Role | Runtime | Cardinality | Sees |
|---|---|---|---|
| **Conductor** | main session, `/council-convene` body | 1 | everything |
| **Framer** | `agents/framer*.md` subagent, fresh spawn per round | n (phase 1) | own stance, own prior Positions, anonymized field, problem text |
| **Researcher** | `agents/researcher*.md` subagent, fresh spawn per round | n (phase 2) | own stance, own prior Positions, anonymized field, approved Brief |
| **Scripts** | `scripts/*.py` via Bash from the conductor | — | run directory |
| **User** | — | 1 | Brief for approval, frozen contests as decisions, final report |

Defaults: n = 5 (odd, ≥3). Exactly one stance per team carries the `adversary` posture.

---

## 3. State model

```
${CLAUDE_PLUGIN_DATA}/runs/<run-id>/
  run.json                       # n, R_max per phase, θ, k, budgets, model assignment, seed
  brief/
    v0.json … vN.json            # framing iterations
    approved.json                # user-approved, with sha256; frozen input to phase 2
  stances/
    phase1.json  phase2.json     # generated stance sets + diversity score
  phase1/rounds/<r>/
    packets/<agent>.json         # what each agent was sent (audit)
    returns/<agent>.json         # raw Position returned (audit; never relayed)
    field.json                   # anonymized, deduped, shuffled claim set
    verdict.json                 # converge.py output
  phase2/rounds/<r>/ …           # same shape; round 0 has no field
  report/
    brief.md  solution.md  ledger.md  verification.md  dissent.md
```

Agents receive the run directory path **never**. Their packet arrives inline in the spawn prompt; their Position leaves as the return string. The only shared readable artifacts are the approved Brief and the round's field, and both are already anonymized.

Researchers are read-only on the project (`disallowedTools: Write, Edit`). Verification that needs code runs in `$TMPDIR`.

---

## 4. Typed records

Schemas ship in `scripts/schema/*.json`. Sketches:

### Stance
```yaml
stance:
  id: S3
  posture: skeptic | builder | empiricist | theorist | operator | adversary | steward | economist
  evidence_standard: "what counts as proof for me"        # ≤2 sentences
  priority_order: [correctness, safety, simplicity, cost, speed]   # permutation
  risk_appetite: low | medium | high
  default_move: "the first question I put to any proposal"  # ≤1 sentence
  declared_blind_spot: "what this posture systematically underweights"
  model: opus | sonnet
```
Diversity constraint (`stances.py`): no two stances share `posture`; no two share the same top-2 of `priority_order`; pairwise distance over the categorical fields ≥ 0.6; at least two `model` values present. Sampled from `stance-catalog`. No per-run stance text from any party; participants apply their posture to the verbatim Problem or Brief in their packet.

### Brief (phase-1 artifact)
```yaml
brief:
  problem_statement: ≤5 sentences
  goals: []            non_goals: []
  constraints: [{statement, kind: hard|soft, source: user|inferred}]
  success_criteria: [{statement, check: "how it will be verified"}]
  assumptions: [{statement, status: user-confirmed|inferred|contested}]
  unknowns: []
  stakeholders: []
  questions_for_user: []     # residual disagreements framed as choices
```

### Position (every agent, every round)
```yaml
position:
  round: r
  thesis: ≤3 sentences
  claims:
    - {id: local-1, statement: ≤40 words, confidence: 0..1,
       evidence: [{kind: url|file|run|reasoning, ref}], falsifier: "what would disprove this",
       load_bearing: bool}
  agreement_vector: {C-017: agree|disagree|abstain, …}     # over the field's claim IDs
  objections:
    - {target: C-017, statement: ≤40 words, evidence: [...], severity: low|medium|high}
  verifications:                                            # quota ≥1 per round, assigned target
    - {target: C-017, method, result: confirmed|refuted|inconclusive, artifact}
  concessions:
    - {my_prior_claim: C-004, replaced_by: C-031, because: ≤40 words, evidence: [...]}
  what_would_change_my_mind: [≤3 items]
  open_questions: []
```
Local claim IDs are rewritten to global `C-nnn` by `relay.py`. Deduplication merges near-identical claims (normalized text or embedding cosine ≥ 0.92) and records the merge.

### Field (what agents see)
```yaml
field:
  round: r
  claims: [{id: C-017, statement, support: 0..n, verified: none|confirmed|refuted|inconclusive}]
  objections: [{id: O-009, target: C-017, statement, severity}]
  verification_assignment: C-023      # this agent must attempt this one
  contested: [C-…]                    # claims with mixed agreement
```
No authors, no stances, no counts that could fingerprint an agent, order shuffled per recipient.

### Verdict (`converge.py`)
```yaml
verdict:
  round: r
  agreement_rate: 0.0..1.0           # share of load-bearing claims in consensus
  consensus: [C-…]  contested: [C-…]  unverified_load_bearing: [C-…]
  open_high_objections: [O-…]
  stable_rounds: int                  # consecutive rounds with unchanged agreement vectors
  status: continue | converged | premature | oscillating | budget_exhausted
  flags: [role_play: [agent], unsupported_concession: [agent, C-…]]
```

---

## 5. Phase 1 — Framing

1. Conductor reads the user's problem text; `stances.py` samples n framing stances (postures biased toward `steward`, `skeptic`, `economist`, `adversary` — framing is about what is *actually* wanted and what is being smuggled in).
2. Round 0: each framer spawns fresh with `{problem_text, stance}` and returns a Brief-shaped Position (claims are brief fields).
3. `relay.py` → field. Rounds 1..R_max(phase1, default 3): each framer gets `{stance, own prior Positions, field}`, returns a Position with agreement vector, objections, concessions.
4. `converge.py` after each round. On `converged` or `budget_exhausted`, the conductor assembles `brief/vN.json` and presents it to the user with `questions_for_user` rendered as explicit choices (AskUserQuestion). Contested brief items are never silently resolved — they become user decisions.
5. User edits/approves → `approved.json` with hash. Framer state archived. **Retirement is a hard boundary:** phase 2 receives `approved.json` only.

Success criterion for the phase: every `success_criteria[].check` is executable or observable. A Brief with an uncheckable success criterion is not approved; the conductor pushes it back to the user as a question.

---

## 6. Phase 2 — Research and debate

1. `stances.py` samples n solving stances (full posture spread, exactly one `adversary`, ≥2 models).
2. **Round 0 — independent research.** Each researcher spawns with `{approved Brief, stance}` and works alone (WebSearch, WebFetch, project read, `$TMPDIR` execution) until it reaches a *defendable solution*, defined by contract: thesis, ≥3 load-bearing claims each with evidence and a falsifier, tradeoffs, risks, and the stance's own `evidence_standard` met. `maxTurns` bounds the search.
3. `relay.py` builds field 0; `converge.py` assigns each agent a verification target — a load-bearing claim it did not author, round-robin by support count (least-supported first).
4. **Rounds 1..R_max(phase2, default 5).** Each researcher gets `{stance, own prior Positions, field}` and must: attempt its assigned verification; place every field claim in its agreement vector; raise objections with evidence; concede with claim-ID-linked evidence; state what would change its mind. Further research is permitted within the turn budget.
5. `converge.py` after each round routes on `status` (§7).
6. **Closing round.** On `converged` (or on `budget_exhausted`, for the majority faction) each agent writes a **Position Change Ledger**: initial thesis; each concession with the evidence that forced it; what tested the claims that survived; why the final solution is superior to its round-0 solution; residual risks it accepts. "My initial position survived; here is what tested it" is a valid ledger — fabricated inferiority is the failure this rule exists to prevent.
7. `ledger.py` validates every concession references a claim whose status changed (refuted or superseded). Unlinked concessions are returned to the agent once; if still unlinked, flagged in the report.
8. Conductor writes `report/` and reveals stances and models **to the user only**.

---

## 7. Convergence rules (`converge.py`)

Let A[i][c] ∈ {+1, −1, 0} be agent i's agreement on claim c.

- **Consensus claim:** all non-abstaining agents +1, and `verified == confirmed` by ≥1 non-author, or explicitly tagged `assumption` in the solution.
- **Agreement rate:** consensus load-bearing claims ÷ all load-bearing claims.
- **Stability:** every agent's agreement vector unchanged from the previous round; count consecutive.
- **Converged** when agreement_rate ≥ θ (default 0.9) ∧ no open `high` objection without a resolution record ∧ `unverified_load_bearing` is empty ∧ `stable_rounds` ≥ k (default 2).
- **Premature** when agreement_rate ≥ θ at r ≤ 1 with zero confirmed verifications. Action: one perturbation round — each agent is assigned to steelman the least-supported claim, and one extra `adversary` stance is spawned for that round only.
- **Oscillating** when any load-bearing claim changes consensus status ≥ 2 times. Action: freeze the claim, route to the user as a decision with both cases, continue on the rest.
- **Role-play flag** when an agent has zero concessions ∧ zero confirmed verifications ∧ zero upheld objections over 3 rounds. Action: respawn that stance on the other model tier; log the swap.
- **Budget exhausted** at R_max or cost cap. Output: majority solution (largest faction by agreement) + Minority Report listing every unresolved high objection with its evidence.

Report Fleiss' κ alongside agreement_rate — it corrects for chance agreement on abstain-heavy rounds.

---

## 8. Failure modes and guards

| Failure | Symptom | Guard |
|---|---|---|
| Groupthink via relay | Rapid agreement, few verifications | Verification quota; `premature` status; adversary stance |
| Conductor homogenization | Field reads like one voice | Relay is code; conductor never touches prose; free text capped |
| Style fingerprinting | Agents infer authorship from voice | Claims ≤40 words, thesis ≤3 sentences, per-recipient shuffle; residual risk accepted |
| Role-play | Stance never moves, never verifies | Role-play flag → model swap; scoring on evidence-linked movement |
| Fabricated concession | Ledger says "I was wrong" with no changed claim | `ledger.py` link check; survival is a legal outcome |
| False consensus under pressure | Unanimity at R_max | Minority Report is a first-class output |
| Judge = generator | All agents share blind spots | Model mixing; user-checkable `success_criteria[].check` |
| Anchoring on framing | Solution team relitigates the Brief | Hard retirement; Brief frozen by hash |
| Budget blowout | n × R × two phases | `maxTurns`, per-run cost cap, phase split default 30/70 |
| Lateral channel | Agents coordinate | `disallowedTools: SendMessage, TeamCreate` + PreToolUse deny |
| Lost run on compaction | Conductor context compacts mid-round | All state on disk; `PreCompact` checkpoint; `/council-convene --resume <run-id>` |

---

## 9. Plugin layout

```
council/
├── .claude-plugin/plugin.json
├── skills/
│   ├── council-convene/SKILL.md        # Command: full frame→approve→solve run
│   ├── council-frame/SKILL.md          # Command: phase 1 only → approved Brief
│   ├── council-solve/SKILL.md          # Command: phase 2 from an approved Brief
│   ├── council-review/SKILL.md         # Procedural: audit a finished run's ledger
│   ├── council-protocol/SKILL.md       # Knowledge: round contract + schemas; preloaded into agents
│   └── stance-catalog/SKILL.md         # Knowledge: postures, diversity constraint; conductor-only
├── agents/
│   ├── framer-deep.md    framer-fast.md        # same body, model: opus / sonnet
│   └── researcher-deep.md  researcher-fast.md
├── scripts/
│   ├── relay.py       # returns → field: validate, globalize IDs, dedupe, strip identity, shuffle
│   ├── converge.py    # verdict per §7; verification assignments
│   ├── stances.py     # sample + validate stance set; diversity score
│   ├── ledger.py      # concession link check; report assembly
│   ├── validate.py    # schema check for a single return (used by SubagentStop hook)
│   └── schema/{stance,brief,position,field,verdict}.json
├── hooks/hooks.json
└── CHANGELOG.md
```

`commands/` is not used — legacy. Species, dials, and name grammar follow `skill-authoring-standards`: Commands are imperative verbs (`convene`, `frame`, `solve`), the procedure is a zero-derivation verb (`review`), Knowledge skills are knowledge nouns (`protocol`, `catalog`), agents are agentive nouns (`framer`, `researcher`).

---

## 10. Skill contracts

### `council-convene` — Command (`disable-model-invocation: true`, `user-invocable: true`)
**description:** Convenes a blind-relay council on a problem: frames a Brief with one stance-diverse team, gets the user's approval, then solves it with a fresh team through debate rounds to a computed consensus or a Minority Report. Use when the user asks to convene a council, run a debate, get several independent takes, red-team a decision, or stress-test a design end to end. NOT for framing only (council-frame), solving an approved Brief (council-solve), or auditing a finished run (council-review).

**body (standing instructions):** the conductor loop — spawn per round from `agents/`, packets inline, one Bash call per script step, never paste a return into a packet, route on `verdict.status`, present Brief via AskUserQuestion, write `report/`. Hard gates: MUST NOT include any agent's raw return or stance in another agent's packet; MUST NOT declare convergence without a `converged` verdict; MUST NOT resolve a contested Brief item without the user.

### `council-frame` / `council-solve` — Commands
Same dials. `council-solve` requires `--brief <path>` to an `approved.json`; refuses otherwise.

### `council-review` — Procedural (`false` / `true`)
**description:** Audits a finished council run: unlinked concessions, unverified load-bearing claims in the solution, premature-consensus rounds, role-play flags, and whether the Minority Report was warranted. Use when the user asks to review, audit, or grade a council run or asks why a council converged. NOT for running one (council-convene).

### `council-protocol` — Knowledge (`false` / `false`), preloaded into framer/researcher
Contracts first: the Position schema, the field schema, the three hard gates —
1. MUST NOT attempt to identify, address, or refer to other participants; the field has no authors.
2. MUST return exactly one Position record conforming to the schema; prose outside it is discarded.
3. MUST NOT concede a claim without the claim ID and the evidence that changed it.
Then: the stance is a prior and an evidence standard, not a conclusion; movement is scored only when evidence-linked; survival of a position is legal; the verification assignment is mandatory and `inconclusive` is a legal result with a stated reason. One contrastive pair (a concession that links vs one that emotes). Numeric anchors on every cap.

### `stance-catalog` — Knowledge (`false` / `false`), conductor-only
The eight postures with one-line evidence standards and declared blind spots; the diversity constraint; the phase-1 bias toward steward/skeptic/economist/adversary.

---

## 11. Agent definitions

```markdown
---
name: researcher-deep
description: Blind council participant — researches independently from an assigned stance and returns one typed Position record. Invoked only by council-convene and council-solve; NOT a general research agent.
model: opus
effort: high
maxTurns: 40
disallowedTools: Write, Edit, SendMessage, TeamCreate
skills: [council-protocol]
---
You are one participant in a blind council. Your packet follows. Work from your stance's
evidence standard, verify your assigned target, return a single Position record and nothing else.
```
`researcher-fast.md` is identical with `model: sonnet`, `maxTurns: 30`. Framers mirror this with `maxTurns: 20` and no WebFetch unless the problem text references URLs.

---

## 12. Hooks (`hooks/hooks.json`)

| Event | Matcher | Action |
|---|---|---|
| `SubagentStop` | — | `validate.py` on the return; on schema failure, block with the validator message so the agent resubmits (verify blocking semantics — §14) |
| `PreToolUse` | `SendMessage\|TeamCreate` | deny — belt and braces over `disallowedTools` |
| `PreCompact` | — | `checkpoint.sh` writes `run.json.status` so `--resume` picks up mid-round |
| `SubagentStart` | — | log `{run, phase, round, agent}` to `runs/<id>/spawns.log` for the audit trail |

---

## 13. Open decisions (defaults proposed)

| Decision | Default | Notes |
|---|---|---|
| n | 5 | odd, ≥3; cost scales linearly |
| R_max phase 1 / phase 2 | 3 / 5 | plus one closing round |
| θ, k | 0.9, 2 | tighten θ for irreversible decisions |
| Model split | 3 opus / 2 sonnet | or haiku for framers |
| Web access for researchers | yes | framers: no |
| Project read for researchers | yes, read-only | `disallowedTools: Write, Edit` |
| Dedupe threshold | cosine ≥ 0.92 | or normalized-text exact match if no embedding available |
| "Sources" interpretation | attribution + stance, not evidence | **needs your confirmation** |
| Cost cap per run | TBD | enforce in conductor via `spawns.log` accounting |

---

## 14. Platform facts — verified vs. unverified

**Verified (Claude Code plugins reference, fetched 2026-09-03):**
- Layout: `.claude-plugin/plugin.json`, `skills/<name>/SKILL.md`, `agents/*.md`, `hooks/hooks.json`, `scripts/`; `commands/` is legacy.
- Plugin agent frontmatter supports `name, description, model, effort, maxTurns, tools, disallowedTools, skills, memory, background, isolation`; `hooks`, `mcpServers`, `permissionMode` are not allowed on plugin-shipped agents.
- Hook events include `SubagentStart`, `SubagentStop`, `PreToolUse`, `PreCompact`; hook types `command | prompt | agent | http | mcp_tool`.
- `${CLAUDE_PLUGIN_DATA}` persists across plugin updates; `${CLAUDE_PLUGIN_ROOT}` does not.
- Skills preload into agents via the `skills:` frontmatter field; a skill with `disable-model-invocation: true` cannot be preloaded (Adia standards, verified 2026-07).

**Unverified / in flux — design does not depend on them:**
- Nested subagent spawning: docs say up to 5 levels since v2.1.172; open issue #80036 reports general-purpose subagents receive no Agent tool. Hence decision #1.
- Whether `SubagentStop` hooks can block to force resubmission. Fallback: conductor re-spawns with the validator message appended.
- Whether hook input identifies the calling subagent. Not relied on.
- Per-spawn model override via the Agent tool. Avoided by shipping one agent file per model tier.
