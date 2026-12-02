"""ACC-11: Progress without leak. The principal-facing progress stream (`conductor.py status`)
carries round metrics (status, agreement_rate, unverified-load-bearing count) but never a
participant id, stance id, or model tier -- attribution is revealed only in the finished Report
(C13/INV-O-12), never during a live run (corpus 10.1).

purpose: proves `conductor.py status` carries round metrics but never a participant id, stance id, or model tier while a run is live.
owner: rsi
verified: 2026-09-03
decision-refs: spec-rsi REQ-C1-16; corpus section 10.1; INV-O-12, C13
invariants: the leak check scans the full literal status output for every known participant/stance id and model-tier string in the run's own roster, never a fixed denylist that could miss a run-specific id.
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
            "Should the team adopt trunk-based development?", n=3, seed="11",
            config={"r_max": {"framing": 3, "solving": 3}},
        )
        approved = {
            "version": 0, "problem_statement": "Should the team adopt trunk-based development?",
            "goals": ["Decide"], "non_goals": [], "constraints": [],
            "success_criteria": [{"statement": "A decision is recorded", "check": {"observable": "the Brief", "procedure": "read it"}}],
            "assumptions": [], "unknowns": [], "stakeholders": [], "questions_for_user": [],
        }
        approved_path = h.tmp_root / "approved.json"
        approved_path.write_text(json.dumps(approved))
        code, out, err = h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(approved_path)])
        if code != 0:
            return False, f"brief-freeze failed: {err}"

        roster = h.compose_team("solving", n=3)
        p1, p2, p3 = sorted(roster)
        stance_ids = {entry["stance_id"] for entry in roster.values()}
        model_tiers = {entry["model"] for entry in roster.values()}

        h.run_round("solving", 0, {
            p1: mk_position(0, claims=[mk_claim("c1", "Trunk-based development reduces integration risk.")]),
            p2: mk_position(0),
            p3: mk_position(0),
        })

        code, status_text, err = h.call(["status", "--run", str(h.run_dir)])
        if code != 0:
            return False, f"status failed: {err}"

        if "agreement_rate=" not in status_text or "status=" not in status_text:
            return False, f"status output carries no round metrics: {status_text!r}"

        leaks = []
        for pid in (p1, p2, p3):
            if pid in status_text:
                leaks.append(f"participant id {pid!r}")
        for sid in stance_ids:
            if sid in status_text:
                leaks.append(f"stance id {sid!r}")
        for tier in model_tiers:
            if tier in status_text:
                leaks.append(f"model tier {tier!r}")
        if leaks:
            return False, f"status output leaked: {', '.join(leaks)}: {status_text!r}"

        return True, "status output carried round metrics and leaked no participant id, stance id, or model tier"
    finally:
        h.cleanup()
