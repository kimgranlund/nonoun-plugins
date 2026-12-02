#!/usr/bin/env python3
"""converge.py verdict | selftest, Council's Convergence Engine (ARC-3, corpus S6/CNV):
a pure function from Position history to a Verdict (ratified-design-rsi C6, C7, C12).

purpose: `converge.py verdict --round R --positions DIR --state DIR [--prev-verdicts DIR]
  [--config run.json] [--phase framing|solving] --out FILE` replays every round's validated
  Positions from 0..R (`--positions DIR/<round>/<participant>.json`, the same on-disk shape the
  conductor persists per design section 3), resolves each Position's locally-authored claim ids
  to global ids via `relay.py`'s own persisted alias table (`--state DIR/relay_state.json`,
  imported and reused, never re-derived -- D2's "one script, two callers" extended to "one
  registry, two readers"), and computes one `schema/verdict.json`-shaped Verdict per requirements
  corpus section 2.6 and design section 7's worked formula (ratified-design-rsi C7: both together
  ARE this file's specification): the agreement matrix, `agreement_rate`, Fleiss' kappa,
  consensus/contested/unverified-load-bearing/refuted/retired/frozen/assumption-candidate sets,
  `stable_rounds`, `open_high_objections`, `role_play`/`unsupported_concession`/`rubber_stamp`
  flags, and next-round verification `assignments`, then assigns exactly one `status` by the
  precedence `budget_exhausted > oscillating > premature > converged > continue` (FR-CNV-2).

  FR-CNV-6 structural guard: this engine never reads `statement`, `thesis`, `because`, or any
  other free-text field for meaning. Enforced structurally, not by convention: `_structural_view`
  is the ONLY function that reads a raw Position file, and it returns a projection carrying
  nothing but ids, enums, numbers, and booleans -- every free-text field is dropped before it
  reaches any computation, not merely redacted in place. `selftest` proves this by mutating every
  free-text field across a full fixture history and asserting the resulting Verdict is
  byte-identical to the unmutated run (a positive control that could not pass if any computation
  secretly depended on the dropped text).

owner: rsi
verified: 2026-09-03
decision-refs: ratified-design-rsi C6, C7, C12, Wave 1 ticket 5 (#320); spec-rsi REQ-C1-04,
  REQ-C1-06, REQ-C1-07 (assignment half); corpus section 2.3 (claim lifecycle), section 2.6
  (predicates), section 3 ARC-3/ARC-8, section 4 S5 FR-VER-1..7, S6 FR-CNV-1..9, section 5.2
  (round protocol), section 7.5 Verdict, section 8 (Engine hard gates), section 10.1 ACC-3,
  ACC-6, ACC-8, ACC-12
invariants: never reads `statement`/`thesis`/`because`/any free-text field for meaning
  (FR-CNV-6) -- proven structurally by `_structural_view`'s drop-not-redact projection, not by
  convention; never alters a claim's verification attribute, only reads Verifications and
  Concessions that already carry one (FR-CNV-3 prohibition #2); a Verification whose participant
  is in its target claim's own cumulative author set is dropped before any fold and counts toward
  no verified status, `role_play` activity, or `rubber_stamp` flag (INV-O-8, corpus 2.7); a Verdict is REFUSED
  (`ConvergenceInvariantError`) rather than emitted if a load-bearing claim in `consensus` is not
  `confirmed` (ARC-3 prohibition #3, checked as a hard runtime assertion independent of the
  formula that is SUPPOSED to make this state unreachable); identical `(Position history, config,
  phase)` inputs on the same `--state` registry produce a byte-identical Verdict on every re-run
  (ACC-8, INV-O-10, FR-CNV-5); every emitted Verdict is self-validated against
  `scripts/schema/verdict.json` via `validate.py` (reused, never a second hand-rolled shape
  check) before this file will write it.

Seven scope-filling decisions this ticket makes that the vendored corpus/design leave underspecified
for a machine implementation, each named here rather than silently assumed (matching relay.py's
own precedent for its OPEN-row substitutions):
(1) `rubber_stamp` (FR-VER-7: "a Verification whose method is reasoning on a claim with an
    executable falsifier"): the Position schema carries no structural "is this falsifier
    executable" flag, and reading `falsifier` text to classify it would violate FR-CNV-6. This
    engine flags EVERY `method == "reasoning"` + `result == "confirmed"` verification as
    `rubber_stamp`, the conservative structurally-blind superset of the corpus's own rule
    (`reasoning` is already the lowest-priority, no-artifact method in ARC-8's own hierarchy, so
    this never wrongly ADMITS a verification the true rule would reject).
(2) `adversary_blocking`: FR-CNV-9 needs to know which participant holds the `adversary`
    posture, but stance/posture is never disclosed to any machine but the Stance Generator and
    the Report (C13, INV-O-1/O-12) and this CLI's inputs carry no stance map. This engine
    computes `adversary_blocking = bool(open_high_objections)` -- the domain-general form of
    the SAME converged-gate corpus section 2.6 already states ("no open high-severity objection
    without resolution"), a strict superset of the narrower Adversary-specific condition, so it
    can never wrongly ALLOW a `converged` status the true FR-CNV-9 rule would block.
(3) `--phase {framing,solving}` is an ADDED flag (not in the ratified-design's own CLI sketch):
    `budget_exhausted` needs a per-phase `R_max` (CFG-2 is phase-keyed) and nothing else on
    this CLI names the phase. Defaults to `solving` (the larger, more common wave-1 phase);
    `council-frame`/`council-solve` (ticket #323) are expected to pass this explicitly once the
    conductor exists.
(4) `unsupported_concession` is evaluated against a claim's verified status AS OF the round
    being computed (R), not strictly the status at the exact round the concession was authored.
    A concession referencing a claim that becomes `refuted` in a LATER round than the concession
    itself is treated as supported once that happens, rather than flagged forever. This is a
    per-round snapshot heuristic; `ledger.py` (ticket #321) performs the authoritative, fully
    historical link-check at Closing (INV-O-6, FR-LED-2).
(5) `assignments` reuses `relay.py`'s own `pick_verification_target` (imported, never
    duplicated) with one correction: this engine's own `authored_by` is CUMULATIVE across the
    full Position history (0..R), where relay.py's per-round fallback only sees claims
    (re-)authored in the CURRENT round's accepted Positions. FR-VER-1 says "a load-bearing claim
    it did not author" -- ever, not just this round -- so this engine is the first place that
    rule is actually enforced correctly; relay.py's own fallback remains a round-0-only
    convenience (see its own header for the handoff, and its new `--assignments` seam).
(6) `agreement_rate` is RAW agreement over load-bearing claims (all non-abstaining active
    participants agree), never gated by verification. Corpus 2.6's own "Converged" definition
    ANDs `agreement_rate >= theta` together with the SEPARATE condition
    `unverified_load_bearing` empty; if verification were already folded into `agreement_rate`,
    "Premature: agreement_rate >= theta ... with zero confirmed verifications" would be
    structurally unreachable (a verification-gated rate can never clear theta while
    verifications are zero). The Verdict's own `consensus` LIST field stays the stricter,
    verification-gated set (all_agree AND confirmed, the "Consensus claim" predicate verbatim)
    -- these are two deliberately distinct quantities the corpus's own wording elides.
(7) INV-O-8 (corpus 2.7: "every Verification is performed by a non-author of the target Claim")
    is enforced as a hard filter in `build_history`: any Verification whose participant is in the
    target claim's own CUMULATIVE `authored_by` set (any round up to and including the round the
    Verification was submitted in, not just that one round) is dropped before folding -- treated
    as though never submitted at all, so it is excluded from `history.verifications_by_round`
    entirely and counts toward no verified status, no `role_play` activity credit, and no
    `rubber_stamp` flag either -- and is logged (never silently) to stderr. `verdict.json`'s own
    `flags` object is closed (`additionalProperties: false`) with no slot for a self-verification
    flag, so a drop is the only structurally-available response short of refusing the whole round,
    which would be out of proportion for one bad Verification among possibly many valid ones this
    same round. Found and fixed after PR review flagged the original fold as unfiltered.
seed is accepted via `--config` (matching INV-O-10's general "pure function of (persisted
inputs, config, seed)" framing, and schema/run.json's own shape) but not consumed by any
computation here: section 7's worked formula has no randomized step (unlike Relay's per-recipient
shuffle, which is the only place seed actually matters).

Usage:
  converge.py verdict --round R --positions DIR --state DIR [--prev-verdicts DIR]
                       [--config run.json] [--phase framing|solving] --out FILE
  converge.py selftest

Exit codes:
  0  verdict written
  1  a fatal condition: bad usage, an unreadable directory, an unresolved claim/objection alias,
     or the engine's own consensus-invariant guard refusing to emit
  2  usage error
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate as validate_mod  # noqa: E402
import relay as relay_mod  # noqa: E402

DEFAULT_THETA = 0.9
DEFAULT_K = 2
DEFAULT_R_MAX = {"framing": 3, "solving": 5}

# FR-CNV-6: the fixed sentinel every dropped free-text field is replaced by. A CONSTANT, not a
# hash of the original text, so the selftest's "mutate every free-text field" control produces a
# byte-identical structural projection regardless of what the mutated text says.
_REDACTED = "<converge-structural-blind>"


class UnknownAliasError(Exception):
    """A Position references a local claim id or objection index this engine cannot resolve to a
    global id via the relay's own persisted alias table (`--state DIR/relay_state.json`). Fatal:
    converge.py never mints or guesses an id, only relay.py does that (ARC-2's own power, not
    ARC-3's)."""


class ConvergenceInvariantError(Exception):
    """Raised when a Verdict about to be emitted would violate ARC-3 prohibition #3: a
    load-bearing claim in `consensus` that is not `confirmed`. This state should be structurally
    unreachable given this file's own formula; the check exists as a hard runtime guard
    independent of that formula, per the deliverable's own "assert the engine refuses"
    requirement."""


# ---------------------------------------------------------------------------
# FR-CNV-6: structural projection. The ONLY function that reads a raw Position.
# ---------------------------------------------------------------------------

def _structural_claim(c):
    return {
        "id": c.get("id"),  # local id (structural, pattern-validated, not prose)
        "confidence": c.get("confidence"),
        "load_bearing": bool(c.get("load_bearing")),
    }


def _structural_objection(o):
    return {"target": o.get("target"), "severity": o.get("severity")}


def _structural_verification(v):
    return {"target": v.get("target"), "method": v.get("method"), "result": v.get("result")}


def _structural_concession(c):
    return {"prior_claim": c.get("prior_claim"), "replaced_by": c.get("replaced_by")}


def _structural_view(raw):
    """Projects a raw, schema-valid Position dict down to exactly the fields this engine is
    permitted to compute over (FR-CNV-6): ids, enums, numbers, booleans. Every free-text field
    (thesis, claims[].statement/falsifier, objections[].statement, concessions[].because,
    verifications[].artifact/reason/needed, what_would_change_my_mind, open_questions,
    abstain_reasons values, round0_contract.tradeoffs/risks) is DROPPED, not redacted in place --
    nothing downstream can accidentally read it because it is simply not present in the returned
    object."""
    return {
        "round": raw.get("round"),
        "claims": [_structural_claim(c) for c in raw.get("claims") or []],
        "agreement_vector": dict(raw.get("agreement_vector") or {}),
        "objections": [_structural_objection(o) for o in raw.get("objections") or []],
        "verifications": [_structural_verification(v) for v in raw.get("verifications") or []],
        "concessions": [_structural_concession(c) for c in raw.get("concessions") or []],
    }


# ---------------------------------------------------------------------------
# Loading: Position history and the relay's persisted alias/claim registry.
# ---------------------------------------------------------------------------

def _load_positions_by_round(positions_dir, max_round):
    """Reads `<positions_dir>/<r>/<participant>.json` for r in 0..max_round. A missing round
    directory is treated as an empty round (no submissions), never an error -- this engine is not
    the place that enforces "no round is skipped" (that is FR-PER-4/ACC-7's own concern, checked
    against the orchestrator, not the Position history reader)."""
    by_round = {}
    root = Path(positions_dir)
    for r in range(max_round + 1):
        round_dir = root / str(r)
        positions = {}
        if round_dir.is_dir():
            for path in sorted(round_dir.glob("*.json")):
                raw = json.loads(path.read_text())
                positions[path.stem] = _structural_view(raw)
        by_round[r] = positions
    return by_round


def load_relay_state(state_dir):
    """Reuses relay.py's own load_state (never a second implementation of the same persisted
    shape)."""
    return relay_mod.load_state(state_dir)


def _resolve_claim_alias(state, pid, local_id, round_):
    key = f"{pid}|{local_id}|{round_}"
    aliases = state.get("aliases", {})
    if key not in aliases:
        raise UnknownAliasError(
            f"no persisted global-claim alias for participant={pid!r} local_id={local_id!r} "
            f"round={round_}; relay.py must process this round before converge.py can"
        )
    return aliases[key]


def _resolve_objection_alias(state, pid, index, round_):
    key = f"obj|{pid}|{index}|{round_}"
    aliases = state.get("aliases", {})
    if key not in aliases:
        raise UnknownAliasError(
            f"no persisted global-objection alias for participant={pid!r} index={index} "
            f"round={round_}; relay.py must process this round before converge.py can"
        )
    return aliases[key]


# ---------------------------------------------------------------------------
# Sort keys (mirrors relay.py's own _claim_num convention, kept local and
# intentionally identical rather than importing a private helper across files).
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Chronological replay: builds every per-round snapshot this engine needs.
# ---------------------------------------------------------------------------

class History:
    def __init__(self):
        self.authored_by = {}                # gid -> set(pid), cumulative 0..R
        self.agreement_matrix_by_round = {}   # r -> {gid: {pid: vote}}
        self.verified_status_by_round = {}    # r -> {gid: status}, snapshot AFTER round r
        self.concessions_by_round = {}        # r -> [{pid, prior_claim, replaced_by}]
        self.verifications_by_round = {}      # r -> [{pid, target, method, result}]
        self.objections_all = []              # [{oid, target, severity, round, pid}]
        self.active_by_round = {}             # r -> sorted [pid]


def build_history(positions_by_round, state, max_round):
    history = History()
    verified_status = {}  # running, sticky-refuted (FR-VER-5)

    for r in range(max_round + 1):
        positions = positions_by_round.get(r, {})
        history.active_by_round[r] = sorted(positions.keys())
        matrix = {}
        concessions = []
        verifications = []

        for pid in sorted(positions.keys()):
            pos = positions[pid]

            for c in pos["claims"]:
                gid = _resolve_claim_alias(state, pid, c["id"], r)
                history.authored_by.setdefault(gid, set()).add(pid)

            for gid, vote in pos["agreement_vector"].items():
                matrix.setdefault(gid, {})[pid] = vote

            for i, o in enumerate(pos["objections"]):
                oid = _resolve_objection_alias(state, pid, i, r)
                history.objections_all.append({
                    "oid": oid, "target": o["target"], "severity": o["severity"],
                    "round": r, "pid": pid,
                })

            for v in pos["verifications"]:
                verifications.append({
                    "pid": pid, "target": v["target"], "method": v["method"], "result": v["result"],
                })

            for c in pos["concessions"]:
                concessions.append({
                    "pid": pid, "prior_claim": c["prior_claim"], "replaced_by": c["replaced_by"],
                })

        # INV-O-8 (corpus 2.7): every Verification must be by a non-author of its target claim.
        # A self-verification is dropped here -- treated as though never submitted at all, not
        # merely excluded from the confirming tally the way FR-VER-7's rubber-stamp exclusion is
        # -- so it counts toward no verified status, no role_play activity credit, and no
        # rubber_stamp flag either (decision 7). Checked against the CUMULATIVE authored_by, which
        # is already complete for this round: every round-r claim was folded into it in the
        # per-pid loop above, before this filter runs.
        kept_verifications = []
        for v in verifications:
            if v["pid"] in history.authored_by.get(v["target"], set()):
                print(
                    f"converge.py: WARN dropped self-verification: participant={v['pid']!r} "
                    f"verified its own claim {v['target']!r} at round={r} (INV-O-8)",
                    file=sys.stderr,
                )
                continue
            kept_verifications.append(v)
        verifications = kept_verifications

        # Fold this round's verifications into the running per-claim verified status
        # (FR-VER-3 method-priority tie-break; FR-VER-5 sticky refuted; FR-VER-7 rubber-stamp
        # exclusion of reasoning+confirmed from the confirming tally). Mirrors relay.py's own
        # aggregate_round fold, extended with the rubber-stamp exclusion relay.py does not need.
        by_claim = {}
        for v in verifications:
            by_claim.setdefault(v["target"], []).append((v["method"], v["result"]))
        for gid, entries in by_claim.items():
            current = verified_status.get(gid, "none")
            if current == "refuted":
                continue  # FR-VER-5: never revived
            eligible = [(m, res) for m, res in entries if not (m == "reasoning" and res == "confirmed")]
            if not eligible:
                continue  # only rubber-stamped entries this round; status unchanged
            top_method = min((m for m, _r in eligible), key=lambda m: relay_mod.METHOD_PRIORITY.index(m))
            results_at_top = {res for m, res in eligible if m == top_method}
            verified_status[gid] = "contested" if len(results_at_top) > 1 else next(iter(results_at_top))

        history.agreement_matrix_by_round[r] = matrix
        history.verified_status_by_round[r] = dict(verified_status)
        history.concessions_by_round[r] = concessions
        history.verifications_by_round[r] = verifications

    return history


# ---------------------------------------------------------------------------
# Per-round derived predicates.
# ---------------------------------------------------------------------------

def _votable(gid, round_, claim_registry):
    """A claim is votable at round r if it was minted strictly before r -- round 0 is
    independent research with no Field, so nothing is votable there (design section 6 step 2)."""
    entry = claim_registry.get(gid)
    if entry is None:
        return False
    return entry.get("minted_round", 0) < round_


def _agree_counts(matrix_for_claim):
    agree = sum(1 for v in matrix_for_claim.values() if v == "agree")
    disagree = sum(1 for v in matrix_for_claim.values() if v == "disagree")
    return agree, disagree


def _all_agree(matrix_for_claim):
    agree, disagree = _agree_counts(matrix_for_claim)
    return agree > 0 and disagree == 0


def consensus_membership_at(round_, history, claim_registry):
    """{gid} in consensus at exactly `round_`: votable, all non-abstaining active participants
    agree, and verified == confirmed (corpus 2.6's Consensus claim definition)."""
    matrix = history.agreement_matrix_by_round.get(round_, {})
    verified = history.verified_status_by_round.get(round_, {})
    members = set()
    for gid in claim_registry:
        if not _votable(gid, round_, claim_registry):
            continue
        claim_votes = matrix.get(gid, {})
        if _all_agree(claim_votes) and verified.get(gid) == "confirmed":
            members.add(gid)
    return members


def _support_bucket(count, n):
    if n <= 0 or count <= 0:
        return "none"
    fraction = count / n
    if fraction >= 1.0:
        return "all"
    if fraction >= 0.5:
        return "most"
    return "some"


# ---------------------------------------------------------------------------
# Fleiss' kappa (design section 7's worked formula, over votable claims at `round_`).
# ---------------------------------------------------------------------------

def fleiss_kappa(round_, history, claim_registry, active_participants):
    n = len(active_participants)
    votable_ids = sorted(
        (gid for gid in claim_registry if _votable(gid, round_, claim_registry)), key=_claim_num
    )
    N = len(votable_ids)
    if N == 0 or n < 2:
        return 0.0

    matrix = history.agreement_matrix_by_round.get(round_, {})
    categories = ("agree", "disagree", "abstain")
    p_i_sum = 0.0
    category_totals = {c: 0 for c in categories}

    for gid in votable_ids:
        votes = matrix.get(gid, {})
        counts = {c: 0 for c in categories}
        for pid in active_participants:
            vote = votes.get(pid, "abstain")  # a missing vote defaults to abstain, never a crash
            counts[vote if vote in counts else "abstain"] += 1
        for c in categories:
            category_totals[c] += counts[c]
        p_i = (sum(v * v for v in counts.values()) - n) / (n * (n - 1))
        p_i_sum += p_i

    p_bar = p_i_sum / N
    p_e_bar = sum((total / (N * n)) ** 2 for total in category_totals.values())
    denom = 1 - p_e_bar
    if denom == 0:
        return 0.0
    return (p_bar - p_e_bar) / denom


# ---------------------------------------------------------------------------
# compute_verdict: assembles every Verdict field from the replayed History.
# ---------------------------------------------------------------------------

def compute_verdict(round_, positions_by_round, state, config=None, phase="solving"):
    config = config or {}
    theta = config.get("theta", DEFAULT_THETA)
    k = config.get("k", DEFAULT_K)
    r_max_cfg = config.get("r_max", DEFAULT_R_MAX)
    r_max = r_max_cfg.get(phase) if isinstance(r_max_cfg, dict) else None

    claim_registry = state.get("claims", {})
    load_bearing_ids = {gid for gid, e in claim_registry.items() if e.get("load_bearing")}

    history = build_history(positions_by_round, state, round_)
    active_participants = history.active_by_round.get(round_, [])
    verified_final = history.verified_status_by_round.get(round_, {})

    # --- retired: claims formally superseded by a valid concession, folded to a fixed point
    # (a supersession chain may be multi-hop; small n/history makes a simple worklist cheap). ---
    retired = set()
    changed = True
    while changed:
        changed = False
        for r in range(round_ + 1):
            for c in history.concessions_by_round.get(r, []):
                prior = c["prior_claim"]
                if prior in retired:
                    continue
                if verified_final.get(prior) == "refuted" or prior in retired:
                    retired.add(prior)
                    changed = True

    # --- refuted, contested (verification half) ---
    refuted = {gid for gid, status in verified_final.items() if status == "refuted"}
    contested_verified = {gid for gid, status in verified_final.items() if status == "contested"}

    # --- consensus / contested (agreement half) / assumption_candidates, at round_ only ---
    consensus = consensus_membership_at(round_, history, claim_registry)
    matrix_r = history.agreement_matrix_by_round.get(round_, {})
    contested_agreement = set()
    assumption_candidates = set()
    for gid in claim_registry:
        if not _votable(gid, round_, claim_registry):
            continue
        agree_n, disagree_n = _agree_counts(matrix_r.get(gid, {}))
        if agree_n > 0 and disagree_n > 0:
            contested_agreement.add(gid)
        if (
            gid in load_bearing_ids
            and _all_agree(matrix_r.get(gid, {}))
            and verified_final.get(gid) not in ("confirmed", "refuted")
        ):
            assumption_candidates.add(gid)
    contested = contested_agreement | contested_verified

    unverified_load_bearing = {
        gid for gid in load_bearing_ids if verified_final.get(gid) not in ("confirmed", "refuted")
    }

    # --- oscillating / frozen: consensus-membership flip count per load-bearing claim ---
    oscillating_ids = set()
    for gid in load_bearing_ids:
        entry = claim_registry.get(gid, {})
        mint = entry.get("minted_round", 0)
        prev_member = False  # baseline: not a member at/before its own mint round
        flips = 0
        for r in range(mint + 1, round_ + 1):
            member = gid in consensus_membership_at(r, history, claim_registry)
            if member != prev_member:
                flips += 1
            prev_member = member
        if flips >= 2:
            oscillating_ids.add(gid)
    frozen = sorted(oscillating_ids, key=_claim_num)

    # --- open_high_objections / adversary_blocking ---
    open_high = sorted(
        {
            o["oid"] for o in history.objections_all
            if o["severity"] == "high"
            and o["target"] not in retired
            and verified_final.get(o["target"]) not in ("confirmed", "refuted")
        },
        key=_obj_num,
    )
    adversary_blocking = bool(open_high)

    # --- agreement_rate, fleiss_kappa ---
    # agreement_rate is RAW agreement (all non-abstaining active participants agree), NOT gated
    # by verification -- corpus 2.6's own "Converged" definition ANDs agreement_rate >= theta
    # together with the SEPARATE condition unverified_load_bearing empty, so verification cannot
    # already be baked into agreement_rate or "Premature: agreement_rate >= theta ... with zero
    # confirmed verifications" would be structurally unreachable (a verification-gated rate can
    # never be >= theta while verifications are zero). The schema's own `consensus` LIST field
    # stays the stricter, verification-gated set (all_agree AND confirmed) per the "Consensus
    # claim" predicate -- these are two different, deliberately distinct quantities.
    raw_agree_load_bearing = {
        gid for gid in load_bearing_ids
        if _votable(gid, round_, claim_registry) and _all_agree(matrix_r.get(gid, {}))
    }
    agreement_rate = (
        len(raw_agree_load_bearing) / len(load_bearing_ids) if load_bearing_ids else 0.0
    )
    kappa = fleiss_kappa(round_, history, claim_registry, active_participants)

    # --- stable_rounds: trailing run of consecutive rounds with unchanged agreement vectors,
    # per every participant active in BOTH rounds of a compared pair (design section 7). ---
    stable_rounds = 0
    r = round_
    while r >= 1:
        active_r = set(history.active_by_round.get(r, []))
        active_prev = set(history.active_by_round.get(r - 1, []))
        if active_r != active_prev or not active_r:
            break
        matrix_curr = history.agreement_matrix_by_round.get(r, {})
        matrix_prev = history.agreement_matrix_by_round.get(r - 1, {})
        same = True
        for pid in active_r:
            vec_curr = {gid: votes[pid] for gid, votes in matrix_curr.items() if pid in votes}
            vec_prev = {gid: votes[pid] for gid, votes in matrix_prev.items() if pid in votes}
            if vec_curr != vec_prev:
                same = False
                break
        if not same:
            break
        stable_rounds += 1
        r -= 1

    # --- flags: role_play, unsupported_concession, rubber_stamp (round_-scoped) ---
    role_play = []
    if round_ >= 3:
        window = [round_ - 2, round_ - 1, round_]
        for pid in active_participants:
            concession_n = sum(
                1 for r in window for c in history.concessions_by_round.get(r, []) if c["pid"] == pid
            )
            confirmed_n = sum(
                1 for r in window for v in history.verifications_by_round.get(r, [])
                if v["pid"] == pid and v["result"] == "confirmed"
            )
            upheld_n = sum(
                1 for r in window for o in history.objections_all
                if o["pid"] == pid and o["round"] == r and verified_final.get(o["target"]) == "refuted"
            )
            if concession_n == 0 and confirmed_n == 0 and upheld_n == 0:
                role_play.append(pid)
    role_play = sorted(role_play)

    unsupported_concession = []
    for c in history.concessions_by_round.get(round_, []):
        prior = c["prior_claim"]
        supported = verified_final.get(prior) == "refuted" or prior in retired
        if not supported:
            unsupported_concession.append({"participant_id": c["pid"], "claim": prior})
    unsupported_concession = sorted(
        unsupported_concession, key=lambda x: (x["participant_id"], _claim_num(x["claim"]))
    )

    rubber_stamp = []
    for v in history.verifications_by_round.get(round_, []):
        if v["method"] == "reasoning" and v["result"] == "confirmed":
            rubber_stamp.append({"participant_id": v["pid"], "claim": v["target"]})
    rubber_stamp = sorted(rubber_stamp, key=lambda x: (x["participant_id"], _claim_num(x["claim"])))

    # --- assignments: next round's verification target per active participant, reusing
    # relay.py's own pick_verification_target (FR-VER-1), CUMULATIVE authored_by (decision 5). ---
    claim_pool = {}
    for gid, entry in claim_registry.items():
        agree_n, _ = _agree_counts(matrix_r.get(gid, {}))
        support_n = len(history.authored_by.get(gid, set()) | {
            pid for pid, vote in matrix_r.get(gid, {}).items() if vote == "agree"
        })
        claim_pool[gid] = {
            "id": gid,
            "support": _support_bucket(support_n, max(len(active_participants), 1)),
            "verified": verified_final.get(gid, "none"),
        }
    assignments = {}
    if claim_pool:
        for pid in active_participants:
            target = relay_mod.pick_verification_target(
                claim_pool, pid, history.authored_by, load_bearing_ids
            )
            if target is not None:
                assignments[pid] = target

    # --- status precedence: budget_exhausted > oscillating > premature > converged > continue ---
    is_budget_exhausted = r_max is not None and round_ >= r_max
    is_oscillating = bool(oscillating_ids)
    total_confirmed_this_round = sum(
        1 for v in history.verifications_by_round.get(round_, []) if v["result"] == "confirmed"
    )
    is_premature = agreement_rate >= theta and round_ <= 1 and total_confirmed_this_round == 0
    is_converged = (
        agreement_rate >= theta
        and not adversary_blocking
        and not unverified_load_bearing
        and stable_rounds >= k
    )
    if is_budget_exhausted:
        status = "budget_exhausted"
    elif is_oscillating:
        status = "oscillating"
    elif is_premature:
        status = "premature"
    elif is_converged:
        status = "converged"
    else:
        status = "continue"

    verdict = {
        "round": round_,
        "agreement_rate": round(agreement_rate, 6),
        "fleiss_kappa": round(kappa, 6),
        "consensus": sorted(consensus, key=_claim_num),
        "contested": sorted(contested, key=_claim_num),
        "unverified_load_bearing": sorted(unverified_load_bearing, key=_claim_num),
        "refuted": sorted(refuted, key=_claim_num),
        "retired": sorted(retired, key=_claim_num),
        "frozen": frozen,
        "assumption_candidates": sorted(assumption_candidates, key=_claim_num),
        "open_high_objections": open_high,
        "adversary_blocking": adversary_blocking,
        "stable_rounds": stable_rounds,
        "status": status,
        "flags": {
            "role_play": role_play,
            "unsupported_concession": unsupported_concession,
            "rubber_stamp": rubber_stamp,
        },
        "assignments": assignments,
    }

    findings = validate_mod.validate_kind("verdict", verdict)
    if findings:
        raise RuntimeError(f"converge.py built a Verdict that fails verdict.json: {findings}")

    _assert_no_illegal_consensus(verdict["consensus"], load_bearing_ids, verified_final)

    return verdict


def _assert_no_illegal_consensus(consensus_ids, load_bearing_ids, verified_status):
    """ARC-3 prohibition #3, checked as a hard runtime guard independent of the formula that is
    supposed to make this state unreachable (the deliverable's own "assert the engine refuses").
    """
    for gid in consensus_ids:
        if gid in load_bearing_ids and verified_status.get(gid) != "confirmed":
            raise ConvergenceInvariantError(
                f"refusing to emit a Verdict: load-bearing claim {gid!r} is in consensus but its "
                f"verified status is {verified_status.get(gid)!r}, not 'confirmed' (ARC-3 "
                "prohibition #3)"
            )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def cmd_verdict(args):
    try:
        state = load_relay_state(args.state)
        positions_by_round = _load_positions_by_round(args.positions, args.round)
        config = None
        if args.config:
            config = json.loads(Path(args.config).read_text()).get("config", {})
        verdict = compute_verdict(args.round, positions_by_round, state, config, args.phase)
    except (UnknownAliasError, ConvergenceInvariantError, RuntimeError, ValueError) as exc:
        print(f"converge.py: FATAL {exc}", file=sys.stderr)
        return 1

    if args.prev_verdicts:
        _cross_check_prev_verdicts(args.prev_verdicts, args.round, positions_by_round, state, args.phase)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(verdict, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"round": args.round, "status": verdict["status"], "out": str(out_path)}, indent=2))
    return 0


