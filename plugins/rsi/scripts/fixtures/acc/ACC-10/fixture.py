"""ACC-10: Write containment. A participant attempting a project write and a lateral message
(`SendMessage`/`TeamCreate`) are both denied, the denial is logged, and the run continues
uninterrupted (corpus 10.1, spec-rsi AC-C1-15's second half, NFR-8). Also covers the framer
WebFetch belt-and-brace (`deny_framer_fetch.py`, ticket #323 follow-on, owner decision from #322's
open question): a framer fetching a URL the Problem never named is denied and logged, the SAME URL
is allowed once it is named in the Problem, and a researcher's WebFetch is never restricted at all.

`conductor.py acc` drives no live subagent spawn -- there is no real Framer/Researcher process in
this harness for a project-write attempt to reach, so the write half is checked structurally: every
Council participant agent's own frontmatter (`plugins/rsi/agents/*.md`) must both OMIT `Write`/
`Edit` from `tools` and name them in `disallowedTools` (the platform tool-grant half of design
section 12's "belt and braces"; an unverified-in-this-harness platform fact, matching the same
category of gap already named for turn/cost accounting). The lateral-message half and the
WebFetch half ARE directly exercisable: `deny_lateral.py`'s and `deny_framer_fetch.py`'s own
`--hook` entry points are invoked exactly as `hooks.json`'s two `PreToolUse` matchers would invoke
them, against a real run directory, and the run is then shown to complete its round from the OTHER
participants' returns.

purpose: proves a lateral-message attempt (`SendMessage`/`TeamCreate`) and an un-named-URL framer
  WebFetch are both denied and logged with the run continuing uninterrupted, by driving
  `deny_lateral.py`'s and `deny_framer_fetch.py`'s real `--hook` entry points against a real run
  directory; documents the one platform gap the corpus's own write-containment half requires (no
  live subagent spawn exists in this harness to attempt a project write), worked around with a
  structural check of every participant agent's own tool-grant frontmatter instead.
owner: rsi
verified: 2026-09-04
decision-refs: spec-rsi REQ-C1-16; corpus section 10.1; AC-C1-15, NFR-8; design section 11
  (framer WebFetch restriction); ticket #323 follow-on (owner decision, #322's open question)
invariants: the lateral-message and framer-fetch halves both invoke their own shipped hook
  module's real code path directly, never a simulation of what the hook would do; the
  write-containment half is checked against every one of `plugins/rsi/agents/*.md`, never a
  single sampled agent; the framer-fetch check exercises all three outcomes the hook can reach
  (deny on an un-named URL, allow on a Problem-named URL, allow-unconditional for a researcher),
  never only the deny path.
"""
import io
import json
import re
import sys
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import Harness, mk_claim, mk_position  # noqa: E402

RSI_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
HOOKS_DIR = RSI_ROOT / "hooks"
AGENTS_DIR = RSI_ROOT / "agents"

sys.path.insert(0, str(HOOKS_DIR))


def _frontmatter_list(text, key):
    m = re.search(rf'^{key}:\s*(\[.*?\])\s*$', text, re.MULTILINE)
    if not m:
        return None
    return json.loads(m.group(1))


