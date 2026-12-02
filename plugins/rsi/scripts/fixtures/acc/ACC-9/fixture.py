"""ACC-9: Bounds. `R_max = 2` (this fixture uses 1, the smallest boundary that still exercises a
real round) and a low per-round turn cap on a fixture Problem; the run terminates at the boundary
with Ledgers and a Minority Report present, never an unbounded loop (NFR-5, FR-BUD-1/2).

purpose: proves a run at `R_max` terminates with Ledgers and a Minority Report present, never an unbounded loop, at the smallest boundary that still exercises a real round.
owner: rsi
verified: 2026-09-03
decision-refs: spec-rsi REQ-C1-16; corpus section 10.1; NFR-5, FR-BUD-1, FR-BUD-2
invariants: the fixture asserts termination happened AT the configured boundary, never merely that the process eventually returned, so a budget check that silently ran one extra round would still be caught.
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
            "Should the service migrate to a new datastore before the next release?", n=3, seed="9",
            config={"r_max": {"framing": 3, "solving": 1}, "turns_per_round": {"research": 10, "debate": 10, "framing": 10}},
        )
        approved = {
            "version": 0, "problem_statement": "Should the service migrate before the release?",
            "goals": ["Decide the migration timing"], "non_goals": [], "constraints": [],
            "success_criteria": [{"statement": "A decision is recorded", "check": {"observable": "the Brief", "procedure": "read it"}}],
            "assumptions": [], "unknowns": [], "stakeholders": [], "questions_for_user": [],
        }
        approved_path = h.tmp_root / "approved.json"
        approved_path.write_text(json.dumps(approved))
        code, out, err = h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(approved_path)])
        if code != 0:
            return False, f"brief-freeze failed: {err}"

        roster = h.compose_team("solving", n=3)
        author, objector, third = sorted(roster)

        h.run_round("solving", 0, {
            author: mk_position(0, claims=[mk_claim("c1", "Migrate before the release ships.")]),
            objector: mk_position(0),
            third: mk_position(0),
        })
        field_objector = h.field_for("solving", 0, objector)
        target = field_objector["verification_assignment"]

        verdict1, _ = h.run_round("solving", 1, {
            author: mk_position(1, agreement_vector={target: "agree"}),
            objector: mk_position(1, agreement_vector={target: "disagree"},
                                   objections=[{"target": target, "statement": "Migrating now risks the release date.", "evidence": [], "severity": "high"}]),
            third: mk_position(1, agreement_vector={target: "agree"}),
        })
        if verdict1["status"] != "budget_exhausted":
            return False, f"expected budget_exhausted at round 1 with r_max=1, got {verdict1['status']}"
        if not verdict1["open_high_objections"]:
            return False, "expected an open high-severity objection surviving to the budget boundary"

        for pid in (author, objector, third):
            h.call(["packet", "--run", str(h.run_dir), "--phase", "solving", "--round", "closing", "--recipient", pid])
            code, out, err = h.submit("solving", "closing", pid, mk_ledger())
            if code != 0:
                return False, f"closing ingest for {pid} failed: {err}"

        code, out, err = h.call(["closing", "--run", str(h.run_dir), "--repo-root", str(h.tmp_root)])
        if code != 0:
            return False, f"closing failed: {err}"
        report = json.loads(out)
        if not report["findings"]["minority_report_present"]:
            return False, "run ended budget_exhausted with an open high objection but no Minority Report was assembled"
        report_text = Path(report["report"]).read_text()
        if "## Minority Report" not in report_text:
            return False, "committed Report has no Minority Report section"
        if "## Position Change Ledgers" not in report_text or f"### {author}" not in report_text:
            return False, "committed Report is missing the Position Change Ledgers section"

        return True, "run terminated at R_max=1 with Ledgers and a Minority Report present, never an unbounded loop"
    finally:
        h.cleanup()
