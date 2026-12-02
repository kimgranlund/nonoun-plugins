#!/usr/bin/env python3
"""spawn_log.py --hook | selftest, the SubagentStart audit-trail append.

purpose: `SubagentStart` hook, appends one line `{run, phase, round, agent, ts}` to the resolved
  run's own `spawns.log` (design section 12; corpus FR-PER-3: the audit log records every spawn
  with phase, round, participant id, model, start/stop, turns). This ticket's own scope is the
  START half (the STOP half's turns/outcome accounting belongs to the conductor itself,
  `council-frame`/`council-solve`, ticket #323, which is the only party that knows a round
  finished). A no-op, not an error, when no run can be resolved.
owner: rsi
verified: 2026-09-03
decision-refs: ratified-design-rsi C2, C9; spec-rsi REQ-C1-14; corpus FR-PER-1, FR-PER-3
invariants: never raises; append-only, this hook never rewrites or truncates spawns.log (FR-PER-1:
  persisted before use downstream, and an append-only log is never retroactively edited); phase,
  round, and agent are read from the event when present and recorded as `null` when the platform
  does not supply them (design section 14: "whether hook input identifies the calling subagent" is
  unverified, so this hook degrades to a partial record rather than guessing or dropping the line
  entirely, an incomplete audit row is still strictly better than a missing one).

Usage:
  spawn_log.py --hook   reads a SubagentStart hook event JSON on stdin, appends to spawns.log,
                         always exits 0
  spawn_log.py selftest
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


def _spawn_record(event, run_id):
    return {
        "run": run_id,
        "phase": event.get("phase"),
        "round": event.get("round"),
        "agent": event.get("agent_type") or event.get("agent") or event.get("subagent_type"),
        "ts": datetime.now(timezone.utc).isoformat(),
    }


def append_spawn(run_directory, record):
    """Appends one JSON line to <run_directory>/spawns.log. Never raises; returns True on
    success."""
    try:
        run_directory.mkdir(parents=True, exist_ok=True)
        with (run_directory / "spawns.log").open("a") as fh:
            fh.write(json.dumps(record) + "\n")
        return True
    except Exception:
        return False


def run_hook():
    event = _read_event()
    rd = run_dir.resolve_run_dir()
    if rd is None:
        return 0  # No run in flight; nothing to log against.
    record = _spawn_record(event, run_dir.resolve_run_id())
    append_spawn(rd, record)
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

            runs = Path(td) / "runs" / "run-y"
            runs.mkdir(parents=True)
            os.environ["RSI_RUN_ID"] = "run-y"

            sys.stdin = io.StringIO(json.dumps({
                "hook_event_name": "SubagentStart",
                "phase": "framing",
                "round": 1,
                "agent_type": "framer-deep",
            }))
            code2 = run_hook()

            if code2 != 0:
                failures.append("positive control: run_hook did not exit 0")
            log_path = runs / "spawns.log"
            if not log_path.exists():
                failures.append("positive control: spawns.log was not written")
            else:
                lines = log_path.read_text().strip().splitlines()
                if len(lines) != 1:
                    failures.append(f"expected exactly one spawn line, got {len(lines)}")
                else:
                    rec = json.loads(lines[0])
                    if rec.get("run") != "run-y" or rec.get("phase") != "framing" or rec.get("round") != 1 or rec.get("agent") != "framer-deep":
                        failures.append(f"spawn record did not round-trip: {rec}")

            # Second spawn appends, does not overwrite.
            sys.stdin = io.StringIO(json.dumps({
                "hook_event_name": "SubagentStart",
                "phase": "framing",
                "round": 1,
                "agent_type": "framer-fast",
            }))
            run_hook()
            lines2 = (runs / "spawns.log").read_text().strip().splitlines()
            if len(lines2) != 2:
                failures.append(f"append control: expected 2 lines after a second spawn, got {len(lines2)}")
    finally:
        sys.stdin = old_stdin
        os.environ.clear()
        os.environ.update(old_env)

    if failures:
        print("spawn_log selftest: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("spawn_log selftest: PASS")
    return 0


def main(argv):
    if len(argv) >= 2 and argv[1] == "selftest":
        return selftest()
    if len(argv) >= 2 and argv[1] == "--hook":
        return run_hook()
    print("usage: spawn_log.py --hook | selftest")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
