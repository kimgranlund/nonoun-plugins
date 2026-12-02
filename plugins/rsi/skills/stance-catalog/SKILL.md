---
name: stance-catalog
description: >-
  The eight Council postures (skeptic, builder, empiricist, theorist, operator, adversary,
  steward, economist) with each one's evidence standard and declared blind spot, the team
  diversity constraint stances.py enforces, and the phase-1 framing bias. Read by the conductor
  when sampling a team; never handed to a participant and never user-invoked. NOT the participant
  round contract (council-protocol) and NOT the sampler itself (stances.py).
species: facts
tier: paged
cadence: on-ratified-design-amendment
disable-model-invocation: false
user-invocable: false
---
# stance-catalog

Reference for the conductor (`council-frame`/`council-solve`/`council-convene`, tickets #322/
#323) when sampling or re-checking a Team's Stance set. Conductor-only: never handed to a
participant, never user-invoked (`ratified-design-rsi` C10). The catalog itself is data the
sampler reads, not a conclusion any participant is told to reach; see `../../docs/rsi-framework.md`
for why stance diversity is Council's own compensating move (a small Cartographer over the
position space) rather than restated here.

## Stance record

`../../scripts/schema/stance.json`: `id` (`S1..Sn`, conductor-only), `posture` (one of eight,
below), `evidence_standard` (<=2 sentences), `priority_order` (a permutation of `correctness,
safety, simplicity, cost, speed, reversibility`), `risk_appetite` (`low|medium|high`),
`default_move` (<=1 sentence), `declared_blind_spot` (<=1 sentence), `model` (`deep|fast`). Every
field but `id` and `model` is copied verbatim from the sampled posture's own catalog entry; no
party authors per run stance text (FR-STG-1).

## The eight postures

`../../scripts/data/postures.json` is the source of truth for each posture's description,
default move, evidence standard, declared-blind-spot template(s), converges-when condition, and
allowed risk appetite; `docs/source/council-requirements.md` section 3.2 is the normative table
it realizes. Read the JSON for current text rather than trusting a copy here: skeptic, builder,
empiricist, theorist, operator, adversary, steward, economist.

## Sampling and re-checking

`../../scripts/stances.py sample --n N --seed S [--model-split deep:K,fast:M] [--attempts K]
[--phase framing|solving] [--diversity-min F] [--out DIR]` draws one Team's stance set,
deterministic for a given `(n, seed, model_split, phase, diversity_min, attempts)`.
`stances.py check <dir-or-file>` re-runs the identical schema-plus-diversity check against an
already-persisted set (a directory of `S*.json` files, or a JSON file holding a list or
`{"stances": [...]}`) -- the conductor's own re-check path before trusting a set it did not just
sample itself. Persisting the sampled set before any spawn (FR-STG-4) is the conductor's own job:
call `sample --out <run-dir>/stances`.

## Diversity constraint (FR-STG-2, stated once)

Postures pairwise distinct; top-2 `priority_order` pairwise distinct; the set's diversity score
(mean pairwise categorical distance over `{posture, risk_appetite, model, priority_order}`,
FR-STG-4) >= `CFG.diversity_min` (CFG-9, default 0.60); at least two model tiers present; exactly
one `adversary`. A sample that cannot satisfy this after `CFG.stance_attempts` (CFG-10, default
5) attempts fails loud, naming the failing constraint (FR-STG-5); `stances.py` never returns a
degraded set.

## Phase bias (FR-STG-3)

`--phase framing` weights `steward`, `skeptic`, `economist` (plus the always-guaranteed
`adversary`) at least 2x the remaining postures when filling a Team's non-adversary slots: framing
is about what is actually wanted and what is being smuggled in, so the postures most useful for
that question are sampled more often. `--phase solving` (default) draws the full spread evenly.
