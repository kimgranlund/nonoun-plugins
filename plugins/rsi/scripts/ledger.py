#!/usr/bin/env python3
"""ledger.py validate | report | audit | selftest, Council's Ledger Assembler (ARC-10, corpus
S8/LED): the authoritative Closing-time link-check over Position Change Ledgers, and the
committed Report writer (ratified-design-rsi C3, C6, C7, C10, C13; Wave 1 ticket 6, #321).

purpose: `validate` schema+cap validates one Ledger (`validate.py`'s own engine, D2's "one
  script, two callers" extended to "one gate, many kinds") then runs the AUTHORITATIVE link-check
  INV-O-6/FR-LED-2/3 require: a concession's `prior_claim` must have a real, persisted status move
  to `refuted`/`retired` (read from the highest-numbered persisted Verdict in `--verdicts DIR`,
  the cumulative fold of the full Position history, never recomputed a second way) and its
  `changed_by` must resolve to a REAL event in `--positions DIR`; a survival's `tested_by` must
  resolve to a real Verification/Objection and the claim must not be refuted/retired. This is the
  "authoritative, fully historical" check `converge.py`'s own per-round `unsupported_concession`
  flag names as this file's job (its own header, decision 4): that flag is a live heuristic a run
  acts on mid-flight; this file gets to say a concession is fabricated (ACC-6) once the run is
  done. `report` assembles the committed Report (corpus 2.1, FR-LED-4's own section order) from a
  run directory (layout named below): Brief, Solution (consensus/assumption/decided only,
  INV-O-7), verification record, every Ledger, a Minority Report when `budget_exhausted` with an
  open high-severity objection (REQ-C1-05), verdict history, run metadata (C13), metrics
  (REQ-C1-17). The Defense (FR-LED-5) is composed ONLY from Ledgers and Verdicts: every span
  carries a provenance tag checked by a hard runtime guard (`_assert_defense_provenance`) before
  the Report is written, mirroring `converge.py`'s own "the formula is supposed to make this
  unreachable; the guard exists anyway" discipline; a `budget_exhausted` run missing a REQUIRED
  Minority Report, or a claim rendered under any status but its own true one, is refused the same
  way, never silently shipped (NFR-14). `audit` is `council-review`'s own machine half: calls the
  SAME `assemble_report` `report` calls (never a second derivation), diffs it against the
  committed `--report FILE` byte-for-byte (FR-LED-7), and emits a typed JSON findings table.

owner: rsi
verified: 2026-09-04
decision-refs: ratified-design-rsi C3, C6, C7, C10, C13; spec-rsi REQ-C1-01, REQ-C1-05,
  REQ-C1-08, REQ-C1-10, REQ-C1-17; PR #452 review (Round 2): Run metadata renders BOTH
  `run.json.teams.framing` and `.solving`, never the single last-write-wins file this replaces;
  corpus section 2.1 (Report entity), section 2.6 (predicates: defendable
  solution, unsupported concession), section 2.7 INV-O-6, INV-O-7, INV-O-11, INV-O-12, section 3
  ARC-10 (Ledger Assembler), section 4 S8 FR-LED-1..8, section 5.3 (closing protocol), section 5.4
  (phase outputs), section 6 NFR-14, section 7.5 Verdict, section 7.6 Position Change Ledger,
  section 10.1 ACC-5, ACC-6, section 10.2 metrics
invariants: never authors a Report sentence with no traceable source (FR-LED-5, FR-ORC-17): every
  Defense entry carries a `source` resolved against artifacts this run actually loaded, checked by
  `_assert_defense_provenance` as a hard runtime guard independent of the assembly code that is
  SUPPOSED to make an untraced span unreachable; a Solution never contains a claim outside
  `consensus`/`assumption`/`decided` (INV-O-7), checked by construction (each status list is built
  from a disjoint source) AND by `_assert_solution_invariant` as a second, independent check; a
  `budget_exhausted` Verdict with a nonempty `open_high_objections` at the final round REQUIRES a
  Minority Report, checked by `_assert_minority_report_present` before the Report is written,
  never merely attempted; an `assumption`-status claim is never rendered under a "verified" label
  (NFR-14), enforced by each Solution entry carrying its own status string next to its claim,
  never a bare "verified" adjective; `report`'s own output is byte-identical on rerun against the
  same run directory (FR-LED-7, ACC-8's own determinism law extended to the Assembler): every
  collection this file iterates is sorted before rendering, no wall-clock timestamp or random
  value enters the rendered bytes; a committed Report always opens with the docs/ YAML
  frontmatter block root CLAUDE.md's "Document conventions" requires of every file under docs/
  (#475), `date:` reading `run.json`'s own persisted `created_at` rather than `now()` so this
  stays true under FR-LED-7's determinism law, checked by `_assert_report_frontmatter` as a hard
  runtime guard and inspectable directly via `check_report_frontmatter`.

Run directory contract (scope-filling decision 1). Design section 3's own tree names `run.json`,
  `brief/approved.json`, and `phase2/rounds/<r>/{returns,verdict.json}` already; no conductor
  exists yet (ticket #323 is next) to have fixed a Closing-time layout or a Solving-phase relay
  registry path, so this file names both explicitly, the same way `relay.py`/`converge.py` name
  their own OPEN-row substitutions rather than silently assuming one:
    <run>/run.json                        run config, seed, status, cost (schema/run.json)
    <run>/brief/approved.json             frozen Brief (schema/brief.json), or --brief overrides
    <run>/phase2/state/relay_state.json   the Solving-phase relay registry (relay.py's own shape)
    <run>/phase2/rounds/<r>/returns/*.json   raw Positions per round (design section 3, verbatim)
    <run>/phase2/rounds/<r>/verdict.json      persisted Verdict per round (design section 3)
    <run>/phase2/closing/returns/*.json   NEW: each active participant's own Ledger, filename is
                                           its participant id (the only place that id is recorded
                                           on disk outside a Position return, never handed to any
                                           participant, INV-O-11)
    <run>/run.json's own `teams` field    {"framing": {pid: {...}}, "solving": {pid: {...}}}
                                           roster for the Report's own run-metadata section (C13's
                                           attribution reveal), rendered as two labeled teams (PR
                                           #452 review bugfix: originally a SEPARATE, OPTIONAL
                                           `<run>/participants.json` file, but `conductor.py`'s own
                                           `stances` subcommand overwrote it wholesale at Solving
                                           team composition, silently losing Team 1 from every
                                           Report; `run.json` is never touched by `phase1/`'s own
                                           archival rename, so its own `teams` field is the one
                                           place both survive). Either team key absent is rendered
                                           as an explicit "not available", never fabricated
                                           (NFR-14) and never silently omitted.
    <run>/decisions.json                  NEW, OPTIONAL: {claim_id: {"note": str}} principal-
                                           frozen claims (INV-O-7's `decided` status). Absent means
                                           no claim is `decided` this run, the conservative default.
    <run>/known_answer.json               NEW, OPTIONAL: {"expected_claim": "C-id"} for the
                                           `known_answer_accuracy` metric (REQ-C1-17); absent means
                                           the metric reports `null` ("not-applicable" per AC-C1-17
                                           wording), never a fabricated number.

V-id (scope-filling decision 2). Corpus section 7.6's own Ledger schema types `changed_by`/
  `tested_by` as `V-id | C-id` and `V-id | O-id`, but no Verification record in any locked schema
  (position.json, verdict.json, field.json) carries a global id the way a Claim or Objection does,
  and INV-O-12 means a participant's own packet history never reveals WHO verified a claim, only
  that a Field's `verified` status changed. `V-<round>` (pattern `^V-[0-9]+$`) is the coarsest
  structurally-available handle: a participant legitimately knows the round number in which its
  own claim's status moved, never the verifier's identity, so a Ledger can cite exactly that and
  no more. This file's own link-check resolves `V-<r>` against `history.verifications_by_round[r]`
  (already INV-O-8-filtered by `converge.py`'s own `build_history`, reused here, never
  reimplemented a second way per D2's "one registry, two readers" precedent).

Defense scope (decision 3, #400 review). `_build_defense`'s Verdict-sourced half lists only
  verification events whose target claim's status actually moved that round (a before/after
  comparison over `history.verified_status_by_round`), never every verification attempt
  regardless of effect: FR-VER-4 ties "moves" to a Verification result, and an entry proving
  nothing moved carries no defensive weight. See `_build_defense`'s own docstring for the full
  citation and the rejected alternative.

Usage:
  ledger.py validate --ledger FILE --positions DIR --verdicts DIR --state DIR
  ledger.py report --run DIR --out FILE [--brief FILE]
  ledger.py audit --run DIR --report FILE
  ledger.py selftest

Exit codes:
  0  validate: clean / report: written / audit: committed Report matches and no finding fired
  1  validate: a schema or link finding / report: a structural guard refused to write / audit: the
     committed Report is stale relative to the run directory, or a finding fired
  2  usage error
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate as validate_mod  # noqa: E402
import converge as converge_mod  # noqa: E402
import relay as relay_mod  # noqa: E402

V_ID_RE = re.compile(r"^V-([0-9]+)$")
C_ID_RE = re.compile(r"^C-[0-9]+$")
O_ID_RE = re.compile(r"^O-[0-9]+$")


class LedgerAssemblyRefused(Exception):
    """Raised when a structural guard (`_assert_defense_provenance`,
    `_assert_solution_invariant`, `_assert_minority_report_present`, `_assert_report_frontmatter`)
    refuses to let `report` write a Report. These guards exist independent of the assembly code
    that is supposed to make the condition they check unreachable, per the deliverable's own
    "assert the assembler refuses" requirement (mirroring `converge.py`'s own
    `ConvergenceInvariantError`)."""


# ---------------------------------------------------------------------------
# Structural view: same projection converge.py's own `_structural_view` performs, kept as a
# local, intentionally-identical copy rather than importing a private helper across files (the
# same "mirrors relay.py's own _claim_num convention" precedent relay.py/converge.py already
# follow for `_claim_num`/`_obj_num`). Used only for feeding `converge_mod.build_history`, which
# expects exactly this shape; free-text rendering below reads the RAW positions instead.
# ---------------------------------------------------------------------------

def _structural_claim(c):
    return {"id": c.get("id"), "confidence": c.get("confidence"), "load_bearing": bool(c.get("load_bearing"))}


def _structural_objection(o):
    return {"target": o.get("target"), "severity": o.get("severity")}


def _structural_verification(v):
    return {"target": v.get("target"), "method": v.get("method"), "result": v.get("result")}


def _structural_concession(c):
    return {"prior_claim": c.get("prior_claim"), "replaced_by": c.get("replaced_by")}


def _structural_view(raw):
    return {
        "round": raw.get("round"),
        "claims": [_structural_claim(c) for c in raw.get("claims") or []],
        "agreement_vector": dict(raw.get("agreement_vector") or {}),
        "objections": [_structural_objection(o) for o in raw.get("objections") or []],
        "verifications": [_structural_verification(v) for v in raw.get("verifications") or []],
        "concessions": [_structural_concession(c) for c in raw.get("concessions") or []],
    }


def _load_raw_positions_by_round(positions_dir, max_round):
    """Full, un-stripped Positions (round -> {pid: raw dict}); used for text rendering (Report)
    and for locating a claim's own minting evidence. A missing round directory is an empty round,
    matching converge.py's own `_load_positions_by_round` convention."""
    by_round = {}
    root = Path(positions_dir)
    for r in range(max_round + 1):
        round_dir = root / str(r)
        positions = {}
        if round_dir.is_dir():
            for path in sorted(round_dir.glob("*.json")):
                positions[path.stem] = json.loads(path.read_text())
        by_round[r] = positions
    return by_round


