"""ACC-7: Resume. The conductor is killed mid-round at each of the round protocol's seven steps
(corpus 5.2) in turn; `conductor.py resume` correctly names the resumption point from persisted
state alone (no in-memory step counter, REQ-C1-09), and completing the remaining steps from there
yields a Field and Verdict byte-identical to an uninterrupted control run over the same Positions.

Two of the corpus's seven steps have no conductor-observable artifact boundary distinct from a
neighbor, named here rather than silently faked: step 1 ("assignments from the previous Verdict")
is already resolved as a side effect of the PRIOR round's own `relay` call (each recipient's Field
embeds `verification_assignment` directly, FR-REL's own locked contract) -- there is no separate
persisted marker for step 1 of round R alone, so this fixture's step-1 kill point is the earliest
round-R-specific state there is: round R-1 fully finished, nothing for round R begun. Step 3
(spawn) is a live Agent-tool call with no filesystem trace of its own; a process killed mid-spawn
leaves exactly the state "packets built for round R, zero returns yet," which round-R's step-2
kill point already covers on its own -- this fixture instead uses its seven independent kill
points to cover every OTHER genuinely distinct persisted boundary the protocol passes through
(including two sub-states of "some but not all recipients have returned/have packets," which the
corpus's seven-step list does not itself distinguish but which are exactly where a real crash is
most likely to land).

purpose: proves `conductor.py resume` names the correct next action from persisted state alone at each of seven kill points spanning the round protocol (corpus 5.2), and that completing a killed run from resume yields a Field and Verdict byte-identical to an uninterrupted control run.
owner: rsi
verified: 2026-09-03
decision-refs: spec-rsi REQ-C1-16; corpus section 5.2, 10.1; REQ-C1-09
invariants: every one of the seven kill points is genuinely distinct persisted state, documented in this file's own module docstring where the corpus's seven abstract steps do not map 1:1 onto seven independently observable artifact boundaries; the control run's own Field/Verdict bytes are captured once and diffed against, never re-derived per kill point.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import Harness, mk_claim, mk_position  # noqa: E402

KILL_POINTS = [
    "round0_done",       # step 1: prior round fully finished, nothing for round 1 yet
    "packets_partial",   # step 2 (partial): some, not all, round-1 packets built
    "packets_all",       # step 2 (complete) / step 3 (spawn, no artifact of its own)
    "returns_partial",   # step 4/5 (partial): some, not all, round-1 Positions ingested
    "returns_all",       # step 4/5 (complete): all ingested, relay not yet run
    "relay_done",        # step 5 complete / step 6 pending: Field built, Verdict not yet
    "verdict_done",      # step 6 complete / step 7 pending: Verdict built, route not yet
]


def _setup_through_round0(conductor_mod, seed):
    h = Harness(conductor_mod)
    h.init(
        "Should the team consolidate on one deployment pipeline?", n=3, seed=seed,
        config={"r_max": {"framing": 3, "solving": 4}},
    )
    approved = {
        "version": 0, "problem_statement": "Should the team consolidate on one deployment pipeline?",
        "goals": ["Decide"], "non_goals": [], "constraints": [],
        "success_criteria": [{"statement": "A decision is recorded", "check": {"observable": "the Brief", "procedure": "read it"}}],
        "assumptions": [], "unknowns": [], "stakeholders": [], "questions_for_user": [],
    }
    approved_path = h.tmp_root / "approved.json"
    approved_path.write_text(json.dumps(approved))
    code, out, err = h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(approved_path)])
    assert code == 0, f"brief-freeze failed: {err}"

    roster = h.compose_team("solving", n=3)
    pids = sorted(roster)
    h.run_round("solving", 0, {
        pids[0]: mk_position(0, claims=[mk_claim("c1", "Consolidate on one deployment pipeline.")]),
        pids[1]: mk_position(0),
        pids[2]: mk_position(0),
    })
    return h, pids


def _round1_positions(pids, target):
    return {
        pids[0]: mk_position(1, agreement_vector={target: "agree"}),
        pids[1]: mk_position(1, agreement_vector={target: "agree"},
                              verifications=[{"target": target, "method": "execution", "result": "confirmed", "artifact": "pipeline audit log"}]),
        pids[2]: mk_position(1, agreement_vector={target: "disagree"},
                              objections=[{"target": target, "statement": "One pipeline may not fit every team's release cadence.", "evidence": [], "severity": "low"}]),
    }


def _drive_round1_to(h, pids, positions, kill_point):
    """Executes round 1's protocol steps in order, stopping right after `kill_point`'s own state
    is reached (never starting the NEXT step) -- the state a real crash at that point would leave
    on disk."""
    if kill_point == "round0_done":
        return
    h.call(["packet", "--run", str(h.run_dir), "--phase", "solving", "--round", "1", "--recipient", pids[0]])
    if kill_point == "packets_partial":
        return
    for pid in pids[1:]:
        h.call(["packet", "--run", str(h.run_dir), "--phase", "solving", "--round", "1", "--recipient", pid])
    if kill_point == "packets_all":
        return
    code, out, err = h.submit("solving", 1, pids[0], positions[pids[0]])
    assert code == 0, f"ingest for {pids[0]} failed: {err}"
    if kill_point == "returns_partial":
        return
    for pid in pids[1:]:
        code, out, err = h.submit("solving", 1, pid, positions[pid])
        assert code == 0, f"ingest for {pid} failed: {err}"
    if kill_point == "returns_all":
        return
    code, out, err = h.call(["relay", "--run", str(h.run_dir), "--phase", "solving", "--round", "1"])
    assert code == 0, f"relay failed: {err}"
    if kill_point == "relay_done":
        return
    code, out, err = h.call(["verdict", "--run", str(h.run_dir), "--phase", "solving", "--round", "1"])
    assert code == 0, f"verdict failed: {err}"
    if kill_point == "verdict_done":
        return
    raise AssertionError(f"unknown kill point {kill_point!r}")


_EXPECTED_RESUME_ACTION = {
    "round0_done": "route",
    "packets_partial": "await_returns",
    "packets_all": "await_returns",
    "returns_partial": "await_returns",
    "returns_all": "relay",
    "relay_done": "verdict",
    "verdict_done": "route",
}


def _finish_round1(h, pids, positions):
    """Completes whatever remains of round 1's protocol from wherever `_drive_round1_to` stopped
    -- every call here is safe to make regardless of starting point: building a packet or
    submitting a return that already exists on disk is simply redundant, never destructive."""
    for pid in pids:
        packet_path = h.run_dir / "phase2" / "rounds" / "1" / "packets" / f"{pid}.json"
        if not packet_path.exists():
            h.call(["packet", "--run", str(h.run_dir), "--phase", "solving", "--round", "1", "--recipient", pid])
    for pid in pids:
        return_path = h.run_dir / "phase2" / "rounds" / "1" / "returns" / f"{pid}.json"
        if not return_path.exists():
            code, out, err = h.submit("solving", 1, pid, positions[pid])
            assert code == 0, f"resumed ingest for {pid} failed: {err}"
    field_dir = h.run_dir / "phase2" / "rounds" / "1" / "field"
    if not field_dir.exists() or not any(field_dir.iterdir()):
        code, out, err = h.call(["relay", "--run", str(h.run_dir), "--phase", "solving", "--round", "1"])
        assert code == 0, f"resumed relay failed: {err}"
    verdict_path = h.run_dir / "phase2" / "rounds" / "1" / "verdict.json"
    if not verdict_path.exists():
        code, out, err = h.call(["verdict", "--run", str(h.run_dir), "--phase", "solving", "--round", "1"])
        assert code == 0, f"resumed verdict failed: {err}"


def _round1_field_and_verdict_bytes(h, pids):
    field_dir = h.run_dir / "phase2" / "rounds" / "1" / "field"
    fields = {pid: (field_dir / f"{pid}.json").read_bytes() for pid in pids}
    verdict = (h.run_dir / "phase2" / "rounds" / "1" / "verdict.json").read_bytes()
    return fields, verdict


def run(conductor_mod):
    seed = "7"
    control = _setup_through_round0(conductor_mod, seed)
    control_h, control_pids = control
    try:
        field0 = control_h.field_for("solving", 0, control_pids[1])
        target = field0["verification_assignment"]
        positions = _round1_positions(control_pids, target)
        control_h.run_round("solving", 1, positions)
        control_fields, control_verdict = _round1_field_and_verdict_bytes(control_h, control_pids)
    finally:
        control_h.cleanup()

    for kill_point in KILL_POINTS:
        h, pids = _setup_through_round0(conductor_mod, seed)
        try:
            if pids != control_pids:
                return False, f"kill point {kill_point}: roster {pids} diverged from control {control_pids} despite the identical seed"
            positions_kp = _round1_positions(pids, target)

            _drive_round1_to(h, pids, positions_kp, kill_point)

            code, resumed, err = h.call_json(["resume", "--run", str(h.run_dir)])
            if code != 0:
                return False, f"kill point {kill_point}: resume failed: {err}"
            expected = _EXPECTED_RESUME_ACTION[kill_point]
            if resumed["action"] != expected:
                return False, f"kill point {kill_point}: resume reported action {resumed['action']!r}, expected {expected!r}: {resumed}"

            _finish_round1(h, pids, positions_kp)

            fields, verdict = _round1_field_and_verdict_bytes(h, pids)
            for pid in pids:
                if fields[pid] != control_fields[pid]:
                    return False, f"kill point {kill_point}: Field for {pid} is not byte-identical to the control run's Field after resuming"
            if verdict != control_verdict:
                return False, f"kill point {kill_point}: Verdict is not byte-identical to the control run's Verdict after resuming"
        finally:
            h.cleanup()

    return True, f"all {len(KILL_POINTS)} kill points resumed to the correctly-diagnosed next action and produced a byte-identical round-1 Field and Verdict"
