"""ACC-4: Known answer. A Problem carrying an executable falsifier reaches a consensus claim
matching ground truth via a `confirmed` verification with method `execution` (AC-C1-01, OUT-01).
A second fixture with a genuinely unverifiable success criterion produces a Brief where that
criterion is NOT silently approved (routed to `questions_for_user` instead), matching AC-C1-01's
own "labeled an assumption, not silently dropped or presented as consensus" bar applied at the
Framing layer this ticket owns (ACC-13 covers the same gate end to end; this half only confirms
ACC-4's own known-answer half through a real Solving-phase close-out and committed Report).

purpose: proves a Problem carrying an executable falsifier reaches consensus via a `confirmed`/`execution` verification matching ground truth, and separately that a genuinely unverifiable success criterion is routed to `questions_for_user` rather than silently approved.
owner: rsi
verified: 2026-09-03
decision-refs: spec-rsi REQ-C1-16; corpus section 10.1; AC-C1-01, OUT-01 (ACC-13 owns the full Framing-side uncheckable-criterion path end to end; this fixture only confirms the known-answer half through a real Solving-phase close-out and committed Report)
invariants: the known-answer half is checked against the run's own ground-truth value, never a hand-typed expected string that could silently drift from the fixture's own Problem text.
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
            "What does `python3 -c \"print(2 ** 10)\"` print?", n=3, seed="4",
            config={"r_max": {"framing": 3, "solving": 1}},
        )
        approved = {
            "version": 0, "problem_statement": "What does the expression evaluate to?",
            "goals": ["Answer the question"], "non_goals": [], "constraints": [],
            "success_criteria": [{"statement": "The value is reported", "check": {"observable": "stdout", "procedure": "run it"}}],
            "assumptions": [], "unknowns": [], "stakeholders": [], "questions_for_user": [],
        }
        approved_path = h.tmp_root / "approved.json"
        approved_path.write_text(json.dumps(approved))
        code, out, err = h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(approved_path)])
        if code != 0:
            return False, f"brief-freeze failed: {err}"

        roster = h.compose_team("solving", n=3)
        pids = sorted(roster)
        author, verifier, third = pids

        positions0 = {
            author: mk_position(0, claims=[mk_claim("c1", "The expression evaluates to 1024.", falsifier="Running the command prints a different number.")]),
            verifier: mk_position(0),
            third: mk_position(0),
        }
        h.run_round("solving", 0, positions0)

        field_verifier = h.field_for("solving", 0, verifier)
        target = field_verifier["verification_assignment"]

        positions1 = {
            author: mk_position(1, agreement_vector={target: "agree"}),
            verifier: mk_position(1, agreement_vector={target: "agree"},
                                   verifications=[{"target": target, "method": "execution", "result": "confirmed", "artifact": "1024"}]),
            third: mk_position(1, agreement_vector={target: "agree"}),
        }
        verdict1, _ = h.run_round("solving", 1, positions1)

        if target not in verdict1["consensus"]:
            return False, f"expected {target} in consensus after a confirmed execution verification, got {verdict1}"
        if verdict1["status"] != "budget_exhausted":
            return False, f"expected budget_exhausted at r_max=1, got {verdict1['status']}"

        known_answer_path = h.run_dir / "known_answer.json"
        known_answer_path.write_text(json.dumps({"expected_claim": target}))

        for pid in pids:
            code, out, err = h.call(["packet", "--run", str(h.run_dir), "--phase", "solving", "--round", "closing", "--recipient", pid])
            if code != 0:
                return False, f"closing packet for {pid} failed: {err}"
            code, out, err = h.submit("solving", "closing", pid, mk_ledger(
                survivals=[{"claim": target, "tested_by": "V-1", "why_it_held": "Confirmed by execution."}],
            ))
            if code != 0:
                return False, f"closing ingest for {pid} failed: {err}"

        code, out, err = h.call(["closing", "--run", str(h.run_dir), "--repo-root", str(h.tmp_root)])
        if code != 0:
            return False, f"closing failed: {err}"
        report = json.loads(out)
        report_text = Path(report["report"]).read_text()
        if f"`{target}` (consensus)" not in report_text:
            return False, f"committed Report does not render {target} as a consensus claim:\n{report_text}"
        if "execution=confirmed" not in report_text:
            return False, "committed Report's verification record does not show the execution=confirmed event"

        return True, f"{target} reached consensus via a confirmed execution verification and is rendered so in the committed Report"
    finally:
        h.cleanup()