def _structural_by_round(raw_by_round):
    return {r: {pid: _structural_view(pos) for pid, pos in positions.items()} for r, positions in raw_by_round.items()}


def _max_round_from_dir(directory, suffix=".json"):
    """The highest integer stem among `<directory>/<n><suffix>` files, or None if none exist."""
    root = Path(directory)
    if not root.is_dir():
        return None
    rounds = []
    for path in root.glob(f"*{suffix}"):
        try:
            rounds.append(int(path.stem))
        except ValueError:
            continue
    return max(rounds) if rounds else None


# ---------------------------------------------------------------------------
# The authoritative link-check (INV-O-6, FR-LED-2, FR-LED-3).
# ---------------------------------------------------------------------------

def check_concession(concession, history, claims_registry, final_verdict):
    """Returns (ok, reason). `ok` is False for exactly the corpus's own ACC-6 shape: a concession
    whose `prior_claim` never actually moved to refuted/retired, OR whose `changed_by` does not
    resolve to a REAL event that moved it."""
    prior = concession["prior_claim"]
    changed_by = concession["changed_by"]

    if prior not in claims_registry:
        return False, f"prior_claim {prior!r} was never minted (no entry in the relay state's claim registry)"

    moved = prior in final_verdict.get("refuted", []) or prior in final_verdict.get("retired", [])
    if not moved:
        return False, f"prior_claim {prior!r} never moved to refuted or retired (INV-O-6): fabricated concession (ACC-6)"

    v_match = V_ID_RE.match(changed_by)
    if v_match:
        round_ = int(v_match.group(1))
        verifications = history.verifications_by_round.get(round_, [])
        found = any(v["target"] == prior and v["result"] == "refuted" for v in verifications)
        if not found:
            return False, f"changed_by {changed_by!r} cites round {round_} but no non-author Verification there refuted {prior!r}"
        return True, "ok"

    if C_ID_RE.match(changed_by):
        for r in range(len(history.concessions_by_round)):
            for c in history.concessions_by_round.get(r, []):
                if c["prior_claim"] == prior and c["replaced_by"] == changed_by:
                    return True, "ok"
        return False, f"changed_by {changed_by!r} names no real Position-level Concession superseding {prior!r}"

    return False, f"changed_by {changed_by!r} matches neither the V-<round> nor the C-id pattern"


def check_survival(survival, history, claims_registry, final_verdict):
    """Returns (ok, reason). `ok` is False when `tested_by` cites nothing real (FR-LED-3's own
    `untested_survival`), or when the named claim is not actually a survivor (it was refuted or
    retired -- a retired/refuted claim did not "hold")."""
    claim = survival["claim"]
    tested_by = survival["tested_by"]

    if claim not in claims_registry:
        return False, f"claim {claim!r} was never minted (no entry in the relay state's claim registry)"

    if claim in final_verdict.get("refuted", []) or claim in final_verdict.get("retired", []):
        return False, f"claim {claim!r} was refuted or retired; it did not survive (untested_survival)"

    v_match = V_ID_RE.match(tested_by)
    if v_match:
        round_ = int(v_match.group(1))
        verifications = history.verifications_by_round.get(round_, [])
        found = any(v["target"] == claim for v in verifications)
        if not found:
            return False, f"tested_by {tested_by!r} cites round {round_} but no Verification there targeted {claim!r} (untested_survival)"
        return True, "ok"

    if O_ID_RE.match(tested_by):
        found = any(o["oid"] == tested_by and o["target"] == claim for o in history.objections_all)
        if not found:
            return False, f"tested_by {tested_by!r} names no real Objection targeting {claim!r} (untested_survival)"
        return True, "ok"

    return False, f"tested_by {tested_by!r} matches neither the V-<round> nor the O-id pattern"