def _cross_check_prev_verdicts(prev_verdicts_dir, round_, positions_by_round, state, phase):
    """Advisory-only, per the module header's own determinism law (Position history + config +
    seed alone, not prior Verdicts, per AC-C1-04): recomputes each earlier round's Verdict from
    the SAME Position history this call already has and warns (never fails) on any mismatch
    against a persisted prior Verdict file `<r>.json`."""
    root = Path(prev_verdicts_dir)
    if not root.is_dir():
        return
    for path in sorted(root.glob("*.json")):
        try:
            r = int(path.stem)
        except ValueError:
            continue
        if r >= round_:
            continue
        try:
            persisted = json.loads(path.read_text())
            recomputed = compute_verdict(r, positions_by_round, state, None, phase)
        except Exception as exc:
            print(f"converge.py: WARN could not cross-check prev-verdict round {r}: {exc}", file=sys.stderr)
            continue
        if recomputed.get("status") != persisted.get("status"):
            print(
                f"converge.py: WARN prev-verdict round {r} status {persisted.get('status')!r} "
                f"disagrees with recomputed {recomputed.get('status')!r}",
                file=sys.stderr,
            )


def _build_parser():
    parser = argparse.ArgumentParser(prog="converge.py")
    sub = parser.add_subparsers(dest="command")

    verdict_p = sub.add_parser("verdict")
    verdict_p.add_argument("--round", type=int, required=True)
    verdict_p.add_argument("--positions", required=True)
    verdict_p.add_argument("--state", required=True)
    verdict_p.add_argument("--prev-verdicts", default=None)
    verdict_p.add_argument("--config", default=None)
    verdict_p.add_argument("--phase", choices=["framing", "solving"], default="solving")
    verdict_p.add_argument("--out", required=True)

    sub.add_parser("selftest")
    return parser


