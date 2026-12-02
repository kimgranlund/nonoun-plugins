---
name: council-frame
description: >-
  Runs Council's Framing phase alone on a Problem: samples a stance-diverse team, runs blind-relay
  rounds to a Verdict, assembles a Brief candidate, and stops for the principal's approval -- it
  never solves the Brief. Use when the user asks to frame a problem, turn a request into a Brief,
  or align on goals/constraints/success-criteria before deliberating. NOT for solving an approved
  Brief (council-solve) or running frame-then-solve end to end (council-convene). NOT for auditing
  a finished run (council-review).
species: procedure
tier: routed
cadence: on-ratified-design-amendment
disable-model-invocation: true
user-invocable: true
argument-hint: "{problem}"
---
# council-frame

Runs Phase 1 (Framing, `ratified-design-rsi` C1/C5) to a principal-approved, frozen Brief and
stops. This skill's own body is the conductor (`ratified-design-rsi` C4): every protocol step
below is one `python3 ../../scripts/conductor.py` call (the deterministic half) plus, where
named, exactly one LLM act (spawning the round's participants). **The conductor never authors an
opinion, a claim, or a sentence of the Brief itself** (S1.1, ACC-14): every word that ends up in
the Brief is either machine-assembled from a participant's own persisted claim text (tag-routed
by `brief-review`, never paraphrased) or the principal's own verbatim answer to a presented
question -- this skill's job is running the protocol and relaying the principal's own choices,
never composing content on their behalf.

## Resume first

Every invocation starts here, whether fresh or continuing an interrupted run:

```
python3 ../../scripts/conductor.py resume --run <run-dir>
```