def link_check_ledger(ledger_data, history, claims_registry, final_verdict):
    """Returns {"concessions": [{index, ok, reason}], "survivals": [{index, ok, reason}]}, every
    entry present regardless of outcome (a clean Ledger's own report is not silently empty)."""
    concessions = []
    for i, c in enumerate(ledger_data.get("concessions") or []):
        ok, reason = check_concession(c, history, claims_registry, final_verdict)
        concessions.append({"index": i, "prior_claim": c.get("prior_claim"), "ok": ok, "reason": reason})
    survivals = []
    for i, s in enumerate(ledger_data.get("survivals") or []):
        ok, reason = check_survival(s, history, claims_registry, final_verdict)
        survivals.append({"index": i, "claim": s.get("claim"), "ok": ok, "reason": reason})
    return {"concessions": concessions, "survivals": survivals}


def _link_check_clean(report):
    return all(c["ok"] for c in report["concessions"]) and all(s["ok"] for s in report["survivals"])


# ---------------------------------------------------------------------------
# CLI: validate
# ---------------------------------------------------------------------------

def cmd_validate(args):
    try:
        ledger_data = json.loads(Path(args.ledger).read_text())
    except Exception as exc:
        print(f"ledger.py: could not read/parse {args.ledger}: {exc}", file=sys.stderr)
        return 2

    schema_findings = validate_mod.validate_kind("ledger", ledger_data)

    state = converge_mod.load_relay_state(args.state)
    claims_registry = state.get("claims", {})

    final_round = _max_round_from_dir(args.verdicts)
    if final_round is None:
        print(f"ledger.py: FATAL no Verdict files found under {args.verdicts}", file=sys.stderr)
        return 1
    final_verdict = json.loads((Path(args.verdicts) / f"{final_round}.json").read_text())

    raw_positions = _load_raw_positions_by_round(args.positions, final_round)
    structural_positions = _structural_by_round(raw_positions)
    history = converge_mod.build_history(structural_positions, state, final_round)

    link_report = {} if schema_findings else link_check_ledger(ledger_data, history, claims_registry, final_verdict)
    link_clean = _link_check_clean(link_report) if link_report else True

    valid = not schema_findings and link_clean
    summary = {
        "ledger": str(args.ledger), "valid": valid,
        "schema_findings": schema_findings, "link_check": link_report,
    }
    print(json.dumps(summary, indent=2))
    if schema_findings:
        for f in schema_findings:
            print(f"ledger.py: FAIL schema {f['path']} [{f['rule']}] {f['message']}", file=sys.stderr)
    if link_report:
        for c in link_report["concessions"]:
            if not c["ok"]:
                print(f"ledger.py: FAIL concession[{c['index']}] {c['prior_claim']}: {c['reason']}", file=sys.stderr)
        for s in link_report["survivals"]:
            if not s["ok"]:
                print(f"ledger.py: FAIL survival[{s['index']}] {s['claim']}: {s['reason']}", file=sys.stderr)
    return 0 if valid else 1


# ---------------------------------------------------------------------------
# Report assembly (report + audit share this).
# ---------------------------------------------------------------------------

def _read_json(path, default=None):
    p = Path(path)
    if not p.exists():
        return default
    return json.loads(p.read_text())


def _claim_num(cid):
    try:
        return int(cid.split("-", 1)[1])
    except (IndexError, ValueError):
        return cid


def _obj_num(oid):
    try:
        return int(oid.split("-", 1)[1])
    except (IndexError, ValueError):
        return oid


def _minting_claim_record(gid, state, raw_positions_by_round):
    """The first (round, pid) that ever minted or matched `gid`, per the persisted alias table,
    used to recover the claim's own evidence[] (never stored on the relay_state registry itself,
    only on the authoring Position). Returns the raw claim dict, or a stand-in with no evidence if
    the minting record can no longer be found (never fatal, this is Report rendering, not a gate)."""
    candidates = []
    for alias_key, mapped_gid in state.get("aliases", {}).items():
        if mapped_gid != gid or alias_key.startswith("obj|"):
            continue
        pid, local_id, round_str = alias_key.split("|", 2)
        candidates.append((int(round_str), pid, local_id))
    for round_, pid, local_id in sorted(candidates):
        raw = raw_positions_by_round.get(round_, {}).get(pid)
        if not raw:
            continue
        for c in raw.get("claims", []):
            if c.get("id") == local_id:
                return c
    return {"statement": state["claims"][gid]["statement"], "evidence": []}


def _provenance_entry(text, source_kind, source_id):
    return {"text": text, "source": {"kind": source_kind, "id": source_id}}


def _assert_defense_provenance(entries, known_ledger_pids, known_rounds):
    """Hard guard (FR-LED-5/FR-ORC-17): every Defense entry's source must resolve to an artifact
    this run actually loaded -- a real Ledger's own pid, or a real persisted round. An entry
    citing anything else is refused, never silently rendered (checked independent of the assembly
    code above that is supposed to make this unreachable, per converge.py's own precedent)."""
    for entry in entries:
        source = entry.get("source") or {}
        kind, sid = source.get("kind"), source.get("id")
        if kind == "ledger" and sid in known_ledger_pids:
            continue
        if kind == "verdict" and sid in known_rounds:
            continue
        if kind == "template":
            continue
        raise LedgerAssemblyRefused(f"Defense entry has no traceable source: {entry!r}")


_VERIFIED_LABEL_RE = re.compile(r"(?<!un)\bverified\b", re.IGNORECASE)


def _assert_solution_invariant(solution_claims):
    for entry in solution_claims:
        if entry["status"] not in ("consensus", "assumption", "decided"):
            raise LedgerAssemblyRefused(f"Solution contains claim {entry['id']!r} with illegal status {entry['status']!r} (INV-O-7)")
        if entry["status"] == "assumption" and _VERIFIED_LABEL_RE.search(entry.get("label", "")):
            raise LedgerAssemblyRefused(f"assumption-status claim {entry['id']!r} rendered with a 'verified' label (NFR-14)")


REPORT_FRONTMATTER_KEYS = ("doc-type", "id", "status", "date", "owner", "scope", "audience")
_FRONTMATTER_LINE_RE = re.compile(r"^([a-zA-Z0-9_-]+):\s*(.*)$")


def check_report_frontmatter(markdown_text):
    """Returns `(ok, missing_keys)`: does `markdown_text` open with a `---`-delimited YAML
    frontmatter block carrying every key this repo's own docs/ convention requires (root
    CLAUDE.md "Document conventions": `doc-type`, `id`, `status`, `date`, `owner`, `scope`,
    `audience`)? No frontmatter block at all (the pre-#475 shape) is reported as every key
    missing; a block present but missing (or blank) individual keys names only those."""
    if not markdown_text.startswith("---\n"):
        return False, list(REPORT_FRONTMATTER_KEYS)
    end = markdown_text.find("\n---\n", 4)
    if end == -1:
        return False, list(REPORT_FRONTMATTER_KEYS)
    fields = {}
    for line in markdown_text[4:end].splitlines():
        m = _FRONTMATTER_LINE_RE.match(line)
        if m:
            fields[m.group(1)] = m.group(2).strip()
    missing = [k for k in REPORT_FRONTMATTER_KEYS if not fields.get(k)]
    return not missing, missing


def _assert_report_frontmatter(markdown_text):
    """Hard guard (#475): a committed Report always opens with the docs/ frontmatter block,
    checked independent of the assembly code above that is supposed to make its absence
    unreachable (mirroring this file's own `_assert_defense_provenance` precedent)."""
    ok, missing = check_report_frontmatter(markdown_text)
    if not ok:
        raise LedgerAssemblyRefused(f"Report is missing required docs/ frontmatter keys: {missing}")


