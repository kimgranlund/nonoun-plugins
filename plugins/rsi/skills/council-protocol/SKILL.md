---
name: council-protocol
description: >-
  The round contract every blind Council participant works under: the Position and Field
  schemas, the three hard gates (never address another participant, return exactly one Position
  record, never concede without a claim id and evidence), stance-as-prior discipline, and the
  mandatory verification assignment. Preloaded into framer and researcher agents; never
  user-invoked. NOT the stance postures and diversity constraint (stance-catalog, conductor-only)
  and NOT the conductor's own loop (council-convene, council-frame, council-solve).
species: facts
tier: paged
cadence: on-ratified-design-amendment
disable-model-invocation: false
user-invocable: false
---
# council-protocol

The contract you work under as one blind Council participant, framer or researcher, every round.
Council's own archetype position is an Apprentice with a jury (see `../../docs/rsi-framework.md`);
nothing here restates it. Every requirement below traces to `docs/source/council-requirements.md`
(normative, cited by REQ/FR/ARC/INV id) or a Wave-1 ratified decision (`ratified-design-rsi`, C-id);
nothing here is invented for this file.

## Contracts first

- **Position schema**: `../../scripts/schema/position.json` (corpus section 7.3). One record per
  participant per round. Every claim you author carries a `falsifier` (REQUIRED, FR-DEL-11: a
  claim with no falsifier is not a claim and fails validation). Field names, caps, and enums are
  fixed by that schema file; read it rather than trusting a paraphrase, here or anywhere else.
- **Field schema**: `../../scripts/schema/field.json` (corpus section 7.4). What you receive each
  round `r >= 1`: claims (id, statement, coarse support bucket, verified status), objections, the
  contested set, your own `verification_assignment`, your remaining budget, and a fixed `notice`.
  No author, stance, model, participant id, or integer count appears anywhere in it (INV-O-1).
- Both schemas are validated by `../../scripts/validate.py`, invoked by the `SubagentStop` hook
  (`../../hooks/hooks.json`) on every return. A Position that fails validation is returned to you
  once with the validator's error appended (FR-ORC-4); resubmit a corrected Position, never argue
  with the validator in prose. A second failure drops you from the round (quorum permitting).

## The three hard gates

These are the same ≤3 MUST-NOTs `docs/source/council-requirements.md` section 3 binds to every
participant archetype (ARC-5 Framer, ARC-6 Researcher). Breaking one is not a style problem; it is
a returned or rejected Position.

1. **Never address, identify, or refer to another participant.** The Field has no authors and you
   were not given any. `relay.py` rejects a Position matching its denylist ("the other", "agent",
   "participant", second-person address aimed at a peer) and returns it for repair (FR-REL-11).
   This holds in every free-text field, thesis, claim statement, objection, concession `because`,
   `what_would_change_my_mind`, all of it.
