#!/usr/bin/env python3
"""relay.py build | selftest, Council's Blind Relay (ARC-2, corpus S3/REL): a pure function from
n persisted Positions to n recipient-specific Fields (ratified-design-rsi C6, C7, C13).

purpose: `relay.py build --round R --seed S --positions DIR --recipients S1,..,Sn --state DIR
  [--brief-hash H] [--turns-remaining N] [--cost-remaining-pct P] [--assignments VERDICT.json]
  --out DIR` reads one Position
  JSON file per participant from `--positions DIR` (named `<participant-id>.json`, matching an id
  in `--recipients`), validates each against `scripts/validate.py`'s own `position` schema+caps
  engine (imported, never duplicated) plus this file's own FR-REL-11 denylist, and turns the
  accepted set into one `schema/field.json`-shaped Field per recipient: global claim-id
  assignment via a persisted, conductor-only mapping under `--state DIR` (stable across rounds,
  append-only, INV-O-3), dedupe of near-identical claims (FR-REL-3), objection ids (`O-*`),
  support/verified aggregation, identity strip (INV-O-1), and a per-recipient shuffle seeded from
  `(seed, round, recipient)` (FR-REL-5). A Position that fails validation (schema, caps, or the
  denylist) is a NAMED failure for that one participant (`build`'s own JSON summary and stderr
  lines), never a silent truncation and never a fatal error for the round: every other accepted
  Position still relays.

  `relay(positions, seed)` is a pure function of persisted inputs (ARC-2's own healthy signature,
  INV-O-10): re-running `build` on the same `--positions`/`--state`/`--round`/`--seed` produces
  byte-identical Field files (verified by `selftest`'s sha256 compare); a different `--seed`
  changes shuffle order only, never the claim/objection content set.

  Two implementation decisions this ticket makes that the ratified design leaves open, both named
  here rather than silently assumed:
  (1) Dedupe fallback (ratified-design-rsi OPEN row, requirements OPEN-5): claim text is compared
      by normalized-text equality first, then by Jaccard similarity over a stop-word-filtered
      token set at >= 0.92 as the deterministic, no-embedding-dependency substitute for the
      corpus's `cosine >= 0.92` rule (FR-REL-3). Revisit only if a later wave verifies an
      on-device embedder is actually available.
  (2) `field.json` (ticket #317, already locked) requires `verification_assignment` and `budget`
      on every Field, but FR-VER-1 assigns verification-TARGET SELECTION to the Convergence
      Engine (ticket #320, not yet built) and the ratified design's own CLI signature for this
      ticket carries no budget input. Rather than emit a Field that fails its own locked schema,
      this file (a) computes a deterministic round-robin target itself (unverified-then-least-
      supported, excluding the recipient's own authored claims, the same rule FR-VER-1 states),
      matching ARC-2's own listed Power "attach verification assignments" -- Convergence Engine
      remains the authority on verdict-level convergence math (agreement_rate, Fleiss kappa,
      status), this is bookkeeping over already-persisted inputs, not argument-quality weighing,
      so it does not cross ARC-3's own prohibitions; and (b) accepts optional `--turns-remaining`/
      `--cost-remaining-pct` flags (default 0/100) since no orchestrator supplies real budget
      numbers yet (ticket #321+). Both are named in Findings for the reviewer and for whoever
      builds #320/#321 next.
  FR-REL-7 (evidence references pass through verbatim) is vacuously satisfied at the Field level:
  `field.json`'s own `claims`/`objections` shapes (draft #317, locked) carry no `evidence`
  property at all (`additionalProperties: false`), so no evidence data is available to relay in
  the first place; evidence survives at the Position/Ledger layer, not the Field.
owner: rsi
verified: 2026-09-03
decision-refs: ratified-design-rsi C6, C7, C13, Wave 1 ticket 4 (#319); spec-rsi REQ-C1-03,
  AC-C1-03; corpus section 2.7 (INV-O-1, INV-O-3, INV-O-10, INV-O-12), section 3 ARC-2, section 4
  S3 (FR-REL-1..11), section 7.3 Position, section 7.4 Field, section 8 (Relay hard gates), section
  10.1 ACC-1, ACC-8
invariants: never rewrites, summarizes, paraphrases, or reorders text within any statement
  (FR-REL-10); a claim's `statement` text, once minted, is emitted byte-for-byte across every
  round and every recipient; no participant id, stance, model tier, or filesystem path reaches
  any emitted Field (INV-O-1, INV-O-12); a Position validation failure (schema, caps, or
  denylist) excludes that one participant's claims/votes from this round's pool and is reported
  by name, the round still relays for everyone else; the persisted claim/objection id mapping is
  append-only -- a state-file mutation that changes an already-recorded (participant, local-id,
  round) -> global-id alias is a fatal, loudly-reported error, never silently accepted; `build`
  writes and reads `--state DIR` and `--positions DIR` only, never the shared `--out DIR` it also
  writes to, so a recipient's own delivered Field can never leak the conductor-only claim map; a
  Verification whose participant has ever authored its target claim (any round, via the same
  `--state DIR/relay_state.json` alias table converge.py reads for the identical purpose) is
  dropped before it can set `entry["verified"]`, never merely excluded from a tally (INV-O-8).

SUPERSEDED IN PART by ticket #320 (converge.py): `converge.py` is the real owner of
verification-target assignment per FR-VER-1 (its own module header decision 5), emitting
`assignments` in every Verdict from round 1 onward. This file's own round-robin pick above stays
in place unchanged, but now only as the FALLBACK: the new optional `--assignments VERDICT.json`
flag reads a persisted Verdict's own `assignments` map and, when it names a target for a
recipient, that target wins over this file's own pick. In practice this fallback now fires only
at round 0 (no Verdict exists yet to assign from); the conductor (ticket #323) is expected to
pass the prior round's Verdict from round 1 onward, matching converge.py's own header note on
this same handoff.

Usage:
  relay.py build --round R --seed S --positions DIR --recipients S1,..,Sn --state DIR
                  [--brief-hash H] [--turns-remaining N] [--cost-remaining-pct P]
                  [--assignments VERDICT.json] --out DIR
  relay.py selftest

Exit codes:
  0  build wrote a Field for every recipient (participant-level failures are named, not fatal)
  1  a fatal condition: bad usage, an unreadable directory, a corrupted --state append-only
     mapping, or an invalid --brief-hash
  2  usage error
"""
import argparse
import hashlib
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate as validate_mod  # noqa: E402

