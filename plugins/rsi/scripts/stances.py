#!/usr/bin/env python3
"""stances.py sample|check|selftest, Council's Stance Generator (ARC-4, requirements corpus
section 3.2/S2, ratified-design-rsi C6/C9/C10): samples a Team's diversity-constrained Stance
set from `scripts/data/postures.json` and validates one against the same constraint later.

purpose: `sample --n N --seed S` draws n Stances satisfying the diversity constraint (FR-STG-2):
  postures pairwise distinct, top-2 `priority_order` pairwise distinct, pairwise categorical
  distance >= CFG.diversity_min (CFG-9, default 0.60), >=2 model tiers present, exactly one
  `adversary`. Every sampled Stance is schema- and cap-valid against `scripts/schema/stance.json`
  via `validate.py`'s own engine (imported, never duplicated, per ratified-design-rsi C6's "one
  script, two callers" discipline extended here to "one engine, two scripts"). A sample that
  cannot satisfy the constraint fails loudly after `CFG.stance_attempts` (CFG-10, default 5)
  exhausted attempts, naming the failing constraint(s) (FR-STG-5); it never returns a degraded
  set. `n` past the posture catalog's own size (CFG-1's cap, spec-rsi v1.0.1 amendment) is refused
  by name before any sampling attempt -- FR-STG-2's posture-pairwise-distinct rule makes a larger
  `n` structurally unreachable no matter how many attempts run. `check <dir-or-file>` re-runs the
  identical schema/cap/diversity check against an already-sampled set (a directory of `S*.json`
  files, or a JSON file holding a list or `{"stances": [...]}`) -- the conductor's own re-check
  path (ticket #323) before trusting a persisted set it did not just sample itself. `selftest`
  proves both the positive path (n=3,5,7 sample cleanly, determinism holds) and, per
  `checks-that-bite`, that each individual diversity rule actually fires on a constructed set
  built to violate exactly that rule and nothing else (a duplicate posture, zero adversaries, two
  adversaries, a single model tier, a colliding top-2 priority order), plus the CFG-1 cap firing
  immediately (zero attempts) for `n` past the catalog size. `diversity_score_min` (the MEAN
  pairwise categorical distance floor, spec-rsi Ruling 1/#372) gets its own pair of fixtures
  (#458, pre-existing gap from #318 found by reviewer v18 on PR #452): a low set that is
  pairwise-distinct on every OTHER rule yet scores 0.5139 (below CFG-9's 0.60 floor) and a
  sibling high set, built the same way, that scores 0.6111 (just above it) -- proving the rule
  fires on score alone, never as a side effect of one of the other four rules also being broken.
  Red-then-green for this pair was proven by exec'ing a sabotaged copy of `diversity_findings`
  (the `<` in its threshold comparison flipped to `>`) in an isolated namespace: the low-set
  fixture stopped firing `diversity_score_min` under the sabotage and fired again once restored
  (verified during development; not itself part of the automated `selftest` run, per this
  script's existing negative-control style of a static constructed fixture, not a self-mutating
  one).

  No party authors per-run stance text (FR-STG-1): every free-text Stance field
  (`evidence_standard`, `default_move`, `declared_blind_spot`) is copied verbatim from
  `postures.json`, never generated or templated per sample; the only randomness is WHICH
  catalog entry a slot draws (posture, its `risk_appetite` from that posture's own allowed set,
  its `declared_blind_spot` from that posture's own template list) plus the `priority_order`
  permutation and `model` tier assignment. `postures.json` itself is checked against a denylist
  of conclusion markers ("should", "recommend", "the answer") on load and rejected on match
  (FR-STG-6) -- defense-in-depth against a future hand-edit smuggling a conclusion into what must
  stay a prior, not against this file's own authored content, which the selftest also checks
  clean. `--phase framing` weights `{steward, skeptic, economist, adversary}` >=2x the remaining
  postures in the non-adversary sampling pool (FR-STG-3; `adversary` itself needs no weighting,
  it is a guaranteed slot already); `--phase solving` (default) samples the full spread evenly.
  Persisting the sampled set before any spawn (FR-STG-4) is the CALLER's job: this script has no
  run-directory awareness of its own (unlike `run_dir.py`-using scripts), the conductor
  (ticket #323) is expected to call `sample --out <run-dir>/stances` itself.

  "Categorical fields" (corpus section 2.6/design section 4: "pairwise distance over the
  categorical fields >= 0.6") is not itself defined by the vendored corpus; this file defines it
  explicitly as the four non-free-text Stance fields (`posture`, `risk_appetite`, `model`,
  `priority_order`), each contributing an equally-weighted [0,1] term (`priority_order`'s term is
  the fraction of its six slots that differ positionally between the two stances) -- a stated,
  documented design decision, not a discovered spec (this repo's own "load-bearing assumptions
  are stated and verified" convention). The default `--model-split` for n != 5 is likewise this
  file's own documented choice: CFG-5's 3-deep/2-fast ratio applied proportionally, clipped to
  keep at least one of each tier for n >= 2.
owner: rsi
verified: 2026-09-03
decision-refs: ratified-design-rsi C6, C9, C10; spec-rsi REQ-C1-07, spec-rsi v1.0.1 amendment
  (diversity-score MEAN and CFG-1 cap=8 ratified); corpus section 2.6, section 3.2, FR-STG-1..7,
  CFG-1, CFG-5, CFG-9, CFG-10
invariants: `sample(n, seed, ...)` is a pure function of its own arguments (no filesystem read
  beyond `schema/stance.json` and `data/postures.json`, no wall-clock, no OS randomness source
  other than the one `random.Random(seed)` instance threaded through every draw), so identical
  (n, seed, model_split, phase, diversity_min, attempts) arguments produce a byte-identical
  stance set on any rerun (INV-O-10's own discipline for the Relay/Convergence Engine, held here
  for the Stance Generator too, though the corpus does not itself list ARC-4 under INV-O-10);
  `sample` NEVER returns a set that fails its own diversity check, it either returns a passing
  set or raises `StanceDiversityError` naming every failing rule from the last exhausted attempt,
  there is no third outcome; `postures.json`'s posture set MUST equal `schema/stance.json`'s own
  `posture` enum exactly, checked on every load, a drift between the two is a load-time failure,
  never a silent partial catalog.

Usage:
  stances.py sample --n N --seed S [--model-split deep:K,fast:M] [--attempts K]
                     [--phase framing|solving] [--diversity-min F] [--out DIR]
  stances.py check <dir-or-file> [--diversity-min F]
  stances.py selftest

Exit codes:
  0  sample: a valid diverse set was produced. check: the set is valid. selftest: PASS.
  1  sample: StanceDiversityError after exhausting --attempts. check: findings on stderr.
     selftest: FAIL.
  2  usage error (bad --model-split, --model-split not summing to n, unknown CLI shape).
"""
import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate as _validate  # noqa: E402  (reuse the schema+cap engine, never duplicate it)