def _assert_minority_report_present(final_status, open_high_objections, minority_report):
    required = final_status == "budget_exhausted" and bool(open_high_objections)
    if required and minority_report is None:
        raise LedgerAssemblyRefused(
            "final Verdict is budget_exhausted with an open high-severity objection but no "
            "Minority Report was assembled (REQ-C1-05, NFR-14)"
        )
    if not required and minority_report is not None:
        raise LedgerAssemblyRefused(
            "a Minority Report was assembled for a run that neither ended budget_exhausted nor "
            "carries an open high-severity objection at the final round"
        )


def _build_solution(final_verdict, claims_registry, raw_positions_by_round, state, decisions):
    load_bearing_ids = {gid for gid, e in claims_registry.items() if e.get("load_bearing")}
    entries = []
    for gid in sorted(claims_registry, key=_claim_num):
        claim = _minting_claim_record(gid, state, raw_positions_by_round)
        if gid in final_verdict.get("consensus", []):
            status = "consensus"
        elif gid in decisions:
            status = "decided"
        elif gid in load_bearing_ids and gid in final_verdict.get("assumption_candidates", []):
            status = "assumption"
        else:
            continue  # INV-O-7: excluded from the Solution, still visible in the verification record
        entries.append({
            "id": gid, "status": status, "statement": claim.get("statement", ""),
            "evidence": claim.get("evidence", []),
            "label": "assumption, unverified at Closing" if status == "assumption" else status,
        })
    _assert_solution_invariant(entries)
    return entries


def _build_verification_record(claims_registry, history, final_round):
    record = []
    for gid in sorted(claims_registry, key=_claim_num):
        events = []
        for r in range(final_round + 1):
            for v in history.verifications_by_round.get(r, []):
                if v["target"] == gid:
                    events.append({"round": r, "method": v["method"], "result": v["result"]})
        record.append({"id": gid, "events": events})
    return record


def _faction_pids(history, open_high_objections):
    return sorted({o["pid"] for o in history.objections_all if o["oid"] in open_high_objections})


def _build_minority_report(final_verdict, history, claims_registry, raw_positions_by_round, state):
    open_high = final_verdict.get("open_high_objections", [])
    faction = _faction_pids(history, open_high)
    objections = []
    for o in history.objections_all:
        if o["oid"] not in open_high:
            continue
        raw = raw_positions_by_round.get(o["round"], {}).get(o["pid"], {})
        statement, evidence = None, []
        for obj in raw.get("objections", []):
            if obj.get("target") == o["target"]:
                statement, evidence = obj.get("statement"), obj.get("evidence", [])
                break
        objections.append({
            "id": o["oid"], "target": o["target"], "statement": statement, "evidence": evidence,
        })
    contested = []
    for gid in final_verdict.get("unverified_load_bearing", []):
        claim = _minting_claim_record(gid, state, raw_positions_by_round)
        needed = [
            v.get("needed") for r in raw_positions_by_round.values() for pos in r.values()
            for v in pos.get("verifications", []) if v.get("target") == gid and v.get("needed")
        ]
        contested.append({
            "claim": gid, "statement": claim.get("statement", ""),
            "would_resolve": needed[0] if needed else "not stated",
        })
    return {
        "faction_size": len(faction),
        "objections": sorted(objections, key=lambda o: _obj_num(o["id"])),
        "contested_claims": sorted(contested, key=lambda c: _claim_num(c["claim"])),
    }


def _build_defense(ledgers, history, final_round):
    """FR-LED-5: composed ONLY from Ledgers and Verdicts. Every entry is a `_provenance_entry`;
    `_assert_defense_provenance` checks every one before `assemble_report` ever serializes them.

    Decision 3 (#400 review). FR-LED-5 requires the Defense's SOURCES be only Ledgers and
    Verdicts; it does not license a Verdict-sourced entry for every verification attempt
    regardless of effect. A Verifier's job is to move a claim's status (FR-VER-4: "a claim's
    verification attribute moves only by a Verification result... never by agreement alone"); an
    entry proving a round's activity left status exactly where it already was carries no
    defensive weight and pads the Defense with noise the corpus does not ask for. This restricts
    the Verdict-sourced half to verification events whose target's `verified_status_by_round`
    snapshot actually differs between the round before and the round it ran in (a `none ->
    inconclusive` move counts: FR-VER-2 makes `inconclusive` a first-class result). A redundant
    reconfirmation, or one `build_history` already folded out via the sticky-refuted/rubber-stamp
    rules, is excluded by this same before/after comparison, deterministically, never by a second
    hand-rolled predicate. (b) -- keeping every verification event regardless of effect -- was
    considered and rejected: nothing in corpus section 4 S8 or section 7.6 reads the Defense as an
    activity log rather than a case for the outcome.
    """
    entries = []
    known_pids = sorted(ledgers.keys())
    for pid in known_pids:
        ledger = ledgers[pid]
        entries.append(_provenance_entry(
            f"Initial thesis: \"{ledger['initial_thesis']}\"", "ledger", pid,
        ))
        entries.append(_provenance_entry(
            f"Final thesis: \"{ledger['final_thesis']}\"", "ledger", pid,
        ))
        for r in ledger.get("residual_risks_accepted") or []:
            entries.append(_provenance_entry(f"Residual risk accepted: {r}", "ledger", pid))
    for r in range(final_round + 1):
        before = history.verified_status_by_round.get(r - 1, {})
        after = history.verified_status_by_round.get(r, {})
        for v in history.verifications_by_round.get(r, []):
            if before.get(v["target"], "none") == after.get(v["target"], "none"):
                continue  # this round's activity did not move the target's status (decision 3)
            entries.append(_provenance_entry(
                f"Round {r}: a {v['method']} verification against {v['target']} returned {v['result']}.",
                "verdict", r,
            ))
    return entries


def _metrics_block(final_verdict, history, final_round, run_config, known_answer, minority_report, link_findings):
    total_assignments = len(final_verdict.get("assignments", {}))
    verified_events = [
        v for r in range(final_round + 1) for v in history.verifications_by_round.get(r, [])
    ]
    confirmed_or_refuted = [v for v in verified_events if v["result"] in ("confirmed", "refuted")]
    verification_rate = (len(confirmed_or_refuted) / total_assignments) if total_assignments else None

    # evidence_linked_movement (PRD success measures, corpus 10.2): linked / all Ledger
    # concessions across every active participant this run, read from the SAME link_check_ledger
    # result the Report's own Ledger section and `unlinked_concessions` finding already use, never
    # recomputed a second way. FR-LED-2 means a clean run reads 1.0 by construction; a fabricated
    # concession (ACC-6) that made it into a committed Ledger anyway is exactly what would pull
    # this below 1.0, which is itself the defect the PRD names, not a metric to merely watch.
    all_ledger_concessions = [c for fr in link_findings.values() for c in fr["concessions"]]
    linked_ledger_concessions = [c for c in all_ledger_concessions if c["ok"]]
    evidence_linked_movement = (
        len(linked_ledger_concessions) / len(all_ledger_concessions) if all_ledger_concessions else 1.0
    )

    known_answer_accuracy = None
    if known_answer and known_answer.get("expected_claim"):
        known_answer_accuracy = 1.0 if known_answer["expected_claim"] in final_verdict.get("consensus", []) else 0.0

    turns_spent = (run_config or {}).get("cost", {}).get("turns_spent")
    converged_claims = len(final_verdict.get("consensus", []))
    cost_per_converged_claim = (turns_spent / converged_claims) if turns_spent and converged_claims else None

    return {
        "verification_rate": round(verification_rate, 6) if verification_rate is not None else None,
        "evidence_linked_movement": evidence_linked_movement,
        "rounds_to_converge": final_round if final_verdict.get("status") == "converged" else None,
        "minority_report": minority_report is not None,
        "known_answer_accuracy": known_answer_accuracy,
        "cost_per_converged_claim_turns": cost_per_converged_claim,
    }


