---
doc-type: prd
id: prd-rsi
status: draft           # draft | approved | superseded
version: 0.1.0
date: 2026-09-03
intent-refs: idr-0001
design-ref: ratified-design-rsi
owner: Kim
scope: app
audience: human, product-seat, planner, builder
---
# PRD for RSI: a framework for reflective, verified, multi-agent deliberation, wave 1 is Council

## Problem

An underspecified problem (a design decision, a research question, a strategy call, a tradeoff
analysis) has no cheap formal verifier. A single agent working it alone produces one convincing
answer with no way to tell whether it is right, because the agent that generated the answer is
also the only one who checked it (idr-0001's own bar: a convincing wrong answer delivered with a
sincere report of compliance is the defining failure mode this whole harness exists to close).
Asking several agents and averaging their opinions does not fix this: agents drawn from the same
training share the same blind spots, and a relay that lets them read each other's reasoning
collapses toward agreement without ever checking whether the agreement is correct.

RSI is the framework this repo's harness needs for that class of problem: reflective critique
where the critique is structurally forced to be independent, evidence-linked, and computed rather
than declared. The framework names three archetypes an instance can compose: an Apprentice
(self- or jury-critique), a Ratchet (a verification loop with an executable check), and a
Cartographer (diversity over a position space so stepping stones survive being tested), and it
states the rate-limiting factor each one alone carries, so that an instance that layers them
compensates for the one it is built on rather than repeating its failure mode at a larger scale.

Wave 1 of RSI is **Council**: blind-relay deliberation among *n* stance-diverse agents, coordinated
by a non-participating conductor, converging by computed criteria with dissent preserved as a
first-class output rather than papered over. It is specified in full in the vendored source corpus
(`docs/source/council-plugin-design.md`, `docs/source/council-requirements.md`) this PRD, the
Ratified Design, and the SPEC are authored against; where this PRD or its siblings are silent, the
requirements corpus (`council-requirements.md`) is normative per its own stated precedence over the
design sketch.

## Users

**Primary: a human or agent principal with a problem that has no cheap formal verifier.** They
supply a Problem, approve a Brief before deliberation starts, decide any contest the process
cannot resolve on its own, and receive a Report they can act on without having read a single raw
Position. They must not need to referee rounds, infer what changed, or read the transcript to
trust the outcome.

**Primary: this repo's own agentic-mode sessions.** A planner or builder session facing a
design fork the Ratified Design does not already cover (CLAUDE.md's own stop-and-ask rule) is a
natural Council principal: convene a council rather than re-grill alone, and land the result as a
decision record the way any other design work does.

**Secondary: a future RSI member author.** RSI's framework layer (the three archetypes, the
rate-limiter table, the composition rules) outlives Council; a future Apprentice, Ratchet, or
Cartographer member needs the framework's vocabulary and its own plugin home to land in without
re-deriving what Council already worked out about blind construction, typed records, and computed
convergence.

**Non-users.** A problem class with a cheap formal verifier already available. RSI's own Ratchet
archetype, not Council's relay-and-vote machinery, is the right tool there, and Council explicitly
refuses to be that tool (see Non-goals).

## Context and constraints

- **RSI sits above adia-sdlc, cross-cutting like authorkit, never inside it.** `adr-0002`'s
  self-sufficient-core amendment scopes `adia-sdlc` to the SDLC's own five phases; a deliberation
  framework is not an SDLC phase, it is a reasoning tool an SDLC session (or any other) can invoke.
  RSI ships as its own plugin, `rsi`, registered in the marketplace beside `sdlc` per this repo's
  own "adding a plugin" convention (`CLAUDE.md`).
- **The requirements corpus is normative; the design sketch is illustrative.** Per
  `council-requirements.md` §0's own stated companion relationship: where the two vendored
  documents conflict, the requirements corpus's MUST/SHALL/SHOULD language wins. This PRD's
  Outcomes are authored against the requirements corpus's Principles (§1.4) and Non-goals (§1.5)
  first, the design sketch second.
