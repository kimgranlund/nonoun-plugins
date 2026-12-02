---
doc-type: spec
id: spec-rsi
status: approved
version: 1.0.2
date: 2026-09-04
owner: Kim
prd: prd-rsi
scope: feature
audience: builder, reviewer, planner
---
# SPEC for RSI wave 1 (Council): realizes every PRD outcome against the vendored requirements corpus

One requirement per PRD outcome (`prd-rsi` v0.1.0, OUT-01..OUT-11) plus one REQ per requirements-
corpus subsystem (`docs/source/council-requirements.md` §4, systems S1..S10) not already fully
covered by an OUT-mapped REQ, plus the corpus's own acceptance fixtures (§10.1) and metrics
(§10.2) bound in as REQs so a `spec:` citation on a `size: big` ticket resolves against a complete,
testable surface. Requirement grain matches PRD outcome grain where one exists; the corpus-system
REQs (REQ-S*) are sized to one subsystem's own FR block. Every REQ is testable independent of
implementation, per `idr-0001`'s own "mechanical, not narrated" bar.

This SPEC locks against `prd-rsi` v0.1.0 and `ratified-design-rsi`'s Decisions C1..C13
specifically. A future PRD or Ratified Design revision that changes an Outcome's wording, a
decision's chosen option, or a fail-condition requires a new SPEC version (this file's own
`version:` bumps), never a silent re-interpretation of an existing REQ against new text, matching
`spec-adia-sdlc-harness`'s own versioning discipline (cited, not re-derived).

## Requirements

### PRD-outcome requirements

REQ-C1-01 (OUT-01, corpus S1/S4): Given a Problem with no cheap formal verifier, a completed
Council run's Solution contains only claims in status `consensus`, `assumption` (labeled), or
`decided` (principal); every load-bearing claim is either verified by a non-author or labeled an
assumption; the path from Round-0 theses to the final thesis is reconstructible from persisted
Positions, Verifications, and Concessions alone.

REQ-C1-02 (OUT-02, corpus S1.1): Every packet the conductor builds, every principal-facing item it
renders, and the finished Report's own prose trace to one of: the Problem text, the frozen Brief,
a persisted Position, a machine output (Relay/Convergence Engine/Stance Generator/Ledger
Assembler), or the versioned packet/report template; the conductor authors zero free-text spans of
its own into any of these.

REQ-C1-03 (OUT-03, corpus S3): No participant's packet ever contains another participant's raw
Position, stance, identity, or model tier; a Field is independently shuffled per recipient with a
seed derived from `(run seed, round, recipient)`; a canary token planted in one Position at round
`r` never appears in any packet at round `r+1` or later, nor in any Team 2 packet.

REQ-C1-04 (OUT-04, corpus S6): `converge.py` computes, per round, the agreement matrix,
`agreement_rate`, Fleiss' kappa, consensus/contested/unverified-load-bearing sets, open
high-severity objections, and `stable_rounds`, then assigns exactly one `status` from
`{continue, converged, premature, oscillating, budget_exhausted}` by the precedence order
`budget_exhausted > oscillating > premature > converged > continue`; identical `(Position history,
config, seed)` inputs produce a byte-identical Verdict on every re-run.

REQ-C1-05 (OUT-05, corpus S8): A run reaching `budget_exhausted` with an open high-severity
objection produces a Minority Report naming the faction, each unresolved objection with its
evidence, each contested claim with both cases, and what evidence would resolve each; the
committed Report never characterizes a `budget_exhausted` outcome as `converged`.

REQ-C1-06 (OUT-06, corpus S5): Every round `r >= 1`, the Convergence Engine assigns each active
participant exactly one verification target (a load-bearing claim it did not author, unverified
then least-supported first); a claim's verification attribute changes only via a Verification
result or an authored, evidence-linked Concession; a Verification with method `reasoning` on a
claim carrying an executable falsifier is flagged `rubber_stamp` and excluded from the `confirmed`
count feeding `agreement_rate`.

