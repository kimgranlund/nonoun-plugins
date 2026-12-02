"""ACC-13: Uncheckable criterion. A Framing `[CRITERION]` claim that reaches consensus but
carries no evidence (so `_assemble_brief_candidate` has no `observable` to pair with its
`falsifier`) is routed to `questions_for_user`, never silently completed as a `success_criteria[]`
entry -- the Brief is not schema-valid for approval until it does, and `brief-freeze` refuses to
approve it as-is (FR-FRM-2, AC-C1-13). Supplying the missing check is the only path forward.

purpose: proves a Framing `[CRITERION]` claim reaching consensus with no evidence entry is routed to `questions_for_user` rather than silently completed, and that `brief-freeze` refuses to approve the Brief until the missing check is supplied.
owner: rsi
verified: 2026-09-03
decision-refs: spec-rsi REQ-C1-16; corpus section 10.1; AC-C1-13, FR-FRM-2
invariants: the claim is verified via a `primary_source`-method verification, never `reasoning`, since a `reasoning`+`confirmed` verification is unconditionally excluded from the confirmed-verification fold (FR-VER-7, decision 7 of converge.py) and could never reach schema-`consensus` on its own -- this fixture would otherwise be exercising the wrong gate.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import Harness, mk_claim, mk_position  # noqa: E402


def run(conductor_mod):
    h = Harness(conductor_mod)
    try:
        h.init(
            "Design a validated onboarding flow for the new feature.", n=3, seed="13",
            config={"r_max": {"framing": 1, "solving": 3}},
        )
        roster = h.compose_team("framing", n=3)
        author, verifier, third = sorted(roster)

        h.run_round("framing", 0, {
            author: mk_position(0, claims=[mk_claim(
                "c1", "[CRITERION] The onboarding flow is validated by real users.",
                evidence=[],
            )]),
            verifier: mk_position(0),
            third: mk_position(0),
        })
        field = h.field_for("framing", 0, verifier)
        target = field["verification_assignment"]

        # A real (non-reasoning) confirmed verification, so the claim reaches consensus at all --
        # `reasoning`+`confirmed` is structurally excluded from the confirmed fold (FR-VER-7) and
        # would leave the claim unverified, never testing the branch this fixture targets.
        verdict1, ingest1 = h.run_round("framing", 1, {
            author: mk_position(1, agreement_vector={target: "agree"}),
            verifier: mk_position(1, agreement_vector={target: "agree"},
                                   verifications=[{"target": target, "method": "primary_source", "result": "confirmed", "artifact": "usability session notes"}]),
            third: mk_position(1, agreement_vector={target: "agree"}),
        })
        for pid, (code, _, err) in ingest1.items():
            if code != 0:
                return False, f"framing round 1 ingest for {pid} failed: {err}"
        if target not in verdict1["consensus"]:
            return False, f"expected {target} in consensus (unanimous agreement + a real confirmed verification), got {verdict1}"

        code, review, err = h.call_json(["brief-review", "--run", str(h.run_dir)])
        if code != 0:
            return False, f"brief-review failed: {err}"
        if review["ready_for_approval"]:
            return False, "an uncheckable CRITERION claim must not leave the Brief ready_for_approval"
        questions = review["brief"]["questions_for_user"]
        if not any("No checkable success criterion" in q["question"] for q in questions):
            return False, f"expected a 'No checkable success criterion' question, got {questions}"
        if review["brief"]["success_criteria"]:
            return False, f"the uncheckable criterion must never be silently completed as a success_criteria entry, got {review['brief']['success_criteria']}"

        # brief-freeze must refuse the candidate as generated: it still carries questions_for_user.
        candidate_path = h.tmp_root / "candidate.json"
        candidate_path.write_text(json.dumps(review["brief"]))
        code, out, err = h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(candidate_path)])
        if code == 0:
            return False, "brief-freeze approved a candidate Brief that still carries questions_for_user (FR-FRM-3)"
        if "questions_for_user" not in err:
            return False, f"brief-freeze rejected the candidate for the wrong reason: {err}"

        # Supplying the missing check is the way forward: a human resolves the question by
        # giving the criterion an observable + procedure, and clearing questions_for_user.
        fixed = dict(review["brief"])
        fixed["questions_for_user"] = []
        fixed["success_criteria"] = [{
            "statement": "The onboarding flow is validated by real users.",
            "check": {"observable": "a completed usability session report", "procedure": "run a moderated usability session and record task completion"},
        }]
        fixed_path = h.tmp_root / "fixed.json"
        fixed_path.write_text(json.dumps(fixed))
        code, out, err = h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(fixed_path)])
        if code != 0:
            return False, f"brief-freeze refused the Brief even after the criterion was given a check: {err}"

        return True, "an uncheckable CRITERION claim was routed to questions_for_user, blocked brief-freeze as generated, and froze only once a check was supplied"
    finally:
        h.cleanup()
