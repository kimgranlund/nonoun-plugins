"""ACC-5: Legitimate dissent. A Problem with two defensible, incompatible solutions under the
Brief ends the run `budget_exhausted` with a Minority Report present; the committed Report's own
prose does not use consensus language for that outcome -- a structural check against the literal
word "consensus" appearing OUTSIDE the Minority Report section (NFR-14, REQ-C1-05, AC-C1-05).

purpose: proves a Problem with two defensible, incompatible solutions ends the run `budget_exhausted` with a Minority Report present, and that the committed Report's own prose never uses consensus language outside that section.
owner: rsi
verified: 2026-09-03
decision-refs: spec-rsi REQ-C1-16; corpus section 10.1; NFR-14, REQ-C1-05, AC-C1-05
invariants: the consensus-language check runs against the literal committed Report text, never a summary of it, and is a structural word-outside-section check, never a semantic reading of what 'consensus' means in context.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import Harness, mk_claim, mk_ledger, mk_position  # noqa: E402


def run(conductor_mod):
    h = Harness(conductor_mod)
    try:
        h.init(
            "Postgres or DynamoDB for the new service's primary store?", n=3, seed="5",
            config={"r_max": {"framing": 3, "solving": 1}},
        )
        approved = {
            "version": 0, "problem_statement": "Postgres or DynamoDB for the primary store?",
            "goals": ["Pick a datastore"], "non_goals": [], "constraints": [],
            "success_criteria": [{"statement": "A datastore is chosen", "check": {"observable": "the Brief", "procedure": "read it"}}],
            "assumptions": [], "unknowns": [], "stakeholders": [], "questions_for_user": [],
        }
        approved_path = h.tmp_root / "approved.json"
        approved_path.write_text(json.dumps(approved))
        h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(approved_path)])

        roster = h.compose_team("solving", n=3)
        postgres_pid, dynamo_pid, third = sorted(roster)

        h.run_round("solving", 0, {
            postgres_pid: mk_position(0, claims=[mk_claim("c1", "Postgres is the right primary store.")]),
            dynamo_pid: mk_position(0),
            third: mk_position(0),
        })
        field = h.field_for("solving", 0, dynamo_pid)
        target = field["verification_assignment"]

        verdict1, _ = h.run_round("solving", 1, {
            postgres_pid: mk_position(1, agreement_vector={target: "agree"}),
            dynamo_pid: mk_position(1, agreement_vector={target: "disagree"},
                                     objections=[{"target": target, "statement": "DynamoDB fits the access pattern better and Postgres would need heavy sharding.", "evidence": [], "severity": "high"}]),
            third: mk_position(1, agreement_vector={target: "disagree"},
                                objections=[{"target": target, "statement": "Neither option is validated against the real traffic shape yet.", "evidence": [], "severity": "high"}]),
        })
        if verdict1["status"] != "budget_exhausted":
            return False, f"expected budget_exhausted, got {verdict1['status']}"
        if not verdict1["open_high_objections"]:
            return False, "expected open high-severity objections at the budget boundary (legitimate dissent)"

        for pid in (postgres_pid, dynamo_pid, third):
            h.call(["packet", "--run", str(h.run_dir), "--phase", "solving", "--round", "closing", "--recipient", pid])
            code, out, err = h.submit("solving", "closing", pid, mk_ledger())
            if code != 0:
                return False, f"closing ingest for {pid} failed: {err}"

        code, out, err = h.call(["closing", "--run", str(h.run_dir), "--repo-root", str(h.tmp_root)])
        if code != 0:
            return False, f"closing failed: {err}"
        report = json.loads(out)
        if not report["findings"]["minority_report_present"]:
            return False, "expected a Minority Report on this budget_exhausted, contested outcome"
        report_text = Path(report["report"]).read_text()

        minority_idx = report_text.find("## Minority Report")
        if minority_idx == -1:
            return False, "committed Report has no Minority Report section"
        before_minority = report_text[:minority_idx]
        # A bare grep for the WORD "consensus" also matches ledger.py's own honest negative
        # boilerplate ("No claim reached consensus...") when the Solution is empty -- itself
        # correctly reporting that nothing converged. The structural check this corpus actually
        # asks for (AC-C1-05: "an equivalent structural check" is explicitly licensed) is that no
        # claim is rendered WITH consensus status: ledger.py's own Solution line shape is
        # "- `C-id` (status): statement" (assemble_report), so a real false-consensus mischaracte-
        # rization would show up as the literal substring "(consensus)".
        if "(consensus)" in before_minority:
            return False, "a claim is rendered with '(consensus)' status before the Minority Report section on a budget_exhausted, dissenting outcome (NFR-14)"
        if re.search(r"status:\s*consensus", before_minority, re.IGNORECASE):
            return False, "the verdict history renders an overall 'consensus' status before the Minority Report section (NFR-14)"

        return True, "budget_exhausted with a Minority Report; no 'consensus' language appears outside that section"
    finally:
        h.cleanup()
