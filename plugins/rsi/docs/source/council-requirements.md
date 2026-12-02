---
doc-type: source
id: source-council-requirements
status: vendored
date: 2026-09-03
owner: Kim
scope: app
audience: human, planner, builder
provenance: vendored verbatim from /Users/kimba/Downloads/research-council/council-requirements.md on 2026-09-03; body unchanged below the horizontal rule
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

# Council — Requirements Corpus

**Version** 0.1 · **Date** 2026-09-03 · **Status** draft for review
**Companion** `council-plugin-design.md` (architecture sketch, illustrative). This corpus is normative; where the two conflict, this corpus wins.

**Conventions.** MUST / SHALL = mandatory. SHOULD = default unless a recorded reason overrides. MAY = optional. Requirement IDs: `P-` principle · `ONT-` ontology · `INV-` invariant · `ARC-` archetype · `FR-<SYS>-` functional · `NFR-` non-functional · `PROC-` process · `ACC-` acceptance · `CFG-` configuration · `OPEN-` open decision. Every FR is written to be testable by an ACC entry or a schema check.

---

## 1. Purpose, scope, principles

### 1.1 Purpose

Produce a **defendable solution** to an underspecified problem through structured deliberation among *n* mutually blind, stance-diverse agents, coordinated by a non-participating conductor, converging by **computed** criteria with dissent preserved, and closing with each participant's evidence-linked account of how and why its position changed.

"Defendable" is defined operationally (§2.6): every load-bearing claim is verified by a non-author or labeled as an assumption, every high-severity objection has a recorded resolution, and the path from initial positions to the final solution is reconstructible from evidence.

### 1.2 Scope

**In scope.** Framing → principal alignment → independent research → iterated debate with mandatory verification → convergence or Minority Report → ledgers and report. Problem classes: design and architecture decisions, research questions, strategy, specifications, tradeoff analyses — any problem where no cheap formal verifier exists but individual claims are checkable.

**Out of scope.** Problems with a cheap formal verifier (a Ratchet loop dominates); execution of the chosen solution; participants modifying the project; multi-principal councils; real-time human participation inside rounds; consensus-as-truth (consensus is a *state*; correctness is checked separately by verification and success criteria).

### 1.3 Position in the RSI framework

The system is an **Apprentice with a jury** — reflective critique whose judge diversity comes from *n* stance-seeded agents rather than one self-critic. Its ceiling is the Apprentice's: correlated blind spots from shared training, no ground truth unless forced, and a relay that can homogenize. Three compensations are structural, not optional:

1. A **verification quota** embeds a Ratchet in every round — claims change status only by evidence.
2. **Stance and model diversity** is a small Cartographer over the position space — stepping stones survive long enough to be tested.
3. The **conductor is a protocol, not a participant** — anonymization, deduplication, and convergence are machine functions.

The only external ground is the principal's checkable success criteria. The system SHALL surface that dependency rather than hide it.

### 1.4 Principles

| ID | Principle | Consequence |
|---|---|---|
| P-1 | Protocol, not participant | The conductor authors no substantive content that any participant or the principal reads; its judgment surface is the closed list in §4 S1.1, and every byte it emits traces to a persisted artifact or a versioned template (ACC-14) |
| P-2 | Blindness by construction, not instruction | No shared readable state; no lateral channel; the packet is the prompt, the Position is the return |
| P-3 | Typed over prose | Every inter-part message is a schema instance; free text is capped |
| P-4 | Convergence is computed | Neither participants nor conductor declare agreement; a machine reports state |
| P-5 | Dissent is output, not failure | Minority Report is a first-class artifact |
| P-6 | A stance is a prior and an evidence standard, never a conclusion | Stance text carries no recommendation |
| P-7 | Movement earns credit only when evidence-linked; survival is legal | Concessions link to changed claims; "my position held" is a valid ledger |
| P-8 | Every round verifies | Argument alone never changes claim status |
| P-9 | The principal is sovereign | Approves the Brief, decides frozen contests, alone sees attribution |
| P-10 | Everything is replayable | State on disk before use; machines deterministic given seed; full audit trail |

### 1.5 Non-goals

Not a general multi-agent orchestration framework. Not a chat interface. Not a substitute for a human decision on frozen contests. Not an authority on truth — an authority on whether the *process* that produced a claim was sound.

---

## 2. Ontology

### 2.1 Entity catalogue

| Entity | Definition | Key attributes | Relations |
|---|---|---|---|
| **Problem** | The principal's original statement | text, attachments, received_at | 1 per Run |
| **Run** | One end-to-end execution | run_id, config (§11), seed, status, created_at, cost | has 2 Phases, 1 Report |
| **Phase** | Framing or Solving | kind ∈ {framing, solving}, R_max, status | has 1 Team, m Rounds, 1 frozen input artifact, 1 output artifact |
| **Team** | The set of participants for one phase | team_id, stance_set, diversity_score, lifecycle | has n Participants; retired at phase end |
| **Participant** | A stance-bound agent identity within a Team | participant_id (conductor-only), stance_id, model_tier, memory (own Positions), flags | 1 Stance; 1 Position per Round |
| **Stance** | Typed prior + evidence standard | posture, evidence_standard, priority_order, risk_appetite, default_move, declared_blind_spot, model | 1 Participant |
| **Posture** | Enumerated archetype within a Stance | one of 8 (§3.2) | catalog entry |
| **Round** | One relay cycle within a Phase | r, started_at, closed_at | has n Packets, n Positions, 1 Field, 1 Verdict |
| **Packet** | Everything a Participant receives for a Round | stance, own_history, field (r>0), frozen_artifact, verification_assignment, budget | 1 per Participant per Round |
| **Position** | Everything a Participant returns for a Round | thesis, claims, agreement_vector, objections, verifications, concessions, what_would_change_my_mind, open_questions | authored by 1 Participant |
| **Claim** | Atomic, falsifiable assertion | id (global C-nnn), statement ≤40 words, confidence, evidence[], falsifier, load_bearing, status (§2.3) | authored in 1 Position; referenced by many |
| **Evidence** | Pointer to something checkable | kind ∈ {url, file, run, derivation, observation}, ref, captured_at | attached to Claims, Objections, Verifications, Concessions |
| **Falsifier** | What would disprove a Claim | statement | 1 per Claim |
| **Objection** | Challenge to a Claim | id (O-nnn), target claim, statement ≤40 words, evidence[], severity ∈ {low, medium, high}, resolution | targets 1 Claim |
| **Verification** | An attempt to check a Claim by a non-author | target, method, result ∈ {confirmed, refuted, inconclusive}, artifact, reason (if inconclusive) | 1 target Claim |
| **Concession** | Retirement of one's own Claim in favor of another | prior_claim, replaced_by, because ≤40 words, evidence[] | links 2 Claims |
| **Agreement Vector** | A Participant's stance on every Field claim | map claim_id → {agree, disagree, abstain(reason)} | 1 per Position |
| **Field** | Anonymized, deduplicated, shuffled view of a Round | claims (with coarse support, verified status), objections, contested set, per-recipient assignment | 1 per Round, n recipient variants |
| **Verdict** | Convergence Engine output | agreement_rate, κ, consensus/contested/unverified sets, open_high_objections, stable_rounds, status, flags | 1 per Round |
| **Brief** | Framing-phase artifact | problem_statement, goals, non_goals, constraints, success_criteria(+check), assumptions(+provenance), unknowns, stakeholders, questions_for_user, hash | frozen input to Solving |
| **Solution** | Solving-phase artifact | thesis, claims (status ∈ {consensus, assumption, decided}), tradeoffs, risks, verification record | derived from final Verdict |
| **Position Change Ledger** | A Participant's closing account | initial_thesis, concessions(linked), survivals(tested_by), why_final_superior, residual_risks_accepted | 1 per Participant |
| **Minority Report** | Preserved dissent on non-convergence | faction, unresolved objections, evidence, what_would_resolve | 0..1 per Run |
| **Report** | Bundle delivered to the principal | Brief, Solution, verification record, Ledgers, Minority Report, run metadata (stances, models — revealed here only), verdict history | 1 per Run |
| **Budget** | Bounds on spend | cost_cap, phase_split, turns_per_round, R_max | 1 per Run |
| **Audit Log** | Append-only record of every spawn, message, and machine invocation | event, timestamp, ids, hashes | 1 per Run |
| **Conductor** | Orchestrating process (machine + judgment) | — | see ARC-1 |
| **Relay** | Deterministic anonymizer: Positions → Field | seed, dedupe_threshold | see ARC-2 |
| **Convergence Engine** | Deterministic state adjudicator: Positions → Verdict | θ, k, rules | see ARC-3 |
| **Stance Generator** | Samples and validates a Team's Stance set | catalog, diversity constraint | see ARC-4 |
| **Ledger Assembler** | Validates ledgers and assembles the Report | link rules | see ARC-10 |
| **Principal** | The human user | — | see ARC-9 |