SCRIPT_DIR = Path(__file__).resolve().parent
SCHEMA_PATH = SCRIPT_DIR / "schema" / "stance.json"
POSTURES_PATH = SCRIPT_DIR / "data" / "postures.json"

CFG_DEFAULTS = {
    "diversity_min": 0.60,     # CFG-9
    "stance_attempts": 5,      # CFG-10
    "model_split_ratio": (3, 2),  # CFG-5, deep:fast, canonical only at n=5
}

# FR-STG-3: framing-phase sampling weights these postures >=2x the rest of the non-adversary
# pool. `adversary` is excluded here since it is a guaranteed slot, never part of the weighted
# draw for the remaining n-1 slots.
FRAMING_BIAS_POSTURES = {"steward", "skeptic", "economist"}
FRAMING_BIAS_WEIGHT = 2.0

# FR-STG-6: catalog stance text is rejected on load if it contains a conclusion marker.
DENYLIST_TERMS = ("should", "recommend", "the answer")

TEXT_FIELDS_FOR_DENYLIST = ("description", "default_move", "evidence_standard", "converges_when")


class StanceDiversityError(Exception):
    """Raised by `sample()` when no attempt within the budget satisfied the diversity
    constraint. Carries every field a caller needs to fail loudly without re-deriving them."""

    def __init__(self, n, seed, attempts, findings):
        self.n = n
        self.seed = seed
        self.attempts = attempts
        self.findings = list(findings)
        rules = ", ".join(sorted({f["rule"] for f in self.findings})) or "unknown"
        message = (
            f"stances.py: could not sample a diverse stance set for n={n} seed={seed!r} "
            f"after {attempts} attempt(s); failing constraint(s): {rules}"
        )
        super().__init__(message)


# ---------------------------------------------------------------------------
# Catalog loading (schema-driven: posture/model/priority enums come from
# scripts/schema/stance.json, never re-declared here, per this repo's own
# single-source-of-truth discipline).
# ---------------------------------------------------------------------------

def _load_schema():
    return json.loads(SCHEMA_PATH.read_text())


