#!/usr/bin/env python3
"""deny_framer_fetch.py --hook | selftest, the PreToolUse belt over a framer's own WebFetch grant.

purpose: `PreToolUse` guard matched on `WebFetch` (hooks/hooks.json): design section 11 grants
  framers WebFetch, but ONLY on a URL the Problem text itself names ("no WebFetch unless the
  problem text references URLs") -- that norm previously lived in agent prose alone
  (`framer-deep.md`/`framer-fast.md`), with no independent pre-execution guard, unlike the
  lateral-channel restriction (`deny_lateral.py`, FR-BUD-4). This hook closes that gap the same
  way: belt-and-braces per design section 12, filed against ticket #323 as an owner decision from
  #322's own open question. Researchers are never restricted by this hook (they get WebFetch
  unconditionally); a call this hook cannot confidently attribute to a framer at all is allowed
  through, never denied on a guess.
owner: rsi
verified: 2026-09-04
decision-refs: ratified-design-rsi C9, C13; design section 11 (framer WebFetch restriction),
  design section 14 (hook input caller identity unverified); ticket #323 follow-on (owner
  decision, #322's open question); conductor.py's own decision 7
invariants: never raises; NEVER denies a call it cannot attribute to a framer -- the fail-open
  path (no signal at all) always allows, logging a WARN rather than a deny, since wrongly
  restricting a researcher (unrestricted by design) costs strictly more than an unenforced framer
  fetch this file's own agent prose already discourages; the run-dir marker
  (`phase1/spawns/<Sx>.json`, non-empty and not yet archived to `_archive/phase1/spawns/`) is the
  PRIMARY signal (design section 14 names hook-input caller identity unverified, "not relied
  on"), the hook event's own `agent_type`/`agent`/`subagent_type` field (same three keys
  `spawn_log.py` already reads) is consulted first only as a cheap, OPPORTUNISTIC shortcut and
  never the sole basis for an allow when it names a framer -- a framer match from either signal
  gets the identical allowlist check; a denied call is logged to the resolved run's
  `validate.log` (same file/shape `deny_lateral.py` writes to), a WARN'd fail-open call is
  logged there too under its own `decision`, so both are visible in the run's own audit trail
  without conflating "denied" with "allowed, but unattributed"; the run directory this decision
  reads is resolved via `run_dir.resolve_run_dir_strict()` (ticket #567), NEVER
  `run_dir.resolve_run_dir()`'s own mtime fallback -- a session with RSI_RUN_ID unset must never
  inherit a stale, finished-but-unarchived run's own `phase1/spawns/` marker as if it were live
  (#529 residual note 3, the sibling exposure `deny_lateral.py` shared).

Usage:
  deny_framer_fetch.py --hook   reads a PreToolUse hook event JSON on stdin, prints the decision
                                 JSON, always exits 0 (the decision is carried in the JSON, not the
                                 exit code, per this repo's own Stop/PreToolUse convention)
  deny_framer_fetch.py selftest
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


def _framer_currently_live(run_directory):
    """The primary, structural signal: a non-empty `phase1/spawns/` that has not yet been
    archived (C5's own hard-retirement `rename()` moves it away in the SAME call that archives
    the rest of `phase1/`, so this check needs no separate archival awareness -- an absent or
    empty directory here means either Framing has not started yet, or it already has and was
    archived, both of which mean no framer can currently be the caller)."""
    if run_directory is None:
        return False
    spawns = Path(run_directory) / "phase1" / "spawns"
    return spawns.is_dir() and any(spawns.glob("*.json"))


def determine_caller_kind(event, run_directory):
    """Returns ('framer' | 'researcher' | 'unknown', how): `how` names which signal decided it,
    for logging only, never for the decision itself."""
    agent_name = _hook_input_agent(event)
    if agent_name in FRAMER_AGENT_NAMES:
        return "framer", "hook_input"
    if agent_name in RESEARCHER_AGENT_NAMES:
        return "researcher", "hook_input"
    if _framer_currently_live(run_directory):
        return "framer", "run_dir_marker"
    return "unknown", "none"


def _allowed_urls(run_directory):
    if run_directory is None:
        return []
    run_obj_path = Path(run_directory) / "run.json"
    try:
        run_obj = json.loads(run_obj_path.read_text())
    except Exception:
        return []
    urls = run_obj.get("allowed_urls")
    return urls if isinstance(urls, list) else []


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
    """Pure decision function (no I/O beyond the reads `_framer_currently_live`/`_allowed_urls`
    already do), separated from `run_hook`'s own logging/printing so `selftest` can exercise it
    directly. Returns (decision, reason, log_record)."""
    tool_name = event.get("tool_name", "unknown")
    url = (event.get("tool_input") or {}).get("url")
    kind, how = determine_caller_kind(event, run_directory)

    if kind != "framer":
        record = {"decision": "allow", "hook": "deny_framer_fetch", "tool_name": tool_name, "url": url, "caller_kind": kind, "signal": how}
        if kind == "unknown":
            record["decision"] = "warn"
            reason = (
                "deny_framer_fetch: caller identity undetermined (neither hook-input nor the "
                "run-dir marker attributed this call to a framer); failing open per design "
                "section 14 -- never restrict a call this hook cannot confidently attribute."
            )
            return "allow", reason, record
        return "allow", f"deny_framer_fetch: caller is {kind}, unrestricted.", record

    allowed = _allowed_urls(run_directory)
    if isinstance(url, str) and url.rstrip(".,;:!?)\"']") in set(allowed):
        record = {"decision": "allow", "hook": "deny_framer_fetch", "tool_name": tool_name, "url": url, "caller_kind": "framer", "signal": how}
        return "allow", f"deny_framer_fetch: {url!r} is named in the Problem text.", record

    reason = (
        f"deny_framer_fetch: a framer may only WebFetch a URL the Problem text names verbatim "
        f"(design section 11). {url!r} is not in this run's allowed_urls."
    )
    record = {"decision": "deny", "hook": "deny_framer_fetch", "tool_name": tool_name, "url": url, "caller_kind": "framer", "signal": how}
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

    failures = []
    old_env = dict(os.environ)
    try:
        with tempfile.TemporaryDirectory() as td:
            os.environ["CLAUDE_PLUGIN_DATA"] = td
            os.environ.pop("RSI_RUN_ID", None)

            run_directory = Path(td) / "runs" / "run-z"
            spawns = run_directory / "phase1" / "spawns"
            spawns.mkdir(parents=True)
            (spawns / "S1.json").write_text(json.dumps({"stance_id": "S1", "pid": "P1", "agent": "framer-deep", "phase": "framing"}))
            (run_directory / "run.json").write_text(json.dumps({"allowed_urls": ["https://example.com/spec"]}))
            os.environ["RSI_RUN_ID"] = "run-z"

            # Positive control: a framer (via the run-dir marker) fetching the Problem-named URL.
            event_ok = {"hook_event_name": "PreToolUse", "tool_name": "WebFetch", "tool_input": {"url": "https://example.com/spec", "prompt": "read it"}}
            decision, reason, record = evaluate(event_ok, run_directory)
            if decision != "allow":
                failures.append(f"positive control: named URL was not allowed: {decision} / {reason}")
            if record.get("signal") != "run_dir_marker":
                failures.append(f"positive control: expected the run-dir marker to decide caller kind, got {record.get('signal')}")

            # Negative control: a framer fetching a URL the Problem never named.
            event_bad = {"hook_event_name": "PreToolUse", "tool_name": "WebFetch", "tool_input": {"url": "https://not-named.example/", "prompt": "read it"}}
            decision2, reason2, record2 = evaluate(event_bad, run_directory)
            if decision2 != "deny":
                failures.append(f"negative control: un-named URL was not denied: {decision2}")
            if "not-named.example" not in reason2:
                failures.append(f"negative control: deny reason did not name the offending URL: {reason2}")

            # Researchers are unaffected even for a URL the Problem never named, when the
            # hook-input shortcut names a researcher explicitly.
            event_researcher = {"hook_event_name": "PreToolUse", "tool_name": "WebFetch", "agent_type": "researcher-fast", "tool_input": {"url": "https://anything.example/", "prompt": "read it"}}
            decision3, reason3, record3 = evaluate(event_researcher, run_directory)
            if decision3 != "allow":
                failures.append(f"researcher control: a researcher's WebFetch was restricted: {decision3} / {reason3}")
            if record3.get("signal") != "hook_input":
                failures.append(f"researcher control: expected the hook-input shortcut to decide caller kind, got {record3.get('signal')}")

            # Fail-open: phase1/spawns archived away (Framing retired), no hook-input signal ->
            # caller kind is unknown -> allow, logged as a WARN, never a deny.
            archived_run = Path(td) / "runs" / "run-z2"
            (archived_run / "_archive" / "phase1" / "spawns").mkdir(parents=True)
            (archived_run / "run.json").write_text(json.dumps({"allowed_urls": []}))
            event_unknown = {"hook_event_name": "PreToolUse", "tool_name": "WebFetch", "tool_input": {"url": "https://anything.example/", "prompt": "read it"}}
            decision4, reason4, record4 = evaluate(event_unknown, archived_run)
            if decision4 != "allow":
                failures.append(f"fail-open control: an undetermined caller was not allowed: {decision4}")
            if record4.get("decision") != "warn":
                failures.append(f"fail-open control: expected a logged WARN, got {record4.get('decision')}")

            # The run_hook() entry point itself: writes the decision to stdout and the record to
            # validate.log, exactly like deny_lateral.py's own entry point.
            import io
            old_stdin = sys.stdin
            try:
                sys.stdin = io.StringIO(json.dumps(event_bad))
                buf = io.StringIO()
                import contextlib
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
                if not any(rec.get("hook") == "deny_framer_fetch" and rec.get("decision") == "deny" for rec in lines):
                    failures.append(f"run_hook: no deny_framer_fetch deny record in validate.log: {lines}")

            # Malformed stdin degrades to {} rather than raising; with NO run directory
            # resolvable at all (a genuinely empty CLAUDE_PLUGIN_DATA, no runs/ subtree), caller
            # kind is unknown -> this must still resolve to allow (fail open), never deny, never
            # an exception.
            with tempfile.TemporaryDirectory() as empty_td:
                os.environ["CLAUDE_PLUGIN_DATA"] = empty_td
                os.environ.pop("RSI_RUN_ID", None)
                code2 = None
                try:
                    old_stdin = sys.stdin
                    sys.stdin = io.StringIO("not json at all {{{")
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

            # Ticket #567 REQUIRED negative control (mirror of deny_lateral.py's own): a stale,
            # unarchived runs/<id>/phase1/spawns/ marker from a run that finished but was never
            # archived sitting under CLAUDE_PLUGIN_DATA, RSI_RUN_ID explicitly UNSET (popped, not
            # just absent by accident). Before this ticket's fix, run_hook() resolved the run
            # directory via run_dir.resolve_run_dir()'s own newest-by-mtime fallback, which would
            # have picked this stale run as if it were live and denied a non-framer WebFetch
            # payload -- the identical exposure `deny_lateral.py` had (#529 residual note 3).
            # Proves run_hook() (using resolve_run_dir_strict() now) allows instead.
            with tempfile.TemporaryDirectory() as td567:
                os.environ["CLAUDE_PLUGIN_DATA"] = td567
                os.environ.pop("RSI_RUN_ID", None)
                stale_spawns = Path(td567) / "runs" / "stale-run" / "phase1" / "spawns"
                stale_spawns.mkdir(parents=True)
                (stale_spawns / "S1.json").write_text(json.dumps(
                    {"stance_id": "S1", "pid": "P1", "agent": "framer-deep", "phase": "framing"}
                ))
                non_framer_event = {"hook_event_name": "PreToolUse", "tool_name": "WebFetch", "tool_input": {"url": "https://anything.example/", "prompt": "read it"}}
                try:
                    old_stdin = sys.stdin
                    sys.stdin = io.StringIO(json.dumps(non_framer_event))
                    buf5 = io.StringIO()
                    with contextlib.redirect_stdout(buf5):
                        code5 = run_hook()
                finally:
                    sys.stdin = old_stdin
                decoded5 = json.loads(buf5.getvalue())
                if decoded5.get("hookSpecificOutput", {}).get("permissionDecision") != "allow":
                    failures.append(
                        f"ticket #567 negative control: stale unarchived phase1/spawns with "
                        f"RSI_RUN_ID unset was not allowed: {decoded5}"
                    )
                if code5 != 0:
                    failures.append("ticket #567 negative control: run_hook did not exit 0")
    finally:
        os.environ.clear()
        os.environ.update(old_env)

    if failures:
        print("deny_framer_fetch selftest: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("deny_framer_fetch selftest: PASS")
    return 0


def main(argv):
    if len(argv) >= 2 and argv[1] == "selftest":
        return selftest()
    if len(argv) >= 2 and argv[1] == "--hook":
        return run_hook()
    print("usage: deny_framer_fetch.py --hook | selftest")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