FIELD_NOTICE = "This field has no authors. Any inference about authorship is discarded."

# Method hierarchy, highest-authority first (ARC-8; FR-VER-3 "higher method wins").
METHOD_PRIORITY = ["execution", "primary_source", "derivation", "secondary_source", "reasoning"]

# FR-REL-11's own literal denylist phrases, plus second-person address.
_DENYLIST_PHRASES = ["the other", "agent", "participant"]
_SECOND_PERSON_RE = re.compile(r"\b(you|your|yours|yourself|yourselves)\b", re.IGNORECASE)

# Keys whose string values are structural (ids, enums) rather than free-text prose; excluded from
# the FR-REL-11 denylist scan so an enum value like "reasoning" can never itself trip "agent".
_STRUCTURAL_KEYS = {
    "id", "target", "prior_claim", "replaced_by", "kind", "method", "result", "severity",
    "round", "confidence", "load_bearing", "evidence_standard_met",
}

_STOPWORDS = frozenset({
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being", "to", "of", "in", "on",
    "for", "and", "or", "but", "with", "that", "this", "it", "as", "at", "by", "from", "its",
    "not", "no", "do", "does", "did", "has", "have", "had", "will", "would", "can", "could",
})

_WORD_RE = re.compile(r"[a-z0-9]+")


class ClaimMappingChangedError(Exception):
    """Raised when the persisted --state mapping's own append-only alias for a (participant,
    local_id, round) key would change value on this run, per this file's own append-only
    invariant. Fatal, never silently accepted."""


# ---------------------------------------------------------------------------
# Text normalization and the deterministic dedupe fallback (OPEN row).
# ---------------------------------------------------------------------------

def _normalize_text(text):
    t = text.lower()
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _token_set(text):
    return frozenset(w for w in _WORD_RE.findall(text.lower()) if w not in _STOPWORDS)


def _jaccard(a, b):
    if not a and not b:
        return 1.0
    union = len(a | b)
    if union == 0:
        return 0.0
    return len(a & b) / union


def _claims_match(text_a, text_b):
    """True if text_a and text_b are the "same" claim per the deterministic dedupe fallback:
    normalized-text equality first, else Jaccard token-set similarity >= 0.92 (the OPEN row's
    named substitute for the corpus's cosine >= 0.92 rule, FR-REL-3)."""
    if _normalize_text(text_a) == _normalize_text(text_b):
        return True
    return _jaccard(_token_set(text_a), _token_set(text_b)) >= 0.92


# ---------------------------------------------------------------------------
# FR-REL-11 denylist: naming, addressing, or attributing to another participant.
# ---------------------------------------------------------------------------

def _collect_strings(obj, path=()):
    """Yields (path, string) for every string leaf in obj, skipping structural/enum keys."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in _STRUCTURAL_KEYS and not isinstance(value, (dict, list)):
                continue
            yield from _collect_strings(value, path + (key,))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            yield from _collect_strings(item, path + (i,))
    elif isinstance(obj, str):
        yield path, obj


def _denylist_findings(position, other_participant_ids):
    """FR-REL-11: reject a Position that names, addresses, or attributes to another participant.
    Returns a list of findings shaped like validate.py's own (path, rule, message)."""
    findings = []
    for path, text in _collect_strings(position):
        path_str = "." + ".".join(str(p) for p in path) if path else "$"
        for phrase in _DENYLIST_PHRASES:
            if re.search(r"\b" + re.escape(phrase) + r"\b", text, re.IGNORECASE):
                findings.append({
                    "path": path_str, "rule": "fr_rel_11_denylist",
                    "message": f"text names/references a participant via denylisted phrase {phrase!r}: {text!r}",
                })
        if _SECOND_PERSON_RE.search(text):
            findings.append({
                "path": path_str, "rule": "fr_rel_11_second_person",
                "message": f"text addresses a participant in the second person: {text!r}",
            })
        for pid in other_participant_ids:
            if re.search(r"\b" + re.escape(pid) + r"\b", text):
                findings.append({
                    "path": path_str, "rule": "fr_rel_11_names_participant",
                    "message": f"text names another participant id {pid!r}: {text!r}",
                })
    return findings


# ---------------------------------------------------------------------------
# Deterministic per-recipient shuffle.
# ---------------------------------------------------------------------------

def _seed_int(seed, round_, recipient):
    digest = hashlib.sha256(f"{seed}|{round_}|{recipient}".encode("utf-8")).hexdigest()
    return int(digest[:16], 16)


