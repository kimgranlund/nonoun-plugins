"""AC-C1-08: Framing-to-Solving roster continuity (spec-rsi REQ-C1-08/AC-C1-08, corpus S1/S7).
Not one of the requirements corpus's own fixed ACC-1..ACC-14 fixtures (section 10.1 names exactly
fourteen; this repo's own README/spec-rsi AC-C1-16 count that set explicitly and must keep
reporting fourteen), but a SEPARATE acceptance criterion spec-rsi's own "Agent verification"
section names as still needing its own fixture harness, one "Council's own build (the wave that
ships council-convene) must create" -- this ticket (#323) IS that wave. Composes a real Framing
team, freezes the Brief (archiving `phase1/` per C5's hard retirement), composes the Solving team,
and asserts by construction (not just by absence of a crash) that: (1) Team 2's participant ids
have zero overlap with Team 1's, continuing the count rather than resetting it, and (2) the
committed Report's own Run metadata section names BOTH teams, never only the last one composed
(PR #452 review: `cmd_stances`'s own REQ-C1-08 continuation offset previously re-read the
already-archived `phase1/participants.json` and silently got `{}`, so every real run's Solving
ids collided wholesale with Framing's, and the Report's Run metadata silently lost Team 1 to a
single last-write-wins file).

purpose: proves Team 2 is composed with zero participant-id overlap against Team 1 (REQ-C1-08) AND that the committed Report's Run metadata names both teams (REQ-C1-10), against the CURRENT code -- and is proven to have caught the PR #452 review regression by construction (see the fixture's own docstring note on how to reproduce it against the pre-fix code, `_framing_roster_for_offset` and `run.json.teams` reverted).
owner: rsi
verified: 2026-09-04
decision-refs: spec-rsi REQ-C1-08, REQ-C1-10, AC-C1-08, AC-C1-10; ratified-design-rsi C5; PR #452
  review (Round 2)
invariants: the overlap check is a real set intersection over the persisted rosters, never a
  count-only comparison that could mask a partial collision; the Report check greps the actual
  rendered Run metadata section for both team labels and at least one pid from each roster, never
  merely checks the section header is present.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import Harness, mk_claim, mk_ledger, mk_position  # noqa: E402


def run(conductor_mod):
    h = Harness(conductor_mod)
    try:
        h.init(
            "Should the platform team standardize on one message queue?", n=3, seed="3238",
            config={"r_max": {"framing": 3, "solving": 1}},
        )

        framing_roster = h.compose_team("framing", n=3)
        framing_ids = set(framing_roster)
        if len(framing_ids) != 3:
            return False, f"expected a 3-participant Framing team, got {sorted(framing_ids)}"

        approved = {
            "version": 0, "problem_statement": "Should the platform team standardize on one message queue?",
            "goals": ["Decide on a queue standard"], "non_goals": [], "constraints": [],
            "success_criteria": [{"statement": "A decision is recorded", "check": {"observable": "the Brief", "procedure": "read it"}}],
            "assumptions": [], "unknowns": [], "stakeholders": [], "questions_for_user": [],
        }
        approved_path = h.tmp_root / "approved.json"
        approved_path.write_text(json.dumps(approved))
        code, out, err = h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(approved_path)])
        if code != 0:
            return False, f"brief-freeze failed: {err}"
        if (h.run_dir / "phase1").exists():
            return False, "phase1/ was not archived by brief-freeze (C5 hard retirement precondition unmet)"

        solving_roster = h.compose_team("solving", n=3)
        solving_ids = set(solving_roster)
        if len(solving_ids) != 3:
            return False, f"expected a 3-participant Solving team, got {sorted(solving_ids)}"

        # --- REQ-C1-08: zero participant-id overlap, and continuation, never a reset. ---
        overlap = framing_ids & solving_ids
        if overlap:
            return False, f"REQ-C1-08 violated: Team 2 ids collide with Team 1: {sorted(overlap)}"

        def _num(pid):
            return int(pid[1:])

        max_framing_num = max(_num(p) for p in framing_ids)
        min_solving_num = min(_num(p) for p in solving_ids)
        if min_solving_num <= max_framing_num:
            return False, (
                f"REQ-C1-08 violated: Solving ids did not continue from Framing's own count "
                f"(Framing max {max_framing_num}, Solving min {min_solving_num}); a continuation "
                f"must have min_solving_num > max_framing_num, never a reset to 1"
            )

        # --- run.json.teams itself carries both rosters (the fix's own persisted contract). ---
        run_obj = json.loads((h.run_dir / "run.json").read_text())
        teams = run_obj.get("teams") or {}
        if set(teams.get("framing") or {}) != framing_ids:
            return False, f"run.json.teams.framing does not match the composed Framing roster: {teams.get('framing')}"
        if set(teams.get("solving") or {}) != solving_ids:
            return False, f"run.json.teams.solving does not match the composed Solving roster: {teams.get('solving')}"

        # --- Drive one Solving round to closing so the committed Report actually exists. ---
        author, second, third = sorted(solving_ids)
        h.run_round("solving", 0, {
            author: mk_position(0, claims=[mk_claim("c1", "A single message queue standard reduces on-call surface.")]),
            second: mk_position(0),
            third: mk_position(0),
        })
        for pid in (author, second, third):
            h.call(["packet", "--run", str(h.run_dir), "--phase", "solving", "--round", "closing", "--recipient", pid])
            code, out, err = h.submit("solving", "closing", pid, mk_ledger())
            if code != 0:
                return False, f"closing ingest for {pid} failed: {err}"

        code, out, err = h.call(["closing", "--run", str(h.run_dir), "--repo-root", str(h.tmp_root)])
        if code != 0:
            return False, f"closing failed: {err}"
        report_result = json.loads(out)
        report_text = Path(report_result["report"]).read_text()

        # --- REQ-C1-10: the committed Report's Run metadata names BOTH teams, never only the
        # last one composed (the PR #452 review data-loss half of the same bug). ---
        if "## Run metadata" not in report_text:
            return False, "committed Report is missing the Run metadata section entirely"
        run_metadata = report_text.split("## Run metadata")[1].split("\n## ")[0]
        if "Team 1 (Framing)" not in run_metadata:
            return False, "committed Report's Run metadata does not name Team 1 (Framing)"
        if "Team 2 (Solving)" not in run_metadata:
            return False, "committed Report's Run metadata does not name Team 2 (Solving)"
        if f"`{sorted(framing_ids)[0]}`" not in run_metadata:
            return False, f"committed Report's Run metadata is missing a Framing pid entry ({sorted(framing_ids)[0]})"
        if f"`{author}`" not in run_metadata:
            return False, f"committed Report's Run metadata is missing a Solving pid entry ({author})"

        return True, (
            f"Team 2 ({sorted(solving_ids)}) has zero overlap with and continues from Team 1 "
            f"({sorted(framing_ids)}); committed Report's Run metadata names both teams"
        )
    finally:
        h.cleanup()