def assemble_report(run_dir, brief_override=None):
    """Returns (markdown_text, findings). `findings` is council-review's own typed audit table:
    unlinked concessions, untested survivals, unverified load-bearing claims present in the
    Solution (always empty by `_assert_solution_invariant`'s own construction, reported anyway so
    a future regression is visible rather than merely refused), premature-consensus rounds,
    role_play flags (union across the verdict history), and the Minority Report warranted/present
    pair."""
    run_dir = Path(run_dir)
    run_config = _read_json(run_dir / "run.json", default={})
    brief = _read_json(brief_override) if brief_override else _read_json(run_dir / "brief" / "approved.json", default={})

    state = converge_mod.load_relay_state(run_dir / "phase2" / "state")
    claims_registry = state.get("claims", {})

    # rounds/<r>/ are directories, not <r>.json files, so `_max_round_from_dir` (built for a flat
    # directory of `<n>.json` files, e.g. --verdicts) does not apply; resolve by directory name.
    round_dirs = [p for p in (run_dir / "phase2" / "rounds").glob("*") if p.is_dir()] if (run_dir / "phase2" / "rounds").is_dir() else []
    round_numbers = sorted(int(p.name) for p in round_dirs if p.name.isdigit())
    final_round = round_numbers[-1] if round_numbers else 0

    raw_positions_by_round = {}
    verdicts_by_round = {}
    for r in range(final_round + 1):
        returns_dir = run_dir / "phase2" / "rounds" / str(r) / "returns"
        raw_positions_by_round[r] = (
            {p.stem: json.loads(p.read_text()) for p in sorted(returns_dir.glob("*.json"))}
            if returns_dir.is_dir() else {}
        )
        verdict_path = run_dir / "phase2" / "rounds" / str(r) / "verdict.json"
        if verdict_path.exists():
            verdicts_by_round[r] = json.loads(verdict_path.read_text())

    structural_positions = _structural_by_round(raw_positions_by_round)
    history = converge_mod.build_history(structural_positions, state, final_round)
    final_verdict = verdicts_by_round.get(final_round) or converge_mod.compute_verdict(
        final_round, structural_positions, state, (run_config or {}).get("config"), "solving",
    )

    ledgers_dir = run_dir / "phase2" / "closing" / "returns"
    ledgers = {
        p.stem: json.loads(p.read_text()) for p in sorted(ledgers_dir.glob("*.json"))
    } if ledgers_dir.is_dir() else {}

    link_findings = {}
    for pid, ledger in ledgers.items():
        link_findings[pid] = link_check_ledger(ledger, history, claims_registry, final_verdict)

    decisions = _read_json(run_dir / "decisions.json", default={}) or {}
    # PR #452 review bugfix: both phases' rosters, not a single last-write-wins file (the old
    # `<run>/participants.json` this replaces was overwritten by the Solving team's own roster
    # at team composition, silently losing Team 1's stance/model from every Report ever
    # rendered). `run.json` is never touched by `phase1/`'s own archival rename, so `teams` is
    # the one place both survive to Report time.
    teams = (run_config or {}).get("teams") or {}
    known_answer = _read_json(run_dir / "known_answer.json", default=None)

    solution = _build_solution(final_verdict, claims_registry, raw_positions_by_round, state, decisions)
    verification_record = _build_verification_record(claims_registry, history, final_round)

    open_high = final_verdict.get("open_high_objections", [])
    minority_required = final_verdict.get("status") == "budget_exhausted" and bool(open_high)
    minority_report = (
        _build_minority_report(final_verdict, history, claims_registry, raw_positions_by_round, state)
        if minority_required else None
    )
    _assert_minority_report_present(final_verdict.get("status"), open_high, minority_report)

    defense_entries = _build_defense(ledgers, history, final_round)
    _assert_defense_provenance(defense_entries, set(ledgers.keys()), set(range(final_round + 1)))

    metrics = _metrics_block(final_verdict, history, final_round, run_config, known_answer, minority_report, link_findings)

    run_id = (run_config or {}).get("run_id", run_dir.name)
    # #475: every doc under docs/ carries YAML frontmatter (root CLAUDE.md "Document
    # conventions"); a committed Report never goes through `make-record` (it is machine-
    # assembled and born complete, never drafted/approved), so `status: final` is minted here
    # rather than borrowed from that engine's draft/locked-or-accepted vocabulary. `date` reads
    # `run.json`'s own persisted `created_at` (schema-required, never wall-clock `now()`) so a
    # rerun against the same run directory stays byte-identical (FR-LED-7).
    report_created_at = (run_config or {}).get("created_at", "")
    lines = []
    lines.append("---")
    lines.append("doc-type: council-report")
    lines.append(f"id: {run_id}")
    lines.append("status: final")
    lines.append(f"date: {report_created_at[:10]}")
    lines.append("owner: rsi")
    lines.append("scope: council-run")
    lines.append("audience: human, reviewer")
    lines.append("---")
    lines.append(f"# Council Report: {run_id}")
    lines.append("")
    lines.append("## Brief")
    lines.append("")
    lines.append("```json")
    lines.append(json.dumps(brief, indent=2, sort_keys=True))
    lines.append("```")
    lines.append("")
    lines.append("## Solution")
    lines.append("")
    if not solution:
        lines.append("No claim reached consensus, assumption, or decided status.")
    for entry in solution:
        lines.append(f"- `{entry['id']}` ({entry['status']}): {entry['statement']}")
    lines.append("")
    lines.append("## Verification record")
    lines.append("")
    for entry in verification_record:
        if not entry["events"]:
            lines.append(f"- `{entry['id']}`: no verification attempted.")
            continue
        events_str = "; ".join(f"round {e['round']} {e['method']}={e['result']}" for e in entry["events"])
        lines.append(f"- `{entry['id']}`: {events_str}")
    lines.append("")
    lines.append("## Position Change Ledgers")
    lines.append("")
    for pid in sorted(ledgers.keys()):
        ledger = ledgers[pid]
        findings = link_findings[pid]
        flags = [c for c in findings["concessions"] if not c["ok"]] + [s for s in findings["survivals"] if not s["ok"]]
        lines.append(f"### {pid}")
        lines.append(f"- initial thesis: {ledger['initial_thesis']}")
        lines.append(f"- final thesis: {ledger['final_thesis']}")
        lines.append(f"- why final superior: {ledger['why_final_superior']}")
        if flags:
            lines.append("- **flagged `unsupported_concession`/`untested_survival` entries:**")
            for f in flags:
                lines.append(f"  - {f}")
        lines.append("")
    lines.append("## Defense")
    lines.append("")
    for entry in defense_entries:
        lines.append(f"- {entry['text']}")
    lines.append("")
    if minority_report is not None:
        lines.append("## Minority Report")
        lines.append("")
        lines.append(f"- faction size: {minority_report['faction_size']}")
        lines.append("- unresolved high-severity objections:")
        for o in minority_report["objections"]:
            lines.append(f"  - `{o['id']}` on `{o['target']}`: {o['statement']}")
        lines.append("- contested claims and what would resolve each:")
        for c in minority_report["contested_claims"]:
            lines.append(f"  - `{c['claim']}` ({c['statement']}): would be resolved by {c['would_resolve']}")
        lines.append("")
    lines.append("## Verdict history")
    lines.append("")
    for r in sorted(verdicts_by_round):
        v = verdicts_by_round[r]
        lines.append(f"- round {r}: status={v['status']}, agreement_rate={v['agreement_rate']}, stable_rounds={v['stable_rounds']}")
    lines.append("")
    lines.append("## Run metadata")
    lines.append("")
    lines.append(f"- run id: {run_id}")
    lines.append(f"- seed: {(run_config or {}).get('seed')}")

    def _pid_num(pid):
        try:
            return int(pid[1:])
        except ValueError:
            return pid

    for team_label, phase_key in (("Team 1 (Framing)", "framing"), ("Team 2 (Solving)", "solving")):
        roster = teams.get(phase_key)
        lines.append(f"- {team_label}:")
        if not roster:
            lines.append(f"  - not available (no `run.json.teams.{phase_key}` persisted for this run)")
            continue
        for pid in sorted(roster, key=_pid_num):
            info = roster[pid]
            lines.append(f"  - `{pid}`: stance `{info.get('stance_id', 'unknown')}`, model `{info.get('model', 'unknown')}`")
    lines.append("")
    lines.append("## Metrics")
    lines.append("")
    for key in sorted(metrics):
        lines.append(f"- {key}: {metrics[key]}")
    lines.append("")

    markdown = "\n".join(lines) + "\n"
    _assert_report_frontmatter(markdown)

    findings = {
        "unlinked_concessions": [
            {"pid": pid, **c} for pid, fr in link_findings.items() for c in fr["concessions"] if not c["ok"]
        ],
        "untested_survivals": [
            {"pid": pid, **s} for pid, fr in link_findings.items() for s in fr["survivals"] if not s["ok"]
        ],
        "unverified_load_bearing_in_solution": [
            e["id"] for e in solution if e["status"] == "consensus"
            and e["id"] in final_verdict.get("unverified_load_bearing", [])
        ],
        "premature_consensus_rounds": sorted(r for r, v in verdicts_by_round.items() if v.get("status") == "premature"),
        "role_play_flags": sorted({pid for v in verdicts_by_round.values() for pid in v.get("flags", {}).get("role_play", [])}),
        "minority_report_warranted": minority_required,
        "minority_report_present": minority_report is not None,
    }
    return markdown, findings