(`<run-dir>` is a path already known from a prior `init`/`resume` in this same session, or the
newest run directory under the plugin's own runtime data directory when none is known yet --
`run_dir.py`'s own fallback, not a path this skill computes itself.) The reported
`action` names the exact next step (REQ-C1-09); route on it directly rather than re-deriving where
the run is from memory. `terminal` means the run is already `DONE`/`ABORTED` -- report that and
stop, no further calls.

## Step 0: start a run

If `resume` found nothing (no run directory yet), start one from the Problem text (verbatim from
the user's request, never summarized or edited before it reaches `init`):

```
python3 ../../scripts/conductor.py init --problem <path-to-problem.txt> --n 5
python3 ../../scripts/conductor.py stances --run <run-dir> --phase framing
```

`--n`/`--seed`/`--config` default to `ratified-design-rsi`'s own CFG defaults (5 participants,
`R_max` 3, `theta` 0.90, `k` 2, a 3/2 deep/fast split); override only when the user's request
names a different team size or budget explicitly.

## The round loop (corpus 5.2, seven steps)

Repeat for round `r = 0, 1, 2, ...` until `route` returns something other than `advance` or
`perturbation_round`:

1. **Build packets** (step 2): `conductor.py packet --run <run-dir> --phase framing --round <r>
   --recipient <pid>` for every active participant on the roster (`<run-dir>/phase1/
   participants.json`). Add `--steelman-claim <claim-id>` for every recipient exactly when the
   PREVIOUS round's `route` returned `perturbation_round` (FR-ORC-9); it is the SAME claim id for
   everyone that round, never invented per-recipient.
2. **Spawn the round** (step 3, the one LLM act): give each participant EXACTLY the packet
   `conductor.py packet` printed for them, nothing else, nothing added.
   - **On a harness with Claude Code's own Agent tool and this plugin's `agents/framer-deep.md`/
     `agents/framer-fast.md`**: spawn all active participants in ONE message, one Agent-tool call
     per participant IN PARALLEL, `framer-deep` for a roster entry whose `model` is `deep`,
     `framer-fast` for `fast` (`<run-dir>/phase1/participants.json` names each). Never sequence
     these calls one at a time; never let one participant's own return leak into another's spawn
     prompt (INV-O-2).
   - **On a harness where those agent definitions are dropped** (Codex, Hermes, Pi -- see this
     plugin's own `HARNESS-NOTES.md` degradation ledger): there is no native subagent primitive to
     spawn n parallel, isolated contexts. Play each participant SERIALLY instead, one packet at a
     time, in a fresh sub-context per participant when the host offers one (a new sub-conversation,
     a reset/compact between them); `council-protocol`'s own three hard gates and stance-as-prior
     discipline are this turn's binding instructions regardless of which mechanism spawned it.
   - A framer's own WebFetch grant ("only on a URL the Problem text itself names") is mechanically
     enforced, not just agent prose: `hooks/deny_framer_fetch.py`'s `PreToolUse` guard denies any
     WebFetch to a URL outside `run.json`'s own `allowed_urls` (every URL `init` extracted from the
     Problem verbatim); this skill never needs to check a URL itself before spawning, the hook
     covers it independently of what a spawned framer attempts.
3. **Ingest + validate/respawn** (step 4): `conductor.py ingest --run <run-dir> --phase framing
   --round <r> --recipient <pid> --return <path-to-that-participant's-raw-return>` for each
   return. A nonzero exit means validation failed; rebuild that ONE recipient's packet with
   `conductor.py packet ... --recipient <pid>` (its `field` now carries the resubmit note
   template automatically once respawned), spawn them again with the validator's own error
   appended, and ingest the correction. A second failure for the same participant drops them
   (`conductor.py`'s own strike tracking; do not manually drop or retry a third time).
4. **Relay** (step 5): `conductor.py relay --run <run-dir> --phase framing --round <r>` once every
   active recipient has ingested (or been dropped).
5. **Verdict** (step 6): `conductor.py verdict --run <run-dir> --phase framing --round <r>`.
6. **Route + progress** (step 7): `conductor.py route --run <run-dir> --phase framing --round <r>`,
   then `conductor.py status --run <run-dir>` and relay that STATUS OUTPUT to the principal
   verbatim as the round's progress line -- it is already leak-free (ACC-11: no participant id,
   stance, or model tier), never paraphrase it into something that adds or removes detail.

Route on the action:

- `advance` -> loop to the next round.
- `perturbation_round` -> spawn one extra adversary (`conductor.py stances --run <run-dir> --phase
  framing --extra-adversary`) and loop to the named `next_round`, packeting the whole team
  (including the new adversary) with `--steelman-claim` per step 1 above.
- `freeze_for_principal` -> an oscillating claim. Present EVERY entry in `frozen_claims` to the
  principal via `AskUserQuestion` using ONLY the `supporting`/`opposing` text `route` returned
  (never a conductor-authored summary of either side, INV-O-12); record the principal's own
  choice to `<run-dir>/decisions.json` and loop to the named `next_round`.
- `brief_review` -> the Framing Verdict converged or exhausted its budget; leave the round loop.

## Brief review and approval

```
python3 ../../scripts/conductor.py brief-review --run <run-dir>
```

Present the candidate Brief to the principal:

- If `ready_for_approval` is true and `questions_for_user` is empty, show the candidate's own
  fields (goals, non_goals, constraints, success_criteria, assumptions, stakeholders) verbatim and
  ask for approval via `AskUserQuestion` (approve / request changes).
- If `questions_for_user` is nonempty (a contested claim, or a `[CRITERION]` with no observable),
  each entry IS one `AskUserQuestion` -- its own `question` and `options`/`positions` verbatim,
  never reworded. A missing-check criterion's own resolution is the principal SUPPLYING the
  `observable`/`procedure` text themselves (their own words, not the conductor's -- REQ-C1-13
  licenses exactly this, S1.1 does not forbid principal-authored text, only conductor-authored
  text).

Build `approved.json` from the candidate plus every resolution above (accepted fields copied
verbatim, contested items resolved to the principal's own choice, missing checks filled with the
principal's own words, `questions_for_user` now empty), then:

```
python3 ../../scripts/conductor.py brief-freeze --run <run-dir> --approved <path-to-approved.json>
```

This computes the Brief's `sha256` hash, archives `phase1/` (C5's hard retirement -- Team 1's
state is now unreachable to any future Solving-phase packet, INV-O-5), and sets the run `DONE`
for this phase. Report the hash and the approved-Brief path back to the principal; if this skill
was invoked standalone (not from `council-convene`), name `/council-solve --brief <that path>` as
the next step and stop -- this skill never proceeds into Solving on its own.