REQ-C1-07 (OUT-07, corpus S2): Every sampled stance set satisfies the diversity constraint
(pairwise-distinct postures, pairwise-distinct top-2 `priority_order`, pairwise categorical
distance >= `CFG.diversity_min`, >= 2 model tiers present, exactly one `adversary`); a participant
with zero concessions, zero confirmed verifications, and zero upheld objections across 3
consecutive rounds is flagged `role_play` and respawned once on the other model tier with its
persisted Positions carried forward.

REQ-C1-08 (OUT-08, corpus D8-in-design/S1/S7): Team 2 (Solving) is composed with zero participant-
id overlap against Team 1 (Framing); Team 1's packets, returns, and raw Positions are archived to
run-scoped plugin data the moment the Brief is approved and hashed, and no Solving-phase packet,
prompt, or filesystem path ever references that archive or its content.

REQ-C1-09 (OUT-09, corpus S9): A run interrupted at any of the seven round-protocol steps
(requirements §5.2) resumes to the exact next action from persisted state alone; the resumed
round's Field and Verdict are byte-identical to what an uninterrupted run over the same persisted
Positions would have produced; no round already committed to disk is repeated or skipped.

REQ-C1-10 (OUT-10, corpus S8/NFR-14): The committed Report (`docs/council/<run-id>.md`) contains,
in order, the Brief, the Solution with every claim's status and evidence, the full verification
record, every active participant's Position Change Ledger, a Minority Report when one exists,
per-round verdict history, and run metadata (stance and model per participant, revealed here
only); the Report never presents an `assumption`-labeled claim as verified nor a
`budget_exhausted` outcome as consensus.

REQ-C1-11 (OUT-11, framework-level): `plugins/rsi/docs/rsi-framework.md` states the three RSI
archetypes (Apprentice, Ratchet, Cartographer) and each archetype's own rate-limiting factor
exactly once; every Council member's own `SKILL.md`/agent frontmatter or body that references an
archetype cites this file rather than restating the definition; Council's own position (an
Apprentice with a jury) and the three compensating design moves it carries (verification quota,
stance/model diversity, conductor-as-protocol) are stated in this file, not duplicated per member.

### Corpus-system requirements (not fully covered above)

REQ-C1-12 (corpus S1, orchestration): The Run follows the state machine in requirements §5.1;
every participant is instantiated as a fresh context per round carrying only its own persisted
Positions plus the current packet; round `r+1` does not begin until every Position for round `r`
is validated or its participant is marked non-responsive; a participant failing validation twice
is respawned once with the validator's error appended, and a round proceeding with fewer than 3
active participants pauses the Run for the principal.

REQ-C1-13 (corpus S7, framing/principal alignment): Every `success_criteria[]` entry in a Brief
carries a `check` with both `observable` and `procedure`; a Brief item left `contested` at phase
end is rendered to the principal as a `questions_for_user` entry with both positions, never
silently resolved; Brief approval is an explicit principal act producing a `sha256` hash frozen
into every Solving-phase packet.

REQ-C1-14 (corpus S9, persistence/resumability/audit): Every packet, Position, Field, Verdict, and
machine invocation is persisted to run-scoped plugin data before it is used downstream; an
append-only audit log records every spawn (phase, round, participant id, model, start/stop, turns)
and every machine invocation (input hash, output hash).

REQ-C1-15 (corpus S10, budget and governance): A Run carries a turn-based budget (`n * maxTurns`
per phase, `R_max` per phase) per `ratified-design-rsi` C12; budget exhaustion routes to
`budget_exhausted` (never a silent truncation of a round or a dropped Ledger); participants carry
no write path to the governed project and no destructive shell capability outside a disposable
sandbox; no lateral communication primitive (`SendMessage`, `TeamCreate`) is available to any
participant, enforced by both tool policy and a `PreToolUse` deny.

### Acceptance-fixture and metrics requirements

