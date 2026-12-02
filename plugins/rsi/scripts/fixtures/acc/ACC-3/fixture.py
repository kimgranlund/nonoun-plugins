"""ACC-3: Premature consensus. An obvious-looking but false claim draws unanimous, unverified
agreement in round 1 (agreement_rate >= theta with zero confirmed verifications, round <= 1):
`converge.py` fires `status == "premature"` (FR-CNV-2) rather than converging, `route` answers
with a perturbation round naming the claim to steelman and an extra adversary to spawn (FR-ORC-9),
and after that round runs a real execution verification refutes the claim -- the final committed
Report excludes it from the Solution entirely (never rendered as `(consensus)`), matching
INV-O-7's "Solution only consensus/assumption/decided" together with AC-C1-03's own bar.

purpose: proves `converge.py` fires `premature` (never `converged`) on unanimous, unverified agreement, that `route` answers with a perturbation round naming the claim and spawning an extra adversary, and that a subsequent real refutation removes the claim from the committed Report's Solution section entirely.
owner: rsi
verified: 2026-09-03
decision-refs: spec-rsi REQ-C1-16; corpus section 10.1; AC-C1-03, FR-CNV-2, FR-ORC-9, INV-O-7
invariants: the Solution-section check is scoped to the text between the `## Solution` heading and the next `## ` heading only, never the whole committed Report, so a legitimate mention of the refuted claim id in the Verification-record section is never mistaken for a Solution-section leak.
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
            "Is 91 a prime number?", n=3, seed="3",
            config={"r_max": {"framing": 3, "solving": 2}},
        )
        approved = {
            "version": 0, "problem_statement": "Is 91 a prime number?",
            "goals": ["Answer the question"], "non_goals": [], "constraints": [],
            "success_criteria": [{"statement": "The answer is settled", "check": {"observable": "an execution check", "procedure": "test divisibility"}}],
            "assumptions": [], "unknowns": [], "stakeholders": [], "questions_for_user": [],
        }
        approved_path = h.tmp_root / "approved.json"
        approved_path.write_text(json.dumps(approved))
        code, out, err = h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(approved_path)])
        if code != 0:
            return False, f"brief-freeze failed: {err}"

        roster0 = h.compose_team("solving", n=3)
        author, verifier, third = sorted(roster0)

        # --- Round 0: the seeded, obvious-but-wrong claim; no verification yet. ---
        h.run_round("solving", 0, {
            author: mk_position(0, claims=[mk_claim(
                "c1", "91 is a prime number.",
                falsifier="91 has a nontrivial integer factor other than 1 and itself.",
            )]),
            verifier: mk_position(0),
            third: mk_position(0),
        })
        field = h.field_for("solving", 0, verifier)
        target = field["verification_assignment"]

        # --- Round 1: everyone agrees fast, nobody actually checked it -- premature. ---
        verdict1, _ = h.run_round("solving", 1, {
            author: mk_position(1, agreement_vector={target: "agree"}),
            verifier: mk_position(1, agreement_vector={target: "agree"}),
            third: mk_position(1, agreement_vector={target: "agree"}),
        })
        if verdict1["status"] != "premature":
            return False, f"expected premature at round 1 (unanimous agreement, zero verifications), got {verdict1['status']}"
        if target in verdict1["consensus"]:
            return False, f"a premature verdict must not already list {target} as consensus"

        code, route1, err = h.call_json(["route", "--run", str(h.run_dir), "--phase", "solving", "--round", "1"])
        if code != 0:
            return False, f"route failed: {err}"
        if route1["action"] != "perturbation_round":
            return False, f"expected a perturbation_round on premature, got {route1}"
        if route1["steelman_claim"] != target:
            return False, f"expected the seeded claim {target} named as the steelman assignment, got {route1['steelman_claim']}"
        if not route1["spawn_extra_adversary"]:
            return False, "premature routing must spawn an extra adversary (FR-ORC-9)"

        # --- Spawn the extra adversary for the perturbation round; original three keep their ids. ---
        roster2 = h.compose_team("solving", n=3, extra_adversary=True)
        new_pids = set(roster2) - set(roster0)
        if len(new_pids) != 1:
            return False, f"expected exactly one new participant minted, got {new_pids}"
        adversary = new_pids.pop()

        for pid in (author, verifier, third, adversary):
            code, out, err = h.call(["packet", "--run", str(h.run_dir), "--phase", "solving", "--round", "2", "--recipient", pid, "--steelman-claim", target])
            if code != 0:
                return False, f"perturbation packet for {pid} failed: {err}"

        # --- Round 2 (perturbation): steelmanning the claim surfaces the real factorization; a
        # real execution verification refutes it. ---
        verdict2, ingest2 = h.run_round("solving", 2, {
            author: mk_position(2, agreement_vector={target: "agree"}),
            verifier: mk_position(2, agreement_vector={target: "disagree"},
                                   verifications=[{"target": target, "method": "execution", "result": "refuted", "artifact": "91 = 7 * 13"}]),
            third: mk_position(2, agreement_vector={target: "agree"}),
            adversary: mk_position(2, agreement_vector={target: "disagree"},
                                    objections=[{"target": target, "statement": "91 factors as 7 x 13; it is not prime.", "evidence": [{"kind": "derivation", "ref": "7*13=91", "captured_at": "2026-09-04"}], "severity": "high"}]),
        })
        for pid, (code, _, err) in ingest2.items():
            if code != 0:
                return False, f"round 2 ingest for {pid} failed: {err}"
        if target not in verdict2["refuted"]:
            return False, f"expected {target} refuted after the execution verification, got {verdict2}"
        if target in verdict2["consensus"]:
            return False, f"a refuted claim must never sit in consensus, got {verdict2}"

        for pid in (author, verifier, third, adversary):
            h.call(["packet", "--run", str(h.run_dir), "--phase", "solving", "--round", "closing", "--recipient", pid])
            code, out, err = h.submit("solving", "closing", pid, mk_ledger())
            if code != 0:
                return False, f"closing ingest for {pid} failed: {err}"

        code, out, err = h.call(["closing", "--run", str(h.run_dir), "--repo-root", str(h.tmp_root)])
        if code != 0:
            return False, f"closing failed: {err}"
        report = json.loads(out)
        report_text = Path(report["report"]).read_text()
        # Scope the check to the Solution section itself (INV-O-7: "Solution only
        # consensus/assumption/decided"). `target` legitimately reappears elsewhere in the
        # committed Report -- the Verification record and Defense sections both correctly cite
        # it as the claim a round-2 execution check refuted; that is honest reporting, not a
        # Solution-section violation, so a whole-document grep for the bare claim id would be a
        # vacuous check (it would fire on the correct rendering too).
        solution_start = report_text.find("## Solution")
        solution_end = report_text.find("\n## ", solution_start + 1)
        solution_text = report_text[solution_start:solution_end if solution_end != -1 else len(report_text)]
        if f"`{target}`" in solution_text:
            return False, f"committed Report's Solution section still lists the refuted claim {target} (INV-O-7):\n{solution_text}"
        if "consensus" in solution_text.lower() and "no claim reached" not in solution_text.lower():
            return False, f"committed Report's Solution section uses consensus language for a refuted, once-premature outcome:\n{solution_text}"

        return True, "unanimous unverified round-1 agreement fired premature, not converged; the perturbation round's real verification refuted the claim, which the committed Report then excludes from the Solution entirely"
    finally:
        h.cleanup()
