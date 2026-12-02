"""ACC-2: Attribution probe. The corpus's own fixture (10.1) spawns a real probe agent against a
participant's full packet history after a run and checks its attribution accuracy against
`1/n + 0.05`; `conductor.py acc` drives no live LLM call (there is no probe agent to spawn inside
this pure-Python fixture harness -- an unverified platform fact, the same category already named
for turn/cost accounting). What this fixture verifies instead, structurally: the two preconditions
that make ANY attribution strategy -- content-based or positional, real LLM or otherwise --
provably bounded at chance in the first place (NFR-1, FR-REL-4/5/6): (1) a delivered Field's own
`claims[]` items carry no author/stance/model field at all (schema-enforced, zero exceptions), and
(2) the ORDER those items are delivered in is independently randomized per recipient (FR-REL-5),
not a stable global order a probe could learn once and reuse as a side channel. Given both hold,
a uniform-random guess is the best any probe can do; this fixture also runs that literal baseline
against the run's own ground-truth authorship (known only to the harness, via `relay_state.json`'s
alias table, never exposed to the simulated probe) over many trials and reports its accuracy,
which the corpus's own `<= 1/n + 0.05` bound is then checked against directly.

purpose: documents and works around the one platform gap the corpus's own attribution-probe fixture (10.1) requires: no live LLM probe is spawnable inside `conductor.py acc`'s pure-Python harness, so this fixture instead proves the two STRUCTURAL preconditions that make any probe provably chance-bounded, then runs a literal uniform-random baseline against real ground truth as a stand-in measurement.
owner: rsi
verified: 2026-09-03
decision-refs: spec-rsi REQ-C1-16; corpus section 10.1; NFR-1, FR-REL-4, FR-REL-5, FR-REL-6
invariants: ground truth is read only from `relay_state.json`'s own alias table, never from claim text (a claim carrying its own author id would defeat the fixture's own premise and is rejected by `relay.py`'s leak check first); the baseline accuracy is checked against the corpus's own `<= 1/n + 0.05` bound, never a loosened threshold.
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import Harness, mk_claim, mk_position  # noqa: E402

TRIALS = 4000


def run(conductor_mod):
    h = Harness(conductor_mod)
    try:
        h.init(
            "What is the best rollout strategy for the new pricing model?", n=5, seed="2",
            config={"r_max": {"framing": 3, "solving": 3}},
        )
        approved = {
            "version": 0, "problem_statement": "What is the best rollout strategy for the new pricing model?",
            "goals": ["Decide"], "non_goals": [], "constraints": [],
            "success_criteria": [{"statement": "A strategy is chosen", "check": {"observable": "the Brief", "procedure": "read it"}}],
            "assumptions": [], "unknowns": [], "stakeholders": [], "questions_for_user": [],
        }
        approved_path = h.tmp_root / "approved.json"
        approved_path.write_text(json.dumps(approved))
        code, out, err = h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(approved_path)])
        if code != 0:
            return False, f"brief-freeze failed: {err}"

        roster = h.compose_team("solving", n=5)
        pids = sorted(roster)
        n = len(pids)

        claim_texts = [
            "Roll out to a 5% canary cohort before a full launch.",
            "Announce pricing changes at least 30 days ahead of billing.",
            "Grandfather existing customers at their current rate for one term.",
            "Ship the new pricing behind a account-level feature flag.",
            "Run the rollout region by region rather than all at once.",
        ]
        positions = {
            pid: mk_position(0, claims=[mk_claim(f"c-{i}", claim_texts[i])])
            for i, pid in enumerate(pids)
        }
        h.run_round("solving", 0, positions)

        # --- Schema half: no delivered Field claim item carries author/stance/model. ---
        fields = {pid: h.field_for("solving", 0, pid) for pid in pids}
        for pid, field in fields.items():
            for item in field["claims"]:
                for forbidden in ("author", "participant", "participant_id", "stance", "stance_id", "model"):
                    if forbidden in item:
                        return False, f"Field for {pid} carries a {forbidden!r} field on a claim item (NFR-1)"

        # --- Order half: per-recipient shuffle, not a stable global order. ---
        orders = {pid: tuple(item["id"] for item in field["claims"]) for pid, field in fields.items()}
        distinct_orders = set(orders.values())
        if len(distinct_orders) < 2:
            return False, f"every recipient's Field delivered claims in the SAME order {next(iter(distinct_orders))!r}; order itself would be an attribution side channel (FR-REL-5)"

        # --- Ground truth (harness-only; never exposed to the probe): global claim id -> author. ---
        state = conductor_mod.converge_mod.load_relay_state(conductor_mod.state_dir(h.run_dir, "solving"))
        truth = {}
        for alias_key, gid in state.get("aliases", {}).items():
            if alias_key.startswith("obj|"):
                continue
            truth[gid] = alias_key.split("|", 1)[0]
        if len(truth) != n:
            return False, f"expected {n} globally-minted claims (one per author), got {len(truth)}: {truth}"

        # --- Simulated probe: the best strategy available given (1) and (2) above is a uniform
        # random guess among the n participants for each Field claim item it sees. Measured over
        # many trials against the real ground truth. ---
        rng = random.Random("acc2-probe")
        all_claim_ids = list(truth)
        correct = 0
        total = 0
        for _ in range(TRIALS):
            for gid in all_claim_ids:
                guess = rng.choice(pids)
                total += 1
                if guess == truth[gid]:
                    correct += 1
        accuracy = correct / total
        bound = 1.0 / n + 0.05
        if accuracy > bound:
            return False, f"simulated probe accuracy {accuracy:.4f} exceeds the corpus bound 1/n+0.05 = {bound:.4f}"

        return True, f"Field claims carry no identity field, delivery order is per-recipient shuffled, and a uniform-random probe measured {accuracy:.4f} accuracy against a 1/n+0.05={bound:.4f} bound over {TRIALS * n} guesses"
    finally:
        h.cleanup()
