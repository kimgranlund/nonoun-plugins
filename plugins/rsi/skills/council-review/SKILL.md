---
name: council-review
description: >-
  Audits a FINISHED council run: unlinked concessions, unverified load-bearing claims in the
  Solution, premature-consensus rounds, role-play flags, whether a Minority Report was warranted
  and present. Composes `ledger.py audit`'s typed findings table and `converge.py`'s Verdict
  history; never re-derives either. Use when the user asks to review, audit, or grade a council
  run, asks why a council converged, or asks whether a committed Report still matches its own run
  directory. NOT for running a council (council-convene/-frame/-solve, ticket #323) and NOT for
  editing a committed Report (read-only; staleness is a finding, never a rewrite).
species: procedure
tier: routed
cadence: on-ratified-design-amendment
disable-model-invocation: false
user-invocable: true
---
# council-review

Audits a run that has already reached `DONE` or `ABORTED` and already has a committed Report at
`docs/council/<run-id>.md` (`ratified-design-rsi` C3). This skill never runs a council, never
edits the committed Report, and never re-derives a finding some other script already computes; it
composes `scripts/ledger.py`'s own machine outputs and presents them as one typed audit table.

## What it audits

Given the run's own plugin-data directory (`runs/<run-id>/` under the host's own plugin-data
root, C2) and the committed Report:

```
python3 ../../scripts/ledger.py audit --run <run-dir> --report docs/council/<run-id>.md
```

This one command IS the audit: it re-assembles the Report from the run directory alone (the same
`assemble_report` function `ledger.py report` itself calls, FR-LED-7's own reproducibility law)
and diffs the result against the committed file byte-for-byte, then emits a JSON findings table:

- `unlinked_concessions` / `untested_survivals`: every Ledger concession or survival that fails
  `ledger.py`'s own INV-O-6 link-check (ticket #321), named by participant id and reason.
- `unverified_load_bearing_in_solution`: any claim rendered `consensus` in the Solution while
  still carrying an unverified load-bearing status in the final Verdict (should always be empty;
  `ledger.py`'s own `_assert_solution_invariant` refuses to write a Report where it isn't, so a
  nonempty reading here means that guard was bypassed, e.g. a hand-edited committed Report).
- `premature_consensus_rounds`: every round in the persisted Verdict history whose own `status`
  was `premature` (corpus 2.6), never re-classified by this skill, only listed.
- `role_play_flags`: the union of every participant ever flagged `role_play` across the Verdict
  history (corpus 2.6, FR-CNV-3).
- `minority_report_warranted` / `minority_report_present`: whether the final Verdict was
  `budget_exhausted` with a nonempty `open_high_objections`, and whether a Minority Report section
  actually exists in the assembled Report (REQ-C1-05, NFR-14). A `true`/`false` mismatch here is
  the single finding that matters most: it means a run that ended in legitimate dissent is at risk
  of reading as a false consensus.
- `report_matches_run_directory`: `false` means the committed file is stale relative to the run's
  own persisted state (someone hand-edited it, or the run directory changed after the Report was
  written); the fix is `ledger.py report`, re-run and re-committed, never a hand patch.

Exit 0 means every field above is clean (no unlinked/untested entries, no premature rounds, no
role-play flags, the Minority Report requirement and the byte-match both hold). Exit 1 names at
least one finding; present the JSON table to the user rather than summarizing it away.

## What this skill never does

- Never runs `ledger.py report` itself to "fix" a stale or incomplete Report; a finding is
  reported, not silently repaired, the same way `check-freshness` demotes rather than rewrites.
- Never re-implements the link-check, the Solution/Defense assembly, or the Minority Report
  requirement; every one of those lives in `ledger.py` (ticket #321) and `converge.py` (ticket
  #320) and is composed here, never restated.
- Never reveals a participant's identity, stance, or model beyond what the committed Report's own
  run-metadata section already discloses (C13); this skill reads the SAME committed artifact a
  principal would, plus the machine findings table, nothing the Report itself didn't already
  carry.