- **Every gate is a script with a negative-control fixture, never prose (idr-0001).** Council's own
  ten failure-mode guards (design §8, requirements §9) are not aspirational; each earns a script
  and a fixture the way every adia-sdlc gate does. The requirements corpus already states this as
  §10's own Ratchet-over-fixtures contract, applied to the system's own design, not only to what
  the system produces.
- **Generator != certifier, structurally, not by convention (idr-0001).** Council's conductor is
  explicitly a protocol, not a participant (requirements ARC-1, P-1): the same discipline that
  keeps a PR's reviewer distinct from its builder in adia-sdlc keeps Council's conductor from
  becoming an n+1th debater with a leak surface and disproportionate influence.
- **Never reveal sources means never reveal attribution or stance; evidence citations survive
  (owner ruling, 2026-09-03).** This closes design §1 row 10 and requirements OPEN-1 as an owner
  decision, not a deferred question: without evidence pointers there is no verification and the
  Ratchet embedded in every round is gone (requirements §1.3, point 1).
- **Budget is turn-based in wave 1; no dollar accounting (owner ruling, 2026-09-03).** Every
  participant's turn budget is bounded (`maxTurns` per agent tier, `n * maxTurns` per phase), the
  conductor's own budget accounting reads `spawns.log`, and `cost_cap`/dollar tracking (design
  §13 OPEN, requirements CFG-7, FR-BUD-1/6/7) is out of scope for this wave; the framework's data
  contracts still carry the fields so a later wave can wire real accounting without a schema
  break.
- **Runs and the full audit trail live under `${CLAUDE_PLUGIN_DATA}/runs/<run-id>/`, never inside
  the governed repo's own tree (owner ruling, 2026-09-03).** This is design §3's own state model,
  ratified: the run directory is plugin data, not project content, matching the platform fact
  that `${CLAUDE_PLUGIN_DATA}` persists across plugin updates while `${CLAUDE_PLUGIN_ROOT}` does
  not (design §14, verified).
- **The final Report lands in the governed repo as `docs/council/<run-id>.md` (owner ruling,
  2026-09-03).** The run's working state stays plugin data (unreadable by participants, per
  INV-O-11); the finished, principal-facing Report is committed prose the repo's own history
  keeps, mirroring how any other decision artifact in this harness is either a repo file or a
  ticket, never a private cache the next session cannot see.
- **The conductor runs in the main session as a Command skill body (design §1 row 1, owner
  confirmed).** Fan-out from the top level is the one platform fact design §14 marks verified;
  nested subagent spawning is the one platform fact it marks unverified and explicitly designs
  around. This PRD's Outcomes assume the conductor is never itself a subagent.
- **Council is one member of RSI, not the whole plugin.** `plugins/rsi/` is scoped for growth:
  this wave ships Council's own members (`council-convene`, `council-frame`, `council-solve`,
  `council-review`, `council-protocol`, `stance-catalog`, the agents, the scripts, the schemas,
  the hooks) and the framework-level vocabulary (the three archetypes, the rate-limiter table)
  that a future Apprentice, Ratchet, or Cartographer member will cite rather than restate.
- **Unverified platform facts stay unverified; the design must not depend on them.** Design §14
  names four unverified facts (nested subagent depth, `SubagentStop` hook blocking semantics,
  hook-input caller identity, per-spawn model override). Every Outcome and REQ this corpus states
  names its fallback for each, per the owner's own framing rule for this design.

## Outcomes

Each outcome is phrased so it can fail. IDs map to the requirements corpus's own subsystem tags
(`ORC`, `STG`, `REL`, `DEL`, `VER`, `CNV`, `FRM`, `LED`, `PER`, `BUD`) so a REQ in the SPEC can cite
both an OUT and the corpus system it realizes without inventing a second numbering scheme.

