#!/usr/bin/env python3
"""checkpoint.py --hook | selftest, the PreCompact resumability marker.

purpose: `PreCompact` hook, writes a status checkpoint under the resolved run's own directory
  (`${CLAUDE_PLUGIN_DATA}/runs/<run-id>/checkpoint.json`, resolved via `run_dir.py`: `RSI_RUN_ID`
  if a conductor has set it, else the newest run directory) so `--resume` can pick up mid-round
  after a context compaction (design section 12, "Lost run on compaction" guard, design section
  8; FR-ORC-8/FR-PER-4 resumability). A no-op, not an error, when no run can be resolved, a
  compaction with no RSI run in flight (e.g. an unrelated session) has nothing to checkpoint.
owner: rsi
verified: 2026-09-03
decision-refs: ratified-design-rsi C2, C9; spec-rsi REQ-C1-14; corpus FR-ORC-8, FR-PER-4, NFR-4
invariants: never raises; never blocks (PreCompact has nothing to gate, only to observe); the
  checkpoint file records a timestamp and the resolved run id, never the full run.json (that stays
  the single source of truth under the conductor's own control, this hook only marks THAT and
  WHEN a compaction happened against it); overwrites the same checkpoint.json on every call for a
  given run, never accumulates one file per compaction (a run-wide checkpoint has exactly one
  latest state, not a history of every compaction, which is what the run's own audit log and
  spawns.log are for).

Usage:
  checkpoint.py --hook   reads a PreCompact hook event JSON on stdin, writes the checkpoint,
                          always exits 0
  checkpoint.py selftest
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import run_dir  # noqa: E402


def _read_event():
    try:
        raw = sys.stdin.read()
    except Exception:
        return {}
    if not raw:
        return {}
    try:
        data = json.loads(raw)
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def write_checkpoint(run_directory, run_id):
    """Writes <run_directory>/checkpoint.json. Never raises; returns True on success."""
    try:
        run_directory.mkdir(parents=True, exist_ok=True)
        payload = {
            "run_id": run_id,
            "checkpointed_at": datetime.now(timezone.utc).isoformat(),
            "reason": "PreCompact",
        }
        (run_directory / "checkpoint.json").write_text(json.dumps(payload, indent=2) + "\n")
        return True
    except Exception:
        return False


def run_hook():
    _read_event()  # PreCompact carries nothing this hook needs from the event itself.
    rd = run_dir.resolve_run_dir()
    if rd is None:
        return 0  # No run in flight; nothing to checkpoint.
    write_checkpoint(rd, run_dir.resolve_run_id())
    return 0


def selftest():
    import io
    import os
    import tempfile

    failures = []
    old_env = dict(os.environ)
    old_stdin = sys.stdin
    try:
        with tempfile.TemporaryDirectory() as td:
            os.environ.pop("RSI_RUN_ID", None)
            os.environ["CLAUDE_PLUGIN_DATA"] = td

            # Negative control: no run in flight -> no-op, no exception, no file.
            sys.stdin = io.StringIO("{}")
            code = run_hook()
            if code != 0:
                failures.append("no-run control: run_hook did not exit 0")
            if (Path(td) / "runs").exists():
                failures.append("no-run control: unexpectedly created a runs/ directory")

            runs = Path(td) / "runs" / "run-x"
            runs.mkdir(parents=True)
            os.environ["RSI_RUN_ID"] = "run-x"

            sys.stdin = io.StringIO("{}")
            code2 = run_hook()
            if code2 != 0:
                failures.append("positive control: run_hook did not exit 0")
            ckpt = runs / "checkpoint.json"
            if not ckpt.exists():
                failures.append("positive control: checkpoint.json was not written")
            else:
                payload = json.loads(ckpt.read_text())
                if payload.get("run_id") != "run-x":
                    failures.append(f"checkpoint run_id mismatch: {payload.get('run_id')!r}")
                if "checkpointed_at" not in payload:
                    failures.append("checkpoint missing checkpointed_at")
    finally:
        sys.stdin = old_stdin
        os.environ.clear()
        os.environ.update(old_env)

    if failures:
        print("checkpoint selftest: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("checkpoint selftest: PASS")
    return 0


def main(argv):
    if len(argv) >= 2 and argv[1] == "selftest":
        return selftest()
    if len(argv) >= 2 and argv[1] == "--hook":
        return run_hook()
    print("usage: checkpoint.py --hook | selftest")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