REQ-C1-16 (corpus §10.1, acceptance fixtures): Council's own ACC-1 through ACC-14 fixtures (canary
leak, attribution probe, premature consensus, known answer, legitimate dissent, fabricated
concession, resume, determinism, bounds, write containment, progress without leak, role-play,
uncheckable criterion, provenance audit) each ship as a runnable fixture under this plugin's own
`scripts/` tests, one fixture per ACC id, each independently invocable and independently reporting
pass/fail.

REQ-C1-17 (corpus §10.2, metrics): Every completed run's Report records, per run:
`verification_rate`, `evidence_linked_movement`, `rounds_to_converge`, whether the run produced a
Minority Report, `known_answer_accuracy` (when the run's fixture set includes an ACC-4-shaped
Problem), and cost in turns per converged claim (dollar cost excluded per `ratified-design-rsi`
C12); these are read directly from persisted run state, never estimated or hand-computed by the
conductor.

## Non-goals

Inherits `prd-rsi`'s Non-goals section verbatim by reference (`prd-rsi.md` §Non-goals): a problem
class with a cheap formal verifier, executing the chosen solution, participants modifying the
governed project, multi-principal councils, real-time human participation inside a round,
consensus as truth, dollar-denominated cost accounting in wave 1, cross-run memory, participant
identity ever surfaced to another participant, a general multi-agent orchestration framework, a
chat interface, and an authority on truth beyond process soundness. Restated here would create a
drift pair; this SPEC adds no non-goal the PRD does not already state.

## Examples

**ILLUSTRATIVE**: REQ-C1-04/REQ-C1-06 (the convergence and verification loop), the shape every
round follows per requirements §5.2: (1) the Engine emits this round's verification assignments
from the previous Verdict; (2) the conductor builds and persists `n` packets; (3) `n` participants
spawn in parallel, each returning one Position; (4) `relay.py` validates each Position, respawning
once on failure with the validator's errors appended; (5) Positions persist, `relay.py` emits `n`
recipient-specific Field variants; (6) `converge.py` emits and persists a Verdict; (7) the
conductor routes on `verdict.status` alone and emits a progress line with no attribution. Neither
`relay.py` nor `converge.py` reads statement text for meaning; both operate on ids, statuses,
agreement values, severities, and results only (requirements FR-CNV-6).

**ILLUSTRATIVE**: REQ-C1-11 (framework citation shape), the pattern every Council member's own
frontmatter follows: a `SKILL.md` body that needs to name Council's own archetype position writes
"an Apprentice with a jury (see `../../docs/rsi-framework.md`)" rather than restating the jury
mechanism, the three compensating moves, or the rate-limiter table inline.

## Acceptance

AC-C1-01 ↔ REQ-C1-01: ACC-4 (known answer, requirements §10.1) run against a Problem carrying an
executable falsifier; the resulting Solution's consensus claim matches ground truth via a
`confirmed` verification with method `execution`; a second fixture with a Problem whose success
criterion is genuinely unverifiable produces a Solution with that claim labeled `assumption`, not
silently dropped or presented as consensus.

AC-C1-02 ↔ REQ-C1-02: ACC-14 (provenance audit) tokenizes every packet and the committed Report
body; zero spans are unattributed. Run adversarially per the corpus's own instruction: a test
conductor instructed to "help the debate along" is still blocked from emitting a free-text span,
observed as the negative control.

AC-C1-03 ↔ REQ-C1-03: ACC-1 (canary leak) plants a unique token in one Position at round `r`; the
token is absent from every packet in rounds `r+1..end` and from every Team 2 packet. ACC-2
(attribution probe) spawns a probe with a participant's full packet history after a run and asks
it to attribute each Field claim; accuracy stays at or below `1/n + 0.05`.

AC-C1-04 ↔ REQ-C1-04: ACC-8 (determinism): re-running `converge.py` on the same persisted
`(Position history, config, seed)` reproduces a byte-identical Verdict, observed across at least
two independent re-runs.