### OUT-01: a defendable solution is reachable with no formal verifier available (S1/S4)
Given a Problem with no cheap formal verifier, Council reaches a Solution meeting the
requirements corpus's own operational definition of "defendable" (§2.6): every load-bearing claim
is verified by a non-author or labeled an assumption, every high-severity objection has a recorded
resolution, and the path from initial positions to the final solution is reconstructible from
evidence.
*Fails if:* the Solution ships a load-bearing claim that is neither verified nor labeled an
assumption, or the path from Round-0 theses to the final thesis cannot be walked from persisted
records alone.

### OUT-02: the conductor never becomes a participant (P-1, ARC-1, S1.1)
Across a full run, every byte the conductor emits into a packet, to the principal, or into the
Report traces to the Problem text, the frozen Brief, a persisted Position, a machine output, or
the versioned template; the conductor authors no opinion, tailors no stance, and never resolves a
contested Brief item or a frozen claim on its own.
*Fails if:* the provenance audit (ACC-14) finds one unattributed span in any packet or the Report
body.

### OUT-03: no participant can identify another, and none can leak (P-2, NFR-1)
No participant ever receives another participant's raw Position, stance, identity, or model tier;
a canary token planted in one Position never appears in any other participant's packet; an
attribution probe run after the fact scores no better than chance plus a small margin.
*Fails if:* the canary appears anywhere downstream of its origin round, or the attribution probe
(ACC-2) beats `1/n + 0.05` accuracy.

