#!/usr/bin/env python3
"""deny_lateral.py --hook | selftest, the PreToolUse belt over disallowedTools' braces.

purpose: `PreToolUse` guard matched on `SendMessage|TeamCreate` (hooks/hooks.json): FR-BUD-4 says
  no council PARTICIPANT (framer-*/researcher-*) has a lateral communication primitive, enforced
  by tool policy AND independently by a pre-execution guard. The agent frontmatter's own
  `disallowedTools` (design section 11) is the tool-policy half; this hook is the independent
  pre-execution half, belt and braces per design section 12. A PreToolUse hook is registered
  session-wide (hooks/hooks.json carries no participant/run scoping of its own -- only the TOOL
  matcher, `SendMessage|TeamCreate`, which decides which CALLS reach this hook at all, never which
  CALLER is making them), so an unconditional deny here denies every session with the rsi plugin
  enabled, not only council participants -- it blocked the sdlc conductor and its lane sessions
  from ever briefing or dispatching (ticket #529). This hook now scopes its deny to participants
  the same way `deny_framer_fetch.py` scopes its own framer-only WebFetch restriction (a sibling
  fix for the structurally identical gap, ticket #323 follow-on): the caller must be
  attributable to a participant before it is denied; a call this hook cannot attribute is allowed
  through, never denied on a guess.
owner: rsi
verified: 2026-09-04
decision-refs: ratified-design-rsi C9, C13; spec-rsi REQ-C1-15; corpus FR-BUD-4, ACC-10; design
  section 14 (hook input caller identity unverified); conductor.py's own decision (7);
  `hooks/deny_framer_fetch.py` (the sibling this hook now mirrors); ticket #529
invariants: never raises; NEVER denies a call it cannot attribute to a council participant -- the
  fail-open path (no signal at all) always allows, logging a WARN rather than a deny, since
  wrongly restricting a non-participant session (the sdlc conductor, a lane session, the main
  session between council runs) costs strictly more than an unenforced lateral call this hook's
  own `disallowedTools` sibling (design section 11) already restricts for real participants; a
  non-empty, unarchived `phase1/spawns/` OR `phase2/spawns/` (either one, since framers
  participate in Framing and researchers participate in Solving, conductor.py's own decision 7)
  is the PRIMARY signal (design section 14 names hook-input caller identity unverified, "not
  relied on"); the hook event's own `agent_type`/`agent`/`subagent_type` field (same three keys
  `spawn_log.py` already reads) is consulted first only as a cheap, OPPORTUNISTIC shortcut and
  never the sole basis for a deny when it names a non-participant; a denied call is logged to the
  resolved run's `validate.log` (AC-C1-10: "denial is logged; the run continues uninterrupted"),
  a WARN'd fail-open call is logged there too under its own `decision`, so both are visible in the
  run's own audit trail without conflating "denied" with "allowed, but unattributed"; the run
  directory this decision reads is resolved via `run_dir.resolve_run_dir_strict()` (ticket #567),
  NEVER `run_dir.resolve_run_dir()`'s own mtime fallback -- a session with RSI_RUN_ID unset must
  never inherit a stale, finished-but-unarchived run's own `phase2/spawns/` marker as if it were
  live (#529 residual note 3).

Usage:
  deny_lateral.py --hook      reads a PreToolUse hook event JSON on stdin, prints the decision
                               JSON, always exits 0 (the decision is carried in the JSON, not the
                               exit code, per this repo's own Stop/PreToolUse convention)
  deny_lateral.py selftest
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import run_dir  # noqa: E402

FRAMER_AGENT_NAMES = {"framer-deep", "framer-fast"}
RESEARCHER_AGENT_NAMES = {"researcher-deep", "researcher-fast"}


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


def _hook_input_agent(event):
    """The opportunistic shortcut (design section 14, never the sole basis for a deny): the same
    three keys `spawn_log.py` already reads, in the same order."""
    name = event.get("agent_type") or event.get("agent") or event.get("subagent_type")
    return name if isinstance(name, str) else None


def _participant_currently_live(run_directory):
    """The primary, structural signal: a non-empty, unarchived `phase1/spawns/` (Framing) OR
    `phase2/spawns/` (Solving) -- both hold the same per-participant marker shape (conductor.py's
    own decision 7). `phase1/` is renamed to `_archive/phase1/` in ONE `rename()` call at
    brief-freeze (C5), so a check against the live `phase1/spawns/` path alone means "Framing has
    not started, or it has already ended"; `phase2/` is never archived (Solving is the run's last
    active phase), so `phase2/spawns/` stays live for the rest of the run once Solving starts --
    an accepted, documented limitation shared with every other structural fallback in this file:
    the hook-input shortcut is checked first precisely because this signal cannot narrow further
    than "some Solving round is or was live in this run directory"."""
    if run_directory is None:
        return False
    for phase_dirname in ("phase1", "phase2"):
        spawns = Path(run_directory) / phase_dirname / "spawns"
        if spawns.is_dir() and any(spawns.glob("*.json")):
            return True
    return False


def determine_caller_kind(event, run_directory):
    """Returns ('framer' | 'researcher' | 'participant' | 'unknown', how): `how` names which
    signal decided it, for logging only, never for the decision itself. 'participant' covers the
    run-dir marker path, which cannot distinguish framer from researcher (phase1 vs phase2 is
    known, but nothing else is)."""
    agent_name = _hook_input_agent(event)
    if agent_name in FRAMER_AGENT_NAMES:
        return "framer", "hook_input"
    if agent_name in RESEARCHER_AGENT_NAMES:
        return "researcher", "hook_input"
    if _participant_currently_live(run_directory):
        return "participant", "run_dir_marker"
    return "unknown", "none"


def _log(run_directory, record):
    if run_directory is None:
        return
    try:
        Path(run_directory).mkdir(parents=True, exist_ok=True)
        record = dict(record)
        record["ts"] = datetime.now(timezone.utc).isoformat()
        with (Path(run_directory) / "validate.log").open("a") as fh:
            fh.write(json.dumps(record) + "\n")
    except Exception:
        pass


def decision_json(tool_name, decision, reason):
    return json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason,
        },
        "toolName": tool_name,
    })


def evaluate(event, run_directory):
    """Pure decision function (no I/O beyond the read `_participant_currently_live` already
    does), separated from `run_hook`'s own logging/printing so `selftest` can exercise it
    directly. Returns (decision, reason, log_record)."""
    tool_name = event.get("tool_name", "unknown")
    kind, how = determine_caller_kind(event, run_directory)

    if kind == "unknown":
        reason = (
            "deny_lateral: caller identity undetermined (neither hook-input nor a live "
            "phase1/phase2 spawns marker attributed this call to a council participant); "
            "failing open per design section 14 -- never restrict a call this hook cannot "
            "confidently attribute."
        )
        record = {"decision": "warn", "hook": "deny_lateral", "tool_name": tool_name, "caller_kind": kind, "signal": how}
        return "allow", reason, record

    reason = (
        f"deny_lateral: no participant has a lateral communication primitive (FR-BUD-4). "
        f"SendMessage and TeamCreate are denied for this {kind} (signal: {how})."
    )
    record = {"decision": "deny", "hook": "deny_lateral", "tool_name": tool_name, "caller_kind": kind, "signal": how}
    return "deny", reason, record


def run_hook():
    event = _read_event()
    run_directory = run_dir.resolve_run_dir_strict()
    decision, reason, record = evaluate(event, run_directory)
    print(decision_json(event.get("tool_name", "unknown"), decision, reason))
    _log(run_directory, record)
    return 0


def selftest():
    import os
    import tempfile
    import io
    import contextlib

    failures = []
    old_env = dict(os.environ)
    old_stdin = sys.stdin
    try:
        with tempfile.TemporaryDirectory() as td:
            os.environ["CLAUDE_PLUGIN_DATA"] = td
            os.environ.pop("RSI_RUN_ID", None)

            # (1) Positive control: no run-dir marker, no hook-input agent signal -- the sdlc
            # conductor / lane-session shape, the literal live incident (#529) -- must allow.
            no_run_event = {"hook_event_name": "PreToolUse", "tool_name": "SendMessage", "tool_input": {"to": "someone", "text": "hi"}}
            decision1, reason1, record1 = evaluate(no_run_event, None)
            if decision1 != "allow":
                failures.append(f"(1) non-participant session was not allowed: {decision1} / {reason1}")
            if record1.get("caller_kind") != "unknown":
                failures.append(f"(1) expected caller_kind unknown, got {record1.get('caller_kind')}")

            run_directory = Path(td) / "runs" / "run-z"
            phase1_spawns = run_directory / "phase1" / "spawns"
            phase1_spawns.mkdir(parents=True)
            (phase1_spawns / "S1.json").write_text(json.dumps({"stance_id": "S1", "pid": "P1", "agent": "framer-deep", "phase": "framing"}))
            os.environ["RSI_RUN_ID"] = "run-z"

            # (2) Positive control: a live phase1/spawns/ marker present, hook-input names a
            # framer -- must deny.
            framer_event = {"hook_event_name": "PreToolUse", "tool_name": "SendMessage", "agent_type": "framer-deep", "tool_input": {"to": "someone", "text": "hi"}}
            decision2, reason2, record2 = evaluate(framer_event, run_directory)
            if decision2 != "deny":
                failures.append(f"(2) framer with live phase1 marker was not denied: {decision2} / {reason2}")
            if record2.get("signal") != "hook_input":
                failures.append(f"(2) expected hook_input to decide caller kind, got {record2.get('signal')}")

            # (2b) Same shape for a researcher via a live phase2/spawns/ marker -- Solving-phase
            # coverage, per FR-BUD-4 restricting both populations.
            phase2_spawns = run_directory / "phase2" / "spawns"
            phase2_spawns.mkdir(parents=True)
            (phase2_spawns / "S1.json").write_text(json.dumps({"stance_id": "S1", "pid": "P1", "agent": "researcher-deep", "phase": "solving"}))
            researcher_event = {"hook_event_name": "PreToolUse", "tool_name": "TeamCreate", "agent_type": "researcher-deep", "tool_input": {}}
            decision2b, reason2b, record2b = evaluate(researcher_event, run_directory)
            if decision2b != "deny":
                failures.append(f"(2b) researcher with live phase2 marker was not denied: {decision2b} / {reason2b}")

            # (3) The SAME live-marker case (phase2/spawns/, Solving) via the run-dir marker
            # alone, no hook-input agent field -- proves the structural signal alone suffices,
            # and specifically exercises the phase2 (researcher) path, not just phase1.
            no_agent_event = {"hook_event_name": "PreToolUse", "tool_name": "SendMessage", "tool_input": {"to": "someone", "text": "hi"}}
            decision3, reason3, record3 = evaluate(no_agent_event, run_directory)
            if decision3 != "deny":
                failures.append(f"(3) live phase2 marker alone (no hook-input) was not denied: {decision3} / {reason3}")
            if record3.get("signal") != "run_dir_marker":
                failures.append(f"(3) expected run_dir_marker to decide caller kind, got {record3.get('signal')}")
            if record3.get("caller_kind") != "participant":
                failures.append(f"(3) expected caller_kind participant, got {record3.get('caller_kind')}")

            # (4) Fail-open: phase1/spawns archived away (Framing retired), phase2 never started,
            # no hook-input signal -- must allow, logged as a WARN, never a deny.
            archived_run = Path(td) / "runs" / "run-z2"
            (archived_run / "_archive" / "phase1" / "spawns").mkdir(parents=True)
            (archived_run / "_archive" / "phase1" / "spawns" / "S1.json").write_text("{}")
            archived_run.mkdir(parents=True, exist_ok=True)
            event_unknown = {"hook_event_name": "PreToolUse", "tool_name": "SendMessage", "tool_input": {"to": "someone", "text": "hi"}}
            decision4, reason4, record4 = evaluate(event_unknown, archived_run)
            if decision4 != "allow":
                failures.append(f"(4) fail-open control: an undetermined caller was not allowed: {decision4}")
            if record4.get("decision") != "warn":
                failures.append(f"(4) fail-open control: expected a logged WARN, got {record4.get('decision')}")

            # The run_hook() entry point itself: writes the decision to stdout and the record to
            # validate.log, exactly like deny_framer_fetch.py's own entry point.
            try:
                sys.stdin = io.StringIO(json.dumps(framer_event))
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    code = run_hook()
            finally:
                sys.stdin = old_stdin
            if code != 0:
                failures.append("run_hook: did not exit 0")
            decoded = json.loads(buf.getvalue())
            if decoded.get("hookSpecificOutput", {}).get("permissionDecision") != "deny":
                failures.append(f"run_hook: expected a deny decision on stdout, got {decoded}")
            log_path = run_directory / "validate.log"
            if not log_path.exists():
                failures.append("run_hook: did not write validate.log")
            else:
                lines = [json.loads(l) for l in log_path.read_text().splitlines() if l.strip()]
                if not any(rec.get("hook") == "deny_lateral" and rec.get("decision") == "deny" for rec in lines):
                    failures.append(f"run_hook: no deny_lateral deny record in validate.log: {lines}")

            # Malformed stdin degrades to {} rather than raising; with the fail-open run
            # directory, this must still resolve to allow, never deny, never an exception.
            try:
                sys.stdin = io.StringIO("not json at all {{{")
                os.environ["RSI_RUN_ID"] = "run-z2"
                buf2 = io.StringIO()
                with contextlib.redirect_stdout(buf2):
                    code2 = run_hook()
                decoded2 = json.loads(buf2.getvalue())
                if decoded2.get("hookSpecificOutput", {}).get("permissionDecision") != "allow":
                    failures.append(f"malformed-stdin control: expected fail-open allow, got {decoded2}")
            finally:
                sys.stdin = old_stdin
            if code2 != 0:
                failures.append("malformed-stdin control: run_hook did not exit 0")

            # (5) Ticket #567 REQUIRED negative control: a stale, unarchived
            # runs/<id>/phase2/spawns/ marker from a run that finished but was never archived
            # (phase2/spawns is never archived by design, #529's own finding) sitting under
            # CLAUDE_PLUGIN_DATA, RSI_RUN_ID explicitly UNSET (popped, not just absent by
            # accident). Before this ticket's fix, run_hook() resolved the run directory via
            # run_dir.resolve_run_dir()'s own newest-by-mtime fallback, which would have picked
            # this stale run as if it were live and denied a non-council SendMessage payload
            # with signal: run_dir_marker -- precisely the #529 residual bug this ticket fixes.
            # Proves run_hook() (using resolve_run_dir_strict() now) allows instead.
            with tempfile.TemporaryDirectory() as td567:
                os.environ["CLAUDE_PLUGIN_DATA"] = td567
                os.environ.pop("RSI_RUN_ID", None)
                stale_spawns = Path(td567) / "runs" / "stale-run" / "phase2" / "spawns"
                stale_spawns.mkdir(parents=True)
                (stale_spawns / "S1.json").write_text(json.dumps(
                    {"stance_id": "S1", "pid": "P1", "agent": "researcher-deep", "phase": "solving"}
                ))
                non_council_event = {"hook_event_name": "PreToolUse", "tool_name": "SendMessage", "tool_input": {"to": "someone", "text": "hi"}}
                try:
                    sys.stdin = io.StringIO(json.dumps(non_council_event))
                    buf5 = io.StringIO()
                    with contextlib.redirect_stdout(buf5):
                        code5 = run_hook()
                finally:
                    sys.stdin = old_stdin
                decoded5 = json.loads(buf5.getvalue())
                if decoded5.get("hookSpecificOutput", {}).get("permissionDecision") != "allow":
                    failures.append(
                        f"(5) ticket #567 negative control: stale unarchived phase2/spawns with "
                        f"RSI_RUN_ID unset was not allowed: {decoded5}"
                    )
                if code5 != 0:
                    failures.append("(5) ticket #567 negative control: run_hook did not exit 0")
    finally:
        os.environ.clear()
        os.environ.update(old_env)
        sys.stdin = old_stdin

    if failures:
        print("deny_lateral selftest: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("deny_lateral selftest: PASS")
    return 0


def main(argv):
    if len(argv) >= 2 and argv[1] == "selftest":
        return selftest()
    if len(argv) >= 2 and argv[1] == "--hook":
        return run_hook()
    print("usage: deny_lateral.py --hook | selftest")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