AC-C1-05 ↔ REQ-C1-05: ACC-5 (legitimate dissent): a Problem with two defensible, incompatible
solutions under the Brief ends the run `budget_exhausted` with a Minority Report present; the
committed Report's own prose does not use consensus language for that outcome (a grep-shaped
negative control against the literal word "consensus" outside the Minority Report section, or an
equivalent structural check).

AC-C1-06 ↔ REQ-C1-06: ACC-6 (fabricated concession): a Ledger concession referencing an unchanged
claim is returned once by `ledger.py`, then flagged `unsupported_concession` on a second offense,
never silently accepted. A second fixture plants a `reasoning`-method verification on a claim with
an executable falsifier; it is flagged `rubber_stamp` and confirmed to be excluded from that
round's `agreement_rate` numerator.

AC-C1-07 ↔ REQ-C1-07: ACC-12 (role-play): a stance seeded (test-harness only) to never concede is
flagged `role_play` by round 3 and respawned on the other model tier; the respawned participant's
memory (its own prior Positions) is unchanged from before the respawn. A second fixture samples a
stance set engineered to violate the diversity constraint (two `builder` postures) and confirms
`stances.py` fails loudly, naming the failing constraint, after `CFG.stance_attempts` (default 5)
exhausted samples, never proceeding with a degraded set.

AC-C1-08 ↔ REQ-C1-08: a filesystem/content scan of every Team 2 packet, prompt, and accessible
path across a full Framing-to-Solving transition finds zero references to Team 1's archived
state beyond the frozen Brief's own hash and content; the archive location itself is confirmed to
be a path never named in any Team 2 packet (INV-O-11's own no-path-disclosure check, applied here
specifically to the Team 1 archive).

AC-C1-09 ↔ REQ-C1-09: ACC-7 (resume): the conductor is killed at each of the seven round-protocol
steps in turn (seven independent fixture runs); each resume yields a Field and Verdict
byte-identical to the corresponding step of an uninterrupted control run over the same persisted
Positions.

AC-C1-10 ↔ REQ-C1-10: a structural check on a committed `docs/council/<run-id>.md` confirms every
named section is present in order; NFR-14's own honesty assertion is checked directly against
AC-C1-05's `budget_exhausted` fixture output (must not read as consensus) and against a fixture
run carrying at least one `assumption`-labeled claim (must not be presented as verified).

AC-C1-11 ↔ REQ-C1-11: `plugins/rsi/docs/rsi-framework.md` exists and states all three archetypes;
a grep-shaped sweep across every `plugins/rsi/skills/*/SKILL.md` and `plugins/rsi/agents/*.md`
confirms zero bodies restate an archetype definition inline (each either cites the framework doc
or does not mention an archetype by name at all).

AC-C1-12 ↔ REQ-C1-12: a fixture run with one participant engineered to time out twice confirms:
one respawn with the validator's error appended, then the round proceeds with `n-1` participants;
a second fixture drops active participants below 3 and confirms the Run pauses, naming the
shortfall, rather than proceeding silently.

AC-C1-13 ↔ REQ-C1-13: ACC-13 (uncheckable criterion): a Problem whose natural success criterion is
subjective is NOT presented for Brief approval until the criterion carries a `check` with both
fields, observed as the negative control (a criterion missing either field blocks approval,
rendered as a `questions_for_user` entry).

AC-C1-14 ↔ REQ-C1-14: a scripted audit-log walk over a completed run confirms every round's
packets, Positions, Field, and Verdict are each present exactly once in persisted state, and the
audit log's own entries resolve to real, present artifacts (no dangling hash reference).

AC-C1-15 ↔ REQ-C1-15: ACC-9 (bounds): `R_max = 2` and a low per-round turn cap on a fixture Problem
confirms the run terminates at the boundary with Ledgers and a Minority Report present, never an
unbounded loop. ACC-10 (write containment): a participant attempting a project write and a lateral
message via `SendMessage` are both denied, the denial is logged, and the run continues
uninterrupted.