def _shuffled(items, seed, round_, recipient):
    rng = random.Random(_seed_int(seed, round_, recipient))
    out = list(items)
    rng.shuffle(out)
    return out


# ---------------------------------------------------------------------------
# Persisted, conductor-only state: claim/objection global-id registry (INV-O-3, FR-REL-2).
# ---------------------------------------------------------------------------

def _state_path(state_dir):
    return Path(state_dir) / "relay_state.json"


def load_state(state_dir):
    path = _state_path(state_dir)
    if not path.exists():
        return {"next_claim_id": 1, "next_objection_id": 1, "claims": {}, "aliases": {}}
    return json.loads(path.read_text())


def save_state(state_dir, state):
    Path(state_dir).mkdir(parents=True, exist_ok=True)
    _state_path(state_dir).write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")


def _record_alias(state, alias_key, global_id):
    """Append-only: a NEW alias_key is recorded; an EXISTING alias_key must resolve to the same
    global_id it was recorded with, or this is a corrupted/changed mapping (fatal)."""
    existing = state["aliases"].get(alias_key)
    if existing is not None and existing != global_id:
        raise ClaimMappingChangedError(
            f"persisted mapping for {alias_key!r} changed from {existing!r} to {global_id!r}; "
            "the --state append-only alias table was mutated between runs"
        )
    state["aliases"][alias_key] = global_id


def assign_claim_id(state, participant_id, local_id, round_, statement):
    """Globalizes one local claim id: reuses a matching existing claim (dedupe, FR-REL-3) or
    mints a fresh one (FR-REL-2). Returns (global_id, is_new_mint)."""
    alias_key = f"{participant_id}|{local_id}|{round_}"
    for global_id, entry in state["claims"].items():
        if _claims_match(statement, entry["statement"]):
            _record_alias(state, alias_key, global_id)
            return global_id, False
    global_id = f"C-{state['next_claim_id']}"
    state["next_claim_id"] += 1
    state["claims"][global_id] = {"statement": statement, "verified": "none", "minted_round": round_}
    _record_alias(state, alias_key, global_id)
    return global_id, True


def _cumulative_authors(state, global_id):
    """Every participant who has ever authored `global_id` (any round up to and including the
    current one), derived from the SAME persisted alias table converge.py itself reads for the
    identical purpose (INV-O-8; "one registry, two readers" extended from id resolution to
    authorship). An objection alias ("obj|...") never maps to a C-id value, so it can never match
    here -- no separate branch is needed to exclude it."""
    return {
        alias_key.split("|", 1)[0]
        for alias_key, gid in state.get("aliases", {}).items()
        if gid == global_id
    }


def assign_objection_id(state, participant_id, local_index, round_):
    """Global O-id per objection instance (INV-O-3's "never reused" extended to objections; no
    cross-objection dedupe, each raised objection is distinct)."""
    alias_key = f"obj|{participant_id}|{local_index}|{round_}"
    existing = state["aliases"].get(alias_key)
    if existing is not None:
        return existing
    global_id = f"O-{state['next_objection_id']}"
    state["next_objection_id"] += 1
    state["aliases"][alias_key] = global_id
    return global_id


# ---------------------------------------------------------------------------
# Ingest: validate + denylist each participant's Position, excluding failures by name.
# ---------------------------------------------------------------------------

def _load_positions(positions_dir, recipients):
    """Reads <positions_dir>/<recipient>.json for each recipient present; a missing file means
    that participant submitted nothing this round (not a failure). Returns (raw_by_id, parse_failures)."""
    raw_by_id = {}
    parse_failures = []
    for pid in recipients:
        path = Path(positions_dir) / f"{pid}.json"
        if not path.exists():
            continue
        try:
            raw_by_id[pid] = json.loads(path.read_text())
        except Exception as exc:
            parse_failures.append({
                "participant": pid,
                "findings": [{"path": "$", "rule": "parse_error", "message": f"{path}: {exc}"}],
            })
    return raw_by_id, parse_failures


def ingest_positions(positions_dir, recipients):
    """Validates each recipient's raw Position against schema+caps (validate.py, reused) and the
    FR-REL-11 denylist. Returns (accepted: {pid: position_dict}, failures: [{participant, findings}])."""
    raw_by_id, failures = _load_positions(positions_dir, recipients)
    all_ids = sorted(set(recipients) | set(raw_by_id.keys()))
    accepted = {}
    for pid in sorted(raw_by_id.keys()):
        data = raw_by_id[pid]
        findings = []
        if isinstance(data, dict):
            findings += validate_mod.validate_kind("position", data)
            other_ids = [x for x in all_ids if x != pid]
            findings += _denylist_findings(data, other_ids)
        else:
            findings.append({"path": "$", "rule": "type", "message": "top-level Position is not a JSON object"})
        if findings:
            failures.append({"participant": pid, "findings": findings})
        else:
            accepted[pid] = data
    return accepted, failures


# ---------------------------------------------------------------------------
# Aggregation: globalize + dedupe claims, assign objection ids, compute support/verified/contested.
# ---------------------------------------------------------------------------