def cmd_report(args):
    try:
        markdown, _findings = assemble_report(args.run, brief_override=args.brief)
    except LedgerAssemblyRefused as exc:
        print(f"ledger.py: REFUSED {exc}", file=sys.stderr)
        return 1
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(markdown)
    print(json.dumps({"run": str(args.run), "out": str(out_path)}, indent=2))
    return 0


def cmd_audit(args):
    try:
        markdown, findings = assemble_report(args.run)
    except LedgerAssemblyRefused as exc:
        print(f"ledger.py: REFUSED {exc}", file=sys.stderr)
        return 1
    committed = Path(args.report).read_text() if Path(args.report).exists() else None
    findings["report_matches_run_directory"] = committed == markdown
    print(json.dumps(findings, indent=2, sort_keys=True))
    any_finding = (
        findings["unlinked_concessions"] or findings["untested_survivals"]
        or findings["unverified_load_bearing_in_solution"] or findings["premature_consensus_rounds"]
        or findings["role_play_flags"]
        or (findings["minority_report_warranted"] and not findings["minority_report_present"])
        or not findings["report_matches_run_directory"]
    )
    return 1 if any_finding else 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _build_parser():
    parser = argparse.ArgumentParser(prog="ledger.py")
    sub = parser.add_subparsers(dest="command")

    validate_p = sub.add_parser("validate")
    validate_p.add_argument("--ledger", required=True)
    validate_p.add_argument("--positions", required=True)
    validate_p.add_argument("--verdicts", required=True)
    validate_p.add_argument("--state", required=True)

    report_p = sub.add_parser("report")
    report_p.add_argument("--run", required=True)
    report_p.add_argument("--out", required=True)
    report_p.add_argument("--brief", default=None)

    audit_p = sub.add_parser("audit")
    audit_p.add_argument("--run", required=True)
    audit_p.add_argument("--report", required=True)

    sub.add_parser("selftest")
    return parser


def main(argv):
    parser = _build_parser()
    args = parser.parse_args(argv[1:])
    if args.command == "validate":
        return cmd_validate(args)
    if args.command == "report":
        return cmd_report(args)
    if args.command == "audit":
        return cmd_audit(args)
    if args.command == "selftest":
        return selftest()
    parser.print_usage(sys.stderr)
    return 2


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures" / "ledger"


def _build_scenario_state(name, recipients, max_round, tmp_root, seed="seed-A"):
    """Drives relay.py's own build() across a checked-in fixtures/ledger/<name>/ Position history,
    exactly as converge.py's own selftest does for fixtures/converge/, so the persisted alias
    table and every Verdict this selftest checks against are always genuinely machine-produced."""
    state_dir = tmp_root / name / "state"
    for r in range(max_round + 1):
        pos_dir = FIXTURES_DIR / name / str(r)
        out_dir = tmp_root / name / "fields" / str(r)
        relay_mod.build(r, seed, pos_dir, recipients, state_dir, out_dir)
    return state_dir