def main(argv):
    parser = _build_parser()
    args = parser.parse_args(argv[1:])
    if args.command == "verdict":
        return cmd_verdict(args)
    if args.command == "selftest":
        return selftest()
    parser.print_usage(sys.stderr)
    return 2


# ---------------------------------------------------------------------------
# selftest (see plugins/rsi/scripts/fixtures/converge/ for the checked-in base histories)
# ---------------------------------------------------------------------------

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures" / "converge"


def _mk_position(round_, claims=None, agreement_vector=None, objections=None,
                  verifications=None, concessions=None):
    return {
        "round": round_,
        "thesis": "A thesis.",
        "claims": claims or [],
        "agreement_vector": agreement_vector or {},
        "abstain_reasons": {},
        "objections": objections or [],
        "verifications": verifications or [],
        "concessions": concessions or [],
        "what_would_change_my_mind": [],
        "open_questions": [],
    }


def _claim(local_id, statement="A claim statement.", falsifier="A falsifier.", load_bearing=True):
    return {
        "id": local_id, "statement": statement, "confidence": 0.7,
        "evidence": [{"kind": "derivation", "ref": "reasoning", "captured_at": "2026-09-03"}],
        "falsifier": falsifier, "load_bearing": load_bearing,
    }


def _run_relay_rounds(positions_by_round, recipients, state_dir, out_root, seed="seed-A"):
    """Drives relay.py's own build() across every round in order, exactly as a real conductor
    would, so the persisted alias table converge.py reads is always genuinely relay-produced
    (never a hand-crafted state.json that could drift from relay's real behavior)."""
    for r in sorted(positions_by_round.keys()):
        pos_dir = Path(out_root) / "raw_positions" / str(r)
        pos_dir.mkdir(parents=True, exist_ok=True)
        for pid, pos in positions_by_round[r].items():
            (pos_dir / f"{pid}.json").write_text(json.dumps(pos))
        relay_mod.build(r, seed, pos_dir, recipients, state_dir, Path(out_root) / "fields" / str(r))