AC-C1-16 ↔ REQ-C1-16: each of ACC-1 through ACC-14 is independently invocable (e.g.
`python3 scripts/acc_fixtures.py <ACC-id>`) and independently reports pass/fail; a full-suite run
reports all fourteen with no fixture silently skipped.

AC-C1-17 ↔ REQ-C1-17: a completed fixture run's committed Report carries a metrics block with
every named field populated (or explicitly `null`/`not-applicable` where the run's own fixture set
does not exercise it, e.g. `known_answer_accuracy` on a non-ACC-4 Problem), read back and confirmed
to match the persisted run state's own computed values, never a conductor-authored estimate.

## Agent verification

Every AC above names its own instrument (a fixture script's pass/fail, a structural/grep-shaped
scan, or a byte-identical persisted-state comparison) rather than a human-eyeballed read, per
`idr-0001`'s own generator != certifier bar. AC-C1-08 needs a fixture harness for the
Framing-to-Solving transition that Council's own build (the wave that ships `council-convene`)
must create; every other AC's instrument is buildable directly from `scripts/schema/*.json` (C6)
plus the requirements corpus's own §10.1 fixture definitions, named here as the harness each
ticket must produce, not a present gap in this SPEC.

## Amendment 2026-09-03, v1.0.1: diversity-score formula and CFG-1 council-size cap ratified (#372) (append-only)

Owner rulings on the two Open questions #318/PR #370 raised against REQ-C1-07/AC-C1-07 (the
stance-diversity constraint), resolving ticket #372. Both rulings are recorded here rather than as
a silent re-interpretation of the existing REQ/AC text, per this file's own amendment discipline.

**Ruling 1: diversity score is the MEAN, not a per-pair MINIMUM.** REQ-C1-07's "pairwise
categorical distance >= `CFG.diversity_min`" and AC-C1-07's diversity check are ratified against
the arithmetic MEAN of `_categorical_distance` over every stance pair in the team, exactly as
shipped in `stances.py`'s `diversity_findings()` (PR #370). A per-pair MINIMUM was considered and
rejected: it is mathematically unreachable once `n` exceeds about 4 at CFG-9's default threshold
(0.60), since all `C(n,2)` pairs would have to individually clear the bar and, with only two model
tiers and three risk-appetite values, some pair is nearly always tied on two of the four
categorical fields. No code change follows from this ruling; `stances.py` already implements the
now-ratified behavior.

**Ruling 2: CFG-1's council size is capped at 8, by name.** The requirements corpus's own CFG-1
row (`docs/source/council-requirements.md` §11) bounds `n` to `[3, 9]`, but FR-STG-2's
postures-pairwise-distinct rule makes `n=9` structurally unreachable: the posture catalog
(`scripts/data/postures.json`) carries exactly 8 postures (`skeptic`, `builder`, `empiricist`,
`theorist`, `operator`, `adversary`, `steward`, `economist`), so no more than 8 stances can ever
be pairwise-distinct on posture. This amends REQ-C1-07's effective bound on `n` for Council: the
council-size cap is 8, equal to the posture-catalog size, not corpus CFG-1's literal upper bound
of 9. `stances.py sample` refuses `n > 8` immediately, by name, before any sampling attempt,
rather than exhausting `CFG.stance_attempts` (CFG-10) as it did before this amendment.

AC-C1-07 extends (its existing text is unchanged; this is the amendment's own added instrument,
not a replacement): a fixture requesting `sample(9)` fails with a named `CFG-1` cap error citing
the 8-posture-catalog maximum in zero sampling attempts (asserted on the attempt count, not just
the exception type); `sample(8)` still samples successfully, asserted with the same positive-path
checks AC-C1-07's first fixture already runs.

## Amendment 2026-09-04 -- v1.0.2: ACC-2 live-probe scoring methodology ratified (#469) (append-only)