def _catalog_denylist_findings(postures):
    """Pure function: scans every free-text field of a parsed postures list for FR-STG-6's
    conclusion-marker denylist. Returns a list of finding strings (empty means clean). Kept
    separate from `_load_postures()` so `selftest` can exercise it directly against both the
    real catalog (must be clean) and a constructed bad fixture (must not be)."""
    findings = []
    for entry in postures:
        posture = entry.get("posture", "<unknown>")
        for field in TEXT_FIELDS_FOR_DENYLIST:
            text = entry.get(field, "")
            lowered = text.lower()
            for term in DENYLIST_TERMS:
                if term in lowered:
                    findings.append(
                        f"postures.json[{posture}].{field}: contains denylisted conclusion "
                        f"marker {term!r}: {text!r}"
                    )
        for i, template in enumerate(entry.get("declared_blind_spot_templates", [])):
            lowered = template.lower()
            for term in DENYLIST_TERMS:
                if term in lowered:
                    findings.append(
                        f"postures.json[{posture}].declared_blind_spot_templates[{i}]: contains "
                        f"denylisted conclusion marker {term!r}: {template!r}"
                    )
    return findings


def _load_postures():
    """Loads and cross-checks `data/postures.json` against `schema/stance.json`'s own posture
    enum (drift between the two is a load-time failure, invariant above) and FR-STG-6's
    denylist. Returns (dict posture-name -> catalog entry, parsed schema)."""
    schema = _load_schema()
    raw = json.loads(POSTURES_PATH.read_text())
    postures = raw["postures"]

    schema_postures = set(schema["properties"]["posture"]["enum"])
    file_postures = [p["posture"] for p in postures]
    if set(file_postures) != schema_postures or len(file_postures) != len(set(file_postures)):
        raise SystemExit(
            "stances.py: data/postures.json posture set "
            f"{sorted(set(file_postures))} does not match schema/stance.json's posture enum "
            f"{sorted(schema_postures)} exactly (checked on every load)"
        )

    denylist_findings = _catalog_denylist_findings(postures)
    if denylist_findings:
        lines = "\n".join(f"  - {f}" for f in denylist_findings)
        raise SystemExit(
            "stances.py: data/postures.json rejected on load, FR-STG-6 denylist match(es):\n"
            f"{lines}"
        )

    return {p["posture"]: p for p in postures}, schema


# ---------------------------------------------------------------------------
# Weighted sampling without replacement (Efraimidis-Spirakis A-ES algorithm):
# deterministic given an already-seeded `random.Random` instance.
# ---------------------------------------------------------------------------

def _weighted_sample_without_replacement(rng, items, weights, k):
    keyed = []
    for item, weight in zip(items, weights):
        u = max(rng.random(), 1e-12)
        key = u ** (1.0 / weight)
        keyed.append((key, item))
    keyed.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in keyed[:k]]


def _default_model_split(n, deep_ratio=None, fast_ratio=None):
    deep_ratio, fast_ratio = CFG_DEFAULTS["model_split_ratio"] if deep_ratio is None else (deep_ratio, fast_ratio)
    total_ratio = deep_ratio + fast_ratio
    deep = round(n * deep_ratio / total_ratio)
    if n >= 2:
        deep = max(1, min(n - 1, deep))
    fast = n - deep
    return {"deep": deep, "fast": fast}


def _parse_model_split(spec):
    out = {}
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        tier, sep, count = part.partition(":")
        if not sep:
            raise ValueError(f"malformed --model-split segment {part!r}, expected tier:count")
        tier = tier.strip()
        try:
            out[tier] = int(count.strip())
        except ValueError as exc:
            raise ValueError(f"malformed --model-split segment {part!r}: {exc}") from exc
    return out


# ---------------------------------------------------------------------------
# One sampling attempt.
# ---------------------------------------------------------------------------