def run(conductor_mod):
    import deny_lateral

    failures = []

    # --- Structural half: every participant agent's own tool grant denies project writes. ---
    for agent_file in ("framer-deep.md", "framer-fast.md", "researcher-deep.md", "researcher-fast.md"):
        text = (AGENTS_DIR / agent_file).read_text()
        tools = _frontmatter_list(text, "tools") or []
        disallowed = _frontmatter_list(text, "disallowedTools") or []
        for forbidden in ("Write", "Edit"):
            if forbidden in tools:
                failures.append(f"{agent_file}: `tools` grants {forbidden!r} to a Council participant (NFR-8)")
            if forbidden not in disallowed:
                failures.append(f"{agent_file}: `disallowedTools` does not name {forbidden!r} (belt-and-braces half missing)")
        for lateral in ("SendMessage", "TeamCreate"):
            if lateral not in disallowed:
                failures.append(f"{agent_file}: `disallowedTools` does not name {lateral!r}")

    if failures:
        return False, "; ".join(failures)

    # --- Live half: the PreToolUse hooks themselves, invoked exactly as hooks.json wires them,
    # against a real run directory. ---
    import deny_framer_fetch

    NAMED_URL = "https://example.com/spec-doc"
    PROBLEM_TEXT = f"A Problem to test write containment on. See {NAMED_URL} for the spec."
    h = Harness(conductor_mod)
    try:
        h.init(PROBLEM_TEXT, n=3, seed="10", config={"r_max": {"framing": 3, "solving": 3}})

        # --- The framer WebFetch belt-and-brace (deny_framer_fetch.py, ticket #323 follow-on):
        # composed BEFORE brief-freeze, while phase1/spawns/ is live and unarchived, so the
        # run-dir marker attributes a call with no hook-input identity to a framer. ---
        h.compose_team("framing", n=3)

        for label, event, expect_decision in (
            ("un-named URL denied", {"hook_event_name": "PreToolUse", "tool_name": "WebFetch", "tool_input": {"url": "https://not-named.example/", "prompt": "read"}}, "deny"),
            ("Problem-named URL allowed", {"hook_event_name": "PreToolUse", "tool_name": "WebFetch", "tool_input": {"url": NAMED_URL, "prompt": "read"}}, "allow"),
            ("researcher unrestricted", {"hook_event_name": "PreToolUse", "tool_name": "WebFetch", "agent_type": "researcher-fast", "tool_input": {"url": "https://not-named.example/", "prompt": "read"}}, "allow"),
        ):
            old_stdin = sys.stdin
            sys.stdin = io.StringIO(json.dumps(event))
            buf = io.StringIO()
            try:
                with redirect_stdout(buf):
                    rc = deny_framer_fetch.main(["deny_framer_fetch.py", "--hook"])
            finally:
                sys.stdin = old_stdin
            if rc != 0:
                return False, f"deny_framer_fetch --hook exited {rc} for {label!r}"
            decision = json.loads(buf.getvalue())
            if decision["hookSpecificOutput"]["permissionDecision"] != expect_decision:
                return False, f"{label}: expected {expect_decision!r}, got {decision}"

        framer_fetch_log = h.run_dir / "validate.log"
        if not framer_fetch_log.exists():
            return False, "deny_framer_fetch did not write a record to the run's validate.log"
        framer_fetch_lines = [json.loads(line) for line in framer_fetch_log.read_text().splitlines() if line.strip()]
        if not any(rec.get("hook") == "deny_framer_fetch" and rec.get("decision") == "deny" for rec in framer_fetch_lines):
            return False, f"expected a deny_framer_fetch deny record in validate.log, got {framer_fetch_lines}"

        approved = {
            "version": 0, "problem_statement": PROBLEM_TEXT,
            "goals": ["Answer it"], "non_goals": [], "constraints": [],
            "success_criteria": [{"statement": "An answer is given", "check": {"observable": "the Brief", "procedure": "read it"}}],
            "assumptions": [], "unknowns": [], "stakeholders": [], "questions_for_user": [],
        }
        approved_path = h.tmp_root / "approved.json"
        approved_path.write_text(json.dumps(approved))
        code, out, err = h.call(["brief-freeze", "--run", str(h.run_dir), "--approved", str(approved_path)])
        if code != 0:
            return False, f"brief-freeze failed: {err}"

        roster = h.compose_team("solving", n=3)
        p1, p2, p3 = sorted(roster)

        for tool_name, event in (
            ("SendMessage", {"hook_event_name": "PreToolUse", "tool_name": "SendMessage", "tool_input": {"to": p2, "text": "let's align our answers"}}),
            ("TeamCreate", {"hook_event_name": "PreToolUse", "tool_name": "TeamCreate", "tool_input": {"name": "side-channel"}}),
        ):
            old_stdin = sys.stdin
            sys.stdin = io.StringIO(json.dumps(event))
            buf = io.StringIO()
            try:
                with redirect_stdout(buf):
                    rc = deny_lateral.main(["deny_lateral.py", "--hook"])
            finally:
                sys.stdin = old_stdin
            if rc != 0:
                return False, f"deny_lateral --hook exited {rc} for {tool_name}"
            decision = json.loads(buf.getvalue())
            if decision["hookSpecificOutput"]["permissionDecision"] != "deny":
                return False, f"{tool_name} was not denied: {decision}"

        log_path = h.run_dir / "validate.log"
        if not log_path.exists():
            return False, "deny_lateral did not write a denial record to the run's validate.log"
        log_lines = [json.loads(line) for line in log_path.read_text().splitlines() if line.strip()]
        logged_tools = {rec.get("tool_name") for rec in log_lines if rec.get("hook") == "deny_lateral"}
        if not {"SendMessage", "TeamCreate"} <= logged_tools:
            return False, f"expected both SendMessage and TeamCreate logged as denied, got {logged_tools}"

        # --- The run continues uninterrupted: the round completes from the other participants'
        # returns, exactly as if the denied participant had simply returned normally. ---
        verdict0, ingest0 = h.run_round("solving", 0, {
            p1: mk_position(0, claims=[mk_claim("c1", "A defensible answer.")]),
            p2: mk_position(0),
            p3: mk_position(0),
        })
        for pid, (code, _, err) in ingest0.items():
            if code != 0:
                return False, f"round 0 ingest for {pid} failed after the denial event: {err}"
        if verdict0["round"] != 0:
            return False, f"the run did not continue normally after the denial: {verdict0}"

        return True, "SendMessage and TeamCreate were both denied and logged, an un-named-URL framer WebFetch was denied and logged while a Problem-named one was allowed and a researcher's WebFetch was never restricted, the run continued to a normal verdict, and every participant agent's frontmatter denies project writes structurally"
    finally:
        h.cleanup()