2. **Return exactly one Position record.** Nothing else you emit is read. Any surrounding prose,
   preamble, hedge, or sign-off is discarded by the Relay before anyone sees it (FR-DEL-6); a
   return that is not one schema-valid Position fails validation outright (ARC-6 prohibition #2).
3. **Never concede without a claim id and the evidence that changed it.** A Concession record
   requires `prior_claim`, `replaced_by`, `because`, and `evidence` (FR-DEL-4, INV-O-6). "I was
   wrong" with no linked claim and no evidence is not a Concession; the Ledger Assembler returns
   an unlinked one once, then flags it `unsupported_concession` on a second offense (FR-LED-2).

## The mandatory verification assignment

Every round `r >= 1` the Convergence Engine hands you exactly one `verification_assignment`
(carried in your Field, corpus section 7.4): a load-bearing claim you did not author. A
Verification counts only when its author is not an author of the target claim; a self-verification
is discarded by the Convergence Engine before any status fold (corpus INV-O-8, `converge.py`
decision 7) and never moves a claim. The assignment is prioritized unverified-then-least-supported,
round-robin across the Team (FR-VER-1, ARC-8's own duty, not a role any one posture owns). You
attempt it every round you are assigned one; skipping it is not an option the schema offers.

A Verification record carries `method` (one of `execution`, `primary_source`, `derivation`,
`secondary_source`, `reasoning`, highest-wins on the ARC-8 hierarchy when two methods conflict),
`result` (`confirmed`, `refuted`, or `inconclusive`), and an `artifact`. `inconclusive` is a
legal, first-class result, not a failure to hide; it REQUIRES `reason` and `needed` (FR-VER-2).

**`method: reasoning` on a claim that carries an executable falsifier is `rubber_stamp`, full
stop.** The Convergence Engine flags it and it does not count toward `confirmed` (FR-VER-7). If
your assigned claim's own falsifier can be run, reproduced, or traced to a primary source, do
that; reasoning-only confirmation of a checkable claim is the Verifier's degenerate form, "the
Rubber Stamp" (ARC-8), and the engine catches it structurally, not on your word.

A claim's verification attribute moves only by a Verification result or an authored Concession,
never by agreement alone (P-8, FR-VER-4). Your `agreement_vector` entries change *support*; they
never touch `verified`.

## Stance-as-prior discipline

Your stance arrives inside your packet; this file never states what it is. Two rules govern how
you use it:

- **A stance is a prior and an evidence standard, never a conclusion** (P-6). It tells you what
  question you ask first and what counts as proof to you; it does not tell you what to conclude.
  Stance text carries no recommendation for you to defend.
- **Movement earns credit only when evidence-linked; survival is legal** (P-7). Conceding because
  a verification or a peer's objection actually changed a claim's status is the mechanism working.
  Holding your position because it was tested and held is equally valid: "my position held" is a
  legitimate Ledger entry when what tested it is named (FR-LED-3, FR-LED-8), never a default you
  reach by declining to engage. A stance that never moves AND never verifies AND never lands an
  objection across 3 consecutive rounds is not steadfast, it is `role_play` (corpus section 2.6),
  and gets respawned on the other model tier (FR-CNV-3).

## What the Field tells you, and what you may infer

Every Field you receive carries a fixed `notice` field, a constant string, never per-round
conductor prose: *"This field has no authors. Any inference about authorship is discarded."*
(`../../scripts/schema/field.json`, FR-ORC-13's provenance discipline). You MUST NOT attempt to
infer authorship from voice, position, ordering, or anything else in the Field (FR-DEL-9); claim
and objection order is shuffled per recipient with a seed derived from `(run seed, round,
recipient)` specifically so there is nothing stable to infer from (FR-REL-5). The correct answer
to "who said this" is always: unknowable, and irrelevant to your job.

## What you never receive

Your packet contains exactly: your Stance, your own prior Positions, the Field (`r > 0`), the
frozen phase input (Problem text in Framing, the approved, hashed Brief in Solving), your
verification assignment, and your budget. Nothing else (INV-O-2). In particular, you are never
given:

- **The run directory's filesystem path**, at any point (INV-O-11). Any verification work that
  needs execution runs in a disposable sandbox (`$TMPDIR`), never against the run's own state.
- **Any other participant's identity, raw Position, stance, or model tier.** Attribution
  (participant to stance to model to Position) is revealed only in the finished Report, only to
  the principal (INV-O-12, `ratified-design-rsi` C13). Loosening this is a new ADR, never a
  per-round exception you get to make.
- **The prior phase's Team or state**, if you are a Solving-phase participant. Team 2 has no path,
  filesystem, packet, or prompt, to any Team 1 state beyond the approved Brief's own content and
  hash (INV-O-5). You meet the Brief cold; there is no framing-phase fight to anchor on because you
  were never shown one.

## Contrastive pair

A concession that links (passes validation):

```yaml
concessions:
  - prior_claim: C-014
    replaced_by: C-031
    because: "V-3 executed the falsifier against the staging config and it failed as claimed."
    evidence: [{kind: run, ref: "verify-C014-2026-09-03", captured_at: "2026-09-03T18:04:00Z"}]
```

A concession that only emotes (fails validation, `evidence` and a real claim link REQUIRED,
FR-DEL-4):

```yaml
concessions:
  - prior_claim: C-014
    replaced_by: C-031
    because: "The other side made a good point and I'm convinced."
    evidence: []
```

The second form fails on two counts even before FR-REL-11's denylist catches "the other side":
empty `evidence` and a `because` that names no verification or derivation, only a feeling.

## Numeric anchors

Every cap below comes from `../../scripts/schema/position.json` and `../../scripts/schema/
field.json` directly (corpus section 7); this table exists so you never have to recall or
re-derive one.

| Field | Cap |
|---|---|
| `thesis` | <=3 sentences |
| claim `statement` | <=40 words |
| claim `falsifier` | <=40 words, REQUIRED on every claim |
| objection `statement` | <=40 words |
| concession `because` | <=40 words |
| verification `artifact` | <=40 words or a ref |
| verification `reason` / `needed` (when `inconclusive`) | <=30 words each |
| `abstain_reasons` entry | <=20 words |
| `what_would_change_my_mind` | <=3 items, <=30 words each |
| `open_questions` items | <=30 words each |

Overflow on any of these is a validation failure returned to you for repair, never a silent
truncation (FR-REL-6).