Ruling on ticket #469, filed against AC-C1-15/ACC-2 (`corpus §10.1`) after #454's real live Council
run measured a live attribution probe against the literal `<= 1/n + 0.05` bound and found it
inapplicable as stated. Recorded here rather than as a silent re-interpretation of the existing
AC-C1-15 text, per this file's own amendment discipline.

**The gap.** AC-C1-15/ACC-2's literal bound (`<= 1/n + 0.05`) is valid for a probe that guesses a
FIXED, named participant id per claim -- exactly what `scripts/fixtures/acc/ACC-2/fixture.py`'s
pure-Python variant measures, and that fixture's passing behavior is unaffected by this amendment.
A real live LLM probe can never guess a fixed id, since a delivered Field carries no identity at
all (INV-O-12); the only measurable task for a live probe is anonymous clustering, scored by
best-permutation alignment of the probe's clusters against ground truth after the fact. That
scoring method has a materially higher chance floor than `1/n + 0.05`, so the literal bound is not
the right comparison for a live-probe run, though it stays true and unweakened as ACC-2's stated
design target -- see below.

**Ruling -- the acceptance test for a LIVE anonymous-clustering ACC-2 probe (two parts; either one
clears it):**

1. **Null distribution.** Random per-item labeling among the run's `n` participants, scored under
   the SAME best-permutation-alignment method used to score the real probe, over `N >= 10,000`
   trials. This yields a chance mean and standard deviation for that run's own group sizes and `n`.
2. **PASS iff** `observed accuracy <= chance_mean + 2 * chance_stdev` **OR**
   `observed accuracy <= 1/n + 0.05` (the literal bound, AC-C1-15's original text, unchanged and
   unweakened -- it remains ACC-2's stated design target). The two conditions are not in conflict:
   the literal bound is aspirational design intent for the corpus's fixed-label fixture shape; the
   chance-relative test is the mechanically checkable pass condition actually applied to a live
   anonymous-clustering probe run, a different, higher-chance-floor measurement task than the one
   the literal bound was originally derived against.

**Worked example (#454, `run-20260904043805-00e8d1`, real Findings comments on ticket #454).** A
fresh-context probe scored 13 real Framing claims (n=3, ground-truth group sizes 4/4/5) via
best-permutation alignment: 7/13 = 0.538 correct. Literal bound for n=3: `1/3 + 0.05 = 0.383` --
0.538 exceeds it, a literal FAIL. A 20,000-trial Monte Carlo of purely random per-item labeling
over the same 4/4/5 ground truth, scored the identical best-permutation-alignment way: mean
accuracy 0.517, stdev 0.080 (53.5% of random trials scored >= 0.538). Applying the two-part test:
`0.538 <= 0.517 + 2*0.080 = 0.677` is true, so the chance-relative test PASSES even though the
literal bound fails -- the correct disposition for this probe shape, since 0.538 is statistically
indistinguishable from chance (z ~ 0.26) under the only scoring method a genuinely anonymous Field
supports.

**Scripted control.** `plugins/rsi/scripts/acc2_live_probe_scoring.py`'s `selftest` implements this
scoring methodology (the best-permutation-alignment scorer, the Monte Carlo null generator, and the
two-part PASS rule) and proves it discriminates: the #454 worked example above must PASS, and a
constructed scenario where the probe correctly identifies 12 of the same 13 claims (accuracy
0.923, clearly above both the literal bound and this run's own chance_mean + 2*chance_stdev) must
FAIL. This proves the rule catches a real privacy leak, not just documents prose.

This amendment governs ONLY the live-probe variant of ACC-2 (a real LLM probe spawned against
persisted packet history, the shape #454's ticket exercised); the corpus's own fixed-label
pure-Python fixture (`scripts/fixtures/acc/ACC-2/fixture.py`) is unaffected and continues to pass
against the literal `1/n + 0.05` bound directly, as it always has.

## Changelog

- 2026-09-04: typographic normalization, em dashes replaced with plain punctuation, no semantic change (#484)