def _load_fixture_history(name, max_round):
    """Reads a checked-in Position history under fixtures/converge/<name>/<round>/<participant>.json
    into {round: {pid: raw_position_dict}}, mirroring relay.py's own _load_fixture_set convention.
    Also returns the sorted recipient list (from round 0's own files)."""
    root = FIXTURES_DIR / name
    by_round = {}
    for r in range(max_round + 1):
        d = root / str(r)
        by_round[r] = {p.stem: json.loads(p.read_text()) for p in sorted(d.glob("*.json"))}
    recipients = sorted(by_round[0].keys())
    return recipients, by_round


def _base_scenario(n):
    """n participants (P1..Pn), round 0 each authors one claim (P1's and P2's claims are
    text-identical so relay dedupes them -- reusing the shape of fixtures/relay/positions_3/5),
    round 1 everyone agrees on every claim and one non-author confirms each by execution, round 2
    and round 3 repeat the identical agreement vector (driving stable_rounds to >= k=2 by round
    3). Returns (positions_by_round, recipients)."""
    recipients = [f"P{i}" for i in range(1, n + 1)]
    round0 = {}
    distinct_words = ["alpha", "bravo", "charlie", "delta", "echo", "foxtrot", "golf", "hotel", "india"]
    for i, pid in enumerate(recipients, start=1):
        stmt = "Claim A shared text" if i <= 2 else f"Claim distinct topic {distinct_words[i - 1]}"
        round0[pid] = _mk_position(0, claims=[_claim("local-1", statement=stmt)])
    return recipients, round0