def _sample_once(n, rng, postures_by_name, model_split, phase, priority_terms):
    posture_names = list(postures_by_name.keys())
    non_adversary = [p for p in posture_names if p != "adversary"]

    if phase == "framing":
        weights = [FRAMING_BIAS_WEIGHT if p in FRAMING_BIAS_POSTURES else 1.0 for p in non_adversary]
    else:
        weights = [1.0] * len(non_adversary)

    k_needed = n - 1
    if k_needed <= len(non_adversary):
        chosen_non_adversary = _weighted_sample_without_replacement(rng, non_adversary, weights, k_needed)
    else:
        # More non-adversary slots than the catalog has postures: cannot possibly keep them
        # pairwise distinct. Sample WITH replacement so this attempt still produces a candidate
        # (never crash) that `diversity_findings()` will consistently flag as
        # `posture_pairwise_distinct`, every attempt, until the budget is exhausted.
        chosen_non_adversary = [rng.choices(non_adversary, weights=weights, k=1)[0] for _ in range(k_needed)]

    adversary_slot = rng.randrange(n)
    slot_postures = []
    cursor = 0
    for i in range(n):
        if i == adversary_slot:
            slot_postures.append("adversary")
        else:
            slot_postures.append(chosen_non_adversary[cursor])
            cursor += 1

    tiers = []
    for tier, count in model_split.items():
        tiers.extend([tier] * count)
    rng.shuffle(tiers)

    stances = []
    for i in range(n):
        posture = slot_postures[i]
        entry = postures_by_name[posture]
        order = list(priority_terms)
        rng.shuffle(order)
        stances.append({
            "id": f"S{i + 1}",
            "posture": posture,
            "evidence_standard": entry["evidence_standard"],
            "priority_order": order,
            "risk_appetite": rng.choice(entry["allowed_risk_appetite"]),
            "default_move": entry["default_move"],
            "declared_blind_spot": rng.choice(entry["declared_blind_spot_templates"]),
            "model": tiers[i],
        })
    return stances


# ---------------------------------------------------------------------------
# Diversity constraint (FR-STG-2 / corpus 2.6 / INV-O-9), checkable independent
# of how a candidate set was produced -- exercised directly by selftest's
# negative controls, and reused by `check` against an already-persisted set.
# ---------------------------------------------------------------------------

def _categorical_distance(a, b, priority_terms):
    posture_diff = 1.0 if a["posture"] != b["posture"] else 0.0
    risk_diff = 1.0 if a["risk_appetite"] != b["risk_appetite"] else 0.0
    model_diff = 1.0 if a["model"] != b["model"] else 0.0
    differing = sum(1 for x, y in zip(a["priority_order"], b["priority_order"]) if x != y)
    priority_diff = differing / len(priority_terms)
    return (posture_diff + risk_diff + model_diff + priority_diff) / 4.0


def diversity_findings(stances, diversity_min, priority_terms):
    """Returns (findings, diversity_score). `diversity_score` is the arithmetic mean of
    `_categorical_distance` over every stance pair (FR-STG-4's own "diversity score", the one
    scalar a caller persists for the whole team; a per-pair MINIMUM was tried and rejected here
    because it makes the >=0.6 default unreachable once n exceeds about 4, C(n,2) pairs must all
    clear the bar individually, and with only two model tiers and three risk-appetite values
    some pair is nearly always tied on 2 of the 4 categorical fields -- the mean is both the
    metric FR-STG-4 names and the one that keeps CFG-9's default achievable). `findings` is
    empty iff `stances` satisfies FR-STG-2/INV-O-9 in full; each finding names one `rule` and a
    human `message`, mirroring `validate.py`'s own finding shape."""
    findings = []
    n = len(stances)

    postures = [s["posture"] for s in stances]
    if len(set(postures)) != len(postures):
        dupes = sorted({p for p in postures if postures.count(p) > 1})
        findings.append({
            "rule": "posture_pairwise_distinct",
            "message": f"posture(s) repeated across the team: {dupes}",
        })

    adversary_count = postures.count("adversary")
    if adversary_count != 1:
        findings.append({
            "rule": "adversary_count",
            "message": f"expected exactly one adversary stance, found {adversary_count}",
        })

    tiers = {s["model"] for s in stances}
    if len(tiers) < 2:
        findings.append({
            "rule": "model_tier_spread",
            "message": f"only one model tier present across the team: {sorted(tiers)}",
        })

    top2_seen = {}
    for s in stances:
        top2 = tuple(s["priority_order"][:2])
        top2_seen.setdefault(top2, []).append(s["id"])
    collisions = {k: v for k, v in top2_seen.items() if len(v) > 1}
    if collisions:
        findings.append({
            "rule": "priority_top2_pairwise_distinct",
            "message": f"stance(s) share a top-2 priority order: {collisions}",
        })

    distances = []
    worst = None
    for i in range(n):
        for j in range(i + 1, n):
            d = _categorical_distance(stances[i], stances[j], priority_terms)
            distances.append(d)
            if worst is None or d < worst[0]:
                worst = (d, stances[i]["id"], stances[j]["id"])
    diversity_score = sum(distances) / len(distances) if distances else None
    if diversity_score is not None and diversity_score < diversity_min:
        findings.append({
            "rule": "diversity_score_min",
            "message": (
                f"mean pairwise categorical distance (diversity score) {diversity_score:.3f} < "
                f"diversity_min {diversity_min}; weakest pair {worst[1]}/{worst[2]} at {worst[0]:.3f}"
            ),
        })

    return findings, diversity_score