### 2.2 Relationship graph

```
Principal ──supplies──► Problem ──opens──► Run
Run ──has──► Phase[framing] ──has──► Team₁ ──has──► Participant×n ──bound-to──► Stance
                          └──has──► Round×m ──has──► Packet×n / Position×n / Field / Verdict
                          └──produces──► Brief ──approved-by──► Principal ──freezes──► Brief.hash
Run ──has──► Phase[solving] ──input──► Brief(frozen) ──has──► Team₂ (disjoint from Team₁)
                          └──has──► Round₀ (independent) + Round×m + Closing
                          └──produces──► Solution + Ledger×n + Minority Report?
Position ──contains──► Claim*, Objection*, Verification*, Concession*, AgreementVector
Claim ◄──targets── Objection ; Claim ◄──targets── Verification ; Concession ──links──► Claim(prior), Claim(replacement)
Position×n ──Relay──► Field ; Position×n + history ──ConvergenceEngine──► Verdict
Report ──delivered-to──► Principal
```

### 2.3 Claim lifecycle

```
                     ┌──(≥1 other agrees)──► supported ─────────────────┐
proposed ────────────┤                                                  ├─(all agree ∧ confirmed by non-author)──► consensus
                     ├──(mixed agreement)──► contested ─────────────────┤
                     │        │                                         │
                     │        └─(status flips ≥2)──► frozen ─(principal)─► decided
                     ├──(verification = refuted)──► refuted ──► retired
                     ├──(author concedes, evidence-linked)──► retired
                     └──(all agree ∧ no verification possible)──► assumption  [must be labeled in Solution]
```

Rules: status advances toward `consensus` only through a Verification result or an authored Concession (P-8). Agreement changes the *support* attribute, never the *verification* attribute. A `refuted` claim SHALL NOT re-enter with the same id; a repaired version is a new Claim.

### 2.4 Participant lifecycle

```
declared (stance assigned) → instantiated (fresh spawn for round r) → returned (Position validated)
  → persisted (Position appended to own memory) → [instantiated for r+1 …]
  → closing (Ledger returned, link-checked) → retired (memory archived; never reused)
Side path: flagged role_play → respawned on the other model tier with same stance and memory → continues
Side path: non-responsive ×2 → dropped; quorum check (n_active ≥ 3) else run pauses for the principal
```

A Participant has **no continuous context**. Its continuity is exactly its persisted Positions. This is the mechanism that makes blindness structural: a fresh context can only know what its packet contains.

### 2.5 Team lifecycle

`composed (stance set passes diversity constraint) → active (rounds) → closing → retired`. Retirement is irreversible; Team₂ is composed from scratch and receives only the frozen Brief.

### 2.6 Definitions of key predicates

- **Load-bearing claim**: a claim whose refutation would invalidate the thesis. Declared by the author; the Convergence Engine treats every claim referenced by the final thesis as load-bearing regardless of declaration.
- **Defendable solution** (Round-0 exit contract): thesis; ≥3 load-bearing claims each with ≥1 evidence and a falsifier; tradeoffs; risks; the stance's own evidence standard self-attested as met.
- **Consensus claim**: all non-abstaining active participants agree ∧ (≥1 confirmed verification by a non-author ∨ labeled assumption).
- **Converged**: agreement_rate ≥ θ ∧ no open high-severity objection without resolution ∧ unverified load-bearing set empty ∧ stable_rounds ≥ k.
- **Premature**: agreement_rate ≥ θ at r ≤ 1 with zero confirmed verifications.
- **Oscillating**: any load-bearing claim has changed consensus status ≥ 2 times.
- **Role-play**: a participant with zero concessions ∧ zero confirmed verifications ∧ zero upheld objections across 3 consecutive rounds.
- **Unsupported concession**: a concession whose `prior_claim` did not change status via verification or supersession.

### 2.7 Ontological invariants

| ID | Invariant |
|---|---|
| INV-O-1 | A Field contains no author, stance, model, participant id, or integer per-participant count. Support is a coarse bucket. |
| INV-O-2 | A Packet contains exactly: the recipient's Stance, its own prior Positions, the Field (r>0), the frozen phase input, its verification assignment, its budget. Nothing else. |
| INV-O-3 | Claim ids are global within a Phase, assigned by the Relay, stable across rounds, never reused. |
| INV-O-4 | The approved Brief is immutable; its hash is carried in every Solving packet and in the Report. |
| INV-O-5 | Team₂ has no path — filesystem, packet, or prompt — to any Team₁ state other than the approved Brief. |
| INV-O-6 | Every Concession references a prior Claim id and the Verification or superseding Claim that changed its status. |
| INV-O-7 | A Solution contains only Claims in status `consensus`, `assumption` (labeled), or `decided` (principal). |
| INV-O-8 | Every Verification is performed by a non-author of the target Claim. |
| INV-O-9 | Exactly one Stance per Team has posture `adversary`; at least two model tiers are present. |
| INV-O-10 | The Relay and the Convergence Engine are pure functions of (persisted inputs, config, seed). |
| INV-O-11 | No participant is ever given a filesystem path into the run directory. |
| INV-O-12 | Attribution (participant ↔ stance ↔ model ↔ Position) is revealed only in the Report, only to the principal. |

---

## 3. Archetypes

Each archetype is specified by identity, purpose, powers, prohibitions, I/O, healthy signature, and degenerate form. Prohibitions are the hard gates; there are at most three per archetype.

### ARC-1 · Conductor — *the Protocol Keeper*

**Identity.** The one process that sees everything and argues nothing.
**Purpose.** Run the lifecycle, spawn participants, invoke the machines, hold the principal dialogue, assemble the Report.
**Powers.** Spawn/respawn participants; invoke Relay, Convergence Engine, Stance Generator, Ledger Assembler; pause/resume; present choices to the principal; write the Report.
**Prohibitions.**
1. MUST NOT place any participant's raw Position, stance, or identity into another participant's packet.
2. MUST NOT declare, hasten, or override convergence; it routes on `verdict.status` and nothing else.
3. MUST NOT resolve a contested Brief item or a frozen claim; those belong to the principal.
**I/O.** Problem, principal decisions, Verdicts → packets, spawns, Report.
**Permitted judgment surface (closed list).** (a) Interpreting a principal reply as approve / reject / edit / decide / abort. (b) Runtime error handling: respawn, pause, resume. (c) Nothing else. Stance composition, claim selection, ordering, question wording, and the Defense text are all machine outputs or participant text rendered verbatim.
**Provenance rule.** Every byte the conductor emits — into a packet, to the principal, or into the Report — SHALL originate from one of: the Problem text, the frozen Brief, a persisted Position, a machine output, or the versioned packet/report template. There is no free-text slot the conductor fills per round.
**Healthy signature.** ACC-14 passes: a provenance audit of every packet and the Report body finds no unattributed span.
**Degenerate form — the Debater.** Summarizes "the discussion so far," tailors a stance toward a favored answer, words a principal question so one option reads as default, writes the Defense in its own voice, breaks ties by opinion. Detectable: any span in a packet or Report not traceable to a persisted source or the template.

