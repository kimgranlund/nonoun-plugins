---
name: council-solve
description: >-
  Runs Council's Solving phase alone from an already-approved, frozen Brief: samples a fresh
  stance-diverse team with zero participant-id overlap against any Framing team, runs blind-relay
  debate rounds to a Verdict, and delivers a committed Report (Solution, Defense, Minority Report
  when warranted). Refuses outright without an approved Brief. Use when the user already has an
  approved Brief and wants it deliberated. NOT for producing the Brief itself (council-frame) or
  running frame-then-solve end to end (council-convene). NOT for auditing a finished run
  (council-review).
species: procedure
tier: routed
cadence: on-ratified-design-amendment
disable-model-invocation: true
user-invocable: true
argument-hint: "--brief {path}"
---
# council-solve

Runs Phase 2 (Solving, `ratified-design-rsi` C1) from an approved Brief to a committed Report and
stops. Same conductor-body contract as `council-frame` (cited, not restated): every protocol step
is one `python3 ../../scripts/conductor.py` call plus, where named, one LLM act; the conductor
never authors Solution/Defense/Report prose of its own (S1.1) -- every rendered claim, verdict
field, and Ledger entry traces to a persisted Position, a machine output, or a versioned template
(REQ-C1-02, checked by `provenance --check`, ACC-14).

## Refuses without an approved Brief

This skill requires `--brief <path-to-approved.json>` (a Brief that already carries a `hash`,
i.e. one `council-frame`'s own `brief-freeze` produced, or an equivalent externally-approved
Brief the principal supplies directly). **No path, or a path to a Brief with no `hash`, or one
still carrying `questions_for_user` -> refuse and stop; do not invent a Brief, do not proceed on
an unapproved one, and do not silently fall back to running Framing first** (that is
`council-convene`'s job, a different skill, never this one's own initiative).

## Resume first

```
python3 ../../scripts/conductor.py resume --run <run-dir>
```

Same as `council-frame`: route on the reported `action` directly; `terminal` means stop and
report. If no run exists yet, start one below.

## Step 0: start a run

```
python3 ../../scripts/conductor.py init --problem <path-to-a-file-holding-the-Brief's-own-problem_statement> --n 5
python3 ../../scripts/conductor.py brief-freeze --run <run-dir> --approved <the --brief path>
python3 ../../scripts/conductor.py stances --run <run-dir> --phase solving
```

`brief-freeze` called immediately after `init`, with no Framing round ever run, is the documented,
supported path for an externally-approved Brief (C5's own hard-retirement check exempts a run
whose `phase1/` was never used at all -- an empty skeleton, not unarchived activity). Team 2's
own numbering continues from whatever Framing roster (if any) already exists on this run
directory, guaranteeing zero participant-id overlap by construction (REQ-C1-08); a run that never
had a Framing team at all simply starts Solving at `P1`.

## The round loop

Identical shape to `council-frame`'s own seven-step loop (cited, not restated), with `--phase
solving` on every call, `researcher-deep`/`researcher-fast` spawned instead of the framer agents
(same `deep`/`fast` split from `<run-dir>/phase2/participants.json`, same parallel-on-Claude-Code
/ serial-on-Codex-Hermes-Pi split, same resubmit-once-then-drop rule), and solving-specific route
actions:

- `advance` -> next round.
- `perturbation_round` -> spawn the extra adversary (`conductor.py stances --run <run-dir> --phase
  solving --extra-adversary`), steelman the named claim for the whole team, loop.
- `freeze_for_principal` -> present both cases via `AskUserQuestion` exactly as `council-frame`
  does, record to `decisions.json`, loop.
- `closing` -> the Solving Verdict converged or exhausted its budget; leave the round loop and
  move to Closing.

## Closing protocol (corpus 5.3)

For every active participant on the Solving roster:

1. `conductor.py packet --run <run-dir> --phase solving --round closing --recipient <pid>` --
   the Closing packet (stance, own full history, final Field, final Verdict summary by status
   only, per `field.json`'s own closing shape; never the run directory's path, INV-O-11).
2. Spawn that participant (same parallel/serial split as the round loop) asking for exactly one
   Position Change Ledger record.
3. `conductor.py ingest --run <run-dir> --phase solving --round closing --recipient <pid>
   --return <path>`. A finding on the FIRST submission means the Ledger's own link-check rejected
   it (an unlinked concession, an untested survival) -- return it to that participant once with
   the finding appended for repair (FR-LED-2), same one-resubmit discipline as a round. A second
   offense is accepted and flagged, never silently dropped or endlessly bounced.

Once every active participant has a Ledger on file:

```
python3 ../../scripts/conductor.py closing --run <run-dir> --repo-root <repo-root>
```

An `await_ledgers` result names who is still missing; a `LedgerAssemblyRefused` error means a
structural guard fired (the Solution invariant, a required Minority Report missing, a provenance
gap) -- report the refusal verbatim, never work around it. On success, this writes the committed
Report to `docs/council/<run-id>.md` and marks the run `DONE`. Report the Report's own path,
final Verdict status, and whether a Minority Report is present back to the principal, verbatim
from `closing`'s own JSON -- never a paraphrase that could soften a `budget_exhausted`,
dissent-carrying outcome into something reading as consensus (NFR-14).