def selftest():
    import shutil
    import tempfile

    failures = []
    tmp_root = Path(tempfile.mkdtemp(prefix="ledger_selftest_"))
    try:
        recipients = ["P1", "P2", "P3"]
        state_a = _build_scenario_state("scenario_a", recipients, 1, tmp_root)
        state = converge_mod.load_relay_state(state_a)
        verdicts_dir = tmp_root / "scenario_a" / "verdicts"
        verdicts_dir.mkdir(parents=True, exist_ok=True)
        raw_by_round = _load_raw_positions_by_round(FIXTURES_DIR / "scenario_a", 1)
        structural = _structural_by_round(raw_by_round)
        for r in (0, 1):
            v = converge_mod.compute_verdict(r, structural, state)
            (verdicts_dir / f"{r}.json").write_text(json.dumps(v))
        final_verdict = json.loads((verdicts_dir / "1.json").read_text())

        if "C-2" not in final_verdict["refuted"]:
            failures.append(f"scenario_a setup: expected C-2 refuted, got {final_verdict['refuted']}")
        if "C-3" not in final_verdict["consensus"]:
            failures.append(f"scenario_a setup: expected C-3 in consensus, got {final_verdict['consensus']}")
        if "O-1" not in final_verdict["open_high_objections"]:
            failures.append(f"scenario_a setup: expected O-1 open, got {final_verdict['open_high_objections']}")

        def run_validate(ledger_name):
            args = argparse.Namespace(
                ledger=str(FIXTURES_DIR / "scenario_a" / "ledgers" / f"{ledger_name}.json"),
                positions=str(FIXTURES_DIR / "scenario_a"),
                verdicts=str(verdicts_dir),
                state=str(state_a),
            )
            return cmd_validate(args)

        import io
        import contextlib

        def run_validate_quiet(ledger_name):
            buf_out, buf_err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(buf_out), contextlib.redirect_stderr(buf_err):
                code = run_validate(ledger_name)
            return code, buf_out.getvalue(), buf_err.getvalue()

        # --- Positive controls ---
        for name in ("P1", "P2", "P3", "P2_cid"):
            code, out, err = run_validate_quiet(name)
            if code != 0:
                failures.append(f"positive control ledger {name} unexpectedly failed validate: {err}")

        # --- Negative controls, each proven non-vacuous (asserted by REASON, not just failure) ---
        code, out, err = run_validate_quiet("neg_fabricated_v")
        if code == 0:
            failures.append("ACC-6 negative control: fabricated concession (unrefuted claim) unexpectedly PASSED validate")
        elif "never moved to refuted or retired" not in err:
            failures.append(f"ACC-6 negative control failed for the wrong reason: {err}")

        code, out, err = run_validate_quiet("neg_never_moved")
        if code == 0:
            failures.append("negative control: concession linked to a claim that never moved unexpectedly PASSED validate")
        elif "never moved to refuted or retired" not in err:
            failures.append(f"never-moved negative control failed for the wrong reason: {err}")

        code, out, err = run_validate_quiet("neg_bad_survival")
        if code == 0:
            failures.append("negative control: survival citing a nonexistent V-id unexpectedly PASSED validate")
        elif "untested_survival" not in err:
            failures.append(f"bad-survival negative control failed for the wrong reason: {err}")

        # --- Structural guard: an untraced Defense span is refused (adversarial, per checks-that-bite) ---
        try:
            _assert_defense_provenance([_provenance_entry("free-standing conductor opinion", "ledger", "P99")], {"P1"}, {0, 1})
            failures.append("provenance guard: an entry citing an unknown ledger pid was NOT refused")
        except LedgerAssemblyRefused:
            pass
        try:
            _assert_defense_provenance([{"text": "no source at all", "source": {}}], {"P1"}, {0, 1})
            failures.append("provenance guard: an entry with no resolvable source was NOT refused")
        except LedgerAssemblyRefused:
            pass

        # --- Structural guard: a Solution entry outside consensus/assumption/decided is refused ---
        try:
            _assert_solution_invariant([{"id": "C-1", "status": "contested", "statement": "x", "label": "contested"}])
            failures.append("solution guard: a claim with status 'contested' was NOT refused (INV-O-7)")
        except LedgerAssemblyRefused:
            pass
        try:
            _assert_solution_invariant([{"id": "C-1", "status": "assumption", "statement": "x", "label": "verified anyway"}])
            failures.append("solution guard: an assumption rendered with a 'verified' label was NOT refused (NFR-14)")
        except LedgerAssemblyRefused:
            pass

        # --- Structural guard: budget_exhausted + open high objection with no Minority Report is refused ---
        try:
            _assert_minority_report_present("budget_exhausted", ["O-1"], None)
            failures.append("minority-report guard: budget_exhausted with an open high objection and no Minority Report was NOT refused")
        except LedgerAssemblyRefused:
            pass
        try:
            _assert_minority_report_present("converged", [], None)
        except LedgerAssemblyRefused as exc:
            failures.append(f"minority-report guard: a converged run with no open objections was wrongly refused: {exc}")

        # --- Full report assembly: scenario_b (budget_exhausted, legitimate dissent, ACC-5) ---
        run_b = tmp_root / "run_b"
        state_b = _build_scenario_state("scenario_b", recipients, 1, tmp_root)
        (run_b / "phase2" / "state").mkdir(parents=True, exist_ok=True)
        shutil.copy(state_b / "relay_state.json", run_b / "phase2" / "state" / "relay_state.json")
        for r in (0, 1):
            returns_dir = run_b / "phase2" / "rounds" / str(r) / "returns"
            returns_dir.mkdir(parents=True, exist_ok=True)
            for path in (FIXTURES_DIR / "scenario_b" / str(r)).glob("*.json"):
                shutil.copy(path, returns_dir / path.name)
        state_b_loaded = converge_mod.load_relay_state(run_b / "phase2" / "state")
        raw_b = _load_raw_positions_by_round(FIXTURES_DIR / "scenario_b", 1)
        structural_b = _structural_by_round(raw_b)
        cfg = {"r_max": {"framing": 3, "solving": 1}}
        for r in (0, 1):
            v = converge_mod.compute_verdict(r, structural_b, state_b_loaded, cfg, "solving")
            vpath = run_b / "phase2" / "rounds" / str(r) / "verdict.json"
            vpath.write_text(json.dumps(v, indent=2, sort_keys=True))
        closing_dir = run_b / "phase2" / "closing" / "returns"
        closing_dir.mkdir(parents=True, exist_ok=True)
        for path in (FIXTURES_DIR / "scenario_b" / "ledgers").glob("*.json"):
            shutil.copy(path, closing_dir / path.name)
        (run_b / "run.json").write_text(json.dumps({"run_id": "run-b-selftest", "seed": 1, "created_at": "2026-09-04T04:38:05Z", "cost": {"turns_spent": 12}}))
        (run_b / "brief").mkdir(parents=True, exist_ok=True)
        (run_b / "brief" / "approved.json").write_text(json.dumps({"version": 0, "problem_statement": "Which architecture."}))

        markdown_b, findings_b = assemble_report(run_b)
        if findings_b["minority_report_warranted"] is not True or findings_b["minority_report_present"] is not True:
            failures.append(f"scenario_b: expected a warranted AND present Minority Report, got {findings_b}")
        if "## Minority Report" not in markdown_b:
            failures.append("scenario_b: rendered Report is missing the Minority Report section")
        if re.search(r"\bconsensus\b", markdown_b.split("## Minority Report")[0], re.IGNORECASE) and "consensus" in markdown_b.lower():
            # NFR-14: a budget_exhausted run must not be characterized as consensus anywhere
            # outside a literal negative statement; scenario_b's own Solution is empty (no claim
            # reached consensus), so the word must not appear describing the OUTCOME.
            outcome_lines = [l for l in markdown_b.splitlines() if "consensus" in l.lower() and "## Minority" not in l]
            bad = [l for l in outcome_lines if "no claim reached" not in l.lower() and "- `" not in l]
            if bad:
                failures.append(f"NFR-14: budget_exhausted Report uses 'consensus' outside the negative/Solution-list context: {bad}")

        # --- Full report assembly: scenario_a as a converged-shaped "happy path" (round 1 only) ---
        run_a = tmp_root / "run_a"
        (run_a / "phase2" / "state").mkdir(parents=True, exist_ok=True)
        shutil.copy(state_a / "relay_state.json", run_a / "phase2" / "state" / "relay_state.json")
        for r in (0, 1):
            returns_dir = run_a / "phase2" / "rounds" / str(r) / "returns"
            returns_dir.mkdir(parents=True, exist_ok=True)
            for path in (FIXTURES_DIR / "scenario_a" / str(r)).glob("*.json"):
                shutil.copy(path, returns_dir / path.name)
            vpath = run_a / "phase2" / "rounds" / str(r) / "verdict.json"
            vpath.write_text((verdicts_dir / f"{r}.json").read_text())
        closing_dir_a = run_a / "phase2" / "closing" / "returns"
        closing_dir_a.mkdir(parents=True, exist_ok=True)
        for name in ("P1", "P2", "P3"):
            shutil.copy(FIXTURES_DIR / "scenario_a" / "ledgers" / f"{name}.json", closing_dir_a / f"{name}.json")
        # PR #452 review (Round 2): run_a's own run.json carries a populated `teams` field so
        # this selftest actually exercises the Run-metadata rendering path for both teams (not
        # just the "not available" fallback scenario_b exercises below) -- the bug this fixed was
        # that Framing's roster was silently overwritten and never rendered at all.
        teams_a = {
            "framing": {"P1": {"stance_id": "S1", "model": "deep", "posture": "skeptic"}},
            "solving": {
                "P2": {"stance_id": "S2", "model": "deep", "posture": "builder"},
                "P3": {"stance_id": "S3", "model": "fast", "posture": "builder"},
            },
        }
        (run_a / "run.json").write_text(json.dumps({"run_id": "run-a-selftest", "seed": 1, "created_at": "2026-09-03T12:00:00Z", "cost": {"turns_spent": 9}, "teams": teams_a}))
        (run_a / "brief").mkdir(parents=True, exist_ok=True)
        (run_a / "brief" / "approved.json").write_text(json.dumps({"version": 0, "problem_statement": "Cache eviction and scaling."}))

        markdown_a, findings_a = assemble_report(run_a)
        run_metadata_a = markdown_a.split("## Run metadata")[1].split("## ")[0]
        if "Team 1 (Framing)" not in run_metadata_a or "`P1`: stance `S1`, model `deep`" not in run_metadata_a:
            failures.append(f"scenario_a Run metadata: expected Team 1 (Framing) to render P1's roster entry, got: {run_metadata_a!r}")
        if "Team 2 (Solving)" not in run_metadata_a or "`P2`: stance `S2`, model `deep`" not in run_metadata_a or "`P3`: stance `S3`, model `fast`" not in run_metadata_a:
            failures.append(f"scenario_a Run metadata: expected Team 2 (Solving) to render both P2 and P3, got: {run_metadata_a!r}")
        if run_metadata_a.index("`P2`") > run_metadata_a.index("`P3`"):
            failures.append(f"scenario_a Run metadata: expected P2 before P3 (numeric pid sort), got: {run_metadata_a!r}")

        # PR #452 review (Round 2): scenario_b's own run.json (written above with no `teams` key
        # at all) proves the "not available" fallback still renders per-team, never silently
        # omitted, for a run that predates this field.
        run_metadata_b = markdown_b.split("## Run metadata")[1].split("## ")[0]
        if "Team 1 (Framing)" not in run_metadata_b or "not available (no `run.json.teams.framing`" not in run_metadata_b:
            failures.append(f"scenario_b Run metadata: expected Team 1 (Framing) 'not available' fallback, got: {run_metadata_b!r}")
        if "Team 2 (Solving)" not in run_metadata_b or "not available (no `run.json.teams.solving`" not in run_metadata_b:
            failures.append(f"scenario_b Run metadata: expected Team 2 (Solving) 'not available' fallback, got: {run_metadata_b!r}")
        if findings_a["unlinked_concessions"] or findings_a["untested_survivals"]:
            failures.append(f"scenario_a report: expected zero link-check findings from its own authored Ledgers, got {findings_a}")
        solution_section_a = markdown_a.split("## Solution")[1].split("## Verification record")[0]
        solution_lines_a = [l for l in solution_section_a.splitlines() if l.startswith("- `C-")]
        if not any(l.startswith("- `C-3` (consensus)") for l in solution_lines_a):
            failures.append(f"scenario_a report: expected C-3 rendered as (consensus) in the Solution section, got {solution_lines_a}")
        if any(l.startswith("- `C-2`") for l in solution_lines_a):
            failures.append(f"scenario_a report: C-2 was refuted and retired, it must never appear in the Solution (INV-O-7), got {solution_lines_a}")
        if any(l.startswith("- `C-1` (consensus)") for l in solution_lines_a):
            failures.append(f"scenario_a report: C-1 is unverified load-bearing, it must be labeled assumption, never consensus (FR-VER-6), got {solution_lines_a}")

        # --- evidence_linked_movement metric (PRD success measures): a clean run reads 1.0; a
        # run whose committed Ledgers carry even one fabricated concession reads below 1.0, never
        # silently masked to 1.0 regardless (checks-that-bite: prove the metric actually moves). ---
        empty_history = converge_mod.History()
        clean_findings = {"P1": {"concessions": [{"ok": True}], "survivals": []}}
        dirty_findings = {"P1": {"concessions": [{"ok": True}, {"ok": False}], "survivals": []}}
        m_clean = _metrics_block({"consensus": [], "assignments": {}}, empty_history, 1, {}, None, None, clean_findings)
        m_dirty = _metrics_block({"consensus": [], "assignments": {}}, empty_history, 1, {}, None, None, dirty_findings)
        if m_clean["evidence_linked_movement"] != 1.0:
            failures.append(f"evidence_linked_movement: expected 1.0 for an all-linked concession set, got {m_clean['evidence_linked_movement']}")
        if m_dirty["evidence_linked_movement"] != 0.5:
            failures.append(f"evidence_linked_movement: expected 0.5 for one linked and one unlinked concession, got {m_dirty['evidence_linked_movement']}")

        # --- _build_defense (decision 3, #400 review): a verification that moved its target's
        # status contributes a Defense entry; one that left status unchanged (a redundant
        # reconfirmation) contributes none, deterministically. ---
        history_defense = converge_mod.History()
        history_defense.verified_status_by_round = {
            0: {},
            1: {"C-1": "confirmed"},
            2: {"C-1": "confirmed"},  # unchanged from round 1: a redundant reconfirmation
        }
        history_defense.verifications_by_round = {
            0: [],
            1: [{"pid": "P1", "target": "C-1", "method": "execution", "result": "confirmed"}],
            2: [{"pid": "P2", "target": "C-1", "method": "execution", "result": "confirmed"}],
        }
        defense_test_entries = _build_defense({}, history_defense, 2)
        defense_verdict_entries = [e for e in defense_test_entries if e["source"]["kind"] == "verdict"]
        if len(defense_verdict_entries) != 1:
            failures.append(
                f"_build_defense: expected exactly 1 status-moving verification entry (round 1 "
                f"only, round 2 is a redundant reconfirmation), got {len(defense_verdict_entries)}: "
                f"{defense_verdict_entries}"
            )
        elif "Round 1" not in defense_verdict_entries[0]["text"]:
            failures.append(f"_build_defense: expected the round-1 status-moving entry, got {defense_verdict_entries[0]}")

        # --- #475: a committed Report opens with the docs/ frontmatter block root CLAUDE.md's
        # own "Document conventions" require, `date:` reading the run's persisted `created_at`. ---
        for markdown, run_id_expected, date_expected in (
            (markdown_a, "run-a-selftest", "2026-09-03"),
            (markdown_b, "run-b-selftest", "2026-09-04"),
        ):
            ok, missing = check_report_frontmatter(markdown)
            if not ok:
                failures.append(f"frontmatter: {run_id_expected}'s rendered Report is missing keys {missing}")
            expected_lines = [
                "doc-type: council-report", f"id: {run_id_expected}", "status: final",
                f"date: {date_expected}", "owner: rsi", "scope: council-run", "audience: human, reviewer",
            ]
            frontmatter_block = markdown.split("---\n")[1]
            for expected in expected_lines:
                if expected not in frontmatter_block:
                    failures.append(f"frontmatter: {run_id_expected} missing expected line {expected!r}, got block: {frontmatter_block!r}")

        # --- #475 negative controls: `check_report_frontmatter` names which keys are missing,
        # never a bare pass/fail, on both the pre-#475 shape (no frontmatter at all) and a
        # partial block (some keys present, some blank or absent). ---
        ok_none, missing_none = check_report_frontmatter("# Council Report: run-x\n\n## Brief\n")
        if ok_none or set(missing_none) != set(REPORT_FRONTMATTER_KEYS):
            failures.append(f"frontmatter negative control (no frontmatter): expected every key missing, got ok={ok_none} missing={missing_none}")

        partial_markdown = (
            "---\ndoc-type: council-report\nid: run-x\nstatus: final\ndate: \nowner: rsi\n---\n# Council Report: run-x\n"
        )
        ok_partial, missing_partial = check_report_frontmatter(partial_markdown)
        if ok_partial or set(missing_partial) != {"date", "scope", "audience"}:
            failures.append(f"frontmatter negative control (partial): expected missing={{'date', 'scope', 'audience'}}, got ok={ok_partial} missing={missing_partial}")

        # --- Determinism (FR-LED-7/ACC-8 extended): re-running report assembly is byte-identical ---
        import hashlib
        markdown_a2, _ = assemble_report(run_a)
        if hashlib.sha256(markdown_a.encode()).hexdigest() != hashlib.sha256(markdown_a2.encode()).hexdigest():
            failures.append("determinism: two independent assemble_report() calls over the same run directory are not byte-identical")

        # --- audit: a Report byte-identical to what assemble_report produces is clean ---
        report_path = tmp_root / "committed_a.md"
        report_path.write_text(markdown_a)
        audit_args = argparse.Namespace(run=str(run_a), report=str(report_path))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cmd_audit(audit_args)
        if code != 0:
            failures.append(f"audit: a freshly-written, matching committed Report unexpectedly reported findings: {buf.getvalue()}")

        # --- audit: a STALE committed Report (edited by hand) is caught (never re-derives, only diffs) ---
        report_path.write_text(markdown_a.replace("Cache eviction", "A stale, hand-edited summary"))
        buf2 = io.StringIO()
        with contextlib.redirect_stdout(buf2):
            code2 = cmd_audit(audit_args)
        if code2 == 0:
            failures.append("audit: a stale committed Report (diverging from the run directory) was NOT flagged")

    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)

    if failures:
        print("ledger.py selftest: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("ledger.py selftest: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