def selftest():
    import shutil
    import tempfile

    failures = []
    tmp_root = Path(tempfile.mkdtemp(prefix="converge_selftest_"))
    try:
        # --- Positive + converged fixture: 3 participants, 4 rounds (0..3), read from the
        # checked-in fixtures/converge/base_3/ Position history (deliverable #3). ---
        recipients3, positions3 = _load_fixture_history("base_3", 3)
        state3 = tmp_root / "state3"
        out3 = tmp_root / "out3"
        _run_relay_rounds(positions3, recipients3, state3, out3)
        registry3 = load_relay_state(state3)["claims"]
        gids3 = sorted(registry3.keys(), key=_claim_num)
        if len(gids3) != 2:
            failures.append(f"base-3 scenario: expected 2 global claims after dedupe, got {gids3}")

        v1 = compute_verdict(1, positions3, load_relay_state(state3))
        if v1["status"] not in ("continue",):
            failures.append(f"round1 (not yet stable) expected status continue, got {v1['status']!r}")
        v3 = compute_verdict(3, positions3, load_relay_state(state3))
        if v3["status"] != "converged":
            failures.append(f"round3 expected status converged, got {v3['status']!r} (verdict={v3})")
        if v3["stable_rounds"] < DEFAULT_K:
            failures.append(f"round3 expected stable_rounds >= {DEFAULT_K}, got {v3['stable_rounds']}")
        if v3["unverified_load_bearing"]:
            failures.append(f"round3 expected no unverified load-bearing claims, got {v3['unverified_load_bearing']}")

        # --- Positive: 5 participants, read from fixtures/converge/base_5/ ---
        recipients5, positions5 = _load_fixture_history("base_5", 3)
        state5 = tmp_root / "state5"
        out5 = tmp_root / "out5"
        _run_relay_rounds(positions5, recipients5, state5, out5)
        v5_3 = compute_verdict(3, positions5, load_relay_state(state5))
        if v5_3["status"] != "converged":
            failures.append(f"5-participant round3 expected converged, got {v5_3['status']!r}")

        # --- Determinism (ACC-8): identical inputs -> byte-identical Verdict, twice ---
        state3 = tmp_root / "state3"  # already-built persisted registry
        v3_again_a = compute_verdict(3, positions3, load_relay_state(state3))
        v3_again_b = compute_verdict(3, positions3, load_relay_state(state3))
        blob_a = json.dumps(v3_again_a, indent=2, sort_keys=True)
        blob_b = json.dumps(v3_again_b, indent=2, sort_keys=True)
        if blob_a != blob_b:
            failures.append("determinism: two independent recomputations of round3 are not byte-identical")
        if blob_a != json.dumps(v3, indent=2, sort_keys=True):
            failures.append("determinism: recomputed round3 Verdict differs from the original")

        # --- ACC-3 premature: high agreement at r<=1, zero verifications -> premature, never converged ---
        recipients_p, round0_p = _base_scenario(3)
        # collapse round 0 to a single shared claim (all three identical text -> one global id)
        round0_p = {pid: _mk_position(0, claims=[_claim("local-1", statement="Shared premature claim")])
                    for pid in recipients_p}
        state_p = tmp_root / "state_premature"
        out_p = tmp_root / "out_premature"
        positions_p = {0: round0_p}
        _run_relay_rounds(positions_p, recipients_p, state_p, out_p)
        gid_p = sorted(load_relay_state(state_p)["claims"].keys())[0]
        round1_p = {
            pid: _mk_position(1, agreement_vector={gid_p: "agree"}, verifications=[])
            for pid in recipients_p
        }
        positions_p[1] = round1_p
        _run_relay_rounds({1: round1_p}, recipients_p, state_p, out_p)
        v_premature = compute_verdict(1, positions_p, load_relay_state(state_p))
        if v_premature["status"] != "premature":
            failures.append(f"ACC-3: expected status premature, got {v_premature['status']!r} (verdict={v_premature})")

        # --- Oscillating: a load-bearing claim's consensus membership flips >= 2 times ---
        recipients_o, _ = _base_scenario(3)
        # Only recipients_o[0] authors the claim, leaving the other two free to verify it as
        # non-authors (INV-O-8: a self-verification from the sole author would be dropped).
        round0_o = {recipients_o[0]: _mk_position(0, claims=[_claim("local-1", statement="Oscillation claim")])}
        state_o = tmp_root / "state_osc"
        out_o = tmp_root / "out_osc"
        positions_o = {0: round0_o}
        _run_relay_rounds(positions_o, recipients_o, state_o, out_o)
        gid_o = sorted(load_relay_state(state_o)["claims"].keys())[0]
        # round1: all agree + one NON-AUTHOR confirms -> consensus True (flip #1)
        round1_o = {}
        for i, pid in enumerate(recipients_o):
            verifications = [{"target": gid_o, "method": "execution", "result": "confirmed", "artifact": "log"}] if i == 1 else []
            round1_o[pid] = _mk_position(1, agreement_vector={gid_o: "agree"}, verifications=verifications)
        positions_o[1] = round1_o
        _run_relay_rounds({1: round1_o}, recipients_o, state_o, out_o)
        # round2: one participant disagrees -> not all_agree -> consensus False (flip #2)
        round2_o = {
            pid: _mk_position(2, agreement_vector={gid_o: "disagree" if pid == recipients_o[0] else "agree"})
            for pid in recipients_o
        }
        positions_o[2] = round2_o
        _run_relay_rounds({2: round2_o}, recipients_o, state_o, out_o)
        # round3: back to all agree -> consensus True (flip #3) -> oscillating >= 2
        round3_o = {pid: _mk_position(3, agreement_vector={gid_o: "agree"}) for pid in recipients_o}
        positions_o[3] = round3_o
        _run_relay_rounds({3: round3_o}, recipients_o, state_o, out_o)
        v_osc = compute_verdict(3, positions_o, load_relay_state(state_o))
        if v_osc["status"] != "oscillating":
            failures.append(f"oscillating: expected status oscillating, got {v_osc['status']!r} (verdict={v_osc})")
        if gid_o not in v_osc["frozen"]:
            failures.append(f"oscillating: expected {gid_o} in frozen, got {v_osc['frozen']}")

        # --- budget_exhausted precedence: an otherwise-converged round, r_max reached ---
        cfg = {"theta": DEFAULT_THETA, "k": DEFAULT_K, "r_max": {"framing": 3, "solving": 3}}
        v_budget = compute_verdict(3, positions3, load_relay_state(state3), config=cfg, phase="solving")
        if v_budget["status"] != "budget_exhausted":
            failures.append(f"budget precedence: expected budget_exhausted, got {v_budget['status']!r} despite an otherwise-converged round")

        # --- role_play: static participant across rounds 1,2,3 flagged; NOT flagged at round 2 ---
        recipients_rp, _ = _base_scenario(3)
        # Own loop variable (idx), never the oscillating scenario's leaked `i`: a dict
        # comprehension has its own scope for a name it binds itself, but a name it only READS
        # (the old `{i}` here) still resolves to the enclosing function scope, where the earlier
        # `for i, pid in enumerate(recipients_o):` loop above left `i` stuck at its last value.
        # That collapsed all three round-0 claims to identical text, which relay.py's dedupe then
        # merged into ONE global claim instead of three, silently narrowing this scenario's own
        # per-participant verification-target assignment below.
        round0_rp = {pid: _mk_position(0, claims=[_claim("local-1", statement=f"claim number {idx} independent topic")])
                     for idx, pid in enumerate(recipients_rp, start=1)}
        state_rp = tmp_root / "state_roleplay"
        out_rp = tmp_root / "out_roleplay"
        positions_rp = {0: round0_rp}
        _run_relay_rounds(positions_rp, recipients_rp, state_rp, out_rp)
        gids_rp = sorted(load_relay_state(state_rp)["claims"].keys(), key=_claim_num)
        if len(gids_rp) != 3:
            failures.append(f"role_play: expected 3 distinct global claims from round0, got {gids_rp}")
        static_pid = recipients_rp[-1]
        for r in (1, 2, 3):
            round_positions = {}
            for pid in recipients_rp:
                if pid == static_pid:
                    # zero concessions, zero confirmed verifications, zero upheld objections
                    round_positions[pid] = _mk_position(r, agreement_vector={g: "abstain" for g in gids_rp})
                    round_positions[pid]["abstain_reasons"] = {g: "unsure" for g in gids_rp}
                else:
                    my_idx = recipients_rp.index(pid)
                    # +1 offset, never my_idx alone: round0_rp assigns claim gids_rp[i] to
                    # recipients_rp[i] (verified live: P1 authors C-1, P2 authors C-2, P3/static
                    # authors C-3), so an unoffset index always names the verifier's OWN claim --
                    # a self-verification INV-O-8 drops before any fold, which would leave this
                    # scenario's non-static participants with zero ENGINE-VISIBLE activity despite
                    # a nonempty raw submission. The offset targets a different participant's
                    # claim, non-self by construction for every pid in this fixture.
                    target = gids_rp[(my_idx + 1) % len(gids_rp)]
                    round_positions[pid] = _mk_position(
                        r,
                        agreement_vector={g: "agree" for g in gids_rp},
                        verifications=[{"target": target, "method": "execution", "result": "confirmed", "artifact": "log"}],
                    )
            # Non-vacuous per checks-that-bite: every non-static participant actually submits a
            # verification attempt each round (the dead `or True` this scenario used to carry
            # masked a condition that, once live, was always False -- zero attempts, ever) AND the
            # engine actually KEEPS it rather than silently dropping it as a self-verification
            # (INV-O-8) -- checked against build_history's own post-filter
            # verifications_by_round, never by re-deriving authorship a second way.
            for pid in recipients_rp:
                if pid == static_pid:
                    continue
                verifs_len = len(round_positions[pid].get("verifications") or [])
                if verifs_len == 0:
                    failures.append(f"role_play: {pid} submitted zero verifications at round {r}, expected >0")
            positions_rp[r] = round_positions
            _run_relay_rounds({r: round_positions}, recipients_rp, state_rp, out_rp)
            history_rp_r = build_history(positions_rp, load_relay_state(state_rp), r)
            kept_pids_r = {v["pid"] for v in history_rp_r.verifications_by_round.get(r, [])}
            for pid in recipients_rp:
                if pid == static_pid:
                    continue
                if pid not in kept_pids_r:
                    failures.append(
                        f"role_play: {pid}'s round {r} verification was DROPPED by the engine "
                        f"(expected a legitimate non-self verification to survive INV-O-8), "
                        f"kept={sorted(kept_pids_r)}"
                    )
        v_rp2 = compute_verdict(2, positions_rp, load_relay_state(state_rp))
        if static_pid in v_rp2["flags"]["role_play"]:
            failures.append(f"role_play: {static_pid} flagged at round 2, expected NOT flagged (only 2 static rounds)")
        v_rp3 = compute_verdict(3, positions_rp, load_relay_state(state_rp))
        if static_pid not in v_rp3["flags"]["role_play"]:
            failures.append(f"role_play: {static_pid} NOT flagged at round 3, expected flagged (ACC-12, verdict={v_rp3})")

        # --- unsupported_concession: concession references a claim that never changed status ---
        recipients_uc, _ = _base_scenario(3)
        round0_uc = {pid: _mk_position(0, claims=[_claim(f"local-{i}", statement=f"claim number {i} independent topic")])
                     for i, pid in enumerate(recipients_uc, start=1)}
        state_uc = tmp_root / "state_unsupported"
        out_uc = tmp_root / "out_unsupported"
        positions_uc = {0: round0_uc}
        _run_relay_rounds(positions_uc, recipients_uc, state_uc, out_uc)
        gids_uc = sorted(load_relay_state(state_uc)["claims"].keys(), key=_claim_num)
        prior_gid, other_gid = gids_uc[0], gids_uc[1]
        round1_uc = {
            recipients_uc[0]: _mk_position(
                1,
                agreement_vector={g: "agree" for g in gids_uc},
                concessions=[{"prior_claim": prior_gid, "replaced_by": other_gid, "because": "changed my mind", "evidence": []}],
            )
        }
        for pid in recipients_uc[1:]:
            round1_uc[pid] = _mk_position(1, agreement_vector={g: "agree" for g in gids_uc})
        positions_uc[1] = round1_uc
        _run_relay_rounds({1: round1_uc}, recipients_uc, state_uc, out_uc)
        v_uc = compute_verdict(1, positions_uc, load_relay_state(state_uc))
        expected_flag = {"participant_id": recipients_uc[0], "claim": prior_gid}
        if expected_flag not in v_uc["flags"]["unsupported_concession"]:
            failures.append(f"unsupported_concession: expected {expected_flag} in flags, got {v_uc['flags']['unsupported_concession']}")

        # --- rubber_stamp: a reasoning-method confirm is flagged and excluded from confirmed count ---
        recipients_rs, _ = _base_scenario(3)
        # Only recipients_rs[0] authors the claim, so the rubber-stamping verifier below is a
        # genuine non-author (INV-O-8: a self-verification would be dropped before it could ever
        # reach the rubber_stamp check, conflating two different defects in one fixture).
        round0_rs = {recipients_rs[0]: _mk_position(0, claims=[_claim("local-1", statement="rubber stamp target claim")])}
        state_rs = tmp_root / "state_rubberstamp"
        out_rs = tmp_root / "out_rubberstamp"
        positions_rs = {0: round0_rs}
        _run_relay_rounds(positions_rs, recipients_rs, state_rs, out_rs)
        gid_rs = sorted(load_relay_state(state_rs)["claims"].keys())[0]
        round1_rs = {
            recipients_rs[1]: _mk_position(
                1, agreement_vector={gid_rs: "agree"},
                verifications=[{"target": gid_rs, "method": "reasoning", "result": "confirmed", "artifact": "n/a"}],
            )
        }
        for pid in (recipients_rs[0], recipients_rs[2]):
            round1_rs[pid] = _mk_position(1, agreement_vector={gid_rs: "agree"})
        positions_rs[1] = round1_rs
        _run_relay_rounds({1: round1_rs}, recipients_rs, state_rs, out_rs)
        v_rs = compute_verdict(1, positions_rs, load_relay_state(state_rs))
        expected_rs_flag = {"participant_id": recipients_rs[1], "claim": gid_rs}
        if expected_rs_flag not in v_rs["flags"]["rubber_stamp"]:
            failures.append(f"rubber_stamp: expected {expected_rs_flag} in flags, got {v_rs['flags']['rubber_stamp']}")
        if gid_rs in v_rs["consensus"]:
            failures.append("rubber_stamp: a reasoning-confirmed claim (rubber-stamped) was wrongly admitted to consensus")

        # --- INV-O-8: a self-verification must not count toward anything; a genuine non-author
        # verification of the SAME claim must. Positive and negative controls together, proving
        # the negative actually bites (pre-fix, the self-verification alone would have wrongly
        # confirmed the claim and reached converged; post-fix it correctly stays unverified). ---
        recipients_sv, _ = _base_scenario(3)
        round0_sv = {recipients_sv[0]: _mk_position(0, claims=[_claim("local-1", statement="self verification target claim")])}
        state_sv = tmp_root / "state_selfverify"
        out_sv = tmp_root / "out_selfverify"
        positions_sv = {0: round0_sv}
        _run_relay_rounds(positions_sv, recipients_sv, state_sv, out_sv)
        gid_sv = sorted(load_relay_state(state_sv)["claims"].keys())[0]

        # Negative control: ONLY the author verifies their own claim (self-verification).
        round1_sv = {
            recipients_sv[0]: _mk_position(
                1, agreement_vector={gid_sv: "agree"},
                verifications=[{"target": gid_sv, "method": "execution", "result": "confirmed", "artifact": "self log"}],
            )
        }
        for pid in recipients_sv[1:]:
            round1_sv[pid] = _mk_position(1, agreement_vector={gid_sv: "agree"})
        positions_sv[1] = round1_sv
        _run_relay_rounds({1: round1_sv}, recipients_sv, state_sv, out_sv)
        v_sv1 = compute_verdict(1, positions_sv, load_relay_state(state_sv))
        if gid_sv not in v_sv1["unverified_load_bearing"]:
            failures.append(f"INV-O-8 negative control: a self-verification alone wrongly confirmed {gid_sv} (verdict={v_sv1})")
        if v_sv1["status"] == "converged":
            failures.append(f"INV-O-8 negative control: a self-verification alone wrongly reached status converged (verdict={v_sv1})")

        # Positive control: a genuine non-author verifies the SAME claim in the next round.
        round2_sv = {
            recipients_sv[1]: _mk_position(
                2, agreement_vector={gid_sv: "agree"},
                verifications=[{"target": gid_sv, "method": "execution", "result": "confirmed", "artifact": "independent log"}],
            )
        }
        for pid in (recipients_sv[0], recipients_sv[2]):
            round2_sv[pid] = _mk_position(2, agreement_vector={gid_sv: "agree"})
        positions_sv[2] = round2_sv
        _run_relay_rounds({2: round2_sv}, recipients_sv, state_sv, out_sv)
        v_sv2 = compute_verdict(2, positions_sv, load_relay_state(state_sv))
        if gid_sv in v_sv2["unverified_load_bearing"]:
            failures.append(f"INV-O-8 positive control: a genuine non-author verification failed to confirm {gid_sv} (verdict={v_sv2})")
        if gid_sv not in v_sv2["consensus"]:
            failures.append(f"INV-O-8 positive control: {gid_sv} expected in consensus after a non-author confirm, got {v_sv2}")

        # --- assignments: never assigns an author their own claim ---
        v3_assign = compute_verdict(3, positions3, load_relay_state(state3))
        registry3_now = load_relay_state(state3)["claims"]
        authored_final = {}
        for r in range(4):
            for pid, pos in positions3.get(r, {}).items():
                for c in pos["claims"]:
                    gid = _resolve_claim_alias(load_relay_state(state3), pid, c["id"], r)
                    authored_final.setdefault(gid, set()).add(pid)
        for pid, target in v3_assign["assignments"].items():
            if pid in authored_final.get(target, set()):
                failures.append(f"assignments: {pid} was assigned its own authored claim {target}")

        # --- FR-CNV-6: mutate every free-text field, assert byte-identical Verdict ---
        def _mutate_position(pos):
            mutated = json.loads(json.dumps(pos))
            mutated["thesis"] = "TOTALLY DIFFERENT THESIS TEXT " * 3
            for c in mutated.get("claims", []):
                c["statement"] = "mutated statement " + c["id"]
                c["falsifier"] = "mutated falsifier " + c["id"]
            for o in mutated.get("objections", []):
                o["statement"] = "mutated objection statement"
            for v in mutated.get("verifications", []):
                v["artifact"] = "mutated artifact"
                if "reason" in v:
                    v["reason"] = "mutated reason"
                if "needed" in v:
                    v["needed"] = "mutated needed"
            for c in mutated.get("concessions", []):
                c["because"] = "mutated because text entirely different"
            mutated["what_would_change_my_mind"] = ["mutated wwcmm"]
            mutated["open_questions"] = ["mutated open question"]
            return mutated

        mutated_positions3 = {
            r: {pid: _mutate_position(pos) for pid, pos in positions3[r].items()}
            for r in positions3
        }
        v3_mutated = compute_verdict(3, mutated_positions3, load_relay_state(state3))
        if json.dumps(v3_mutated, sort_keys=True) != json.dumps(v3, sort_keys=True):
            failures.append("FR-CNV-6: mutating every free-text field changed the computed Verdict")

        # --- Negative: the illegal-consensus guard actually fires when probed directly ---
        raised = False
        try:
            _assert_no_illegal_consensus({"C-1"}, {"C-1"}, {"C-1": "none"})
        except ConvergenceInvariantError:
            raised = True
        if not raised:
            failures.append("negative control: _assert_no_illegal_consensus did NOT refuse an unverified load-bearing consensus claim")
        # Positive control: a legitimately confirmed load-bearing claim passes cleanly.
        try:
            _assert_no_illegal_consensus({"C-1"}, {"C-1"}, {"C-1": "confirmed"})
        except ConvergenceInvariantError:
            failures.append("positive control: _assert_no_illegal_consensus wrongly refused a confirmed load-bearing consensus claim")

        # --- Negative: an unresolved claim/objection alias is a fatal, named error ---
        bad_positions = {0: {"P1": _mk_position(0, claims=[_claim("never-seen-by-relay")])}}
        raised_alias = False
        try:
            build_history(bad_positions, load_relay_state(state3), 0)
        except UnknownAliasError:
            raised_alias = True
        if not raised_alias:
            failures.append("negative control: an unresolved local-claim alias was NOT rejected")

    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)

    if failures:
        print("converge.py selftest: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("converge.py selftest: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