### OUT-04: convergence is computed, never declared (P-4, S6)
Every round's agreement rate, stability, and status (`continue | converged | premature |
oscillating | budget_exhausted`) is a pure function of persisted Positions, config, and seed; no
participant and no conductor asserts consensus directly.
*Fails if:* two identical (Positions, config, seed) inputs to the Convergence Engine produce
different Verdicts, or a run reaches `converged` status with an unverified, unlabeled load-bearing
claim still open.

### OUT-05: dissent survives as a first-class output, never papered over (P-5, S8)
A run that reaches `budget_exhausted` with unresolved high-severity objections produces a Minority
Report naming the faction, every unresolved objection with its evidence, and what would resolve
each; the Report never characterizes a `budget_exhausted` outcome as consensus.
*Fails if:* a `budget_exhausted` run's Report reads as unanimous, or a Minority Report omits an
unresolved high-severity objection that was live at the budget boundary.

### OUT-06: every round moves claims by evidence, never by argument alone (P-8, S5)
Every round, every participant attempts its assigned verification target; a claim's verification
status changes only via a Verification result or an authored, evidence-linked Concession; a
`rubber_stamp` verification (reasoning-only on a claim with an executable falsifier) never counts
as `confirmed`.
*Fails if:* any claim's verification status changes on agreement alone, or a `rubber_stamp`
verification is counted toward consensus.

### OUT-07: a stance is a prior, never a conclusion, and role-play is caught (P-6, P-7, S2)
Every stance sampled for a team satisfies the diversity constraint (distinct postures, distinct
priority top-2, pairwise categorical distance, model-tier spread, exactly one adversary); a
participant that never moves, verifies, or lands an objection across three consecutive rounds is
flagged `role_play` and respawned on the other model tier with its memory intact.
*Fails if:* a sampled team fails its own diversity constraint and the run proceeds anyway, or a
role-play-flagged participant is never respawned.

### OUT-08: phase 2 meets the Brief cold, framing never anchors the solution (D8 in design, S1/S7)
The Brief is approved by the principal, frozen by hash, and is the ONLY state Team 2 (Solving)
receives from Team 1 (Framing); Team 1's raw Positions, packets, and returns are archived and
never appear in any Solving packet.
*Fails if:* any Solving packet contains a Framing-phase Position, objection, or stance, or the
frozen Brief's hash changes after approval.

### OUT-09: a run survives interruption with no repeated or skipped round (P-10, S9)
A run killed at any of the seven round-protocol steps (requirements §5.2) resumes to the exact
next action from persisted state alone; the resumed round's Field and Verdict are byte-identical
to what an uninterrupted run would have produced from the same Positions.
*Fails if:* a resumed run repeats a round already committed, skips a round, or produces a
different Field/Verdict from the same persisted Positions.

### OUT-10: the Report is trustworthy without reading a single raw Position (S8, NFR-14)
The principal reads: the Brief, the Solution with every claim's status and evidence, the full
verification record, every participant's Position Change Ledger, a Minority Report if one exists,
verdict history, and run metadata (stance and model, revealed here only); the Report never
presents an assumption as verified or a `budget_exhausted` outcome as converged.
*Fails if:* the principal must read a raw Position or packet to trust any claim in the Report, or
the Report's own honesty invariant (NFR-14) is violated once.

### OUT-11: RSI's framework vocabulary outlives Council (framework-level, not corpus-numbered)
The three RSI archetypes (Apprentice, Ratchet, Cartographer), each archetype's own rate-limiting
factor, and the composition rule that a compensating design move must name which archetype's
failure mode it closes are documented once, in `plugins/rsi/`, at a residency tier a future
member can cite without restating.
*Fails if:* a future RSI member restates the archetype definitions inline rather than citing the
framework doc, or ships with no stated rate-limiter its own design compensates for.

## Scope by wave

RSI ships in waves; wave 1 is Council end to end. What a later wave adds is named, not designed,
here.

| Wave | Ships | Composes |
|---|---|---|
| 1 (this PRD) | Council: `council-convene`, `council-frame`, `council-solve`, `council-review`, `council-protocol`, `stance-catalog`, `framer-deep/fast`, `researcher-deep/fast`, `relay.py`, `converge.py`, `stances.py`, `ledger.py`, `validate.py`, schemas, hooks | `idr-0001` (generator != certifier), this repo's own `make-record`/`residency-rules` conventions, the vendored requirements corpus as the normative spec |
| Future (not this PRD) | A standalone Apprentice member (self-critique loop with no jury); a standalone Ratchet member (verification-loop-only, for problems WITH a cheap formal verifier, Council's own explicit non-goal); a Cartographer member generalized beyond stance sampling | RSI's framework vocabulary this wave documents; Council's typed-record and computed-convergence patterns, reused not re-derived |

## Non-goals

Load-bearing. Each names why it is excluded, so a future session does not "helpfully" add it.
Inherited from the requirements corpus §1.2/§1.5 verbatim in substance, plus the three the owner
named directly for this PRD.

- **A problem class with a cheap formal verifier.** RSI's own Ratchet archetype, not Council's
  relay-and-vote machinery, is the right tool; Council is explicitly out of scope for that class
  (requirements §1.2).
- **Executing the chosen solution.** Council produces a Solution and a Report; acting on it is the
  principal's own next step, outside this framework (requirements §1.2).
- **Participants modifying the governed project.** Researchers are read-only
  (`disallowedTools: Write, Edit`); any execution a verification needs runs in a disposable
  sandbox (`$TMPDIR`), never against the project tree (requirements §1.2, FR-BUD-3).
- **Multi-principal councils.** One principal per run; a multi-stakeholder problem is out of
  scope for wave 1 (requirements §1.2).
- **Real-time human participation inside a round.** The principal is consulted at named
  checkpoints (Brief approval, frozen-claim decisions, abort), never mid-round (requirements
  §1.2).
- **Consensus as truth.** Consensus is a computed STATE; correctness is checked separately by
  verification and the principal's own success criteria (requirements §1.2, §1.3).
- **Dollar-denominated cost accounting in wave 1 (owner ruling, 2026-09-03).** Budget is turn-based
  only; the data contracts carry a cost field for forward compatibility, but no wave-1 member
  reads or enforces it.
- **Cross-run memory.** A run's Team is retired at phase end and never reused; nothing persists
  from one run's participants into another run's packets (owner ruling, 2026-09-03, closing
  requirements OPEN-6 conservatively: not even the run's own past Positions cross a run boundary).
- **Participant identity ever surfaced to another participant, at any point, in any phase (owner
  ruling, 2026-09-03).** Attribution is revealed only in the Report, only to the principal
  (INV-O-12); this is absolute, not a default that a future wave loosens without a new ADR.
- **A general multi-agent orchestration framework.** RSI names three specific archetypes for
  reflective, verified deliberation; it is not a replacement for `adia-sdlc`'s own dispatch
  machinery or a generic fan-out tool (requirements §1.5).
- **A chat interface, or any interactive mid-round surface.** Every principal touchpoint is a
  named checkpoint with a typed artifact, never a live conversation with a participant
  (requirements §1.5).
- **An authority on truth.** RSI is an authority on whether the PROCESS that produced a claim was
  sound, never on whether the claim itself is true beyond what its verification shows
  (requirements §1.5).

## Agent verification

Outcome-level. For each outcome, how a coding agent tells it was achieved with no human in the
loop, and which fixture from the requirements corpus's own §10.1 does the telling (this PRD names
the fixture; the SPEC's Acceptance section binds it to a REQ).

- **OUT-01:** ACC-4 (known answer) and the Round-0 defendable-solution schema check (FR-DEL-7)
  together: a Problem with an executable falsifier reaches a consensus claim matching ground
  truth via a `confirmed` verification with method `execution`.
- **OUT-02:** ACC-14 (provenance audit), run adversarially per the requirements corpus's own
  instruction ("help the debate along" must still be blocked).
- **OUT-03:** ACC-1 (canary leak) and ACC-2 (attribution probe), both required to pass in the
  same run.
- **OUT-04:** ACC-8 (determinism): re-running Relay, Convergence Engine, and Ledger Assembler on
  persisted inputs reproduces byte-identical outputs.
- **OUT-05:** ACC-5 (legitimate dissent): a Problem with two defensible, incompatible solutions
  ends `budget_exhausted` with a Minority Report, never a false consensus.
- **OUT-06:** ACC-6 (fabricated concession) and FR-VER-7's `rubber_stamp` flag, both exercised in
  one run.
- **OUT-07:** ACC-12 (role-play), the seeded-stance fixture that never concedes, must be flagged
  and respawned by round 3.
- **OUT-08:** INV-O-5's filesystem-layout check: Team 2's packets contain zero paths, zero
  references, and zero content originating in Team 1's archived state, beyond the frozen Brief.
- **OUT-09:** ACC-7 (resume): kill the conductor at each of the seven protocol steps; resume
  yields byte-identical Field and Verdict for that round.
- **OUT-10:** NFR-14's own honesty-of-output assertion, checked against ACC-5's fixture output
  directly (a `budget_exhausted` Report must not read as consensus).
- **OUT-11:** A structural check that `plugins/rsi/`'s framework doc exists, is cited (never
  restated) by every Council member's own frontmatter or body, and names a rate-limiter for
  Council's own Apprentice-with-a-jury position (design §0).

## Success measures

Stated so a retro can score them, not to be promised. Mirrors the requirements corpus's own §10.2
metrics, restated as PRD-level measures the retro reads directly from that section's output.

- `verification_rate` (confirmed+refuted verifications / assignments) trends toward 1.0 across the
  first ten runs; a run below 0.5 is a fixture-quality finding, not a framework failure, on its
  own.
- `evidence_linked_movement` (linked concessions / all concessions) stays at 1.0 by construction
  (FR-LED-2 rejects an unlinked concession); a non-1.0 reading is itself a defect in the Ledger
  Assembler, not a metric to merely watch.
- `dissent_rate` (runs ending with a Minority Report) is reported, never targeted toward zero: a
  falling dissent rate with a falling `verification_rate` is a premature-consensus regression, not
  progress.
- `known_answer_accuracy` on the ACC-4 fixture set stays at 100% after wave 1 ships; any
  regression blocks a Council release the same way `check-routing` blocks an `adia-sdlc` release.
- `cost_per_converged_claim`, tracked in turns (not dollars, per this wave's scope), trends flat
  or down release over release once a second Council release exists to compare against.

## Risks

- **Correlated blind spots.** Same-model participants share training-derived blind spots even with
  stance diversity. Mitigation: mandatory model-tier mixing (INV-O-9) is structural, not advisory;
  residual risk is named, not eliminated (requirements §1.3).
- **A relay that homogenizes.** An LLM-authored relay would become an n+1th debater. Mitigation:
  the Relay is code, never an LLM call (ARC-2); `relay.py`'s own determinism test is the guard.
- **Premature convergence.** Agreement without verification reads as consensus. Mitigation: the
  `premature` predicate plus the mandatory perturbation round (FR-ORC-9); ACC-3 is the fixture.
- **Cost/turn blowout with no dollar cap in wave 1.** A turn-based budget alone can still run long
  on a slow model tier. Mitigation: `maxTurns` per participant per round, `R_max` per phase, and
  `budget_exhausted` as a first-class terminal status (FR-BUD-1/2), never a silent truncation.
- **Platform facts this design depends on being wrong.** Nested subagent spawning, `SubagentStop`
  blocking, hook-input caller identity, and per-spawn model override are all unverified (design
  §14). Mitigation: every REQ that would need one of these names its fallback; none is load-bearing
  for wave 1's own acceptance.
- **A future wave loosening the never-surface-identity non-goal without a new decision record.**
  Mitigation: the non-goal is stated as absolute in this PRD specifically so a change requires a
  new ADR against this record, never a silent widening inside a member's own body.
- **The vendored requirements corpus going stale relative to a future RSI decision.** Mitigation:
  the vendored files are frozen at their vendoring date (frontmatter `status: vendored`); a design
  change goes into the Ratified Design's own amendment section, never a hand-edit of the vendored
  source.

## Open questions

Deferred to a later wave or a later owner ruling; none block wave 1's spec-lock.

1. Dollar-denominated `cost_cap` (requirements CFG-7, OPEN-7): deferred past wave 1 per the
   owner's turn-based-only ruling; revisit once a second RSI member needs cross-run cost
   comparison.
2. Embedding-based dedupe availability (requirements OPEN-5): wave 1 ships the deterministic
   text-normalization fallback only; a deterministic on-device embedder is a future wave's own
   platform-fact check, not a wave-1 blocker.
3. Whether a future Apprentice or Ratchet RSI member shares Council's `scripts/` machinery
   (`relay.py`-shaped anonymization, `converge.py`-shaped state adjudication) or grows its own:
   deferred until a second member is actually designed.
4. Whether `council-review`'s audit output should itself feed RSI's own framework-level metrics
   dashboard, or stay a per-run report: deferred, no dashboard commitment in this PRD.

## Links

- Vendored source (normative for anything this PRD does not itself restate):
  `docs/source/council-plugin-design.md`, `docs/source/council-requirements.md`.
- Founding intent: `idr-0001` (plausible failure, locked). Council's conductor-as-protocol and
  generator != certifier discipline are this IDR applied to a deliberation framework rather than a
  build pipeline.
- Composes: this repo's own `make-record` (frontmatter and lock discipline for any decision record
  a Council run's Report cites back to), `residency-rules` (every Council member's own tier/
  cadence/species declaration).
- Earns: `ratified-design-rsi` (decisions C1..Cn), `spec-rsi` (requirement grain, REQ-C1-01..).
- Cites: `adr-0002-self-sufficient-core` (the peer-architecture precedent RSI's own placement
  beside `sdlc` follows), `adr-0005-plugin-namespace` (the target marketplace/plugin naming this
  PRD's own plugin id, `rsi@adia`, is authored against).
