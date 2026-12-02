#!/usr/bin/env python3
"""validate.py <kind> <file> | hook | selftest, Council's one schema+cap gate (ratified-design-rsi
C6, D2's "one script, two callers": this file plus its own selftest IS both the SubagentStop
hook's validator and the CI/manual check path, never a second hand-rolled shape check).

purpose: validate one typed record (`stance`, `brief`, `position`, `field`, `verdict`, `run`, or
  `ledger`, the last added by ticket #321 for `ledger.py`'s own schema+cap pass, ahead of that
  file's own INV-O-6 link-check) against its JSON Schema under `scripts/schema/*.json` (draft
  2020-12) plus the free-text word/
  sentence caps the corpus states as `str(n)`/`sent(n)` (requirements corpus section 7, normative)
  that JSON Schema cannot express on its own. `<kind> <file>` is the CI/manual path: prints a JSON
  summary to stdout always, and on failure also prints each finding to stderr naming path, rule,
  and message (FR-REL-1's own "structured errors naming path, rule, and limit"), exit 0 clean /
  1 on any finding. `hook` reads a `SubagentStop` hook event on stdin and first attributes the
  returning sub-agent with `hooks/deny_lateral.py`'s own `determine_caller_kind` (hook-input agent
  name, then a live phase1/phase2 spawns marker in the `RSI_RUN_ID` run); a return it cannot
  attribute to a council participant is allowed untouched (fail-open, T-0899). For a participant
  it extracts the final text, validates it as a Position, and emits a `{"decision": "block",
  "reason": ...}` JSON on stdout (Stop-family hook shape, matching `sdlc`'s own
  `close_out_gate.py` convention) so the agent resubmits, per design section 12. Every decision is
  additionally logged to the resolved run's own `validate.log` (via `run_dir.py`) when a run can
  be resolved, so a human or a future conductor can see what happened even when the platform's own
  blocking semantics silently no-op.

  FR-VER-2's own `artifact: str(40) | ref` (corpus section 7.3) is the one capped field typed as
  "prose OR a reference" rather than prose-only: a Verification's `artifact` is capped at 40
  words like any other `str(n)` field UNLESS it parses as a reference, in which case it is exempt
  from the word cap entirely. A reference is a URL (`scheme://...`), a path-like locator
  (`file:`-prefixed, or a relative/absolute path), an id (`run:<id>`, or a `V-`/`C-`/`O-` id per
  the same `^[VCO]-[0-9]+$` grammar `ledger.py`'s own V_ID_RE/C_ID_RE/O_ID_RE use), or a JSON
  object matching the `evidence` $def shape (`{kind, ref, captured_at}`, `schema/position.json`).
  Anything else -- a sentence, a phrase, a citation written out in prose -- is free text and stays
  capped (`_artifact_is_ref`, ticket #400: council-protocol's own SKILL.md already told
  participants overflow is a validation failure before this file enforced it).

  Deliberately pure stdlib: this file implements its own minimal JSON Schema (draft 2020-12)
  SUBSET engine (type, enum, const, required, properties, additionalProperties, patternProperties,
  items, minItems/maxItems, uniqueItems, minLength/maxLength, minimum/maximum, pattern, local
  $ref/$defs, if/then) rather than importing the third-party `jsonschema` package, even where that
  package happens to be installed. A `SubagentStop` hook runs in whatever environment spawned the
  subagent; this repo cannot assume a pip dependency is present there, and a hook whose behavior
  silently differs depending on what happens to be installed is worse than one that is always the
  same, slightly narrower, engine (checks-that-bite: a gate must behave identically wherever it
  runs). The six schema files under `scripts/schema/` are still ordinary, portable draft 2020-12
  documents; a project that DOES have `jsonschema` installed can validate them with it directly,
  this file's own engine is just never the one making that assumption.

  Unverified platform fact (design section 14, named here per that section's own discipline
  rather than assumed away): the exact `SubagentStop` payload shape, and whether hook input
  identifies the calling subagent, are both unverified. `hook`'s extraction tries, in order, a
  handful of plausible direct fields, then falls back to reading the last assistant message out of
  `transcript_path` if present. When NEITHER strategy finds text, `hook` degrades to a LOGGED
  NON-BLOCK (never a false block on a payload shape this file cannot read) rather than assuming
  blocking works; the durable fallback either way is design section 14's own conductor re-spawn
  loop (`council-frame`/`council-solve`, ticket #323), which re-validates the PERSISTED Position
  via this same `<kind> <file>` path independent of whether the hook's own block landed.
owner: rsi
verified: 2026-09-03
decision-refs: ratified-design-rsi C6, C9, C12; spec-rsi REQ-C1-14, REQ-C1-15; corpus section 7
  (data contracts, normative), FR-REL-1, FR-REL-6, FR-DEL-11, FR-FRM-2, FR-VER-2; design section
  12 (hooks), section 14 (platform facts)
invariants: schema files are read fresh per invocation, never cached across a process (each CLI
  call is one validation, no persistent server); a finding always names `path`, `rule`, and
  `message`, never a bare boolean; `hook` NEVER exits nonzero (Stop-family hooks carry their
  decision in stdout JSON at exit 0, an SDLC-repo convention this file follows, see
  `close_out_gate.py`); `hook` NEVER raises on malformed or absent stdin, an empty or wrong-shape
  event degrades to a logged non-block, the same "wrong class -> silent, never a crash" discipline
  `hook_io.py` documents for `sdlc`'s own hooks; `selftest`'s negative controls are asserted by
  RULE, not just by "some finding fired" (a vacuous negative control that merely checks the file
  fails, without checking WHY, is the failure mode `checks-that-bite` names); `hook`'s JSON
  extraction rejects BOTH leading and trailing non-whitespace around the one Position record (a
  bare `raw_decode` silently accepts and discards trailing prose after a complete value, reading
  only the first value and ignoring the rest, see `_parse_strict_json`), so `{...}\nhope that
  helps!` is a parse failure, never a silently-accepted Position with discarded chatter.

Usage:
  validate.py <kind> <file>   kind in {stance, brief, position, field, verdict, run, ledger}
  validate.py hook            reads a SubagentStop hook event JSON on stdin
  validate.py selftest        positive fixture per kind + four Position negative controls

Exit codes:
  0  valid (or `hook`, always)
  1  invalid, findings on stderr, JSON summary on stdout
  2  usage error
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_dir  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hooks"))
import deny_lateral  # noqa: E402  (participant attribution, shared with the PreToolUse hooks)

KINDS = ["stance", "brief", "position", "field", "verdict", "run", "ledger"]
SCHEMA_DIR = Path(__file__).resolve().parent / "schema"
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"


# ---------------------------------------------------------------------------
# Minimal JSON Schema (draft 2020-12) subset engine. See module header for why
# this is hand-rolled rather than a `jsonschema` import.
# ---------------------------------------------------------------------------

def load_schema(kind):
    return json.loads((SCHEMA_DIR / f"{kind}.json").read_text())


def _resolve_ref(ref, root):
    if not ref.startswith("#/"):
        raise ValueError(f"only local refs are supported by this minimal engine: {ref!r}")
    node = root
    for part in ref[2:].split("/"):
        node = node[part]
    return node


def _path_str(path):
    if not path:
        return "$"
    out = ""
    for seg in path:
        if isinstance(seg, int):
            out += f"[{seg}]"
        else:
            out += f".{seg}" if out else str(seg)
    return out


def _finding(path, rule, message, **extra):
    d = {"path": _path_str(path), "rule": rule, "message": message}
    d.update(extra)
    return d


def _matches_type(instance, t):
    if t == "object":
        return isinstance(instance, dict)
    if t == "array":
        return isinstance(instance, list)
    if t == "string":
        return isinstance(instance, str)
    if t == "boolean":
        return isinstance(instance, bool)
    if t == "integer":
        if isinstance(instance, bool):
            return False
        if isinstance(instance, int):
            return True
        return isinstance(instance, float) and instance.is_integer()
    if t == "number":
        return isinstance(instance, (int, float)) and not isinstance(instance, bool)
    if t == "null":
        return instance is None
    return False


def _validate_object(instance, schema, root, path, findings):
    props = schema.get("properties", {})
    pattern_props = schema.get("patternProperties", {})
    additional = schema.get("additionalProperties", True)
    required = schema.get("required", [])
    for name in required:
        if name not in instance:
            findings.append(_finding(path + [name], "required", f"missing required field {name!r}"))
    for key, value in instance.items():
        matched_schema = None
        if key in props:
            matched_schema = props[key]
        else:
            for pat, subschema in pattern_props.items():
                if re.search(pat, key):
                    matched_schema = subschema
                    break
        if matched_schema is not None:
            _validate_instance(value, matched_schema, root, path + [key], findings)
        elif additional is False:
            findings.append(_finding(path + [key], "additionalProperties", f"unexpected field {key!r}"))
        elif isinstance(additional, dict):
            _validate_instance(value, additional, root, path + [key], findings)


def _validate_instance(instance, schema, root, path, findings):
    if "$ref" in schema:
        schema = _resolve_ref(schema["$ref"], root)

    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_matches_type(instance, t) for t in types):
            findings.append(_finding(path, "type", f"expected type {schema['type']!r}, got {type(instance).__name__}"))
            return

    if "enum" in schema and instance not in schema["enum"]:
        findings.append(_finding(path, "enum", f"{instance!r} not in {schema['enum']!r}"))

    if "const" in schema and instance != schema["const"]:
        findings.append(_finding(path, "const", f"expected {schema['const']!r}, got {instance!r}"))

    if isinstance(instance, str):
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            findings.append(_finding(path, "pattern", f"{instance!r} does not match {schema['pattern']!r}"))
        if "minLength" in schema and len(instance) < schema["minLength"]:
            findings.append(_finding(path, "minLength", f"length {len(instance)} < minLength {schema['minLength']}"))
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            findings.append(_finding(path, "maxLength", f"length {len(instance)} > maxLength {schema['maxLength']}"))

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            findings.append(_finding(path, "minimum", f"{instance} < minimum {schema['minimum']}"))
        if "maximum" in schema and instance > schema["maximum"]:
            findings.append(_finding(path, "maximum", f"{instance} > maximum {schema['maximum']}"))

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            findings.append(_finding(path, "minItems", f"{len(instance)} items < minItems {schema['minItems']}"))
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            findings.append(_finding(path, "maxItems", f"{len(instance)} items > maxItems {schema['maxItems']}"))
        if schema.get("uniqueItems"):
            seen = []
            for item in instance:
                if item in seen:
                    findings.append(_finding(path, "uniqueItems", f"duplicate item {item!r}"))
                    break
                seen.append(item)
        if "items" in schema:
            for i, item in enumerate(instance):
                _validate_instance(item, schema["items"], root, path + [i], findings)

    if isinstance(instance, dict):
        _validate_object(instance, schema, root, path, findings)

    if "if" in schema:
        trial = []
        _validate_instance(instance, schema["if"], root, path, trial)
        if not trial and "then" in schema:
            _validate_instance(instance, schema["then"], root, path, findings)
        elif trial and "else" in schema:
            _validate_instance(instance, schema["else"], root, path, findings)


# ---------------------------------------------------------------------------
# Free-text caps (str(n) words, sent(n) sentences). JSON Schema cannot express
# these; each kind that carries capped fields gets its own explicit walker
# rather than a generic path-glob engine, since the six shapes are fixed and
# known (simpler and harder to get subtly wrong than a generic matcher).
# ---------------------------------------------------------------------------

_SENT_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


def _word_count(text):
    return len(text.split())


def _sentence_count(text):
    text = text.strip()
    if not text:
        return 0
    return len([p for p in _SENT_SPLIT_RE.split(text) if p.strip()])


def _cap_words(text, limit, path, findings):
    if not isinstance(text, str):
        return
    n = _word_count(text)
    if n > limit:
        findings.append(_finding(path, "word_cap", f"{n} words > limit {limit}", limit=limit, actual=n))


def _cap_sentences(text, limit, path, findings):
    if not isinstance(text, str):
        return
    n = _sentence_count(text)
    if n > limit:
        findings.append(_finding(path, "sentence_cap", f"{n} sentences > limit {limit}", limit=limit, actual=n))


_ARTIFACT_URL_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.\-]*://\S+$")
_ARTIFACT_ID_RE = re.compile(r"^(run:\S+|[VCO]-[0-9]+)$")
_ARTIFACT_PATH_RE = re.compile(r"^(file:\S+|\.{1,2}/\S+|/\S+|[\w.\-]+(?:/[\w.\-]+)+(?::[0-9]+)?)$")
_ARTIFACT_EVIDENCE_KINDS = {"url", "file", "run", "derivation", "observation"}


def _artifact_is_ref(text):
    """True when a Verification's `artifact` (corpus section 7.3: `str(40) | ref`, FR-VER-2)
    parses as a REFERENCE rather than free prose, exempting it from the 40-word cap `_caps_position`
    applies below. A ref is: a URL (`scheme://...`), a path-like locator (`file:`-prefixed, or a
    relative/absolute path, optionally with a trailing `:<line>`), an id (`run:<id>`, or a
    `V-`/`C-`/`O-` id per the same `^[VCO]-[0-9]+$` grammar `ledger.py`'s own
    V_ID_RE/C_ID_RE/O_ID_RE use), or a JSON object matching the `evidence` $def shape
    (`{kind, ref, captured_at}`, `schema/position.json`). Anything else -- a sentence, a phrase, a
    citation written out in prose -- is free text and stays capped."""
    if not isinstance(text, str):
        return False
    stripped = text.strip()
    if not stripped:
        return False
    if stripped.startswith("{"):
        try:
            obj = json.loads(stripped)
        except Exception:
            obj = None
        if (
            isinstance(obj, dict)
            and obj.get("kind") in _ARTIFACT_EVIDENCE_KINDS
            and isinstance(obj.get("ref"), str)
            and isinstance(obj.get("captured_at"), str)
        ):
            return True
    if _ARTIFACT_URL_RE.match(stripped):
        return True
    if _ARTIFACT_ID_RE.match(stripped):
        return True
    if _ARTIFACT_PATH_RE.match(stripped):
        return True
    return False


def _caps_stance(data, findings):
    _cap_sentences(data.get("evidence_standard"), 2, ["evidence_standard"], findings)
    _cap_sentences(data.get("default_move"), 1, ["default_move"], findings)
    _cap_sentences(data.get("declared_blind_spot"), 1, ["declared_blind_spot"], findings)


def _caps_brief(data, findings):
    _cap_sentences(data.get("problem_statement"), 5, ["problem_statement"], findings)
    for i, g in enumerate(data.get("goals") or []):
        _cap_words(g, 30, ["goals", i], findings)
    for i, g in enumerate(data.get("non_goals") or []):
        _cap_words(g, 30, ["non_goals", i], findings)
    for i, c in enumerate(data.get("constraints") or []):
        _cap_words(c.get("statement"), 30, ["constraints", i, "statement"], findings)
    for i, sc in enumerate(data.get("success_criteria") or []):
        _cap_words(sc.get("statement"), 30, ["success_criteria", i, "statement"], findings)
        check = sc.get("check") or {}
        _cap_words(check.get("observable"), 20, ["success_criteria", i, "check", "observable"], findings)
        _cap_words(check.get("procedure"), 30, ["success_criteria", i, "check", "procedure"], findings)
    for i, a in enumerate(data.get("assumptions") or []):
        _cap_words(a.get("statement"), 30, ["assumptions", i, "statement"], findings)
    for i, u in enumerate(data.get("unknowns") or []):
        _cap_words(u, 30, ["unknowns", i], findings)
    for i, s in enumerate(data.get("stakeholders") or []):
        _cap_words(s, 15, ["stakeholders", i], findings)
    for i, q in enumerate(data.get("questions_for_user") or []):
        _cap_words(q.get("question"), 40, ["questions_for_user", i, "question"], findings)
        for j, o in enumerate(q.get("options") or []):
            _cap_words(o, 30, ["questions_for_user", i, "options", j], findings)
        for j, p in enumerate(q.get("positions") or []):
            _cap_words(p, 40, ["questions_for_user", i, "positions", j], findings)


def _caps_position(data, findings):
    _cap_sentences(data.get("thesis"), 3, ["thesis"], findings)
    for i, c in enumerate(data.get("claims") or []):
        _cap_words(c.get("statement"), 40, ["claims", i, "statement"], findings)
        _cap_words(c.get("falsifier"), 40, ["claims", i, "falsifier"], findings)
    for i, o in enumerate(data.get("objections") or []):
        _cap_words(o.get("statement"), 40, ["objections", i, "statement"], findings)
    for i, v in enumerate(data.get("verifications") or []):
        artifact = v.get("artifact")
        if isinstance(artifact, str) and not _artifact_is_ref(artifact):
            _cap_words(artifact, 40, ["verifications", i, "artifact"], findings)
        _cap_words(v.get("reason"), 30, ["verifications", i, "reason"], findings)
        _cap_words(v.get("needed"), 30, ["verifications", i, "needed"], findings)
    for i, c in enumerate(data.get("concessions") or []):
        _cap_words(c.get("because"), 40, ["concessions", i, "because"], findings)
    for i, w in enumerate(data.get("what_would_change_my_mind") or []):
        _cap_words(w, 30, ["what_would_change_my_mind", i], findings)
    for i, q in enumerate(data.get("open_questions") or []):
        _cap_words(q, 30, ["open_questions", i], findings)
    r0 = data.get("round0_contract") or {}
    for i, t in enumerate(r0.get("tradeoffs") or []):
        _cap_words(t, 30, ["round0_contract", "tradeoffs", i], findings)
    for i, r in enumerate(r0.get("risks") or []):
        _cap_words(r, 30, ["round0_contract", "risks", i], findings)

    # FR-DEL-2 in substance: an "abstain" agreement_vector entry requires a reason.
    agreement_vector = data.get("agreement_vector") or {}
    abstain_reasons = data.get("abstain_reasons") or {}
    for cid, vote in agreement_vector.items():
        if vote == "abstain" and cid not in abstain_reasons:
            findings.append(_finding(["abstain_reasons", cid], "abstain_requires_reason", f"{cid} is abstain but has no abstain_reasons entry"))
    for cid, reason in abstain_reasons.items():
        _cap_words(reason, 20, ["abstain_reasons", cid], findings)


def _caps_ledger(data, findings):
    _cap_sentences(data.get("initial_thesis"), 3, ["initial_thesis"], findings)
    _cap_sentences(data.get("final_thesis"), 3, ["final_thesis"], findings)
    for i, c in enumerate(data.get("concessions") or []):
        _cap_words(c.get("because"), 40, ["concessions", i, "because"], findings)
    for i, s in enumerate(data.get("survivals") or []):
        _cap_words(s.get("why_it_held"), 40, ["survivals", i, "why_it_held"], findings)
    _cap_sentences(data.get("why_final_superior"), 4, ["why_final_superior"], findings)
    for i, r in enumerate(data.get("residual_risks_accepted") or []):
        _cap_words(r, 30, ["residual_risks_accepted", i], findings)


CAPS_BY_KIND = {
    "stance": _caps_stance,
    "brief": _caps_brief,
    "position": _caps_position,
    "ledger": _caps_ledger,
}


def validate_kind(kind, data):
    """Returns a list of findings (empty means valid) for `data` against `kind`'s schema plus
    its free-text caps, if any."""
    schema = load_schema(kind)
    findings = []
    _validate_instance(data, schema, schema, [], findings)
    cap_fn = CAPS_BY_KIND.get(kind)
    if cap_fn and isinstance(data, dict):
        cap_fn(data, findings)
    return findings


# ---------------------------------------------------------------------------
# CLI: <kind> <file>
# ---------------------------------------------------------------------------

def cmd_validate(kind, file_path):
    if kind not in KINDS:
        print(f"validate.py: unknown kind {kind!r}, expected one of {KINDS}", file=sys.stderr)
        return 2
    try:
        data = json.loads(Path(file_path).read_text())
    except Exception as exc:
        print(f"validate.py: could not read/parse {file_path}: {exc}", file=sys.stderr)
        return 2
    findings = validate_kind(kind, data)
    summary = {"kind": kind, "file": str(file_path), "valid": not findings, "findings": findings}
    print(json.dumps(summary, indent=2))
    if findings:
        for f in findings:
            print(f"validate.py: FAIL {f['path']} [{f['rule']}] {f['message']}", file=sys.stderr)
        return 1
    return 0


# ---------------------------------------------------------------------------
# CLI: hook (SubagentStop)
# ---------------------------------------------------------------------------

def _read_stdin_event():
    """Never raises; malformed or absent stdin returns {}. Mirrors sdlc's own hook_io.read_event
    discipline (a flaky hook is worse than none)."""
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


def _entry_text(entry):
    """Best-effort text extraction from one transcript JSONL line shaped like a Claude Code
    assistant turn. Returns None on any shape this does not recognize."""
    if not isinstance(entry, dict):
        return None
    entry_type = entry.get("type")
    entry_role = entry.get("role")
    if entry_type not in (None, "assistant") and entry_role not in (None, "assistant"):
        return None
    message = entry.get("message", entry)
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, str) and content.strip():
        return content
    if isinstance(content, list):
        parts = [
            c.get("text")
            for c in content
            if isinstance(c, dict) and c.get("type") == "text" and isinstance(c.get("text"), str)
        ]
        parts = [p for p in parts if p.strip()]
        if parts:
            return "\n".join(parts)
    return None


def _extract_return_text(event):
    """Best-effort extraction of a subagent's final returned text from a SubagentStop hook event.
    See module header: the exact payload shape is an unverified platform fact (design section 14).
    Tries a handful of plausible direct field names first, then falls back to the last assistant
    message in `transcript_path`. Returns None if neither strategy finds text."""
    for key in ("last_message", "response", "result", "output", "final_response"):
        val = event.get(key)
        if isinstance(val, str) and val.strip():
            return val
    transcript_path = event.get("transcript_path")
    if transcript_path:
        try:
            lines = Path(transcript_path).read_text().splitlines()
        except Exception:
            return None
        for line in reversed(lines):
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except Exception:
                continue
            text = _entry_text(entry)
            if text:
                return text
    return None


def _parse_strict_json(text):
    """Parses `text` as exactly one JSON value with nothing but whitespace before or after it.
    Returns (value, None) on success, (None, error_message) on failure. A bare
    `json.JSONDecoder().raw_decode` only rejects LEADING prose (it cannot start parsing there at
    all); it silently accepts and ignores TRAILING prose after a complete value, reading only the
    first value and returning the index it stopped at. This wrapper additionally rejects any
    non-whitespace left over after that index, so a subagent return shaped like
    `{...valid Position...}\\nhope that helps!` is a parse failure, not a silently-accepted
    Position with discarded trailing chatter."""
    stripped = text.strip()
    try:
        data, end = json.JSONDecoder().raw_decode(stripped)
    except Exception as exc:
        return None, f"does not parse as JSON: {exc}"
    remainder = stripped[end:].strip()
    if remainder:
        return None, f"trailing content after the JSON value: {remainder[:80]!r}"
    return data, None


def _log_decision(run_directory, record):
    """Best-effort append to <run_dir>/validate.log; a no-op (never raises) when run_directory is
    None or unwritable, since this is defense-in-depth logging, not the gate itself."""
    if run_directory is None:
        return
    try:
        run_directory.mkdir(parents=True, exist_ok=True)
        record = dict(record)
        record["ts"] = datetime.now(timezone.utc).isoformat()
        with (run_directory / "validate.log").open("a") as fh:
            fh.write(json.dumps(record) + "\n")
    except Exception:
        pass


def cmd_hook():
    event = _read_stdin_event()
    # Participant scoping (T-0899, the SubagentStop sibling of source #529): only a returning
    # council participant is validated as a Position. Attribution reuses deny_lateral's own
    # signals (hook-input agent name, then a live phase1/phase2 spawns marker in the run that
    # RSI_RUN_ID names) and fails open: a return this hook cannot attribute is allowed, so plain
    # sub-agents and other plugins' roles stop normally.
    kind, how = deny_lateral.determine_caller_kind(event, run_dir.resolve_run_dir_strict())
    if kind == "unknown":
        return 0

    text = _extract_return_text(event)
    rd = run_dir.resolve_run_dir()

    if text is None:
        _log_decision(rd, {
            "decision": "non_block",
            "reason": "could not extract subagent return text; SubagentStop payload shape is "
                       "unverified (design section 14), falling back to the conductor re-spawn path",
        })
        return 0

    data, parse_err = _parse_strict_json(text)
    if parse_err is not None:
        reason = f"validate.py: subagent return does not parse as a single JSON record: {parse_err}"
        _log_decision(rd, {"decision": "block", "reason": reason})
        print(json.dumps({"decision": "block", "reason": reason}))
        return 0

    if isinstance(data, dict):
        findings = validate_kind("position", data)
    else:
        findings = [_finding([], "type", "top-level return is not a JSON object")]

    if findings:
        lines = ["validate.py: Position schema/cap violation(s), resubmit a corrected Position."]
        lines += [f"- {f['path']} [{f['rule']}] {f['message']}" for f in findings]
        reason = "\n".join(lines)
        _log_decision(rd, {"decision": "block", "reason": reason, "findings": findings})
        print(json.dumps({"decision": "block", "reason": reason}))
        return 0

    _log_decision(rd, {"decision": "allow"})
    return 0


# ---------------------------------------------------------------------------
# CLI: selftest
# ---------------------------------------------------------------------------

def selftest():
    failures = []

    positive = [
        ("stance", "stance_valid.json"),
        ("brief", "brief_valid.json"),
        ("position", "position_valid.json"),
        ("field", "field_valid.json"),
        ("verdict", "verdict_valid.json"),
        ("run", "run_valid.json"),
        ("ledger", "ledger_valid.json"),
    ]
    for kind, fname in positive:
        data = json.loads((FIXTURES_DIR / fname).read_text())
        findings = validate_kind(kind, data)
        if findings:
            failures.append(f"positive control {kind}/{fname} unexpectedly failed: {findings}")

    negative = [
        ("position", "position_missing_field.json", "required"),
        ("position", "position_thesis_too_long.json", "sentence_cap"),
        ("position", "position_claim_too_long.json", "word_cap"),
        ("position", "position_claim_no_falsifier.json", "required"),
    ]
    for kind, fname, expect_rule in negative:
        data = json.loads((FIXTURES_DIR / fname).read_text())
        findings = validate_kind(kind, data)
        if not findings:
            failures.append(f"negative control {fname} unexpectedly PASSED, expected a {expect_rule!r} finding")
        elif not any(f["rule"] == expect_rule for f in findings):
            failures.append(f"negative control {fname} failed but not via expected rule {expect_rule!r}: {findings}")

    # Engine self-check: if/then (FR-VER-2, inconclusive requires reason + needed).
    base_position = json.loads((FIXTURES_DIR / "position_valid.json").read_text())
    inconclusive_ok = dict(base_position)
    inconclusive_ok["verifications"] = [{
        "target": "C-1", "method": "reasoning", "result": "inconclusive",
        "artifact": "n/a", "reason": "no repro available", "needed": "a reproduction script",
    }]
    if validate_kind("position", inconclusive_ok):
        failures.append("if/then positive control: inconclusive with reason+needed unexpectedly failed")

    inconclusive_missing = dict(base_position)
    inconclusive_missing["verifications"] = [{
        "target": "C-1", "method": "reasoning", "result": "inconclusive", "artifact": "n/a",
    }]
    findings = validate_kind("position", inconclusive_missing)
    if not any(f["rule"] == "required" and "reason" in f["path"] for f in findings):
        failures.append(f"if/then negative control: inconclusive without reason did not fail as expected: {findings}")

    # Engine self-check: FR-VER-2's own `artifact: str(40) | ref` (ticket #400). A 60-word prose
    # artifact fails via word_cap named on verifications[0].artifact (this negative control was
    # proven red against the pre-#400 code: with no artifact entry in _caps_position's
    # verifications loop, validate_kind returned zero findings for this same fixture); a 60-char
    # URL artifact is ref-exempt and passes; a 30-word prose artifact is under the cap and passes.
    artifact_prose_too_long = dict(base_position)
    artifact_prose_too_long["verifications"] = [{
        "target": "C-1", "method": "reasoning", "result": "confirmed",
        "artifact": " ".join(["word"] * 60),
    }]
    findings = validate_kind("position", artifact_prose_too_long)
    if not any(f["rule"] == "word_cap" and f["path"] == "verifications[0].artifact" for f in findings):
        failures.append(
            f"artifact-cap negative control: 60-word prose artifact did not fail via word_cap "
            f"on verifications[0].artifact: {findings}"
        )

    long_url = "https://example.com/evidence/" + ("x" * 30)
    if len(long_url) < 60:
        long_url += "y" * (60 - len(long_url))
    artifact_ref_url = dict(base_position)
    artifact_ref_url["verifications"] = [{
        "target": "C-1", "method": "primary_source", "result": "confirmed", "artifact": long_url,
    }]
    findings = validate_kind("position", artifact_ref_url)
    if findings:
        failures.append(f"artifact-cap positive control: a {len(long_url)}-char URL artifact (ref-exempt) unexpectedly failed: {findings}")

    artifact_prose_ok = dict(base_position)
    artifact_prose_ok["verifications"] = [{
        "target": "C-1", "method": "primary_source", "result": "confirmed",
        "artifact": " ".join(["word"] * 30),
    }]
    findings = validate_kind("position", artifact_prose_ok)
    if findings:
        failures.append(f"artifact-cap positive control: a 30-word prose artifact unexpectedly failed: {findings}")

    # Engine self-check: _parse_strict_json rejects leading/trailing prose around the one
    # JSON record a subagent returns (red-then-green: a bare raw_decode silently accepts and
    # discards trailing prose, this proves the wrapper actually catches what raw_decode misses).
    clean_json = (FIXTURES_DIR / "position_valid.json").read_text()
    data, err = _parse_strict_json(clean_json)
    if err is not None or not isinstance(data, dict):
        failures.append(f"strict-JSON positive control: clean Position JSON unexpectedly failed to parse: {err}")

    leading_prose = "Here is my Position:\n" + clean_json
    _, err = _parse_strict_json(leading_prose)
    if err is None:
        failures.append("strict-JSON negative control: leading prose before the JSON value did not fail to parse")

    trailing_prose = clean_json + "\nhope that helps!"
    _, err = _parse_strict_json(trailing_prose)
    if err is None:
        failures.append("strict-JSON negative control: trailing prose after the JSON value did not fail to parse")
    elif "trailing content" not in err:
        failures.append(f"strict-JSON negative control: trailing prose failed for the wrong reason: {err}")

    failures += _selftest_hook_scoping()

    if failures:
        print("validate.py selftest: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("validate.py selftest: PASS")
    return 0


def _selftest_hook_scoping():
    """cmd_hook end to end (T-0899): a non-participant return is allowed whatever its text; a
    participant's malformed return during a run is still blocked."""
    import contextlib
    import io
    import os
    import tempfile

    failures = []
    old_env = dict(os.environ)
    old_stdin = sys.stdin

    def run(event):
        sys.stdin = io.StringIO(json.dumps(event))
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                code = cmd_hook()
        finally:
            sys.stdin = old_stdin
        return code, buf.getvalue()

    try:
        with tempfile.TemporaryDirectory() as td:
            os.environ["CLAUDE_PLUGIN_DATA"] = td
            os.environ.pop("RSI_RUN_ID", None)

            # (H1) A plain sub-agent, no active run: allowed, not blocked.
            plain = {"hook_event_name": "SubagentStop", "agent_type": "general-purpose", "last_message": "ok"}
            code, out = run(plain)
            if code != 0 or '"decision": "block"' in out:
                failures.append(f"hook-scope (H1): non-participant with no active run was blocked: {out!r}")

            # (H2) An sdlc role return with a stale unarchived run on disk and RSI_RUN_ID unset:
            # still allowed (strict resolution, never the mtime fallback).
            stale = Path(td) / "runs" / "stale-run" / "phase2" / "spawns"
            stale.mkdir(parents=True)
            (stale / "S1.json").write_text("{}")
            role = {"hook_event_name": "SubagentStop", "agent_type": "sdlc:solo-L2", "last_message": "solo done /tmp/r.md"}
            code, out = run(role)
            if code != 0 or '"decision": "block"' in out:
                failures.append(f"hook-scope (H2): sdlc role with a stale run on disk was blocked: {out!r}")

            # (H3) A participant's malformed return during a live run: still blocked.
            spawns = Path(td) / "runs" / "run-h" / "phase1" / "spawns"
            spawns.mkdir(parents=True)
            (spawns / "S1.json").write_text(json.dumps({"stance_id": "S1", "agent": "framer-deep", "phase": "framing"}))
            os.environ["RSI_RUN_ID"] = "run-h"
            framer = {"hook_event_name": "SubagentStop", "agent_type": "framer-deep", "last_message": "not a Position"}
            code, out = run(framer)
            if code != 0 or '"decision": "block"' not in out:
                failures.append(f"hook-scope (H3): participant malformed return during a run was not blocked: {out!r}")

            # (H4) Same run, no hook-input agent name: the live spawns marker alone attributes it.
            anon = {"hook_event_name": "SubagentStop", "last_message": "not a Position"}
            code, out = run(anon)
            if '"decision": "block"' not in out:
                failures.append(f"hook-scope (H4): live spawns marker alone did not attribute a malformed return: {out!r}")
    finally:
        os.environ.clear()
        os.environ.update(old_env)
        sys.stdin = old_stdin
    return failures


def main(argv):
    if len(argv) >= 2 and argv[1] == "selftest":
        return selftest()
    if len(argv) >= 2 and argv[1] == "hook":
        return cmd_hook()
    if len(argv) == 3:
        return cmd_validate(argv[1], argv[2])
    print("usage: validate.py <kind> <file> | hook | selftest", file=sys.stderr)
    print(f"  kind is one of: {', '.join(KINDS)}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