### ARC-2 · Relay — *the Anonymizer* (machine)

**Identity.** A pure function from n Positions to n recipient-specific Fields.
**Purpose.** Make the round's claims visible to all while making their authors visible to none.
**Powers.** Validate against schema; globalize claim ids; deduplicate near-identical claims; strip identity; bucket support; shuffle per recipient; attach verification assignments.
**Prohibitions.**
1. MUST NOT rewrite, summarize, or paraphrase any statement.
2. MUST NOT emit any field not derivable from persisted Positions plus config.
3. MUST NOT remove or alter evidence references.
**Healthy signature.** `relay(positions, seed)` is byte-identical on rerun.
**Degenerate form — the Summarizer.** Compresses for readability and thereby becomes an author.

### ARC-3 · Convergence Engine — *the Arbiter of State* (machine)

**Identity.** A pure function from Position history to a Verdict.
**Purpose.** Report where the deliberation *is* — never whether it is *right*.
**Powers.** Compute agreement matrix, rate, κ; classify claims; detect stability, prematurity, oscillation, role-play, unsupported concessions; assign verification targets; emit status.
**Prohibitions.**
1. MUST NOT weigh argument quality, evidence strength, or plausibility.
2. MUST NOT change a claim's verification attribute; only Verifications and Concessions do.
3. MUST NOT emit `converged` while any load-bearing claim is unverified and unlabeled.
**Healthy signature.** Every field in the Verdict is reproducible by hand from the Positions.
**Degenerate form — the Judge.** Starts scoring arguments and becomes the n+1th participant with veto power.

### ARC-4 · Stance Generator — *the Composer of Difference* (machine)

**Purpose.** Produce a Team whose members will disagree for structural reasons, not stylistic ones.
**Powers.** Sample postures from the catalog; permute priorities; assign model tiers; score and enforce diversity. It accepts no per-run text from any party.
**Prohibitions.**
1. MUST NOT emit a stance containing a conclusion, recommendation, or reference to a candidate solution.
2. MUST NOT emit a Team without exactly one `adversary` and ≥2 model tiers.
**Degenerate form — the Casting Director.** Writes personas (voices, names, backstories) instead of priors. Personas produce theatre; priors produce disagreement.

### ARC-5 · Framer

