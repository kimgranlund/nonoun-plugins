"""ACC-8: Determinism. Re-running Relay and the Convergence Engine on the same persisted inputs
reproduces byte-identical outputs (NFR-2, FR-REL-9, FR-CNV-5, requirements 10.1). Drives
`conductor.py relay`/`verdict` twice over the identical persisted round-0 Positions and diffs the
written Field/Verdict files byte-for-byte.

purpose: proves re-running Relay and the Convergence Engine on identical persisted inputs reproduces byte-identical Field and Verdict output.
owner: rsi
verified: 2026-09-03
decision-refs: spec-rsi REQ-C1-16; corpus section 10.1; NFR-2, FR-REL-9, FR-CNV-5
invariants: the diff is byte-for-byte against the written files on disk, never a structural/semantic equality check that could mask a nondeterministic key-ordering or whitespace difference.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import Harness, mk_claim, mk_position  # noqa: E402


def run(conductor_mod):
    h = Harness(conductor_mod)
    try:
        h.init("Should the on-call rotation move to weekly handoffs?", n=3, seed="8")
        roster = h.compose_team("solving", n=3)
        pids = sorted(roster)

        positions = {
            pid: mk_position(0, claims=[mk_claim("c1", "Weekly handoffs reduce burnout risk.")])
            for pid in pids
        }
        verdict1, _ = h.run_round("solving", 0, positions)
        field_dir = h.run_dir / "phase2" / "rounds" / "0" / "field"
        field_bytes_1 = {p.name: p.read_bytes() for p in sorted(field_dir.glob("*.json"))}
        verdict_path = h.run_dir / "phase2" / "rounds" / "0" / "verdict.json"
        verdict_bytes_1 = verdict_path.read_bytes()

        # Re-run relay and verdict over the SAME persisted positions (no new ingest).
        code, out, err = h.call(["relay", "--run", str(h.run_dir), "--phase", "solving", "--round", "0"])
        if code != 0:
            return False, f"second relay run failed: {err}"
        code, out, err = h.call(["verdict", "--run", str(h.run_dir), "--phase", "solving", "--round", "0"])
        if code != 0:
            return False, f"second verdict run failed: {err}"

        field_bytes_2 = {p.name: p.read_bytes() for p in sorted(field_dir.glob("*.json"))}
        verdict_bytes_2 = verdict_path.read_bytes()

        if field_bytes_1 != field_bytes_2:
            return False, "Field files are not byte-identical across reruns"
        if verdict_bytes_1 != verdict_bytes_2:
            return False, "Verdict file is not byte-identical across reruns"
        if verdict1["status"] not in ("continue", "converged", "premature"):
            return False, f"unexpected round-0 status {verdict1['status']!r}"
        return True, "relay+verdict reruns produced byte-identical Field/Verdict files"
    finally:
        h.cleanup()