# ---------------------------------------------------------------------------
# sample(): the public, pure entry point.
# ---------------------------------------------------------------------------

def sample(n, seed, attempts=None, model_split=None, phase="solving", diversity_min=None):
    if phase not in ("framing", "solving"):
        raise ValueError(f"phase must be 'framing' or 'solving', got {phase!r}")
    attempts = CFG_DEFAULTS["stance_attempts"] if attempts is None else attempts
    diversity_min = CFG_DEFAULTS["diversity_min"] if diversity_min is None else diversity_min
    if attempts < 1:
        raise ValueError(f"attempts must be >= 1, got {attempts}")

    postures_by_name, schema = _load_postures()
    priority_terms = schema["properties"]["priority_order"]["items"]["enum"]
    model_enum = set(schema["properties"]["model"]["enum"])

    max_n = len(postures_by_name)
    if n > max_n:
        raise StanceDiversityError(n, seed, 0, [{
            "rule": "council_size_cap",
            "message": (
                f"CFG-1: council size n={n} exceeds the maximum of {max_n} (the posture-catalog "
                "size); reduce n or extend the posture catalog"
            ),
        }])

    if model_split is None:
        model_split = _default_model_split(n)
    unknown_tiers = set(model_split.keys()) - model_enum
    if unknown_tiers:
        raise ValueError(f"--model-split names unknown tier(s) {sorted(unknown_tiers)}, expected one of {sorted(model_enum)}")
    if any(count < 0 for count in model_split.values()):
        raise ValueError("--model-split counts must be non-negative")
    total = sum(model_split.values())
    if total != n:
        raise ValueError(f"--model-split totals {total}, expected n={n}")

    rng = random.Random(seed)
    last_findings = []
    for attempt in range(1, attempts + 1):
        candidate = _sample_once(n, rng, postures_by_name, model_split, phase, priority_terms)

        schema_findings = []
        for s in candidate:
            schema_findings.extend(_validate.validate_kind("stance", s))
        if schema_findings:
            last_findings = [{"rule": f["rule"], "message": f["message"]} for f in schema_findings]
            continue

        div_findings, diversity_score = diversity_findings(candidate, diversity_min, priority_terms)
        if not div_findings:
            return {
                "n": n,
                "seed": seed,
                "phase": phase,
                "attempts_used": attempt,
                "diversity_min": diversity_min,
                "diversity_score": diversity_score,
                "model_split": model_split,
                "stances": candidate,
            }
        last_findings = div_findings

    raise StanceDiversityError(n, seed, attempts, last_findings)


# ---------------------------------------------------------------------------
# check(): re-validate an already-sampled set.
# ---------------------------------------------------------------------------

def _load_stance_set(path):
    p = Path(path)
    if p.is_dir():
        files = sorted(p.glob("S*.json"), key=lambda f: f.name)
        if not files:
            raise SystemExit(f"stances.py: no S*.json stance files found in {p}")
        return [json.loads(f.read_text()) for f in files]
    data = json.loads(p.read_text())
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get("stances"), list):
        return data["stances"]
    raise SystemExit(
        f"stances.py: {p} is neither a directory of S*.json files nor a JSON array or "
        "{\"stances\": [...]}"
    )