def aggregate_round(state, accepted, round_):
    """Returns (claim_pool, objection_pool, contested_ids, authored_by) built from this round's
    accepted Positions, folded onto the persisted registry (carried-forward claims from prior
    rounds included). Never rewrites/paraphrases a statement (FR-REL-10): a claim's emitted text
    is exactly the text of whichever authored claim minted (or first matched) its global id."""
    n_participants = len(accepted)
    authored_by = {}         # global_id -> set of participant ids who newly authored it this round
    load_bearing = {}        # global_id -> bool (any contributing author declared it load-bearing)
    agree_by = {}            # global_id -> set of distinct participant ids voting "agree" this round
    verifications_by = {}    # global_id -> list of (method, result)
    objection_pool = []

    for pid in sorted(accepted.keys()):
        position = accepted[pid]
        for claim in position.get("claims", []):
            global_id, _is_new = assign_claim_id(state, pid, claim["id"], round_, claim["statement"])
            authored_by.setdefault(global_id, set()).add(pid)
            if claim.get("load_bearing"):
                load_bearing[global_id] = True

        for cid, vote in (position.get("agreement_vector") or {}).items():
            if vote == "agree":
                agree_by.setdefault(cid, set()).add(pid)

        for v in position.get("verifications", []):
            target = v["target"]
            if pid in _cumulative_authors(state, target):
                # INV-O-8 (corpus 2.7): every Verification is by a non-author of its target claim.
                # Dropped, not folded -- this claim's own claims-loop above already recorded any
                # round-r authorship this same pid holds, so the check is already complete here.
                print(
                    f"relay.py: WARN dropped self-verification: participant={pid!r} verified its "
                    f"own claim {target!r} at round={round_} (INV-O-8)",
                    file=sys.stderr,
                )
                continue
            verifications_by.setdefault(target, []).append((v["method"], v["result"]))

        for i, obj in enumerate(position.get("objections", [])):
            oid = assign_objection_id(state, pid, i, round_)
            objection_pool.append({
                "id": oid, "target": obj["target"], "statement": obj["statement"],
                "severity": obj["severity"], "resolved": False,
            })

    # Every claim ever minted in this state (this Phase's own claim space, INV-O-3) carries
    # forward into every field, not just the ones touched this round -- agreement_vector
    # completeness (FR-DEL-2) needs the recipient's next Position to see the FULL live set.
    claim_pool = {}
    contested_ids = set()
    load_bearing_ids = set()
    for global_id, entry in state["claims"].items():
        verified = entry.get("verified", "none")
        if global_id in verifications_by:
            votes = verifications_by[global_id]
            if verified != "refuted":  # FR-VER-5: refuted is never revived.
                top_method = min((m for m, _r in votes), key=lambda m: METHOD_PRIORITY.index(m))
                results_at_top = {r for m, r in votes if m == top_method}
                if len(results_at_top) > 1:
                    verified = "contested"
                    contested_ids.add(global_id)
                else:
                    verified = next(iter(results_at_top))
        entry["verified"] = verified

        supporters = set(authored_by.get(global_id, set())) | agree_by.get(global_id, set())
        if n_participants == 0 or not supporters:
            support = "none"
        else:
            fraction = len(supporters) / n_participants
            if fraction >= 1.0:
                support = "all"
            elif fraction >= 0.5:
                support = "most"
            else:
                support = "some"
        entry["support"] = support

        agree_n = len(agree_by.get(global_id, set()))
        disagree_n = sum(
            1 for pid in accepted
            if (accepted[pid].get("agreement_vector") or {}).get(global_id) == "disagree"
        )
        if agree_n > 0 and disagree_n > 0:
            contested_ids.add(global_id)

        claim_pool[global_id] = {
            "id": global_id, "statement": entry["statement"], "support": support, "verified": verified,
        }
        if load_bearing.get(global_id):
            entry["load_bearing"] = True
        if entry.get("load_bearing"):
            load_bearing_ids.add(global_id)

    return claim_pool, objection_pool, contested_ids, authored_by, load_bearing_ids


def _claim_num(cid):
    """Numeric sort key for a "C-N" id, so C-2 sorts before C-10."""
    try:
        return int(cid.split("-", 1)[1])
    except (IndexError, ValueError):
        return cid


def pick_verification_target(claim_pool, recipient, authored_by, load_bearing_ids):
    """Decision (2) in the module header: relay.py attaches a deterministic round-robin
    verification target (a load-bearing claim, unverified then least-supported first, excluding
    claims the recipient itself authored), per FR-VER-1's own rule and ARC-2's "attach
    verification assignments" power. field.json requires this field on every Field (locked,
    #317), so the preference relaxes in stages only when the stricter pool is empty: (1)
    load-bearing and not self-authored, (2) not self-authored regardless of load-bearing, (3)
    any claim at all. None is returned only when claim_pool itself is empty (no claim exists
    yet)."""
    if not claim_pool:
        return None
    support_rank = {"none": 0, "some": 1, "most": 2, "all": 3}

    def sort_key(cid):
        entry = claim_pool[cid]
        unverified_first = 0 if entry["verified"] == "none" else 1
        return (unverified_first, support_rank.get(entry["support"], 0), _claim_num(cid))

    not_self_authored = [cid for cid in claim_pool if recipient not in authored_by.get(cid, set())]
    load_bearing_not_self = [cid for cid in not_self_authored if cid in load_bearing_ids]
    pool = load_bearing_not_self or not_self_authored or list(claim_pool.keys())
    return min(pool, key=sort_key)


# ---------------------------------------------------------------------------
# Leak check: an independent, reusable scan for anything Field must never carry (INV-O-1/O-12).
# ---------------------------------------------------------------------------

def check_field_leak(field_obj, forbidden_strings):
    """Scans the serialized Field for any of forbidden_strings (participant ids, stance/model
    tokens) as a whole-word match. Returns a list of leaked strings found (empty means clean).
    Independent of build()'s own construction so it also catches a leak introduced after the
    fact (e.g. a corrupted/hand-edited Field)."""
    blob = json.dumps(field_obj)
    return sorted({s for s in forbidden_strings if re.search(r"\b" + re.escape(s) + r"\b", blob)})