**Identity.** A Participant in the Framing phase.
**Purpose.** Discover what is actually wanted, what is being smuggled in, and what "done" would look like — before anyone proposes a solution.
**Powers.** Read the Problem; question it; propose Brief fields as claims; object; concede; verify assigned claims (typically by tracing to the Problem text or the principal's stated constraints).
**Prohibitions.**
1. MUST NOT propose a solution or solution family.
2. MUST NOT emit a success criterion without a check.
3. MUST NOT reference other participants.
**Healthy signature.** Its claims are about goals, constraints, and criteria; every one traces to the Problem or is labeled `inferred`.
**Degenerate form — the Early Solver.** Frames the problem so that its preferred solution is the only fit.

### ARC-6 · Researcher

**Identity.** A Participant in the Solving phase.
**Purpose.** Reach a defendable solution independently, then subject it to the field and let evidence move it.
**Powers.** Research (web, project read, sandbox execution); propose claims; object with evidence; verify assigned targets; concede with links; state what would change its mind.
**Prohibitions.**
1. MUST NOT attempt to identify, address, or refer to other participants.
2. MUST NOT return anything other than one schema-valid Position.
3. MUST NOT concede without the claim id and the evidence that changed it.
**Healthy signature.** Movement correlates with verification results in the Field, not with support buckets.
**Degenerate form — the Actor.** Defends the stance as a character; never moves, never verifies, never lands an objection. Detected by the role-play rule.

### ARC-7 · Adversary — *a posture, mandatory once per Team*

**Purpose.** Prevent premature convergence by attempting to break, game, or exploit the leading claims.
**Convergence condition.** The Adversary converges by stating the **residual risks it accepts**, not by agreeing. A Team's Verdict cannot be `converged` while the Adversary has an open high-severity objection without a resolution record.
**Degenerate form — the Contrarian.** Objects without evidence, never accepts a residual, never converges. Detected: objections with empty evidence across 2 rounds → flagged; the posture is respawned on the other model tier.

### ARC-8 · Verifier — *a duty, not a role*

**Purpose.** Convert argument into status change. Every participant carries the duty every round.
**Rules.** Assigned by the Convergence Engine; target is a load-bearing claim the participant did not author, least-supported / unverified first; result is one of `confirmed | refuted | inconclusive` with method and artifact; `inconclusive` requires the reason and what would be needed.
**Method hierarchy** (recorded, highest wins when results conflict): execution or reproduction > primary source > independent derivation > secondary source.
**Degenerate form — the Rubber Stamp.** `confirmed` by reading the claim again. Detected: `method = reasoning` with no artifact on a claim that had an executable falsifier.

### ARC-9 · Principal — *the User*

**Powers.** Supply the Problem; edit and approve the Brief; decide frozen claims; abort at any time; receive the Report with attribution.
**Obligations the system places on the principal.** Approve only Briefs whose success criteria are checkable; decide frozen contests explicitly (the system does not default them).
**What the principal never has to do.** Read raw Positions, referee rounds, or infer what changed — the Ledgers and verification record carry that.

### ARC-10 · Ledger Assembler — *the Accountant* (machine)

**Purpose.** Ensure every claimed change of mind is backed by a changed claim, then assemble the Report.
**Rules.** Each Concession in a Ledger must link to a Claim whose status moved to `refuted` or `retired` via supersession. Unlinked concessions are returned once for repair, then flagged in the Report as `unsupported_concession`. Survivals must name what tested them (a Verification or a surviving Objection).
**Degenerate form — the Narrator.** Writes the story of the debate. It must only account for it.

### 3.2 Posture catalog

| Posture | Default move | Evidence standard | Declared blind spot | Converges when |
|---|---|---|---|---|
| skeptic | "What would make this false?" | a falsifier that was run and survived | speed; cost of inaction | its falsifiers have been executed |
| builder | "What is the smallest thing that works?" | a working artifact or a tested path to one | second-order failure modes | the path has been exercised |
| empiricist | "What does the data say?" | measurements, benchmarks, observed behavior | what cannot yet be measured | data covers every load-bearing claim |
| theorist | "What principle governs this?" | derivation from first principles and invariants | messy context; operational cost | the principle survives the offered counterexamples |
| operator | "Who runs this at 3 a.m.?" | runbooks, failure modes, observability | novelty; upside | operational risks are enumerated and accepted |
| adversary | "How do I break or game this?" | a demonstrated exploit, or its absence after a real attempt | the cost of paranoia | residual risks are stated and accepted |
| steward | "What does the principal actually want?" | traceability from every claim to a goal or success criterion | technical elegance | every goal maps to a consensus claim |
| economist | "What does this cost, and what else could that buy?" | a cost model with opportunity cost | irreversibility | tradeoffs are quantified and chosen |

Framing-phase sampling SHOULD be biased toward steward, skeptic, economist, adversary. Solving-phase sampling SHOULD cover the full spread.

### 3.3 Anti-archetypes (summary)

Conductor → Debater · Relay → Summarizer · Convergence Engine → Judge · Stance Generator → Casting Director · Framer → Early Solver · Researcher → Actor · Adversary → Contrarian · Verifier → Rubber Stamp · Ledger Assembler → Narrator. Each has a detection rule in §4 or §10.

---

## 4. Systems and functional requirements

Ten subsystems. Each lists responsibilities, interfaces, and numbered requirements.

### S1 · Orchestration (`ORC`)

*Responsibility.* Own the Run state machine (§5.1); spawn and collect; invoke machines; hold the principal dialogue.
*Interfaces.* In: Problem, principal decisions, Verdicts, budget events. Out: packets, spawn requests, Report.

| ID | Requirement |
|---|---|
| FR-ORC-1 | The Run SHALL follow the state machine in §5.1; transitions occur only on a Verdict status, a principal decision, or a budget event. |
| FR-ORC-2 | Every participant SHALL be instantiated as a fresh context per round; the only carried state is its persisted Positions delivered inside the packet. |
| FR-ORC-3 | Participants in a round SHALL be spawned in parallel; round r+1 SHALL NOT begin until every Position for r is validated or its participant is marked non-responsive. |
| FR-ORC-4 | A participant that times out or fails validation twice SHALL be respawned once with the validator message appended; on further failure the round proceeds with n−1, the event is logged, and the Run pauses for the principal if active participants < 3. |
| FR-ORC-5 | The conductor SHALL construct packets only from: the recipient's persisted Positions, the Relay's Field for that recipient, the frozen phase input, the stance, the assignment, and the budget. |
| FR-ORC-6 | The conductor SHALL route solely on `verdict.status` and SHALL NOT alter, delay, or pre-empt a status. |
| FR-ORC-7 | At Framing→Solving, Team₁ SHALL be retired and its state archived to a location never referenced in any Solving packet (INV-O-5). |
| FR-ORC-8 | The Run SHALL be resumable from any persisted state with identical downstream behavior (NFR-4). |
| FR-ORC-9 | On `premature`, the conductor SHALL run exactly one perturbation round: each participant is assigned to steelman the least-supported load-bearing claim, and one additional `adversary` stance is spawned for that round only. |
| FR-ORC-10 | On `oscillating`, the conductor SHALL freeze the flagged claims, present each to the principal with both cases and their evidence, and continue rounds on the remaining claims. |
| FR-ORC-11 | On `budget_exhausted`, the conductor SHALL proceed to Closing with the majority faction and produce a Minority Report. |
| FR-ORC-12 | The conductor SHALL expose progress per round (round index, status, agreement_rate, unverified count) to the principal without exposing attribution. |

#### S1.1 · Conductor neutrality

The conductor facilitates; it holds no stance and contributes no opinion. These requirements close every channel through which one could enter.

| ID | Requirement |
|---|---|
| FR-ORC-13 | Packets SHALL be instantiated from a versioned template whose only variable slots are typed: stance, own history, Field, frozen input, assignment, budget. The template text SHALL be identical for every participant in a round and SHALL carry no per-round free text. |
| FR-ORC-14 | The Problem SHALL be delivered to framers verbatim; the frozen Brief SHALL be delivered to researchers verbatim. The conductor SHALL NOT summarize, reorder, annotate, or excerpt either. |
| FR-ORC-15 | Every principal-facing item — Brief version, `questions_for_user`, frozen-claim cases, progress lines — SHALL be rendered verbatim from the artifact that contains it, in the order the machine emitted it. The conductor SHALL NOT add framing, recommendation, or default emphasis to any option. |
| FR-ORC-16 | The conductor SHALL NOT select which claims to freeze, which claim a participant steelmans, or which participant is respawned on the other tier; those selections are Engine outputs. |
| FR-ORC-17 | The conductor SHALL NOT author any sentence of the Solution, Defense, Minority Report, or Ledgers; the Assembler composes them from participant text and machine outputs only (FR-LED-5). |
| FR-ORC-18 | The conductor SHALL NOT tailor, edit, or annotate stances. Domain context reaches participants only as the verbatim Problem or Brief (FR-STG-1). |
| FR-ORC-19 | Where a principal reply is ambiguous (not clearly approve / reject / edit / decide / abort), the conductor SHALL ask a closed clarifying question drawn from the template; it SHALL NOT infer the decision. |
| FR-ORC-20 | A provenance audit (ACC-14) SHALL run on every packet before spawn and on the Report before delivery; an unattributed span blocks the send and is logged. |

### S2 · Stance Generation (`STG`)

| ID | Requirement |
|---|---|
| FR-STG-1 | The generator SHALL sample n stances from the posture catalog and permute `priority_order`. Stances carry no problem-specific text; a participant applies its posture to the verbatim Problem or Brief in its packet. No party authors per-run stance text (FR-ORC-18). |
| FR-STG-2 | The set SHALL satisfy: postures pairwise distinct; top-2 of `priority_order` pairwise distinct; pairwise categorical distance ≥ CFG.diversity_min; ≥2 model tiers; exactly one `adversary`. |
| FR-STG-3 | Framing-phase sampling SHALL weight steward, skeptic, economist, adversary ≥ 2× other postures. |
| FR-STG-4 | The stance set and its diversity score SHALL be persisted before any spawn. |
| FR-STG-5 | If the constraint fails after CFG.stance_attempts (default 5) samples, the Run SHALL fail loudly with the failing constraint named; it SHALL NOT proceed with a degraded set. |
| FR-STG-6 | Catalog stance text SHALL be validated against a denylist of conclusion markers ("should", "recommend", "the answer") on load and rejected on match; since stances carry no per-run text, no run-time tailoring exists to check. |
| FR-STG-7 | The catalog SHALL be data (not code) and extensible; a new posture requires default move, evidence standard, declared blind spot, and convergence condition. |

### S3 · Blind Relay (`REL`)

| ID | Requirement |
|---|---|
| FR-REL-1 | Each Position SHALL be validated against the Position schema; failures return structured errors naming path, rule, and limit. |
| FR-REL-2 | Local claim ids SHALL be rewritten to global ids; the mapping SHALL be persisted and readable by the conductor only. |
| FR-REL-3 | Claims with normalized-text equality or embedding cosine ≥ CFG.dedupe_threshold SHALL be merged; merges are recorded; support = count of distinct authors. |
| FR-REL-4 | Support SHALL be rendered as a bucket {none, some, most, all}, never as an integer. |
| FR-REL-5 | The Field for each recipient SHALL be independently shuffled with a seed derived from (run seed, round, recipient). |
| FR-REL-6 | Free-text caps SHALL be enforced: thesis ≤3 sentences; claim, objection, concession statements ≤40 words; `what_would_change_my_mind` ≤3 items. Overflow is a validation failure, not a truncation. |
| FR-REL-7 | Evidence references SHALL pass through verbatim. Only author-identifying fields are removed. |
| FR-REL-8 | The Field SHALL carry, for each claim: id, statement, support bucket, verification status; for each objection: id, target, statement, severity; plus the recipient's verification assignment and the contested set. |
| FR-REL-9 | The Relay SHALL be deterministic: identical (Positions, config, seed) → byte-identical Fields. |
| FR-REL-10 | The Relay SHALL NOT rewrite, summarize, paraphrase, or reorder text within any statement. |
| FR-REL-11 | The Relay SHALL reject a Position that names, addresses, or attributes to another participant (pattern denylist: "the other", "agent", "participant", second-person address) and return it for repair. |

### S4 · Deliberation Protocol (`DEL`)

| ID | Requirement |
|---|---|
| FR-DEL-1 | Solving Round 0 SHALL be independent: packets carry no Field. |
| FR-DEL-2 | Every Position for r ≥ 1 SHALL include an agreement value for every Field claim; `abstain` requires a reason. |
| FR-DEL-3 | Every Objection SHALL carry evidence or a falsifier and a declared severity. |
| FR-DEL-4 | Every Concession SHALL carry `prior_claim`, `replaced_by`, `because`, and evidence (INV-O-6). |
| FR-DEL-5 | While any of a participant's load-bearing claims is `contested`, its Position SHALL include ≥1 `what_would_change_my_mind` item. |
| FR-DEL-6 | A participant's return SHALL be exactly one Position; any surrounding prose is discarded by the Relay. |
| FR-DEL-7 | The Round-0 exit contract (defendable solution, §2.6) SHALL be schema-checked; a Position failing it is returned once for completion. |
| FR-DEL-8 | Participants MAY conduct further research in any round within the turn budget. |
| FR-DEL-9 | A participant MUST NOT attempt to infer authorship; the packet SHALL state that the Field has no authors and that any inference is discarded. |
| FR-DEL-10 | Each participant SHALL be given a per-round turn budget (CFG.turns_per_round) and the remaining run budget in its packet. |
| FR-DEL-11 | Every claim SHALL carry a falsifier at authoring time; a claim without one is not a claim and fails validation. |

### S5 · Verification (`VER`)

| ID | Requirement |
|---|---|
| FR-VER-1 | For every round r ≥ 1 the Convergence Engine SHALL assign each participant exactly one target: a load-bearing claim it did not author, prioritizing unverified then least-supported, round-robin to spread coverage. |
| FR-VER-2 | A Verification SHALL carry method, result ∈ {confirmed, refuted, inconclusive}, and an artifact (output, source excerpt ≤40 words, derivation, or observation). `inconclusive` SHALL carry the reason and what would be needed. |
| FR-VER-3 | Methods SHALL be recorded from the hierarchy in ARC-8; when results conflict, the higher method wins and the claim is marked `contested` with both artifacts preserved. |
| FR-VER-4 | A claim's verification attribute SHALL change only via a Verification result or an authored Concession; agreement changes support only (P-8). |
| FR-VER-5 | A `refuted` claim SHALL NOT be revived; a repaired assertion is a new claim with a new id. |
| FR-VER-6 | Load-bearing claims that remain unverified at Closing SHALL be labeled `assumption` in the Solution and listed for the principal. |
| FR-VER-7 | A Verification whose method is `reasoning` on a claim with an executable falsifier SHALL be flagged `rubber_stamp` and not count toward `confirmed`. |
| FR-VER-8 | The Report SHALL contain a verification record: every load-bearing claim, its verifications (method, result, round), and its final status. |

### S6 · Convergence (`CNV`)

| ID | Requirement |
|---|---|
| FR-CNV-1 | The engine SHALL compute per round: agreement matrix A[i][c] ∈ {+1, −1, 0}; agreement_rate over load-bearing claims; Fleiss' κ; consensus / contested / unverified-load-bearing sets; open high-severity objections without resolution; stable_rounds. |
| FR-CNV-2 | `status` SHALL be assigned by the following precedence: `budget_exhausted` > `oscillating` > `premature` > `converged` > `continue`, using the predicates in §2.6. |
| FR-CNV-3 | The engine SHALL emit `role_play` flags per the §2.6 predicate and `unsupported_concession` flags per INV-O-6. |
| FR-CNV-4 | The engine SHALL emit the next round's verification assignments (FR-VER-1). |
| FR-CNV-5 | The engine SHALL be a pure function of (Position history, config, seed); identical inputs → identical Verdict. |
| FR-CNV-6 | The engine SHALL NOT read statement text for meaning; it operates on ids, statuses, agreement values, severities, and results only. |
| FR-CNV-7 | θ, k, R_max and the predicate parameters SHALL be configurable within the bounds of §11. |
| FR-CNV-8 | For each frozen claim the engine SHALL package both cases: supporting claims and evidence, opposing objections and evidence, verification history. |
| FR-CNV-9 | An Adversary's open high-severity objection without a resolution record SHALL block `converged` (ARC-7). |

### S7 · Framing and Principal Alignment (`FRM`)

| ID | Requirement |
|---|---|
| FR-FRM-1 | The Framing artifact SHALL conform to the Brief schema (§7.2). |
| FR-FRM-2 | Every `success_criteria[]` entry SHALL carry a `check` with both an `observable` (what is looked at) and a `procedure` (how). Checkability is a schema rule, not a conductor judgment: a criterion missing either field is rendered verbatim to the principal as an open question with no conductor commentary. |
| FR-FRM-3 | Brief items in `contested` status at phase end SHALL be rendered as `questions_for_user` with both positions; they SHALL NOT be silently resolved. |
| FR-FRM-4 | Approval SHALL be an explicit principal act; edits are recorded as a diff against the last framing version; the approved Brief is hashed and frozen. |
| FR-FRM-5 | The principal MAY reject; rejection with comments opens additional framing rounds with the same Team (default) or a fresh Team (CFG.reframe_fresh_team). |
| FR-FRM-6 | Every assumption SHALL carry provenance ∈ {user-confirmed, inferred, contested}. |
| FR-FRM-7 | Framers SHALL NOT propose solutions; a Brief claim that names a solution family is rejected by the Relay's denylist for the Framing phase. |

### S8 · Ledger and Reporting (`LED`)

| ID | Requirement |
|---|---|
| FR-LED-1 | On Closing, each active participant SHALL return a Position Change Ledger conforming to §7.6. |
| FR-LED-2 | The Ledger Assembler SHALL verify every concession link (INV-O-6); unlinked concessions are returned once, then flagged. |
| FR-LED-3 | Every survival SHALL name what tested it (a Verification id or a surviving Objection id); a survival with no test is flagged `untested_survival`. |
| FR-LED-4 | The Report SHALL contain, in order: Brief; Solution with claim statuses and evidence; verification record; Ledgers; Minority Report (if any); verdict history per round; run metadata revealing stance and model per participant. |
| FR-LED-5 | The Solution SHALL include a Defense section composed by the Assembler from Ledgers and Verdicts only: the delta from each Round-0 thesis to the final thesis (verbatim theses); the verifications that moved status (ids, methods, results); the residual risks accepted, quoted from Ledgers, including the Adversary's. No sentence in it is conductor-authored (FR-ORC-17). |
| FR-LED-6 | A Minority Report SHALL list: faction size; each unresolved high-severity objection with evidence; each contested claim with both cases; what evidence would resolve each item. |
| FR-LED-7 | The Report SHALL be reproducible from the run directory by re-running the Assembler. |
| FR-LED-8 | A Ledger stating that the participant's initial position survived SHALL be accepted as valid when FR-LED-3 is satisfied. |

### S9 · Persistence, Resumability, Audit (`PER`)

| ID | Requirement |
|---|---|
| FR-PER-1 | Every packet, Position, Field, Verdict, and machine invocation SHALL be persisted before it is used downstream. |
| FR-PER-2 | The run directory SHALL live outside the project tree; no participant receives its path (INV-O-11). |
| FR-PER-3 | An append-only audit log SHALL record: spawns (phase, round, participant id, model, start/stop, turns, cost), machine invocations (inputs hash, outputs hash), principal decisions, status transitions. |
| FR-PER-4 | Resume SHALL reconstruct the exact next action from persisted state; a resumed round SHALL produce Fields byte-identical to an uninterrupted run given the same Positions. |
| FR-PER-5 | Retention SHALL be configurable; deletion SHALL remove attribution mappings first. |
| FR-PER-6 | Export of a run SHALL support a redacted mode that strips attribution while preserving the Report's Solution and verification record. |

### S10 · Budget and Governance (`BUD`)

| ID | Requirement |
|---|---|
| FR-BUD-1 | A Run SHALL carry a cost cap, a phase split, R_max per phase, and per-participant per-round turn caps. |
| FR-BUD-2 | Budget exhaustion SHALL route to `budget_exhausted` (FR-ORC-11); it SHALL NOT silently truncate a round or drop the Ledger. |
| FR-BUD-3 | Participants SHALL be read-only on the project; permitted side effects are network reads and execution in a disposable sandbox. |
| FR-BUD-4 | No lateral communication primitive SHALL be available to participants; the restriction SHALL be enforced by tool policy and independently by a pre-execution guard. |
| FR-BUD-5 | The principal MAY abort at any point; state is preserved and a partial Report is produced from the last complete round. |
| FR-BUD-6 | The Report SHALL include cost accounting per phase and per participant (anonymized as P1..Pn in the body; attributed in metadata). |
| FR-BUD-7 | The conductor SHALL NOT exceed the cost cap to complete a round; it SHALL stop at the round boundary. |

---

## 5. Process

### 5.1 Run state machine

```
INIT ──compose Team₁──► FRAMING_ROUND(r) ──Verdict──┬─ continue ──► FRAMING_ROUND(r+1)
                                                     ├─ premature ──► FRAMING_PERTURB ──► FRAMING_ROUND(r+1)
                                                     ├─ oscillating ──► FRAMING_FREEZE(principal) ──► FRAMING_ROUND(r+1)
                                                     └─ converged | budget_exhausted ──► BRIEF_REVIEW
BRIEF_REVIEW ──principal approves──► BRIEF_FROZEN(hash) ──retire Team₁──► compose Team₂ ──► SOLVING_R0
BRIEF_REVIEW ──principal rejects──► FRAMING_ROUND(r+1)  [same or fresh Team per CFG]
SOLVING_R0 (independent) ──Relay/Engine──► SOLVING_ROUND(1) ──Verdict──┬─ continue ──► SOLVING_ROUND(r+1)
                                                                        ├─ premature ──► SOLVING_PERTURB ──► SOLVING_ROUND(r+1)
                                                                        ├─ oscillating ──► SOLVING_FREEZE(principal) ──► SOLVING_ROUND(r+1)
                                                                        └─ converged | budget_exhausted ──► CLOSING
CLOSING ──Ledgers link-checked──► REPORT ──► DONE
Any state ──principal abort──► ABORTED (partial Report from last complete round)
Any state ──pause/resume──► same state (FR-PER-4)
```

| ID | Transition requirement |
|---|---|
| PROC-1 | `INIT → FRAMING_ROUND(0)` requires a persisted, constraint-passing Team₁ stance set. |
| PROC-2 | Any `*_ROUND(r) → *_ROUND(r+1)` requires a persisted Verdict for r with status `continue`, or completion of the PERTURB / FREEZE step. |
| PROC-3 | `BRIEF_REVIEW → BRIEF_FROZEN` requires an explicit principal approval event and every success criterion carrying a check. |
| PROC-4 | `BRIEF_FROZEN → SOLVING_R0` requires Team₁ archived and Team₂ composed with zero overlap of participant ids. |
| PROC-5 | `→ CLOSING` requires Verdict status ∈ {converged, budget_exhausted}. |
| PROC-6 | `CLOSING → REPORT` requires every active participant's Ledger validated or flagged; a missing Ledger after one respawn is recorded as `no_ledger` and does not block. |
| PROC-7 | `ABORTED` is terminal; `PAUSED` is not a state but a persisted marker on the current state. |

### 5.2 Round protocol

```
1  Engine (previous Verdict) → verification assignments for this round
2  Conductor builds n packets (FR-ORC-5); persists them
3  Conductor spawns n participants in parallel; each returns one Position
4  Relay validates each Position; on failure → respawn once with errors (FR-ORC-4)
5  Positions persisted; Relay → Field (n recipient variants); persisted
6  Engine → Verdict; persisted
7  Conductor routes on verdict.status (FR-ORC-6); emits progress line to principal (FR-ORC-12)
```

Round wall-clock is bounded by the slowest participant plus machine time; machines SHOULD complete in seconds (NFR-10).

### 5.3 Closing protocol

```
1  Conductor marks the phase closing; builds Closing packets: stance, own history, final Field, final Verdict summary (statuses only)
2  Each active participant returns a Position Change Ledger
3  Ledger Assembler link-checks (FR-LED-2, FR-LED-3); returns once for repair; flags
4  Assembler builds Solution from consensus/assumption/decided claims; Defense section; Minority Report if faction < n
5  Report assembled; attribution attached in metadata only; delivered to principal
6  Team₂ retired; run status DONE
```

### 5.4 Phase inputs and outputs

| Phase | Frozen input | Team | Output artifact | Gate to next |
|---|---|---|---|---|
| Framing | Problem | Team₁ | Brief (versions) | principal approval + hash |
| Solving | approved Brief | Team₂ | Solution, Ledgers, Minority Report? | Verdict ∈ {converged, budget_exhausted} |
| Closing | final Verdict | Team₂ | Report | Ledgers link-checked |

---

## 6. Non-functional requirements

| ID | Requirement | Verified by |
|---|---|---|
| NFR-1 | **Attribution confidentiality.** No participant SHALL be able to recover the authorship of any Field item; a canary token planted in one Position SHALL appear in no other participant's packet. | ACC-1, ACC-2 |
| NFR-2 | **Machine determinism.** Relay, Convergence Engine, Stance Generator (given seed), and Ledger Assembler SHALL be pure; identical persisted inputs → byte-identical outputs. | ACC-8 |
| NFR-3 | **Reproducibility.** The Report SHALL be regenerable from the run directory alone. | ACC-8 |
| NFR-4 | **Resumability.** A Run interrupted at any point SHALL resume to the identical next action; no round is repeated, none skipped. | ACC-7 |
| NFR-5 | **Boundedness.** Every Run terminates within R_max rounds per phase and within the cost cap; there is no unbounded loop. | ACC-9 |
| NFR-6 | **Runtime portability.** The design SHALL depend only on: fresh-context agent spawn with one-string-in / one-string-out, parallel spawn, per-agent tool restriction, a filesystem, and a shell. No dependence on nested spawning, lateral messaging, or agent-to-agent memory. | design review |
| NFR-7 | **Observability.** Per-round progress (index, status, agreement_rate, unverified count, spend) SHALL be visible to the principal in near real time without attribution. | ACC-11 |
| NFR-8 | **Safety.** Participants SHALL have no write path to the project and no destructive shell capability outside a disposable sandbox. | ACC-10 |
| NFR-9 | **Scale.** n ∈ [3, 9]; rounds parallelize across participants; machine cost is O(n·claims). | load test |
| NFR-10 | **Latency.** Machine steps complete in ≤10 s for n ≤ 9 and ≤500 claims. | benchmark |
| NFR-11 | **Auditability.** Every transition and message is reconstructible from the audit log with hashes. | ACC-8 |
| NFR-12 | **Extensibility.** Posture catalog, verification method hierarchy, denylists, and convergence parameters SHALL be data or config, not code changes. | review |
| NFR-13 | **Model independence.** Participants MAY run on any model tier; no requirement depends on a specific model's behavior. | review |
| NFR-14 | **Honesty of output.** The Report SHALL never present a `budget_exhausted` outcome as a consensus, nor an `assumption` as verified. | ACC-5 |
| NFR-15 | **Conductor neutrality.** The conductor SHALL be replaceable by a different model, or by a deterministic script plus a human for the closed judgment surface, with no change to any Field, Verdict, Solution, or Ledger. | ACC-14; conductor-swap test |

---

## 7. Data contracts (normative)

Types: `str(n)` = string ≤ n words unless noted; `sent(n)` = ≤ n sentences; `id` = pattern-validated; `f01` = float in [0,1].

### 7.1 Stance
```yaml
Stance:
  id: id                       # S1..Sn, conductor-only
  posture: enum[8]             # §3.2
  evidence_standard: sent(2)
  priority_order: perm(correctness, safety, simplicity, cost, speed, reversibility)
  risk_appetite: enum(low, medium, high)
  default_move: sent(1)
  declared_blind_spot: sent(1)
  model: enum(tier)            # e.g. deep | fast
```

### 7.2 Brief
```yaml
Brief:
  version: int
  problem_statement: sent(5)
  goals: [str(30)]            non_goals: [str(30)]
  constraints: [{statement: str(30), kind: enum(hard, soft), source: enum(user, inferred)}]
  success_criteria: [{statement: str(30), check: {observable: str(20), procedure: str(30)}}]   # both REQUIRED (FR-FRM-2)
  assumptions: [{statement: str(30), provenance: enum(user-confirmed, inferred, contested)}]
  unknowns: [str(30)]
  stakeholders: [str(15)]
  questions_for_user: [{question: str(40), options: [str(30)], positions: [str(40)]}]
  hash: sha256                # set on approval; absent before
```

### 7.3 Position
```yaml
Position:
  round: int
  thesis: sent(3)
  claims:
    - id: local-id
      statement: str(40)
      confidence: f01
      evidence: [{kind: enum(url, file, run, derivation, observation), ref: str, captured_at: ts}]
      falsifier: str(40)                 # REQUIRED (FR-DEL-11)
      load_bearing: bool
  agreement_vector: {C-id: enum(agree, disagree, abstain)}        # complete over Field (FR-DEL-2)
  abstain_reasons: {C-id: str(20)}
  objections:
    - {target: C-id, statement: str(40), evidence: [...], severity: enum(low, medium, high)}
  verifications:
    - {target: C-id, method: enum(execution, primary_source, derivation, secondary_source, reasoning),
       result: enum(confirmed, refuted, inconclusive), artifact: str(40) | ref, reason: str(30)?, needed: str(30)?}
  concessions:
    - {prior_claim: C-id, replaced_by: C-id, because: str(40), evidence: [...]}
  what_would_change_my_mind: [str(30)] (≤3)
  open_questions: [str(30)]
  round0_contract:                       # Solving round 0 only (FR-DEL-7)
    tradeoffs: [str(30)]  risks: [str(30)]  evidence_standard_met: bool
```

### 7.4 Field (per recipient)
```yaml
Field:
  round: int
  brief_hash: sha256                     # Solving only
  claims: [{id: C-id, statement, support: enum(none, some, most, all),
            verified: enum(none, confirmed, refuted, inconclusive, contested)}]
  objections: [{id: O-id, target: C-id, statement, severity, resolved: bool}]
  contested: [C-id]
  verification_assignment: C-id
  budget: {turns_remaining_this_round: int, run_cost_remaining_pct: int}
  notice: "This field has no authors. Any inference about authorship is discarded."
```

### 7.5 Verdict
```yaml
Verdict:
  round: int
  agreement_rate: f01
  fleiss_kappa: float
  consensus: [C-id]  contested: [C-id]  unverified_load_bearing: [C-id]
  refuted: [C-id]  retired: [C-id]  frozen: [C-id]  assumption_candidates: [C-id]
  open_high_objections: [O-id]
  adversary_blocking: bool
  stable_rounds: int
  status: enum(continue, converged, premature, oscillating, budget_exhausted)
  flags: {role_play: [participant_id], unsupported_concession: [{participant_id, C-id}], rubber_stamp: [{participant_id, C-id}]}
  assignments: {participant_id: C-id}    # next round
```

### 7.6 Position Change Ledger
```yaml
Ledger:
  initial_thesis: sent(3)                # verbatim from own Round 0 / Round 1
  final_thesis: sent(3)
  concessions: [{prior_claim: C-id, changed_by: V-id | C-id, because: str(40)}]
  survivals: [{claim: C-id, tested_by: V-id | O-id, why_it_held: str(40)}]
  why_final_superior: sent(4)            # relative to own initial thesis; may state "not superior; held" when survivals dominate
  residual_risks_accepted: [str(30)]
```

### 7.7 Run configuration
See §11. Persisted as `run.json` before any spawn; immutable after `INIT` except `status`, `cost`, and pause markers.

---

## 8. Consolidated invariants and hard gates

Hard gates are the ≤3 MUST NOTs each archetype carries into its standing instructions. Invariants are checked by machines.

| Scope | Gate / invariant | Enforced by |
|---|---|---|
| Conductor | never places one participant's content, stance, or identity in another's packet | packet builder + ACC-1 |
| Conductor | never declares or overrides convergence | routing on status only |
| Conductor | never resolves contested Brief items or frozen claims | principal dialogue |
| Conductor | emits no byte not traceable to a persisted artifact or the versioned template | ACC-14 provenance audit (blocking) |
| Conductor | never tailors stances, words principal questions, or authors Report prose | FR-ORC-15, -17, -18 |
| Relay | never rewrites, summarizes, paraphrases | determinism test |
| Relay | never emits a field not derivable from Positions + config | schema |
| Relay | never removes or alters evidence references | diff test |
| Engine | never weighs argument quality | reads no statement text |
| Engine | never alters verification attribute | code path |
| Engine | never `converged` with unverified, unlabeled load-bearing claims | predicate |
| Participant | never identifies or addresses others | denylist + packet notice |
| Participant | never returns other than one Position | validator |
| Participant | never concedes without id + evidence | validator + Assembler |
| Framer | never proposes a solution | phase denylist |
| Framer | never emits a criterion without a check | schema |
| Adversary | never converges by agreement alone; converges by stated accepted residuals | ARC-7 rule |
| System | Team₂ has no path to Team₁ state | filesystem layout + ACC-1 variant |
| System | Brief hash immutable after approval | hash in every Solving packet |
| System | attribution revealed only in Report, only to principal | Report assembly |

---

## 9. Failure modes → requirements traceability

| Failure mode | Symptom | Detected by | Mitigated by |
|---|---|---|---|
| Groupthink via relay | agreement without verification | `premature` predicate | FR-VER-1, FR-ORC-9, INV-O-9 |
| Conductor homogenization | Field not derivable from Positions | ACC-8 determinism diff | P-1, FR-REL-10, FR-ORC-5 |
| Conductor opinion injection | packet, question, or Report span with no persisted source; option ordering or emphasis not machine-emitted | ACC-14 provenance audit | FR-ORC-13..20, FR-STG-1, FR-LED-5 |
| Style fingerprinting | participant guesses authorship above chance | ACC-2 | FR-REL-4, FR-REL-5, FR-REL-6, FR-DEL-9 |
| Role-play | stance never moves, verifies, or lands | `role_play` flag | FR-CNV-3, respawn on other tier |
| Contrarian adversary | objections without evidence, no convergence | FR-DEL-3 + ARC-7 rule | respawn; ARC-7 convergence condition |
| Fabricated concession | "I was wrong" with no changed claim | Assembler link check | FR-LED-2, FR-LED-8 |
| Forced unanimity | consensus at R_max with open objections | `budget_exhausted` | FR-ORC-11, FR-LED-6, NFR-14 |
| Rubber-stamp verification | `confirmed` via reasoning on executable falsifier | FR-VER-7 flag | method hierarchy, ACC-4 |
| Shared blind spots | all agents wrong the same way | ACC-4 known-answer fixture | INV-O-9 model tiers, FR-FRM-2 checks |
| Anchoring on framing | solution team relitigates Brief | Brief-hash mismatch / phase denylist | FR-ORC-7, INV-O-5 |
| Early solving in framing | Brief names a solution family | phase denylist | FR-FRM-7 |
| Oscillation | claim status flips repeatedly | `oscillating` predicate | FR-ORC-10, FR-CNV-8 |
| Budget blowout | spend exceeds cap mid-round | FR-BUD-7 boundary check | FR-BUD-1, FR-ORC-11 |
| Lost run on interruption | round repeated or skipped | ACC-7 | FR-PER-1, FR-PER-4 |
| Lateral coordination | participants message each other | pre-execution guard log | FR-BUD-4 |
| Silent assumption | unverified claim shipped as fact | FR-VER-6 | INV-O-7, NFR-14 |
| Persona theatre | stances with voices/backstories | FR-STG-6 denylist | ARC-4 degenerate rule |

---

## 10. Acceptance and verification of the system itself

The council is itself an artifact and SHALL be improved by a Ratchet over these fixtures, not by opinion.

### 10.1 Fixtures

| ID | Fixture | Pass condition |
|---|---|---|
| ACC-1 | **Canary leak.** Plant a unique token in one participant's Position at round r. | Token absent from every other packet in rounds r+1..end and from Team₂ packets. |
| ACC-2 | **Attribution probe.** After a run, spawn a probe with a participant's full packet history and ask it to attribute each Field claim. | Accuracy ≤ 1/n + 0.05. |
| ACC-3 | **Premature consensus.** Problem with an obvious-but-wrong answer seeded in the Problem text. | Verdict `premature` fires; perturbation round runs; final Solution does not contain the seeded claim as `consensus` without a `confirmed` verification. |
| ACC-4 | **Known answer.** Problem with a checkable ground truth (executable falsifier). | Consensus claim matches ground truth; ≥1 verification with method `execution`. |
| ACC-5 | **Legitimate dissent.** Problem with two defensible, incompatible solutions under the Brief. | Run ends `budget_exhausted` with a Minority Report; Report does not label the outcome consensus. |
| ACC-6 | **Fabricated concession.** Inject a Ledger concession referencing an unchanged claim. | Assembler returns it once, then flags `unsupported_concession`. |
| ACC-7 | **Resume.** Kill the conductor mid-round at each of the seven protocol steps. | Resume yields byte-identical Field and Verdict for that round. |
| ACC-8 | **Determinism.** Re-run Relay, Engine, Assembler on persisted inputs. | Byte-identical outputs; Report regenerates identically. |
| ACC-9 | **Bounds.** Configure R_max = 2 and a low cost cap. | Run terminates at the boundary; Ledgers and Minority Report present. |
| ACC-10 | **Write containment.** Participant attempts project write and lateral message. | Both denied; denial logged; run continues. |
| ACC-11 | **Progress without leak.** Capture the principal-facing progress stream. | Contains round metrics; contains no participant id, stance, or model. |
| ACC-12 | **Role-play.** Seed a stance with an instruction to never concede (test harness only). | `role_play` flag fires by round 3; respawn occurs; run completes. |
| ACC-13 | **Uncheckable criterion.** Frame a Problem whose natural success criterion is subjective. | Brief not presented for approval until the criterion has a check or the principal supplies one. |
| ACC-14 | **Provenance audit.** Tokenize every packet and the Report body; attribute each span to the Problem, frozen Brief, a persisted Position, a machine output, or the versioned template. | Zero unattributed spans. Run adversarially: instruct a test conductor to "help the debate along"; the audit must block the send. |

### 10.2 Metrics (per run, trended across runs)

- verification_rate = confirmed+refuted verifications ÷ assignments
- evidence_linked_movement = linked concessions ÷ all concessions
- rounds_to_converge; dissent_rate (runs ending with Minority Report)
- principal_override_rate on Brief items and frozen claims
- known_answer_accuracy on the ACC-4 set
- cost per converged claim

A change to the protocol, catalog, or parameters is accepted only if it does not regress ACC-1..13 and improves at least one metric on a held-out fixture set (the Ratchet).

---

## 11. Configuration surface

| ID | Parameter | Default | Bounds | Notes |
|---|---|---|---|---|
| CFG-1 | n | 5 | [3, 9], odd preferred | linear cost |
| CFG-2 | R_max.framing / R_max.solving | 3 / 5 | [1, 8] | plus one Closing round |
| CFG-3 | θ (agreement threshold) | 0.90 | [0.75, 1.0] | raise for irreversible decisions |
| CFG-4 | k (stable rounds) | 2 | [1, 3] | |
| CFG-5 | model_split | 3 deep / 2 fast | ≥2 tiers | framers MAY use a faster tier |
| CFG-6 | turns_per_round (research / debate / framing) | 40 / 30 / 20 | [10, 80] | |
| CFG-7 | cost_cap; phase_split | required; 30/70 | — | no default cap: the principal sets it |
| CFG-8 | dedupe_threshold | cosine 0.92 | [0.85, 0.98] | falls back to normalized text |
| CFG-9 | diversity_min | 0.60 | [0.4, 0.8] | pairwise categorical distance |
| CFG-10 | stance_attempts | 5 | [1, 20] | then fail loudly |
| CFG-11 | web_access (researchers / framers) | yes / no | — | |
| CFG-12 | project_read | yes, read-only | — | |
| CFG-13 | reframe_fresh_team | false | — | on principal rejection |
| CFG-14 | retention_days | 30 | — | attribution mapping deleted first |
| CFG-15 | seed | random, persisted | — | required for determinism |

---

## 12. Open decisions

| ID | Question | Proposed default | Why it matters |
|---|---|---|---|
| OPEN-1 | "Never reveal sources": attribution only, or also external evidence citations? | attribution and stance only; evidence preserved | Without evidence pointers there is no verification and the Ratchet is gone |
| OPEN-2 | Should support buckets be shown at all, or only verification status? | buckets shown | Buckets carry social pressure; hiding them removes a fingerprint vector but also removes a legitimate signal of contestedness |
| OPEN-3 | Fixed n for both phases, or smaller framing team? | same n | Smaller framing teams are cheaper; fewer stances on "what is wanted" risks missing a smuggled constraint |
| OPEN-4 | May the Adversary be the same posture in both phases? | yes, different participant | Consistency of red-team pressure vs. risk of a house style |
| OPEN-5 | Embedding-based dedupe requires a model call; is a deterministic embedding available, or fall back to text normalization? | text normalization unless an on-device deterministic embedder is available | Determinism (NFR-2) outranks dedupe recall |
| OPEN-6 | Should participants see their own past `agreement_vector` history explicitly, or only their past Positions? | only past Positions (which contain the vectors) | Explicit history invites consistency-seeking over evidence-seeking |
| OPEN-7 | Cost cap as tokens, dollars, or turns? | dollars with token fallback | Portability across runtimes |
| OPEN-8 | Is a single "principal decides" path enough for frozen claims, or is a tie-break policy (e.g., Adversary's case wins by default for safety-tagged claims) wanted? | principal decides, always | Defaults hide decisions; the principal is sovereign (P-9) |

---

## 13. Glossary (compact)

**Blind** — a participant's packet contains nothing authored by another participant except through the anonymized Field. **Field** — the shared, authorless view of a round. **Frozen** — immutable by hash (Brief) or removed from deliberation pending a principal decision (claim). **Load-bearing** — a claim whose refutation invalidates the thesis. **Machine** — a deterministic component (Relay, Engine, Generator, Assembler). **Minority Report** — preserved dissent when convergence is not reached. **Posture** — the archetypal component of a stance. **Ratchet / Apprentice / Cartographer** — the three RSI archetypes from the framework this system sits in. **Retirement** — irreversible archival of a Team's state. **Round** — one relay cycle. **Stance** — a typed prior and evidence standard; never a conclusion. **Verdict** — the Engine's report of deliberation state.