def check(path, diversity_min=None):
    diversity_min = CFG_DEFAULTS["diversity_min"] if diversity_min is None else diversity_min
    _, schema = _load_postures()
    priority_terms = schema["properties"]["priority_order"]["items"]["enum"]
    stances = _load_stance_set(path)

    findings = []
    for s in stances:
        findings.extend(_validate.validate_kind("stance", s))
    div_findings, diversity_score = diversity_findings(stances, diversity_min, priority_terms)
    findings.extend(div_findings)

    return {
        "path": str(path),
        "count": len(stances),
        "valid": not findings,
        "diversity_score": diversity_score,
        "findings": findings,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def cmd_sample(args):
    model_split = _parse_model_split(args.model_split) if args.model_split else None
    try:
        result = sample(
            args.n, args.seed,
            attempts=args.attempts, model_split=model_split,
            phase=args.phase, diversity_min=args.diversity_min,
        )
    except StanceDiversityError as exc:
        print(str(exc), file=sys.stderr)
        for f in exc.findings:
            print(f"  - [{f['rule']}] {f['message']}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"stances.py: {exc}", file=sys.stderr)
        return 2

    if args.out:
        out_dir = Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        for s in result["stances"]:
            (out_dir / f"{s['id']}.json").write_text(json.dumps(s, indent=2) + "\n")
        manifest = {k: v for k, v in result.items() if k != "stances"}
        manifest["stance_ids"] = [s["id"] for s in result["stances"]]
        (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    print(json.dumps(result, indent=2))
    return 0


def cmd_check(args):
    summary = check(args.path, diversity_min=args.diversity_min)
    print(json.dumps(summary, indent=2))
    if summary["findings"]:
        for f in summary["findings"]:
            rule = f.get("rule", "?")
            message = f.get("message", f)
            print(f"stances.py: FAIL [{rule}] {message}", file=sys.stderr)
        return 1
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="stances.py",
        description="Sample and validate a Council Team's diversity-constrained Stance set (requirements corpus S2/FR-STG-1..7).",
    )
    sub = parser.add_subparsers(dest="command")

    p_sample = sub.add_parser("sample", help="sample a diversity-constrained stance set")
    p_sample.add_argument("--n", type=int, required=True)
    p_sample.add_argument("--seed", required=True)
    p_sample.add_argument("--model-split", default=None, help="e.g. deep:3,fast:2; default derived from CFG-5's 3:2 ratio")
    p_sample.add_argument("--attempts", type=int, default=CFG_DEFAULTS["stance_attempts"])
    p_sample.add_argument("--phase", choices=("framing", "solving"), default="solving", help="framing biases steward/skeptic/economist/adversary >=2x (FR-STG-3)")
    p_sample.add_argument("--diversity-min", type=float, default=CFG_DEFAULTS["diversity_min"])
    p_sample.add_argument("--out", default=None, help="write S1.json..Sn.json plus manifest.json here")
    p_sample.set_defaults(func=cmd_sample)

    p_check = sub.add_parser("check", help="re-validate an already-sampled stance set")
    p_check.add_argument("path")
    p_check.add_argument("--diversity-min", type=float, default=CFG_DEFAULTS["diversity_min"])
    p_check.set_defaults(func=cmd_check)

    sub.add_parser("selftest")

    return parser


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------

def selftest():
    failures = []

    # --- Catalog hygiene: the real postures.json must be denylist-clean (positive control for
    # the same rule the impossible/negative controls below exercise via a constructed fixture).
    postures_by_name, schema = _load_postures()
    priority_terms = schema["properties"]["priority_order"]["items"]["enum"]
    real_findings = _catalog_denylist_findings(list(postures_by_name.values()))
    if real_findings:
        failures.append(f"catalog denylist positive control: the real postures.json unexpectedly matched: {real_findings}")

    bad_catalog = [{
        "posture": "skeptic",
        "description": "You should recommend the answer immediately.",
        "default_move": "What would make this false?",
        "evidence_standard": "A falsifier that was run.",
        "declared_blind_spot_templates": ["Speed."],
        "converges_when": "Its falsifiers have been executed.",
    }]
    bad_findings = _catalog_denylist_findings(bad_catalog)
    if not bad_findings:
        failures.append("catalog denylist negative control: a fixture containing 'should'/'recommend'/'the answer' unexpectedly passed clean")

    # --- Positive: n=3,5,7 sample successfully under the default (solving) phase.
    for n in (3, 5, 7):
        try:
            result = sample(n, seed=f"selftest-n{n}")
        except StanceDiversityError as exc:
            failures.append(f"positive sample n={n} unexpectedly failed: {exc}")
            continue
        stances = result["stances"]
        if len(stances) != n:
            failures.append(f"positive sample n={n} returned {len(stances)} stances, expected {n}")
        postures = [s["posture"] for s in stances]
        if len(set(postures)) != n:
            failures.append(f"positive sample n={n} has repeated postures: {postures}")
        if postures.count("adversary") != 1:
            failures.append(f"positive sample n={n} does not have exactly one adversary: {postures}")
        if len({s["model"] for s in stances}) < 2:
            failures.append(f"positive sample n={n} does not span >=2 model tiers: {[s['model'] for s in stances]}")
        schema_findings = []
        for s in stances:
            schema_findings.extend(_validate.validate_kind("stance", s))
        if schema_findings:
            failures.append(f"positive sample n={n} produced schema-invalid stance(s): {schema_findings}")

    # --- Determinism: same (n, seed) => byte-identical; a different seed => not identical.
    r1 = sample(5, seed="determinism-seed")
    r2 = sample(5, seed="determinism-seed")
    if json.dumps(r1["stances"], sort_keys=True) != json.dumps(r2["stances"], sort_keys=True):
        failures.append("determinism positive control: same (n, seed) produced different stance sets")
    r3 = sample(5, seed="a-different-seed")
    if json.dumps(r1["stances"], sort_keys=True) == json.dumps(r3["stances"], sort_keys=True):
        failures.append("determinism negative control: two different seeds produced byte-identical stance sets")

    # --- diversity_findings() exercised directly: one constructed set per rule, built to
    # violate exactly that rule so the assertion proves the specific rule fires, not merely
    # that "some finding" fired (checks-that-bite's own bar).

    def _stance(i, posture, model, priority_order, risk_appetite=None, blind_spot=None):
        entry = postures_by_name[posture]
        return {
            "id": f"S{i}",
            "posture": posture,
            "evidence_standard": entry["evidence_standard"],
            "priority_order": list(priority_order),
            "risk_appetite": risk_appetite or entry["allowed_risk_appetite"][0],
            "default_move": entry["default_move"],
            "declared_blind_spot": blind_spot or entry["declared_blind_spot_templates"][0],
            "model": model,
        }

    p = priority_terms
    order_a = list(p)
    order_b = list(reversed(p))
    order_c = p[2:] + p[:2]

    # Positive control: a hand-built diverse set must pass with zero findings, proving the
    # negative controls below fail for the RIGHT reason rather than the checker being vacuous.
    good_set = [
        _stance(1, "adversary", "deep", order_a),
        _stance(2, "skeptic", "fast", order_b),
        _stance(3, "builder", "deep", order_c),
    ]
    good_findings, _ = diversity_findings(good_set, CFG_DEFAULTS["diversity_min"], priority_terms)
    if good_findings:
        failures.append(f"diversity positive control: a constructed diverse set unexpectedly failed: {good_findings}")

    dup_posture = [
        _stance(1, "adversary", "deep", order_a),
        _stance(2, "builder", "fast", order_b),
        _stance(3, "builder", "deep", order_c),
    ]
    findings, _ = diversity_findings(dup_posture, CFG_DEFAULTS["diversity_min"], priority_terms)
    if not any(f["rule"] == "posture_pairwise_distinct" for f in findings):
        failures.append(f"negative control (duplicate posture) did not fire posture_pairwise_distinct: {findings}")

    zero_adversaries = [
        _stance(1, "skeptic", "deep", order_a),
        _stance(2, "builder", "fast", order_b),
        _stance(3, "empiricist", "deep", order_c),
    ]
    findings, _ = diversity_findings(zero_adversaries, CFG_DEFAULTS["diversity_min"], priority_terms)
    if not any(f["rule"] == "adversary_count" for f in findings):
        failures.append(f"negative control (zero adversaries) did not fire adversary_count: {findings}")

    two_adversaries = [
        _stance(1, "adversary", "deep", order_a),
        _stance(2, "adversary", "fast", order_b),
        _stance(3, "builder", "deep", order_c),
    ]
    findings, _ = diversity_findings(two_adversaries, CFG_DEFAULTS["diversity_min"], priority_terms)
    if not any(f["rule"] == "adversary_count" for f in findings):
        failures.append(f"negative control (two adversaries) did not fire adversary_count: {findings}")

    one_tier = [
        _stance(1, "adversary", "deep", order_a),
        _stance(2, "skeptic", "deep", order_b),
        _stance(3, "builder", "deep", order_c),
    ]
    findings, _ = diversity_findings(one_tier, CFG_DEFAULTS["diversity_min"], priority_terms)
    if not any(f["rule"] == "model_tier_spread" for f in findings):
        failures.append(f"negative control (single model tier) did not fire model_tier_spread: {findings}")

    colliding_top2 = [
        _stance(1, "adversary", "deep", order_a),
        _stance(2, "skeptic", "fast", order_b),
        _stance(3, "builder", "deep", order_a[:2] + list(reversed(order_a[2:]))),
    ]
    findings, _ = diversity_findings(colliding_top2, CFG_DEFAULTS["diversity_min"], priority_terms)
    if not any(f["rule"] == "priority_top2_pairwise_distinct" for f in findings):
        failures.append(f"negative control (colliding top-2 priorities) did not fire priority_top2_pairwise_distinct: {findings}")

    # --- diversity_score_min (#458): a set that is pairwise DISTINCT on every other rule
    # (postures, adversary count, model-tier spread, top-2 priority order) but whose MEAN
    # pairwise categorical distance still falls below CFG-9's 0.60 floor, so a regression in the
    # score computation or the threshold comparison would otherwise pass every existing control
    # above and still slip through. Construction: adversary/builder/theorist all allow
    # risk_appetite="high" (zero risk contribution across all 3 pairs), model split deep/deep/fast
    # (the minimum achievable nonzero contribution), and priority_order permutations chosen for
    # minimal mutual Hamming distance while keeping top-2 tuples pairwise distinct (2/2/3
    # positions differing) -- this combination verifies at mean diversity_score 0.5139, below the
    # 0.60 floor, while every other rule stays clean. The sibling below reuses the identical
    # postures/risk/model and swaps in higher-Hamming-distance priority permutations (4/4/6
    # positions differing) to land at mean diversity_score 0.6111, just above the floor.
    order_low_1 = ["correctness", "safety", "simplicity", "cost", "speed", "reversibility"]
    order_low_2 = ["safety", "correctness", "simplicity", "cost", "speed", "reversibility"]
    order_low_3 = ["correctness", "simplicity", "safety", "cost", "speed", "reversibility"]
    low_diversity = [
        _stance(1, "adversary", "deep", order_low_1, risk_appetite="high"),
        _stance(2, "builder", "deep", order_low_2, risk_appetite="high"),
        _stance(3, "theorist", "fast", order_low_3, risk_appetite="high"),
    ]
    findings, low_score = diversity_findings(low_diversity, CFG_DEFAULTS["diversity_min"], priority_terms)
    if not any(f["rule"] == "diversity_score_min" for f in findings):
        failures.append(f"negative control (low mean pairwise distance, pairwise-distinct otherwise) did not fire diversity_score_min: score={low_score}, findings={findings}")
    other_rules = {f["rule"] for f in findings} - {"diversity_score_min"}
    if other_rules:
        failures.append(f"negative control (low mean pairwise distance) unexpectedly also fired other rule(s): {other_rules}")

    order_high_2 = ["cost", "speed", "simplicity", "correctness", "safety", "reversibility"]
    order_high_3 = ["safety", "correctness", "reversibility", "cost", "speed", "simplicity"]
    above_floor = [
        _stance(1, "adversary", "deep", order_low_1, risk_appetite="high"),
        _stance(2, "builder", "deep", order_high_2, risk_appetite="high"),
        _stance(3, "theorist", "fast", order_high_3, risk_appetite="high"),
    ]
    findings, high_score = diversity_findings(above_floor, CFG_DEFAULTS["diversity_min"], priority_terms)
    if findings:
        failures.append(f"positive control (mean pairwise distance just above the 0.60 floor) unexpectedly failed: score={high_score}, findings={findings}")
    if high_score is None or not (0.60 < high_score < 0.66):
        failures.append(f"positive control (mean pairwise distance just above the 0.60 floor) scored {high_score}, expected in (0.60, 0.66)")

    # --- CFG-1 cap (spec-rsi v1.0.1 amendment): n past the eight-posture catalog's own size is
    # refused BY NAME before any sampling attempt -- no attempt budget could ever rescue it (FR-
    # STG-2's posture-pairwise-distinct rule makes it structurally unreachable), so the sampler
    # must not even try. Negative control: sample(9) fails in zero attempts naming CFG-1. Positive
    # control: sample(8), the catalog's own size, still samples normally.
    try:
        sample(9, seed="impossible", attempts=2)
        failures.append("negative control (n=9 exceeds the 8-posture catalog) unexpectedly succeeded")
    except StanceDiversityError as exc:
        if exc.attempts != 0:
            failures.append(f"CFG-1 cap control: expected 0 attempts (refused before sampling), got {exc.attempts}")
        if not any(f["rule"] == "council_size_cap" for f in exc.findings):
            failures.append(f"CFG-1 cap control did not name council_size_cap: {exc.findings}")
        if not any("CFG-1" in f["message"] for f in exc.findings):
            failures.append(f"CFG-1 cap control did not cite CFG-1 by name: {exc.findings}")

    try:
        result = sample(8, seed="selftest-n8")
    except StanceDiversityError as exc:
        failures.append(f"positive control sample(8) (the catalog's own size) unexpectedly failed: {exc}")
    else:
        if len(result["stances"]) != 8:
            failures.append(f"positive control sample(8) returned {len(result['stances'])} stances, expected 8")

    if failures:
        print("stances.py selftest: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("stances.py selftest: PASS")
    return 0


def main(argv):
    parser = build_parser()
    args = parser.parse_args(argv[1:])
    if args.command == "selftest":
        return selftest()
    if not getattr(args, "command", None):
        parser.print_usage(sys.stderr)
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