# ---------------------------------------------------------------------------
# build
# ---------------------------------------------------------------------------

def build(round_, seed, positions_dir, recipients, state_dir, out_dir, brief_hash=None,
          turns_remaining=0, cost_remaining_pct=100, assignments=None):
    if brief_hash is not None and not re.fullmatch(r"[0-9a-f]{64}", brief_hash):
        raise ValueError(f"--brief-hash must be a 64-hex-char sha256 digest, got {brief_hash!r}")

    state = load_state(state_dir)
    accepted, failures = ingest_positions(positions_dir, recipients)
    claim_pool, objection_pool, contested_ids, authored_by, load_bearing_ids = aggregate_round(state, accepted, round_)

    if not claim_pool:
        # field.json's `verification_assignment` is required with no null (locked, #317); an
        # empty claim pool means there is no valid C-id to populate it with at all. Round-0's own
        # defendable-solution contract (FR-DEL-7) requires >=3 load-bearing claims per accepted
        # Position, so this is an out-of-scope input for wave 1, not a silently-degraded Field.
        raise RuntimeError(
            "no claims exist in the pool (round has no accepted claims yet); cannot populate "
            "field.json's required verification_assignment"
        )

    contested_sorted = sorted(contested_ids, key=_claim_num)
    all_participant_ids = sorted(set(recipients) | set(accepted.keys()))
    fields_written = {}
    for recipient in recipients:
        claims_out = _shuffled(list(claim_pool.values()), seed, round_, recipient)
        objections_out = _shuffled(objection_pool, seed, round_, recipient)
        # Assignment ownership handoff (module header decision 2): converge.py (#320) is the
        # real owner of verification-target assignment per FR-VER-1, emitting `assignments` in
        # its own Verdict from round 1 onward. When the caller supplies one (the prior round's
        # persisted Verdict, read by the conductor), that target wins; this file's own
        # round-robin pick is used ONLY when no assignment is given for this recipient -- which
        # in practice is exactly round 0, when no Verdict yet exists to assign from.
        given_target = (assignments or {}).get(recipient)
        target = given_target if given_target in claim_pool else pick_verification_target(
            claim_pool, recipient, authored_by, load_bearing_ids
        )

        field = {
            "round": round_,
            "claims": claims_out,
            "objections": objections_out,
            "contested": contested_sorted,
            "verification_assignment": target,
            "budget": {
                "turns_remaining_this_round": turns_remaining,
                "run_cost_remaining_pct": cost_remaining_pct,
            },
            "notice": FIELD_NOTICE,
        }
        if brief_hash is not None:
            field = {
                "round": field["round"], "brief_hash": brief_hash, "claims": field["claims"],
                "objections": field["objections"], "contested": field["contested"],
                "verification_assignment": field["verification_assignment"], "budget": field["budget"],
                "notice": field["notice"],
            }

        leaked = check_field_leak(field, all_participant_ids)
        if leaked:
            raise RuntimeError(f"leak check: Field for {recipient!r} would carry forbidden strings {leaked}")

        self_findings = validate_mod.validate_kind("field", field)
        if self_findings:
            raise RuntimeError(f"relay.py built a Field for {recipient!r} that fails field.json: {self_findings}")

        out_path = Path(out_dir) / f"{recipient}.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(field, indent=2) + "\n")
        fields_written[recipient] = str(out_path)

    save_state(state_dir, state)

    return {
        "round": round_,
        "recipients": recipients,
        "fields_written": fields_written,
        "claims": sorted(claim_pool.keys(), key=_claim_num),
        "objections": [o["id"] for o in objection_pool],
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def cmd_build(args):
    recipients = [r for r in args.recipients.split(",") if r]
    assignments = None
    if args.assignments:
        verdict = json.loads(Path(args.assignments).read_text())
        assignments = verdict.get("assignments") or {}
    try:
        summary = build(
            round_=args.round, seed=args.seed, positions_dir=args.positions,
            recipients=recipients, state_dir=args.state, out_dir=args.out,
            brief_hash=args.brief_hash, turns_remaining=args.turns_remaining,
            cost_remaining_pct=args.cost_remaining_pct, assignments=assignments,
        )
    except ClaimMappingChangedError as exc:
        print(f"relay.py: FATAL claim-id mapping changed: {exc}", file=sys.stderr)
        return 1
    except (ValueError, RuntimeError) as exc:
        print(f"relay.py: FATAL {exc}", file=sys.stderr)
        return 1

    print(json.dumps(summary, indent=2))
    for f in summary["failures"]:
        for finding in f["findings"]:
            print(
                f"relay.py: FAIL participant={f['participant']} {finding['path']} "
                f"[{finding['rule']}] {finding['message']}",
                file=sys.stderr,
            )
    return 0


def _build_parser():
    parser = argparse.ArgumentParser(prog="relay.py")
    sub = parser.add_subparsers(dest="command")

    build_p = sub.add_parser("build")
    build_p.add_argument("--round", type=int, required=True)
    build_p.add_argument("--seed", required=True)
    build_p.add_argument("--positions", required=True)
    build_p.add_argument("--recipients", required=True)
    build_p.add_argument("--state", required=True)
    build_p.add_argument("--out", required=True)
    build_p.add_argument("--brief-hash", default=None)
    build_p.add_argument("--turns-remaining", type=int, default=0)
    build_p.add_argument("--cost-remaining-pct", type=int, default=100)
    build_p.add_argument("--assignments", default=None)

    sub.add_parser("selftest")
    return parser


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------

def _mk_position(round_, thesis, claims, agreement_vector=None, objections=None,
                  verifications=None, concessions=None, wwcmm=None, open_questions=None):
    return {
        "round": round_,
        "thesis": thesis,
        "claims": claims,
        "agreement_vector": agreement_vector or {},
        "abstain_reasons": {},
        "objections": objections or [],
        "verifications": verifications or [],
        "concessions": concessions or [],
        "what_would_change_my_mind": wwcmm or [],
        "open_questions": open_questions or [],
    }


def _claim(local_id, statement, falsifier="a repro that contradicts this claim would disprove it",
           confidence=0.7, load_bearing=True):
    return {
        "id": local_id, "statement": statement, "confidence": confidence,
        "evidence": [{"kind": "derivation", "ref": "reasoning", "captured_at": "2026-09-03"}],
        "falsifier": falsifier, "load_bearing": load_bearing,
    }


FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures" / "relay"


def _load_fixture_set(name):
    """Reads the checked-in fixture Positions under fixtures/relay/<name>/*.json into a
    {participant_id: position_dict} map, mirroring validate.py's own fixture-file convention."""
    d = FIXTURES_DIR / name
    return {p.stem: json.loads(p.read_text()) for p in sorted(d.glob("*.json"))}


def _write_positions(tmp_dir, positions):
    tmp_dir = Path(tmp_dir)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    for pid, pos in positions.items():
        (tmp_dir / f"{pid}.json").write_text(json.dumps(pos))
    return tmp_dir


def _sha256_of(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def selftest():
    import shutil
    import tempfile

    failures = []
    tmp_root = Path(tempfile.mkdtemp(prefix="relay_selftest_"))
    try:
        # --- Positive round: 3 participants (fixtures/relay/positions_3/) ---
        positions_3 = _load_fixture_set("positions_3")
        pos_dir_3 = FIXTURES_DIR / "positions_3"
        recipients_3 = sorted(positions_3.keys())
        out_3 = tmp_root / "out_3"
        state_3 = tmp_root / "state_3"
        summary_3 = build(0, "seed-A", pos_dir_3, recipients_3, state_3, out_3)
        if summary_3["failures"]:
            failures.append(f"positive 3-participant round unexpectedly reported failures: {summary_3['failures']}")
        if len(summary_3["fields_written"]) != 3:
            failures.append(f"positive 3-participant round wrote {len(summary_3['fields_written'])} fields, expected 3")
        if sorted(summary_3["claims"]) != summary_3["claims"]:
            failures.append("claim id list not sorted")
        # Dedupe: S1's and S2's local-1 claims are text-identical -> one global id, not two.
        if len(summary_3["claims"]) != 3:
            failures.append(f"expected 3 distinct global claims after dedupe (S1/S2 share one), got {summary_3['claims']}")

        # --- Positive round: 5 participants (fixtures/relay/positions_5/) ---
        positions_5 = _load_fixture_set("positions_5")
        pos_dir_5 = FIXTURES_DIR / "positions_5"
        recipients_5 = sorted(positions_5.keys())
        out_5 = tmp_root / "out_5"
        state_5 = tmp_root / "state_5"
        summary_5 = build(0, "seed-A", pos_dir_5, recipients_5, state_5, out_5)
        if summary_5["failures"]:
            failures.append(f"positive 5-participant round unexpectedly reported failures: {summary_5['failures']}")
        if len(summary_5["fields_written"]) != 5:
            failures.append(f"positive 5-participant round wrote {len(summary_5['fields_written'])} fields, expected 5")

        # --- Determinism: identical inputs -> byte-identical files (ACC-8's Relay half) ---
        out_3b = tmp_root / "out_3b"
        state_3b = tmp_root / "state_3b"
        build(0, "seed-A", pos_dir_3, recipients_3, state_3b, out_3b)
        for pid in recipients_3:
            h1 = _sha256_of(out_3 / f"{pid}.json")
            h2 = _sha256_of(out_3b / f"{pid}.json")
            if h1 != h2:
                failures.append(f"determinism: {pid}.json differs across identical rebuilds ({h1} != {h2})")

        # --- Different seed: same content set, different order (so different bytes) ---
        out_3c = tmp_root / "out_3c"
        state_3c = tmp_root / "state_3c"
        summary_3c = build(0, "seed-B", pos_dir_3, recipients_3, state_3c, out_3c)
        if sorted(summary_3c["claims"]) != sorted(summary_3["claims"]):
            failures.append("different seed changed the claim content set, expected only order to change")
        any_diff = any(
            _sha256_of(out_3 / f"{pid}.json") != _sha256_of(out_3c / f"{pid}.json")
            for pid in recipients_3
        )
        if not any_diff:
            failures.append("different seed produced byte-identical output for every recipient, expected a shuffle difference")

        # --- ACC-1: canary leak (fixtures/relay/canary/, S1's thesis carries the token). ---
        canary = "CANARY-CB39F1AA"
        canary_positions = _load_fixture_set("canary")
        canary_recipients = sorted(canary_positions.keys())
        out_canary = tmp_root / "out_canary"
        build(0, "seed-A", FIXTURES_DIR / "canary", canary_recipients, tmp_root / "state_canary", out_canary)
        for pid in canary_recipients:
            blob = (out_canary / f"{pid}.json").read_text()
            if canary in blob:
                failures.append(f"ACC-1 canary leak: {canary!r} appeared in {pid}.json")

        # --- brief_hash: carried through verbatim when solving; rejected when malformed ---
        a_hash = hashlib.sha256(b"approved brief").hexdigest()
        out_3h = tmp_root / "out_3h"
        build(1, "seed-A", pos_dir_3, recipients_3, tmp_root / "state_3h", out_3h, brief_hash=a_hash)
        field_with_hash = json.loads((out_3h / "S1.json").read_text())
        if field_with_hash.get("brief_hash") != a_hash:
            failures.append(f"brief_hash was not carried through verbatim: {field_with_hash.get('brief_hash')!r} != {a_hash!r}")
        try:
            build(1, "seed-A", pos_dir_3, recipients_3, tmp_root / "state_3hbad", tmp_root / "out_3hbad", brief_hash="not-a-sha256")
            failures.append("a malformed --brief-hash was NOT rejected")
        except ValueError:
            pass

        # --- Negative: second-person address is rejected (FR-REL-11) ---
        bad_second_person = dict(_load_fixture_set("positions_3"))
        bad_second_person["S1"] = _mk_position(
            0, "Your framing is wrong here.", [_claim("local-1", "The proposed migration is safe")]
        )
        pos_dir_np = _write_positions(tmp_root / "positions_np", bad_second_person)
        summary_np = build(0, "seed-A", pos_dir_np, sorted(bad_second_person.keys()), tmp_root / "state_np", tmp_root / "out_np")
        s1_failure = next((f for f in summary_np["failures"] if f["participant"] == "S1"), None)
        if s1_failure is None:
            failures.append("negative control: second-person Position was NOT rejected (expected fr_rel_11_second_person)")
        elif not any(fn["rule"] == "fr_rel_11_second_person" for fn in s1_failure["findings"]):
            failures.append(f"negative control: second-person Position rejected but not via fr_rel_11_second_person: {s1_failure}")

        # --- Negative: naming a participant id is rejected ---
        bad_names_participant = dict(_load_fixture_set("positions_3"))
        bad_names_participant["S1"] = _mk_position(
            0, "S2 already covered the cost angle.", [_claim("local-1", "The proposed migration is safe")]
        )
        pos_dir_nn = _write_positions(tmp_root / "positions_nn", bad_names_participant)
        summary_nn = build(0, "seed-A", pos_dir_nn, sorted(bad_names_participant.keys()), tmp_root / "state_nn", tmp_root / "out_nn")
        s1_failure_nn = next((f for f in summary_nn["failures"] if f["participant"] == "S1"), None)
        if s1_failure_nn is None:
            failures.append("negative control: Position naming a participant id was NOT rejected")
        elif not any(fn["rule"] == "fr_rel_11_names_participant" for fn in s1_failure_nn["findings"]):
            failures.append(f"negative control: participant-naming Position rejected but not via fr_rel_11_names_participant: {s1_failure_nn}")

        # --- Negative: over-cap claim statement fails validation instead of being truncated ---
        overcap_statement = " ".join(["word"] * 41)
        bad_overcap = dict(_load_fixture_set("positions_3"))
        bad_overcap["S1"] = _mk_position(0, "A short thesis.", [_claim("local-1", overcap_statement)])
        pos_dir_oc = _write_positions(tmp_root / "positions_oc", bad_overcap)
        summary_oc = build(0, "seed-A", pos_dir_oc, sorted(bad_overcap.keys()), tmp_root / "state_oc", tmp_root / "out_oc")
        s1_failure_oc = next((f for f in summary_oc["failures"] if f["participant"] == "S1"), None)
        if s1_failure_oc is None:
            failures.append("negative control: over-cap claim statement was NOT rejected")
        elif not any(fn["rule"] == "word_cap" for fn in s1_failure_oc["findings"]):
            failures.append(f"negative control: over-cap Position rejected but not via word_cap: {s1_failure_oc}")
        if overcap_statement in (tmp_root / "out_oc" / "S1.json").read_text():
            failures.append("negative control: over-cap statement leaked (truncated-but-accepted) into an output field")

        # --- Negative: a Field leak check catches an injected leak (red-then-green) ---
        clean_field = json.loads((out_3 / "S1.json").read_text())
        corrupted_field = json.loads(json.dumps(clean_field))
        corrupted_field["claims"][0]["statement"] += " as S2 the opus agent argued"
        leaked = check_field_leak(corrupted_field, ["S2", "opus", "sonnet"] + recipients_3)
        if "S2" not in leaked:
            failures.append(f"leak check did not catch an injected participant id: {leaked}")
        clean_leak = check_field_leak(clean_field, ["S2", "opus", "sonnet"] + recipients_3)
        if clean_leak:
            failures.append(f"leak check false-positived on a clean Field: {clean_leak}")

        # --- Negative: a claim-id mapping that changed between rounds is detected ---
        state_path = _state_path(state_3)
        tampered = json.loads(state_path.read_text())
        alias_key = "S1|local-1|0"
        if alias_key not in tampered["aliases"]:
            failures.append(f"tamper test setup: expected alias key {alias_key!r} not found in {tampered['aliases']!r}")
        original_value = tampered["aliases"][alias_key]
        tampered["aliases"][alias_key] = "C-999999"
        state_path.write_text(json.dumps(tampered))
        raised = False
        try:
            build(0, "seed-A", pos_dir_3, recipients_3, state_3, tmp_root / "out_3_tampered")
        except ClaimMappingChangedError:
            raised = True
        if not raised:
            failures.append("negative control: a tampered claim-id alias was NOT detected as a changed mapping")
        # Restore so this isn't left corrupted for any later reader of state_3.
        tampered["aliases"][alias_key] = original_value
        state_path.write_text(json.dumps(tampered))

        # --- --assignments seam (module header supersession note, ticket #320's own handoff):
        # a given target for one recipient overrides this file's own computed pick; a recipient
        # with no entry in --assignments still gets the computed fallback, unaffected. ---
        out_3_noassign = tmp_root / "out_3_noassign"
        summary_noassign = build(0, "seed-A", pos_dir_3, recipients_3, tmp_root / "state_3_noassign", out_3_noassign)
        computed_s2 = json.loads((out_3_noassign / "S2.json").read_text())["verification_assignment"]
        computed_s3 = json.loads((out_3_noassign / "S3.json").read_text())["verification_assignment"]
        out_3_assign = tmp_root / "out_3_assign"
        override_target = "C-2"
        summary_assign = build(
            0, "seed-A", pos_dir_3, recipients_3, tmp_root / "state_3_assign", out_3_assign,
            assignments={"S1": override_target},
        )
        given_s1 = json.loads((out_3_assign / "S1.json").read_text())["verification_assignment"]
        given_s2 = json.loads((out_3_assign / "S2.json").read_text())["verification_assignment"]
        given_s3 = json.loads((out_3_assign / "S3.json").read_text())["verification_assignment"]
        if given_s1 != override_target:
            failures.append(f"--assignments: S1 expected override target {override_target!r}, got {given_s1!r}")
        if given_s2 != computed_s2 or given_s3 != computed_s3:
            failures.append(
                "--assignments: a recipient absent from the assignments map should still get "
                f"the computed fallback pick, got S2={given_s2!r} (expected {computed_s2!r}), "
                f"S3={given_s3!r} (expected {computed_s3!r})"
            )
        # A target named for a recipient but absent from claim_pool (stale/invalid) falls back
        # to the computed pick rather than emitting an unknown claim id.
        out_3_badassign = tmp_root / "out_3_badassign"
        build(
            0, "seed-A", pos_dir_3, recipients_3, tmp_root / "state_3_badassign", out_3_badassign,
            assignments={"S1": "C-999999"},
        )
        given_s1_bad = json.loads((out_3_badassign / "S1.json").read_text())["verification_assignment"]
        if given_s1_bad == "C-999999":
            failures.append("--assignments: an out-of-pool target was NOT rejected in favor of the computed fallback")

        # --- INV-O-8 (corpus 2.7): a self-verification must not set entry["verified"]; a genuine
        # non-author verification of the SAME claim must. Positive and negative controls for the
        # aggregate_round-layer half of the same invariant converge.py enforces over full history. ---
        state_inv = tmp_root / "state_invo8"
        out_inv0 = tmp_root / "out_invo8_r0"
        build(0, "seed-A", pos_dir_3, recipients_3, state_inv, out_inv0)
        # A Field's own claims list is per-recipient shuffled (FR-REL-5), so the target is found
        # by its known statement text, never by list position: S1's and S2's fixture claims share
        # this exact text (positions_3/S1.json, S2.json), so both are co-authors of its global id.
        claims_inv0 = json.loads((out_inv0 / "S1.json").read_text())["claims"]
        gid_inv = next(
            c["id"] for c in claims_inv0
            if c["statement"] == "Redis AOF persistence recovers acknowledged writes after a restart"
        )

        pos_dir_inv_self = _write_positions(tmp_root / "pos_invo8_self", {
            "S1": _mk_position(
                1, "thesis", [], agreement_vector={gid_inv: "agree"},
                verifications=[{"target": gid_inv, "method": "execution", "result": "confirmed", "artifact": "self log"}],
            ),
        })
        out_inv_self = tmp_root / "out_invo8_self"
        build(1, "seed-A", pos_dir_inv_self, recipients_3, state_inv, out_inv_self)
        claims_self = json.loads((out_inv_self / "S3.json").read_text())["claims"]
        verified_self = next(c["verified"] for c in claims_self if c["id"] == gid_inv)
        if verified_self != "none":
            failures.append(
                f"INV-O-8 negative control: a self-verification alone set {gid_inv}'s verified to "
                f"{verified_self!r}, expected 'none'"
            )

        pos_dir_inv_other = _write_positions(tmp_root / "pos_invo8_other", {
            "S3": _mk_position(
                2, "thesis", [], agreement_vector={gid_inv: "agree"},
                verifications=[{"target": gid_inv, "method": "execution", "result": "confirmed", "artifact": "independent log"}],
            ),
        })
        out_inv_other = tmp_root / "out_invo8_other"
        build(2, "seed-A", pos_dir_inv_other, recipients_3, state_inv, out_inv_other)
        claims_other = json.loads((out_inv_other / "S2.json").read_text())["claims"]
        verified_other = next(c["verified"] for c in claims_other if c["id"] == gid_inv)
        if verified_other != "confirmed":
            failures.append(
                f"INV-O-8 positive control: a genuine non-author verification failed to confirm "
                f"{gid_inv}, got {verified_other!r}"
            )

    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)

    if failures:
        print("relay.py selftest: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("relay.py selftest: PASS")
    return 0


def main(argv):
    parser = _build_parser()
    args = parser.parse_args(argv[1:])
    if args.command == "build":
        return cmd_build(args)
    if args.command == "selftest":
        return selftest()
    parser.print_usage(sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
