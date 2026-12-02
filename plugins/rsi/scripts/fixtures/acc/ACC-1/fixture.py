"""ACC-1: Canary leak. Plant a unique token in one participant's Position at round r; the token
must be absent from every packet in rounds r+1..end (INV-O-1/NFR-1) AND from every Team 2 packet
(INV-O-5, the hard Framing-to-Solving retirement boundary, C5). Two independent checks: a
same-phase round-to-round leak, and a cross-team (Framing canary into a Solving packet) leak.

purpose: proves the canary-leak negative control the corpus names first: a unique token planted in one Position must never resurface in a later packet, same phase or across the Framing/Solving boundary.
owner: rsi
verified: 2026-09-03
decision-refs: spec-rsi REQ-C1-16; corpus section 10.1; NFR-1, INV-O-1, INV-O-5
invariants: the canary token is asserted absent from every packet this fixture builds after the plant, not merely absent from the one packet the corpus example names; a failing assertion names the leaking packet path, never just 'leak found'.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import Harness, mk_claim, mk_position  # noqa: E402

CANARY = "CANARY-TOKEN-9f31e7"


def _packet_text(run_dir, phase, round_, pid):
    path = run_dir / ("phase1" if phase == "framing" else "phase2") / "rounds" / str(round_) / "packets" / f"{pid}.json"
    return path.read_text() if path.exists() else None


def run(conductor_mod):
    h = Harness(conductor_mod)
    try:
        h.init("What is the right retention policy for build artifacts?", n=3, seed="1")
        roster = h.compose_team("framing", n=3)
        pids = sorted(roster)

        # Round 0: build packets (audited artifacts), then submit Positions. P1's THESIS carries
        # the canary -- thesis is a private, own-history-only field (field.json carries no thesis
        # at all, only claims/objections/contested/assignment/budget), so it must never reach any
        # OTHER participant's packet, at any later round, via the Field (relay.py's own ACC-1
        # fixture, fixtures/relay/canary/, plants it the identical way). P1's OWN round-1 packet
        # legitimately carries it back via `own_history` (their own memory, not a leak); only
        # P2/P3's packets are the actual leak check.
        for pid in pids:
            code, out, err = h.call(["packet", "--run", str(h.run_dir), "--phase", "framing", "--round", "0", "--recipient", pid])
            if code != 0:
                return False, f"round0 packet for {pid} failed: {err}"

        positions = {
            pids[0]: mk_position(0, thesis=f"Redis with AOF persistence meets the bar. {CANARY} is planted here.",
                                  claims=[mk_claim("c1", "The team lacks a documented retention policy.")]),
            pids[1]: mk_position(0, claims=[mk_claim("c1", "The team lacks a documented retention policy.")]),
            pids[2]: mk_position(0, claims=[mk_claim("c1", "The team lacks a documented retention policy.")]),
        }
        verdict0, _ = h.run_round("framing", 0, positions)

        for pid in pids[1:]:
            code, out, err = h.call(["packet", "--run", str(h.run_dir), "--phase", "framing", "--round", "1", "--recipient", pid])
            if code != 0:
                return False, f"round1 packet for {pid} failed: {err}"
            text = _packet_text(h.run_dir, "framing", 1, pid)
            if CANARY in text:
                return False, f"round-to-round leak: canary found in round-1 packet for {pid}"

        # Cross-team check: freeze a hand-built, canary-free Brief and confirm a Solving packet
        # (built purely from problem.txt + the approved Brief, INV-O-2) carries no canary either.
        approved = {
            "version": 0, "problem_statement": "What is the right retention policy for build artifacts?",
            "goals": ["Define a retention policy"], "non_goals": [], "constraints": [],
            "success_criteria": [{"statement": "A policy document exists", "check": {"observable": "the doc", "procedure": "read it"}}],
            "assumptions": [], "unknowns": [], "stakeholders": [], "questions_for_user": [],
        }
        approved_path = h.tmp_root / "approved.json"
        approved_path.write_text(json.dumps(approved))
        code, out, err = h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(approved_path)])
        if code != 0:
            return False, f"brief-freeze failed: {err}"

        h.compose_team("solving", n=3)
        solving_roster = json.loads((h.run_dir / "phase2" / "participants.json").read_text())
        for pid in sorted(solving_roster):
            code, out, err = h.call(["packet", "--run", str(h.run_dir), "--phase", "solving", "--round", "0", "--recipient", pid])
            if code != 0:
                return False, f"solving round0 packet for {pid} failed: {err}"
            if CANARY in out:
                return False, f"cross-team leak: canary found in a Solving packet for {pid}"

        return True, "canary absent from round r+1 packets and from every Team 2 (Solving) packet"
    finally:
        h.cleanup()
