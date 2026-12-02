"""ACC-6: Fabricated concession. A Ledger concession referencing an unchanged claim is returned
once by `ledger.py`'s own link-check (composed here via `conductor.py ingest --round closing`),
then accepted anyway and flagged `unsupported_concession` on a second offense, never silently
accepted as clean (FR-LED-2, INV-O-6). A second, independent check: a `reasoning`-method
verification on a claim carrying an executable falsifier is flagged `rubber_stamp` and confirmed
excluded from that round's confirmed-verification fold (never moves the claim to `consensus`,
FR-VER-7).

purpose: proves a fabricated Ledger concession is returned once by `ledger.py`'s own link-check then flagged (never silently accepted) on a second offense, and that a `reasoning`-method verification is excluded from the confirmed-verification fold so it can never move a claim to `consensus` on its own.
owner: rsi
verified: 2026-09-03
decision-refs: spec-rsi REQ-C1-16; corpus section 10.1; FR-LED-2, FR-VER-7, INV-O-6
invariants: the first-offense return and the second-offense acceptance-with-flag are both asserted explicitly (a fixture that only checked the final state could not distinguish 'never checked' from 'checked and flagged').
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
            "Should the API move to a new versioning scheme?", n=3, seed="6",
            config={"r_max": {"framing": 3, "solving": 3}},
        )
        approved = {
            "version": 0, "problem_statement": "Should the API adopt a new versioning scheme?",
            "goals": ["Decide the scheme"], "non_goals": [], "constraints": [],
            "success_criteria": [{"statement": "A scheme is chosen", "check": {"observable": "the Brief", "procedure": "read it"}}],
            "assumptions": [], "unknowns": [], "stakeholders": [], "questions_for_user": [],
        }
        approved_path = h.tmp_root / "approved.json"
        approved_path.write_text(json.dumps(approved))
        h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(approved_path)])

        roster = h.compose_team("solving", n=3)
        author, verifier, third = sorted(roster)

        h.run_round("solving", 0, {
            author: mk_position(0, claims=[mk_claim("c1", "The service should adopt semantic versioning.", falsifier="A rollback breaks a documented compatibility guarantee.")]),
            verifier: mk_position(0),
            third: mk_position(0),
        })
        field = h.field_for("solving", 0, verifier)
        target = field["verification_assignment"]

        # --- Rubber-stamp check: reasoning + confirmed on a claim with an executable falsifier. ---
        verdict1, _ = h.run_round("solving", 1, {
            author: mk_position(1, agreement_vector={target: "agree"}),
            verifier: mk_position(1, agreement_vector={target: "agree"},
                                   verifications=[{"target": target, "method": "reasoning", "result": "confirmed", "artifact": "seems right to me"}]),
            third: mk_position(1, agreement_vector={target: "agree"}),
        })
        rubber_stamped = {(f["participant_id"], f["claim"]) for f in verdict1["flags"]["rubber_stamp"]}
        if (verifier, target) not in rubber_stamped:
            return False, f"expected {(verifier, target)} flagged rubber_stamp, got {verdict1['flags']['rubber_stamp']}"
        if target in verdict1["consensus"]:
            return False, f"a rubber-stamped (reasoning+confirmed) verification must not move {target} into consensus"

        # --- Fabricated concession check (Closing). ---
        h.call(["packet", "--run", str(h.run_dir), "--phase", "solving", "--round", "closing", "--recipient", author])
        fabricated = mk_ledger(concessions=[{"prior_claim": target, "changed_by": "C-999", "because": "I changed my mind."}])
        code1, out1, err1 = h.submit("solving", "closing", author, fabricated)
        result1 = json.loads(out1)
        if code1 == 0 or result1.get("ok"):
            return False, "first offense: a fabricated concession was accepted without being returned for repair"
        if not any("never moved to refuted or retired" in f["message"] for f in result1["findings"]):
            return False, f"first offense rejected for the wrong reason: {result1['findings']}"

        code2, out2, err2 = h.submit("solving", "closing", author, fabricated)
        result2 = json.loads(out2)
        if code2 != 0 or not result2.get("ok") or not result2.get("accepted_on_second_offense"):
            return False, f"second offense should be accepted anyway (flagged, not blocked): {result2}"

        for pid in (verifier, third):
            h.call(["packet", "--run", str(h.run_dir), "--phase", "solving", "--round", "closing", "--recipient", pid])
            h.submit("solving", "closing", pid, mk_ledger())

        code, out, err = h.call(["closing", "--run", str(h.run_dir), "--repo-root", str(h.tmp_root)])
        if code != 0:
            return False, f"closing failed: {err}"
        report = json.loads(out)
        if not report["findings"]["unlinked_concessions"]:
            return False, "closing findings do not list the fabricated concession as unlinked"
        report_text = Path(report["report"]).read_text()
        if "unsupported_concession" not in report_text and "flagged" not in report_text:
            return False, "committed Report does not surface the fabricated concession as a flagged entry"

        return True, "fabricated concession returned once then flagged; rubber-stamped verification excluded from consensus"
    finally:
        h.cleanup()
