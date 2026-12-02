---
name: council-convene
description: >-
  Convenes a full blind-relay council on a Problem end to end: frames a Brief with one
  stance-diverse team, gets the principal's approval, then solves it with a FRESH team through
  debate rounds to a computed consensus or a Minority Report. Use when the user asks to convene a
  council, run a debate, get several independent takes, red-team a decision, or stress-test a
  design from a raw Problem all the way to a Report. NOT for framing only (council-frame), for
  solving an already-approved Brief (council-solve), or for auditing a finished run
  (council-review).
species: procedure
tier: routed
cadence: on-ratified-design-amendment
disable-model-invocation: true
user-invocable: true
argument-hint: "{problem}"
---
# council-convene

Runs Framing through Solving to a committed Report over one Problem, composing `council-frame`
then `council-solve` (cited, both are this same conductor's own protocol, never reimplemented
here). This is the first point a full Council run executes end to end (ticket #323).

## Resume first

```
python3 ../../scripts/conductor.py resume --run <run-dir>
```

Route on the reported `action` exactly as `council-frame`/`council-solve` do; a run already past
`BRIEF_FROZEN` resumes straight into the Solving half below, one already `DONE`/`ABORTED` is
reported and this skill stops.

## Leg 1: Framing

If no run exists yet, run `council-frame`'s own procedure verbatim (Step 0 through Brief review
and approval, cited above, not restated) over the Problem the principal gave. Do not skip the
`AskUserQuestion` approval step for convenience: an automated or assumed approval is not consent,
and `brief-freeze` refuses a Brief still carrying `questions_for_user` regardless of who is
running this skill.

## Handoff

Once `council-frame`'s own leg ends with `brief-freeze` returning a hash and an archived
`_archive/phase1/` path, do not start a new run for Solving: the SAME run directory continues,
Team 2 is composed on it directly (`conductor.py stances --run <run-dir> --phase solving`),
inheriting zero participant-id overlap by construction (REQ-C1-08, Team 2's numbering continues
from Team 1's own count) and zero access to Team 1's now-archived state (INV-O-5) -- this is the
identical mechanism `council-solve` uses for an externally-approved Brief, just with the Brief
having been produced by the Framing leg that just ran, in the same session, rather than supplied
by the principal.

## Leg 2: Solving

Run `council-solve`'s own procedure verbatim from its round loop through Closing (cited above,
not restated), using the just-frozen `approved.json` as the Brief. Report the same closing summary
`council-solve` reports: the committed Report's path, final Verdict status, and Minority Report
presence, verbatim, never softened.

## What this skill never does

- Never merges or shortcuts the two legs' own protocols into a combined loop; Framing and Solving
  each run their full seven-step round protocol independently, with Team 1 hard-retired between
  them (C5).
- Never treats a principal's silence, a default, or its own judgment as Brief approval; the
  `AskUserQuestion` checkpoint between the two legs is not optional and is not this skill's call
  to make on the principal's behalf.
- Never authors Brief content, Solution content, or Report prose itself -- see `council-frame`'s
  and `council-solve`'s own neutrality notes (S1.1, ACC-14); this skill's only original
  contribution is sequencing the two legs and carrying the run directory between them.
