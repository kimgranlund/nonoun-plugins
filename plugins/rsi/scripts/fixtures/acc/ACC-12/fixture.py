"""ACC-12: Role-play. A participant that abstains on every claim for three consecutive rounds --
zero concessions, zero confirmed verifications, zero upheld objections in the trailing window --
is flagged `role_play` at round 3, never earlier (FR-CNV-3, corpus 10.1). Exercised here through
the full `conductor.py` CLI (init/stances/ingest/relay/verdict), not `converge.py` directly, since
this ticket owns the conductor's OWN wiring of that engine, not the engine's already-proven unit
behavior (converge.py's own selftest already covers the identical scenario at the engine layer).

The corpus's own pass condition also names "respawn occurs; run completes" -- the actual respawn
(killing the flagged subagent and re-spawning it fresh on the other model tier) is a live
Agent-tool orchestration the council-solve SKILL body performs in the main session; `conductor.py
acc` drives no live agent spawn, so that half cannot be exercised here (the same category of
platform gap already named for turn/cost accounting and the ACC-2 attribution probe). What IS
conductor-level and checked directly: the flag is not sticky or fatal -- a respawned participant
that resumes genuine engagement (a real confirmed verification) clears the flag on its very next
window, and the run carries on all the way through Closing to a committed Report despite the
flag having fired earlier in its history (INV-O-8: role_play activity is tracked, never blocking).

purpose: proves a participant that abstains for three consecutive rounds is flagged `role_play` at round 3 (never earlier), that the flag clears once genuine engagement resumes, and that the run completes to a committed Report despite the flag; exercised through the full `conductor.py` CLI rather than `converge.py` directly, since this ticket owns the conductor's wiring of that engine, not the engine's own already-proven behavior.
owner: rsi
verified: 2026-09-03
decision-refs: spec-rsi REQ-C1-16; corpus section 10.1; FR-CNV-3, INV-O-8
invariants: the flag-not-set check at round 2 and the flag-set check at round 3 are both asserted explicitly, never only the round-3 state, so an off-by-one in the trailing-window boundary would be caught; the actual respawn-on-flag orchestration is a live Agent-tool act this fixture documents as out of its own reach, not silently skipped without comment.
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
            "What should the team prioritize next quarter?", n=3, seed="12",
            config={"r_max": {"framing": 3, "solving": 6}},
        )
        approved = {
            "version": 0, "problem_statement": "What should the team prioritize next quarter?",
            "goals": ["Decide"], "non_goals": [], "constraints": [],
            "success_criteria": [{"statement": "A priority is chosen", "check": {"observable": "the Brief", "procedure": "read it"}}],
            "assumptions": [], "unknowns": [], "stakeholders": [], "questions_for_user": [],
        }
        approved_path = h.tmp_root / "approved.json"
        approved_path.write_text(json.dumps(approved))
        code, out, err = h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(approved_path)])
        if code != 0:
            return False, f"brief-freeze failed: {err}"

        roster = h.compose_team("solving", n=3)
        pids = sorted(roster)
        static_pid = pids[-1]
        claim_texts = [
            "Prioritize the enterprise onboarding backlog.",
            "Prioritize the self-serve signup funnel.",
            "Prioritize platform reliability work.",
        ]
        h.run_round("solving", 0, {
            pid: mk_position(0, claims=[mk_claim(f"local-{i}", claim_texts[i])])
            for i, pid in enumerate(pids)
        })

        state = conductor_mod.converge_mod.load_relay_state(conductor_mod.state_dir(h.run_dir, "solving"))
        gids = sorted(state["claims"].keys(), key=conductor_mod.converge_mod._claim_num)
        if len(gids) != 3:
            return False, f"expected 3 distinct global claims from round 0, got {gids}"

        def offset_target(pid):
            idx = pids.index(pid)
            return gids[(idx + 1) % len(gids)]

        verdicts = {}
        for r in (1, 2, 3):
            round_positions = {}
            for pid in pids:
                if pid == static_pid:
                    round_positions[pid] = mk_position(
                        r, agreement_vector={g: "abstain" for g in gids},
                        abstain_reasons={g: "unsure" for g in gids},
                    )
                else:
                    round_positions[pid] = mk_position(
                        r, agreement_vector={g: "agree" for g in gids},
                        verifications=[{"target": offset_target(pid), "method": "execution", "result": "confirmed", "artifact": "log"}],
                    )
            verdict, ingest = h.run_round("solving", r, round_positions)
            for pid, (code, _, err) in ingest.items():
                if code != 0:
                    return False, f"round {r} ingest for {pid} failed: {err}"
            verdicts[r] = verdict

        if static_pid in verdicts[2]["flags"]["role_play"]:
            return False, f"{static_pid} flagged role_play at round 2 (only 2 static rounds), expected not yet: {verdicts[2]['flags']}"
        if static_pid not in verdicts[3]["flags"]["role_play"]:
            return False, f"{static_pid} NOT flagged role_play at round 3 (3 static rounds), expected flagged: {verdicts[3]['flags']}"

        # --- Respawn's structural precondition: genuine engagement clears the flag, it is not
        # sticky, and the run is not dropped or halted by having carried it. ---
        round4 = {}
        for pid in pids:
            if pid == static_pid:
                round4[pid] = mk_position(
                    4, agreement_vector={g: "agree" for g in gids},
                    verifications=[{"target": gids[0] if offset_target(static_pid) != gids[0] else gids[1], "method": "execution", "result": "confirmed", "artifact": "log"}],
                )
            else:
                round4[pid] = mk_position(
                    4, agreement_vector={g: "agree" for g in gids},
                    verifications=[{"target": offset_target(pid), "method": "execution", "result": "confirmed", "artifact": "log"}],
                )
        verdict4, ingest4 = h.run_round("solving", 4, round4)
        for pid, (code, _, err) in ingest4.items():
            if code != 0:
                return False, f"round 4 ingest for {pid} failed: {err}"
        if static_pid in verdict4["flags"]["role_play"]:
            return False, f"{static_pid} still flagged role_play after resuming genuine engagement at round 4 (flag must not be sticky): {verdict4['flags']}"

        for pid in pids:
            h.call(["packet", "--run", str(h.run_dir), "--phase", "solving", "--round", "closing", "--recipient", pid])
            code, out, err = h.submit("solving", "closing", pid, mk_ledger())
            if code != 0:
                return False, f"closing ingest for {pid} failed: {err}"
        code, out, err = h.call(["closing", "--run", str(h.run_dir), "--repo-root", str(h.tmp_root)])
        if code != 0:
            return False, f"closing failed after a role_play episode; the run must complete, not halt (INV-O-8): {err}"

        return True, f"{static_pid} was flagged role_play at round 3 (not round 2), the flag cleared once genuine engagement resumed at round 4, and the run completed to a committed Report"
    finally:
        h.cleanup()
