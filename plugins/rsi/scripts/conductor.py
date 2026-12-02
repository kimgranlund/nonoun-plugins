#!/usr/bin/env python3
"""conductor.py init|stances|packet|ingest|relay|verdict|route|brief-review|brief-freeze|
closing|resume|status|abort|provenance|acc|selftest -- Council's deterministic, non-LLM
conductor half (ARC-1's machine-invocation powers; ratified-design-rsi C2, C4, C5, C11, C12, C13;
Wave 1 ticket 8, #323): the CLI `council-frame`/`council-solve`/`council-convene`'s SKILL bodies
compose one call per protocol step, so the SKILL body never narrates round mechanics itself, only
the one LLM act each step needs (spawning participants) plus principal-facing checkpoints.

purpose: this file is a thin orchestration layer over the already-shipped machines
  (`stances.py` ARC-4, `relay.py` ARC-2, `converge.py` ARC-3, `ledger.py` ARC-10, `validate.py`)
  plus `run_dir.py`'s shared resolution: it owns run-directory I/O, id/roster bookkeeping, and the
  round-protocol state machine (requirements corpus section 5.1/5.2/5.3), and calls straight
  through to each machine's own PURE FUNCTION (never re-implementing convergence, relay, or
  ledger-assembly math a second way, D2 extended to "one script per machine, one caller"). Every
  run's entire working state lives under `${CLAUDE_PLUGIN_DATA}/runs/<run-id>/` (C2), resolved via
  `run_dir.py` when `--run` is omitted, never inside the governed repo's tree.

  Run directory layout (this ticket's own scope-filling decision, since no conductor existed
  before it to fix one; `phase2/`'s own shape below is NOT a free choice, it is `ledger.py`'s
  (#321) own already-locked contract, reused verbatim, never diverged from):
    run.json                          run config, seed, status, cost, teams (schema/run.json)
    problem.txt                       verbatim Problem text, the frozen Framing input (FR-ORC-14)
    stances/{framing,solving}/        Sn.json + manifest.json (stances.py sample --out)
    phase1/participants.json          {pid: {stance_id, model, posture}} Framing roster
    phase1/dropped.json               {pid: {reason, round}} non-responsive drops (FR-ORC-4)
    phase1/spawns/<Sx>.json            {stance_id, pid, agent, phase} per participant, written at
                                       team composition (`stances`); `deny_framer_fetch.py`'s own
                                       structural "is a framer currently live" signal (decision 7).
    phase1/state/relay_state.json     Framing's own claim/objection id registry (INV-O-3)
    phase1/rounds/<r>/packets/<pid>.json, returns/<pid>.json, field/<pid>.json, verdict.json
    brief/v<N>.json, brief/approved.json          Framing artifact, frozen by hash (INV-O-4)
    _archive/phase1/                  Team 1's entire directory, MOVED here at brief-freeze (C5);
                                       the ORIGINAL `phase1/` path no longer exists afterward, and
                                       `packet --phase solving` refuses to run while it still does
                                       (the filesystem check enforcing hard retirement).
    phase2/participants.json          Solving roster (ALSO copied to run.json.teams.solving at
                                       team composition, `ledger.py`'s own Run-metadata contract)
    phase2/spawns/<Sx>.json            same shape as phase1's own, researcher-deep/researcher-fast;
                                       written for symmetry, unread by `deny_framer_fetch.py` (only
                                       framers are restricted).
    phase2/dropped.json
    phase2/state/relay_state.json     Solving's own claim/objection id registry (fresh per phase)
    phase2/rounds/<r>/packets/<pid>.json, returns/<pid>.json, field/<pid>.json, verdict.json
    phase2/closing/packets/<pid>.json, returns/<pid>.json     Ledgers (ledger.py's own contract)
    decisions.json, known_answer.json      ledger.py's own top-level contract (Run-metadata's
                                       own roster field is run.json.teams, above, not a separate
                                       file, PR #452 review bugfix)
    spawns.log, validate.log, audit.jsonl, checkpoint.json
  `--round closing` is accepted by `packet`/`ingest` as a literal string (not an int) addressing
  the Closing protocol (5.3) instead of a numbered round; nothing else treats it specially.

owner: rsi
verified: 2026-09-04
decision-refs: ratified-design-rsi C2, C4, C5, C11, C12, C13; spec-rsi REQ-C1-02, REQ-C1-08,
  REQ-C1-09, REQ-C1-13, REQ-C1-14, REQ-C1-15, REQ-C1-16; corpus section 5.1 (run state machine),
  5.2 (round protocol), 5.3 (closing protocol), FR-ORC-1..20, FR-FRM-1..7, FR-BUD-1..7,
  FR-PER-1..6, INV-O-1..12; design section 11 (framer WebFetch restriction), design section 14
  (hook input caller identity unverified); ticket #323 follow-on (owner decision, #322's own open
  question), `hooks/deny_framer_fetch.py`
invariants: every artifact this file builds (packet, roster, brief draft, Field/Verdict/Ledger it
  reads back) is validated against its own schema via `validate.py` before being trusted or
  persisted, exactly once, never a second hand-rolled shape check; `packet` NEVER includes another
  participant's raw content, stance, identity, or the run directory's own filesystem path
  (INV-O-2, INV-O-11); `packet --phase solving` refuses outright while `phase1/` (unarchived) still
  exists on disk (C5's hard-retirement filesystem check); every principal-facing render this file
  produces (`route`'s case packages, `status`'s progress line, `brief-review`'s draft) is built
  ONLY from persisted artifact fields or a `TEMPLATES` constant, never a free-text sentence this
  file composes about the deliberation's content; `resume` is idempotent and never repeats or
  skips a round already committed to disk, computed purely from file presence plus `run.json`'s
  own coarse `status`, never a second, separately-tracked step counter that could drift from what
  is actually on disk; `stances` never writes a `phase1/spawns/<Sx>.json` marker without that same
  stance already being schema-valid and on the roster, so `deny_framer_fetch.py`'s own "is a
  framer currently live" check can never see a marker for a participant this file itself has not
  yet committed to the roster.

Seven scope-filling decisions this ticket makes, each named here rather than silently assumed,
matching relay.py/converge.py/ledger.py's own precedent of naming what the vendored corpus and
design sketch leave underspecified for a machine implementation:

(1) Participant identity is a SEPARATE id space from Stance identity. `stances.py` mints
    conductor-only Stance ids `S1..Sn`; `verdict.json`'s own locked schema (#320) requires every
    participant-shaped id to match `^P[0-9]+$`. This file therefore mints Participant ids
    `P1..Pn` per team at composition time (the `stances` subcommand), maps each to a sampled
    Stance 1:1, and persists the mapping as a per-phase `participants.json` (roster). REQ-C1-08's
    zero-overlap requirement is satisfied by construction: the Solving team's numbering CONTINUES
    from the Framing team's own count (Framing P1..Pn1, Solving P(n1+1)..P(n1+n2)), never resets --
    PR #452 review bugfix: the offset MUST be read from `run.json.teams.framing` (written by this
    same subcommand the moment the Framing team is composed, and never touched by brief-freeze's
    own `phase1/` rename), never `phase1/participants.json` directly, which every real run's own
    call order (`council-solve`'s Step 0 always freezes BEFORE composing Solving) has already
    archived away by the time Solving's own `stances` call runs, silently collapsing the offset to
    0 and colliding both teams' ids wholesale (`_framing_roster_for_offset`'s own three-tier
    fallback, see its docstring, is what actually closes this).

(2) Brief assembly from Framing claims uses a structural TAG PREFIX convention, since
    `position.json`'s locked schema (#317) carries no Brief-section field on a claim. A Framing
    claim's `statement` is expected to begin with one of `[GOAL]`, `[NON_GOAL]`,
    `[CONSTRAINT:HARD]`, `[CONSTRAINT:SOFT]`, `[CRITERION]`, `[ASSUMPTION:USER]`,
    `[ASSUMPTION:INFERRED]`, `[STAKEHOLDER]`; `brief-review` splits on this prefix STRUCTURALLY
    (a literal bracket-delimited token match, never a semantic reading of the remaining text,
    preserving FR-CNV-6's own "ids/statuses/results, never meaning" discipline extended here to
    a declared delimiter). An untagged claim lands in `unknowns`, never silently dropped. A
    `[CRITERION]` claim's own REQUIRED `falsifier` (FR-DEL-11) becomes `check.procedure`
    verbatim; its first `evidence[]` entry's `ref` (any kind) becomes `check.observable`; a
    criterion with no evidence entry has no observable and is therefore NOT schema-valid as a
    `success_criteria[]` entry (brief.json requires both fields), so `brief-review` routes it to
    `questions_for_user` instead of silently completing it (FR-FRM-2, AC-C1-13) -- this is a
    schema-shaped refusal, not a conductor judgment call. A CONTESTED claim (mixed agreement at
    phase end) is ALWAYS routed to `questions_for_user` regardless of its tag (FR-FRM-3), rendered
    with both positions built verbatim from the claim's own statement and the objections that
    target it, never a conductor-authored summary. `framer-deep.md`/`framer-fast.md` (#322,
    already shipped) are given one additive paragraph teaching this exact convention in this same
    change, since without it a REAL Framing run cannot produce a schema-valid Brief at all; no
    other already-shipped file is touched.

(3) The "least-supported load-bearing claim" a perturbation round (FR-ORC-9) assigns each
    participant to steelman is read directly from `relay_state.json`'s own persisted `claims`
    registry (`support` bucket, `load_bearing` flag -- both already written there by `relay.py`'s
    own `aggregate_round`, reused, never recomputed a second way), tie-broken by claim number.
    The single extra adversary a perturbation round spawns (FR-ORC-9) is minted via `stances.py`'s
    own `_sample_once` primitive directly, not its public `sample()` entry point: `sample()`'s
    `diversity_findings` gate checks whole-TEAM invariants (`model_tier_spread` requires >=2
    model tiers present, `adversary_count` requires exactly one across the set being checked),
    which a lone n=1 draw can never satisfy on its own (one stance is always exactly one model
    tier) regardless of `diversity_min` -- calling the public entry point for a singleton
    addendum is a category error, not a gap in schema validation, which this still runs
    (`validate.validate_kind("stance", ...)` against every candidate, same as `sample()` does
    internally). `_sample_once(n=1, ...)`'s own adversary-slot draw already always lands on the
    single slot (`randrange(1) == 0`), so forcing `posture="adversary"` afterward is defensive,
    not a fresh re-roll.

(4) FR-CNV-8's "package both cases for a frozen claim" (oscillating routing, FR-ORC-10) is
    assembled here, at the conductor layer, from already-persisted artifacts only (the claim's
    own statement, and the RAW statement/evidence of every Objection whose target is that claim,
    resolved by the same `obj|<pid>|<index>|<round>` alias key `relay.py`/`converge.py` already
    use) -- never authored prose, and never attribution (INV-O-12: a live run shows no participant
    id, even to the principal; only the finished Report does). `converge.py` itself is deliberately
    text-blind (FR-CNV-6) and therefore cannot be the one to assemble this; nothing about that
    guard is loosened by doing the assembly here from persisted text the Positions themselves
    already carry verbatim.

(5) `provenance --check FILE` (ACC-14, REQ-C1-02) is a LINE-based substring audit: every
    non-blank line of the checked text must appear verbatim (whitespace-normalized) inside the
    concatenation of every artifact this run has persisted so far (problem.txt, brief JSON files,
    every raw Position/Field/Verdict/Ledger under phase1/phase2, participants/decisions/
    known-answer JSON, the committed Report) plus this file's own fixed `TEMPLATES` registry. A
    line found nowhere is reported as an unattributed span. This is coarser than a true per-clause
    tokenizer, but satisfies the exact adversarial bar the corpus names (ACC-14: an inserted
    "helpful" sentence that traces to no persisted artifact and no template is always caught,
    since it is, by construction, a novel line no prior artifact could contain), and every
    principal-facing surface this file itself renders is deliberately LINE-ORIENTED (one field
    per line, a packet is checked against a corpus that already contains that SAME packet's own
    just-persisted copy, so the audit's real job is catching anything appended or changed AFTER
    that point) so the check is exact, never approximate, against this file's own output. The
    committed Report (`ledger.py`'s own `assemble_report`) is the one principal-facing surface
    THIS file does not itself render, and it used to be persisted only at a repo-root path
    (`docs/council/<run-id>.md`) entirely outside the run directory `_run_corpus_text` walks --
    `cmd_closing` now also writes it to `<run>/report.md` for exactly this reason, so the Report
    has a witness copy in the same corpus its own audit is run against, matching the "every
    artifact THIS RUN has persisted" framing rather than treating the Report as a second-class
    surface this audit cannot reach.

(6) Turn/cost budget accounting (C12): the Agent tool's return to the calling (conductor) session
    exposes no verified API for "how many turns did that spawn actually use" (unverified platform
    fact, design section 14's own discipline extended here). `spawns.log`'s own SubagentStart hook
    is start-events only (`hooks/spawn_log.py`'s own header: the stop-side accounting belongs to
    whichever party knows a round finished). This file does not attempt a second, invented
    accounting scheme: `R_max` (CFG-2, already the corpus's own primary bound) stays the
    authoritative termination trigger, exactly matching `converge.py`'s own already-shipped
    `is_budget_exhausted = round_ >= r_max` -- real per-turn dollar/token accounting is out of
    scope for wave 1 per ratified-design-rsi C12 (the unread `cost` field exists for a later wave).
    This same category of gap (no live orchestration inside `conductor.py acc`'s pure-Python
    fixture harness to observe against) is why `ACC-2` (attribution probe) and `ACC-10` (write
    containment) each verify a structural precondition rather than a live observation, per their
    own docstrings; ticket #454 is the filed follow-up that closes both with a real run.

(7) The framer WebFetch belt-and-brace (owner decision, #322's own open question, filed against
    this ticket after its original build): design section 11 grants framers WebFetch but only on
    a URL the Problem text itself names; that norm previously lived in agent prose alone
    (`framer-deep.md`/`framer-fast.md`'s "WebFetch only on a named URL"), with no independent
    pre-execution guard, unlike the lateral-channel restriction (`deny_lateral.py`, FR-BUD-4,
    belt-and-braces per design section 12). `hooks/deny_framer_fetch.py` closes that gap the same
    way: a `PreToolUse` guard matched on `WebFetch`. Two decisions it needed that this file now
    owns: (a) the ALLOWLIST itself is `init`'s own job, not the hook's: `_extract_urls` pulls
    every `https?://` token verbatim out of the Problem text into `run.json.allowed_urls` at
    `init` time, once, so the hook never re-parses the Problem itself (never re-implementing a
    second, possibly-divergent URL-extraction pass at hook time, this file's own "one script, one
    caller" discipline extended to a value computed once and read many times). (b) WHICH agent is
    calling is itself an unverified platform fact (design section 14: "whether hook input
    identifies the calling subagent... not relied on"): `stances` writes a
    `phase1/spawns/<Sx>.json`/`phase2/spawns/<Sx>.json` marker per participant at team
    composition time naming that stance's own agent (`framer-deep`/`framer-fast`/`researcher-
    deep`/`researcher-fast`, derived from phase + the stance's already-sampled model tier), and
    the hook treats a non-empty, unarchived `phase1/spawns/` as the STRUCTURAL, primary signal
    that a framer could legitimately be the caller (mirroring C5's own "real activity, not mere
    directory existence" check, and correct by construction: `phase1/spawns/` moves to
    `_archive/phase1/spawns/` in the SAME `rename()` call brief-freeze already uses for the rest
    of `phase1/`, so the signal disappears the instant Framing retires, with no separate archival
    step this file would need to remember). The hook input's own `agent_type`/`agent`/
    `subagent_type` field (already read this same way by `spawn_log.py`) is consulted FIRST as a
    cheap, opportunistic shortcut, never the sole basis for a deny: a positive framer match from
    it still gets the allowlist check, and an agent identity the hook cannot determine at all
    (neither signal fires) fails OPEN with a logged WARN, since the cost of wrongly restricting a
    researcher (who has no such restriction at all) is worse than the cost of an occasional
    unenforced framer fetch this file's own agent prose already discourages.

Usage: see `--help` on any subcommand. `selftest` and `acc --id ACC-N [--all]` are self-contained
(pure stdlib, no network, no real agent spawn); every other subcommand is meant to be driven by
`council-frame`/`council-solve`/`council-convene`'s own SKILL body via one Bash call per step.
"""
import argparse
import hashlib
import json
import os
import random
import re
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import run_dir  # noqa: E402
import stances as stances_mod  # noqa: E402
import relay as relay_mod  # noqa: E402
import converge as converge_mod  # noqa: E402
import ledger as ledger_mod  # noqa: E402
import validate as validate_mod  # noqa: E402

FIXTURES_ACC_DIR = SCRIPT_DIR / "fixtures" / "acc"

# ---------------------------------------------------------------------------
# Fixed, versioned templates (FR-ORC-13): the ONLY per-round text a packet ever carries beyond
# typed fields. Never per-round free text; a change to any of these is a template-version change,
# never a silent per-run edit.
# ---------------------------------------------------------------------------

TEMPLATES = {
    "packet_round0": (
        "Your packet follows as one JSON object. Return exactly one Position record and nothing "
        "else; any surrounding prose is discarded."
    ),
    "packet_round_n": (
        "Your packet, including this round's Field, follows as one JSON object. Return exactly "
        "one Position record and nothing else; any surrounding prose is discarded. This field "
        "has no authors; any inference about authorship is discarded."
    ),
    "packet_closing": (
        "This is the Closing round. Your packet follows as one JSON object. Return exactly one "
        "Position Change Ledger record and nothing else; any surrounding prose is discarded."
    ),
    "steelman_note": (
        "Additionally, this is a perturbation round: steelman claim {claim} as hard as your "
        "stance allows, and state explicitly whether it survives."
    ),
    "resubmit_note": (
        "Your prior return failed validation. Errors below; resubmit one corrected record and "
        "nothing else.\n{errors}"
    ),
    "field_notice": "This field has no authors. Any inference about authorship is discarded.",
}

CFG_DEFAULTS = {
    "n": 5,
    "r_max": {"framing": 3, "solving": 5},
    "theta": 0.90,
    "k": 2,
    "model_split": {"deep": 3, "fast": 2},
    "turns_per_round": {"research": 40, "debate": 30, "framing": 20},
    "cost_cap": None,
    "phase_split": {"framing": 30, "solving": 70},
    "dedupe_threshold": 0.92,
    "diversity_min": 0.60,
    "stance_attempts": 5,
    "web_access": {"researchers": True, "framers": False},
    "project_read": "read-only",
    "reframe_fresh_team": False,
    "retention_days": 30,
}

BRIEF_TAG_RE = re.compile(r"^\[([A-Z_:]+)\]\s*(.*)$")
BRIEF_TAG_TO_LIST = {
    "GOAL": "goals",
    "NON_GOAL": "non_goals",
    "STAKEHOLDER": "stakeholders",
}
CID_RE = re.compile(r"^C-[0-9]+$")


class ConductorError(Exception):
    """A fatal, named conductor-level error (bad usage, an unmet precondition, a run directory
    invariant violation). Always printed with a `conductor.py: FATAL` prefix and exit 1."""


# ---------------------------------------------------------------------------
# Small IO helpers
# ---------------------------------------------------------------------------

def _read_json(path, default=None):
    p = Path(path)
    if not p.exists():
        return default
    return json.loads(p.read_text())


def _write_json(path, data, sort_keys=True):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, sort_keys=sort_keys) + "\n")


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


def _claim_num(cid):
    try:
        return int(cid.split("-", 1)[1])
    except (IndexError, ValueError):
        return cid


def _append_audit(run_directory, record):
    """Append-only audit log (FR-PER-3): every machine invocation and spawn this file itself
    orchestrates, input/output hashes where applicable. Never raises; a logging failure must
    never block the protocol step it is merely recording."""
    try:
        run_directory = Path(run_directory)
        run_directory.mkdir(parents=True, exist_ok=True)
        record = dict(record)
        record["ts"] = _now_iso()
        with (run_directory / "audit.jsonl").open("a") as fh:
            fh.write(json.dumps(record) + "\n")
    except Exception:
        pass


def _sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sha256_json(obj):
    return _sha256_text(json.dumps(obj, sort_keys=True))


# ---------------------------------------------------------------------------
# Run-directory path helpers
# ---------------------------------------------------------------------------

PHASE_DIRNAME = {"framing": "phase1", "solving": "phase2"}


def resolve_run(run_arg):
    if run_arg:
        p = Path(run_arg)
        if not p.exists():
            raise ConductorError(f"--run {run_arg!r} does not exist")
        return p
    p = run_dir.resolve_run_dir()
    if p is None:
        raise ConductorError(
            "no --run given and no run could be resolved (RSI_RUN_ID unset, no runs/ directory); "
            "pass --run <run-dir> explicitly"
        )
    return p


def phase_root(run_directory, phase):
    return Path(run_directory) / PHASE_DIRNAME[phase]


def round_dir(run_directory, phase, round_):
    return phase_root(run_directory, phase) / "rounds" / str(round_)


def packets_dir(run_directory, phase, round_):
    return round_dir(run_directory, phase, round_) / "packets"


def returns_dir(run_directory, phase, round_):
    return round_dir(run_directory, phase, round_) / "returns"


def field_dir(run_directory, phase, round_):
    return round_dir(run_directory, phase, round_) / "field"


def verdict_path(run_directory, phase, round_):
    return round_dir(run_directory, phase, round_) / "verdict.json"


def state_dir(run_directory, phase):
    return phase_root(run_directory, phase) / "state"


def roster_path(run_directory, phase):
    return phase_root(run_directory, phase) / "participants.json"


def dropped_path(run_directory, phase):
    return phase_root(run_directory, phase) / "dropped.json"


def spawns_dir(run_directory, phase):
    return phase_root(run_directory, phase) / "spawns"


# Phase + model tier -> the one agent name that tier ever spawns for that phase (design section
# 11: one agent file per model tier, no per-spawn model override, decision 6). Used only to WRITE
# `spawns_dir()` markers at team composition; `deny_framer_fetch.py` reads the marker's own
# `agent` field back, never re-derives it from phase+model a second time.
AGENT_NAME_BY_PHASE_MODEL = {
    ("framing", "deep"): "framer-deep",
    ("framing", "fast"): "framer-fast",
    ("solving", "deep"): "researcher-deep",
    ("solving", "fast"): "researcher-fast",
}


def closing_dir(run_directory):
    return phase_root(run_directory, "solving") / "closing"


def _max_round(run_directory, phase):
    rounds_root = phase_root(run_directory, phase) / "rounds"
    if not rounds_root.is_dir():
        return None
    nums = sorted(int(p.name) for p in rounds_root.iterdir() if p.is_dir() and p.name.isdigit())
    return nums[-1] if nums else None


def _roster(run_directory, phase):
    return _read_json(roster_path(run_directory, phase), default={}) or {}


def _active_recipients(run_directory, phase):
    roster = _roster(run_directory, phase)
    dropped = _read_json(dropped_path(run_directory, phase), default={}) or {}
    return sorted(pid for pid in roster if pid not in dropped)


# ---------------------------------------------------------------------------
# init
# ---------------------------------------------------------------------------

def _default_config(overrides=None):
    cfg = json.loads(json.dumps(CFG_DEFAULTS))  # deep copy
    if overrides:
        for key, val in overrides.items():
            if isinstance(val, dict) and isinstance(cfg.get(key), dict):
                cfg[key].update(val)
            else:
                cfg[key] = val
    return cfg


_URL_RE = re.compile(r"https?://[^\s<>\"'()\[\]]+")


def _extract_urls(text):
    """Every `https?://` URL the Problem text names verbatim, order-preserving, deduplicated,
    trailing sentence punctuation stripped (decision 7: this is `run.json.allowed_urls`'
    ONE source, computed once at `init`, never re-parsed by `deny_framer_fetch.py` itself)."""
    urls = []
    seen = set()
    for match in _URL_RE.finditer(text):
        url = match.group(0).rstrip(".,;:!?)\"']")
        if url and url not in seen:
            seen.add(url)
            urls.append(url)
    return urls


def _read_config_overrides(config_arg):
    """`init --config`'s own reader (#466): unlike `_read_json`'s other call sites (roster_path,
    dropped_path, attempts_path), a missing path here is a caller mistake, never "no overrides" --
    the flag's entire purpose is an explicit override, so a bad value must refuse loudly rather
    than silently falling back to CFG_DEFAULTS. Three distinct outcomes: omitted entirely (this
    function is never called, see its caller) stays silent; a path that is not a readable file
    (including the common mistake of passing inline JSON text instead of a file path, ticket
    #466's own repro) is a named ConductorError; a readable file with invalid JSON is also a named
    ConductorError; a readable file with valid JSON returns its parsed overrides unchanged."""
    config_path = Path(config_arg)
    if not config_path.is_file():
        raise ConductorError(
            f"--config {config_arg!r} is not a readable file; --config requires a path to a JSON "
            "file (e.g. --config path/to/overrides.json), not inline JSON text"
        )
    try:
        return json.loads(config_path.read_text())
    except json.JSONDecodeError as exc:
        raise ConductorError(f"--config {config_arg!r} is not valid JSON: {exc}") from exc


def cmd_init(args):
    problem_text = Path(args.problem).read_text()
    overrides = _read_config_overrides(args.config) if args.config else {}
    config = _default_config(overrides)
    if args.n:
        config["n"] = args.n

    run_id = f"run-{datetime.now(timezone.utc):%Y%m%d%H%M%S}-{secrets.token_hex(3)}"
    out_root = Path(args.out_root) if args.out_root else (run_dir.plugin_data_dir() or Path.cwd()) / "runs"
    run_directory = out_root / run_id

    seed = args.seed if args.seed is not None else secrets.randbelow(2**31)
    run_obj = {
        "run_id": run_id,
        "config": config,
        "seed": int(seed),
        "status": "INIT",
        "created_at": _now_iso(),
        "cost": {"turns_spent": 0},
        "allowed_urls": _extract_urls(problem_text),
    }
    findings = validate_mod.validate_kind("run", run_obj)
    if findings:
        raise ConductorError(f"assembled run.json fails its own schema: {findings}")

    for sub in (
        "phase1/state", "phase1/rounds", "phase2/state", "phase2/rounds",
        "phase2/closing/packets", "phase2/closing/returns", "brief", "_archive", "stances",
    ):
        (run_directory / sub).mkdir(parents=True, exist_ok=True)

    _write_json(run_directory / "run.json", run_obj)
    (run_directory / "problem.txt").write_text(problem_text)
    _append_audit(run_directory, {"event": "init", "run_id": run_id, "problem_hash": _sha256_text(problem_text)})

    print(json.dumps({"run_id": run_id, "run": str(run_directory), "status": "INIT"}, indent=2))
    return 0


# ---------------------------------------------------------------------------
# stances (team composition: sample stances + mint participant ids)
# ---------------------------------------------------------------------------

def _framing_roster_for_offset(run_directory, run_obj):
    """REQ-C1-08's own zero-overlap continuation, three tiers (PR #452 review bugfix): (1)
    `run_obj["teams"]["framing"]`, written by THIS function's own caller the moment the Framing
    team was composed, survives brief-freeze's archival move since `run.json` is never touched by
    it -- the primary, always-correct source once a Framing team has ever been composed. (2) a
    run whose `run.json` predates this field (or one hand-constructed by an older fixture) but
    whose `phase1/` HAS already been archived: read `_archive/phase1/participants.json` directly,
    the same file the now-missing `teams.framing` would have been copied from. (3) `phase1/` still
    un-archived (an unusual call order no SKILL body uses, `stances --phase solving` invoked
    before `brief-freeze`): the ORIGINAL `_roster(run_directory, "framing")` read, still correct
    in that case. A run that never composed a Framing team at all (`council-solve` given an
    externally-approved Brief) correctly falls through every tier to `{}`, offset 0."""
    teams = run_obj.get("teams") or {}
    if teams.get("framing"):
        return teams["framing"]
    archived = _read_json(run_directory / "_archive" / "phase1" / "participants.json", default=None)
    if archived:
        return archived
    return _roster(run_directory, "framing")


def cmd_stances(args):
    run_directory = resolve_run(args.run)
    run_obj = _read_json(run_directory / "run.json")
    if run_obj is None:
        raise ConductorError(f"{run_directory}: no run.json found")
    config = run_obj["config"]
    n = args.n or config["n"]

    # Zero participant-id overlap (REQ-C1-08): numbering continues across phases, never resets.
    id_offset = 0
    if args.phase == "solving":
        framing_roster = _framing_roster_for_offset(run_directory, run_obj)
        id_offset = len(framing_roster)

    phase_seed = f"{run_obj['seed']}:{args.phase}"
    try:
        result = stances_mod.sample(
            n=n, seed=phase_seed, attempts=config["stance_attempts"],
            model_split=None, phase=args.phase, diversity_min=config["diversity_min"],
        )
    except stances_mod.StanceDiversityError as exc:
        raise ConductorError(str(exc)) from exc

    if args.extra_adversary:
        # FR-ORC-9: one extra adversary stance, spawned for the perturbation round only. Minted
        # via `_sample_once` directly, not the public `sample()` entry point -- see scope-filling
        # decision 3 above: `sample()`'s own `diversity_findings` gate checks whole-TEAM
        # invariants (>=2 model tiers present, exactly one adversary across the SET being
        # checked) that a lone n=1 draw can never satisfy on its own, so calling it here would
        # unconditionally raise regardless of `diversity_min`. `_sample_once(n=1, ...)`'s own
        # adversary-slot draw always lands on the single slot (`randrange(1) == 0`); the schema
        # check `sample()` would also have run is still run here, unconditionally.
        postures_by_name, stance_schema = stances_mod._load_postures()
        priority_terms = stance_schema["properties"]["priority_order"]["items"]["enum"]
        extra_rng = random.Random(f"{phase_seed}:extra-adversary")
        extra_stances = stances_mod._sample_once(
            n=1, rng=extra_rng, postures_by_name=postures_by_name,
            model_split={"deep": 1, "fast": 0}, phase=args.phase, priority_terms=priority_terms,
        )
        schema_findings = []
        for s in extra_stances:
            schema_findings.extend(validate_mod.validate_kind("stance", s))
        if schema_findings:
            raise ConductorError(f"extra-adversary stance failed schema/stance.json: {schema_findings}")
        adversary_stance = dict(extra_stances[0])
        adversary_stance["posture"] = "adversary"
        result["stances"] = result["stances"] + [adversary_stance]

    out_dir = phase_root(run_directory, args.phase).parent / "stances" / args.phase
    out_dir.mkdir(parents=True, exist_ok=True)
    spawns_out_dir = spawns_dir(run_directory, args.phase)
    spawns_out_dir.mkdir(parents=True, exist_ok=True)
    roster = {}
    for i, stance in enumerate(result["stances"]):
        pid = f"P{id_offset + i + 1}"
        stance_out = dict(stance)
        stance_out["id"] = f"S{i + 1}"
        (out_dir / f"{stance_out['id']}.json").write_text(json.dumps(stance_out, indent=2) + "\n")
        roster[pid] = {"stance_id": stance_out["id"], "model": stance_out["model"], "posture": stance_out["posture"]}
        # Decision 7: the structural "which agent is this" marker `deny_framer_fetch.py` reads
        # back, written at the SAME moment the roster entry is, never a separate pass that could
        # observe a roster with no matching marker (or vice versa).
        agent_name = AGENT_NAME_BY_PHASE_MODEL[(args.phase, stance_out["model"])]
        _write_json(spawns_out_dir / f"{stance_out['id']}.json", {
            "stance_id": stance_out["id"], "pid": pid, "agent": agent_name, "phase": args.phase,
        })

    _write_json(roster_path(run_directory, args.phase), roster)

    # Both phases' rosters live in run.json.teams (PR #452 review bugfix), NEVER the single
    # flat `<run>/participants.json` file this replaces: run.json is untouched by phase1's own
    # archival rename, so writing per-phase here is the one write that survives brief-freeze.
    run_obj.setdefault("teams", {})[args.phase] = roster
    schema_findings = validate_mod.validate_kind("run", run_obj)
    if schema_findings:
        raise ConductorError(f"run.json fails its own schema after recording teams.{args.phase}: {schema_findings}")
    _write_json(run_directory / "run.json", run_obj)

    _append_audit(run_directory, {
        "event": "stances", "phase": args.phase, "n": len(roster),
        "diversity_score": result.get("diversity_score"),
    })
    print(json.dumps({"phase": args.phase, "roster": roster, "diversity_score": result.get("diversity_score")}, indent=2))
    return 0


# ---------------------------------------------------------------------------
# packet
# ---------------------------------------------------------------------------

def _load_stance(run_directory, phase, pid):
    roster = _roster(run_directory, phase)
    entry = roster.get(pid)
    if entry is None:
        raise ConductorError(f"{pid!r} is not on the {phase} roster")
    stance_path = phase_root(run_directory, phase).parent / "stances" / phase / f"{entry['stance_id']}.json"
    return _read_json(stance_path)


def _own_history(run_directory, phase, pid, upto_round):
    history = []
    for r in range(upto_round):
        pos = _read_json(returns_dir(run_directory, phase, r) / f"{pid}.json")
        if pos is not None:
            history.append(pos)
    return history


def _turns_cap(config, phase, round_):
    if phase == "framing":
        return config["turns_per_round"]["framing"]
    return config["turns_per_round"]["research" if round_ == 0 else "debate"]


def cmd_packet(args):
    run_directory = resolve_run(args.run)
    run_obj = _read_json(run_directory / "run.json")
    config = run_obj["config"]

    phase1_rounds = run_directory / "phase1" / "rounds"
    if args.phase == "solving" and phase1_rounds.is_dir() and any(phase1_rounds.iterdir()):
        raise ConductorError(
            "phase1/ carries real Framing round activity but was never archived; call "
            "brief-freeze before building any solving packet (C5 hard retirement, INV-O-5). A "
            "run that never used Framing at all (council-solve given an externally-approved "
            "Brief) has an empty phase1/ skeleton and is not blocked by this check."
        )

    stance = _load_stance(run_directory, args.phase, args.recipient)
    is_closing = args.round == "closing"
    round_num = None if is_closing else int(args.round)

    packet = {"stance": stance}
    if is_closing:
        packet["preamble"] = TEMPLATES["packet_closing"]
        final_round = _max_round(run_directory, args.phase)
        packet["own_history"] = _own_history(run_directory, args.phase, args.recipient, (final_round or 0) + 1)
        packet["final_field"] = _read_json(field_dir(run_directory, args.phase, final_round) / f"{args.recipient}.json") if final_round is not None else None
        final_verdict = _read_json(verdict_path(run_directory, args.phase, final_round)) if final_round is not None else None
        packet["final_verdict_summary"] = None if final_verdict is None else {
            "status": final_verdict["status"], "agreement_rate": final_verdict["agreement_rate"],
        }
    else:
        packet["own_history"] = _own_history(run_directory, args.phase, args.recipient, round_num)
        packet["budget"] = {
            "turns_remaining_this_round": _turns_cap(config, args.phase, round_num),
            "run_cost_remaining_pct": 100,
        }
        if round_num == 0:
            packet["preamble"] = TEMPLATES["packet_round0"]
        else:
            packet["preamble"] = TEMPLATES["packet_round_n"]
            packet["field"] = _read_json(field_dir(run_directory, args.phase, round_num - 1) / f"{args.recipient}.json")
        if args.phase == "framing":
            packet["problem_text"] = (run_directory / "problem.txt").read_text()
        else:
            packet["brief"] = _read_json(run_directory / "brief" / "approved.json")
        if args.steelman_claim:
            packet["steelman_assignment"] = TEMPLATES["steelman_note"].format(claim=args.steelman_claim)

    out_dir = closing_dir(run_directory) / "packets" if is_closing else packets_dir(run_directory, args.phase, round_num)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{args.recipient}.json"
    _write_json(out_path, packet, sort_keys=False)
    _append_audit(run_directory, {
        "event": "packet", "phase": args.phase, "round": args.round, "recipient": args.recipient,
        "packet_hash": _sha256_json(packet),
    })
    print(json.dumps(packet, indent=2, sort_keys=False))
    return 0


# ---------------------------------------------------------------------------
# ingest
# ---------------------------------------------------------------------------

def cmd_ingest(args):
    run_directory = resolve_run(args.run)
    raw_text = Path(args.return_file).read_text()
    try:
        data = json.loads(raw_text)
    except Exception as exc:
        print(json.dumps({"ok": False, "findings": [{"path": "$", "rule": "parse_error", "message": str(exc)}]}, indent=2))
        return 1

    is_closing = args.round == "closing"
    kind = "ledger" if is_closing else "position"
    findings = validate_mod.validate_kind(kind, data) if isinstance(data, dict) else [
        {"path": "$", "rule": "type", "message": "top-level return is not a JSON object"}
    ]

    link_report = None
    if is_closing and not findings:
        final_round = _max_round(run_directory, "solving")
        raw_by_round = {
            r: {p.stem: json.loads(p.read_text()) for p in sorted(returns_dir(run_directory, "solving", r).glob("*.json"))}
            for r in range(final_round + 1)
        } if final_round is not None else {}
        state = converge_mod.load_relay_state(state_dir(run_directory, "solving"))
        structural = ledger_mod._structural_by_round(raw_by_round)
        history = converge_mod.build_history(structural, state, final_round or 0)
        final_verdict = _read_json(verdict_path(run_directory, "solving", final_round)) if final_round is not None else {}
        link_report = ledger_mod.link_check_ledger(data, history, state.get("claims", {}), final_verdict or {})
        if not ledger_mod._link_check_clean(link_report):
            findings = [
                {"path": f"concessions[{c['index']}]", "rule": "unlinked_concession", "message": c["reason"]}
                for c in link_report["concessions"] if not c["ok"]
            ] + [
                {"path": f"survivals[{s['index']}]", "rule": "untested_survival", "message": s["reason"]}
                for s in link_report["survivals"] if not s["ok"]
            ]

    out_dir = closing_dir(run_directory) / "returns" if is_closing else returns_dir(run_directory, args.phase, int(args.round))
    result = {"ok": not findings, "findings": findings}

    accepted_on_second_offense = False
    if findings and is_closing and link_report is not None:
        # FR-LED-2: an unlinked concession/untested survival is returned ONCE for repair; on a
        # SECOND offense it is accepted anyway so `ledger.py report`'s own rendering can flag it
        # (`unsupported_concession`/`untested_survival`) rather than blocking Closing forever --
        # `ledger.py` itself never refuses a Report over a merely-flagged entry, only over the
        # separate structural guards (provenance, Solution invariant, required Minority Report).
        attempts_path = closing_dir(run_directory) / "attempts.json"
        attempts = _read_json(attempts_path, default={}) or {}
        strikes = attempts.get(args.recipient, 0) + 1
        attempts[args.recipient] = strikes
        _write_json(attempts_path, attempts)
        accepted_on_second_offense = strikes >= 2

    if findings and not accepted_on_second_offense:
        print(json.dumps(result, indent=2))
        return 1
    if accepted_on_second_offense:
        result = {"ok": True, "findings": findings, "accepted_on_second_offense": True}

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{args.recipient}.json").write_text(json.dumps(data, indent=2) + "\n")
    _append_audit(run_directory, {
        "event": "ingest", "phase": args.phase, "round": args.round, "recipient": args.recipient,
        "kind": kind, "input_hash": _sha256_json(data),
    })
    print(json.dumps(result, indent=2))
    return 0


# ---------------------------------------------------------------------------
# relay
# ---------------------------------------------------------------------------

def cmd_relay(args):
    run_directory = resolve_run(args.run)
    run_obj = _read_json(run_directory / "run.json")
    round_num = int(args.round)
    recipients = _active_recipients(run_directory, args.phase)
    # A participant added mid-phase (the perturbation round's extra adversary, decision 3) is not
    # yet on the roster file; include anyone who actually returned a Position this round too.
    returned = sorted(p.stem for p in returns_dir(run_directory, args.phase, round_num).glob("*.json"))
    recipients = sorted(set(recipients) | set(returned))

    assignments = None
    if round_num >= 1:
        prev_verdict = _read_json(verdict_path(run_directory, args.phase, round_num - 1))
        if prev_verdict:
            assignments = prev_verdict.get("assignments")

    brief_hash = None
    if args.phase == "solving":
        approved = _read_json(run_directory / "brief" / "approved.json")
        brief_hash = approved.get("hash") if approved else None

    try:
        summary = relay_mod.build(
            round_=round_num, seed=run_obj["seed"],
            positions_dir=returns_dir(run_directory, args.phase, round_num),
            recipients=recipients, state_dir=state_dir(run_directory, args.phase),
            out_dir=field_dir(run_directory, args.phase, round_num),
            brief_hash=brief_hash, turns_remaining=_turns_cap(run_obj["config"], args.phase, round_num),
            cost_remaining_pct=100, assignments=assignments,
        )
    except (relay_mod.ClaimMappingChangedError, ValueError, RuntimeError) as exc:
        raise ConductorError(str(exc)) from exc

    for f in summary["failures"]:
        prior = _read_json(dropped_path(run_directory, args.phase), default={}) or {}
        strikes = prior.get(f["participant"], {}).get("strikes", 0) + 1
        prior[f["participant"]] = {"reason": "validation failure", "round": round_num, "strikes": strikes}
        if strikes >= 2:
            _write_json(dropped_path(run_directory, args.phase), prior)

    _append_audit(run_directory, {"event": "relay", "phase": args.phase, "round": round_num, "failures": len(summary["failures"])})
    print(json.dumps(summary, indent=2))
    return 0


# ---------------------------------------------------------------------------
# verdict
# ---------------------------------------------------------------------------

def _load_positions_by_round(run_directory, phase, max_round):
    out = {}
    for r in range(max_round + 1):
        d = returns_dir(run_directory, phase, r)
        out[r] = {p.stem: json.loads(p.read_text()) for p in sorted(d.glob("*.json"))} if d.is_dir() else {}
    return out


def cmd_verdict(args):
    run_directory = resolve_run(args.run)
    run_obj = _read_json(run_directory / "run.json")
    round_num = int(args.round)
    state = converge_mod.load_relay_state(state_dir(run_directory, args.phase))
    positions_by_round = _load_positions_by_round(run_directory, args.phase, round_num)
    try:
        verdict = converge_mod.compute_verdict(round_num, positions_by_round, state, run_obj["config"], args.phase)
    except (converge_mod.UnknownAliasError, converge_mod.ConvergenceInvariantError, RuntimeError, ValueError) as exc:
        raise ConductorError(str(exc)) from exc

    _write_json(verdict_path(run_directory, args.phase, round_num), verdict)
    _append_audit(run_directory, {"event": "verdict", "phase": args.phase, "round": round_num, "status": verdict["status"]})
    print(json.dumps({"round": round_num, "status": verdict["status"], "agreement_rate": verdict["agreement_rate"]}, indent=2))
    return 0


# ---------------------------------------------------------------------------
# route
# ---------------------------------------------------------------------------

def _least_supported_load_bearing(state):
    support_rank = {"none": 0, "some": 1, "most": 2, "all": 3}
    candidates = [(gid, e) for gid, e in state.get("claims", {}).items() if e.get("load_bearing")]
    if not candidates:
        return None
    return min(candidates, key=lambda kv: (support_rank.get(kv[1].get("support", "none"), 0), _claim_num(kv[0])))[0]


def _obj_alias_lookup(state, oid):
    for alias_key, mapped in state.get("aliases", {}).items():
        if mapped == oid and alias_key.startswith("obj|"):
            _, pid, index, round_ = alias_key.split("|", 3)
            return pid, int(index), int(round_)
    return None


def _case_package(run_directory, phase, state, claim_id, max_round):
    """FR-CNV-8: both cases for a frozen claim, assembled from persisted artifacts only, with no
    attribution (a live run reveals stance/model/participant identity only in the final Report,
    C13/INV-O-12); scope-filling decision 4."""
    claim_entry = state.get("claims", {}).get(claim_id, {})
    objections = []
    for alias_key, oid in state.get("aliases", {}).items():
        if not alias_key.startswith("obj|"):
            continue
        _, pid, index, round_str = alias_key.split("|", 3)
        raw = _read_json(returns_dir(run_directory, phase, int(round_str)) / f"{pid}.json")
        if not raw:
            continue
        idx = int(index)
        objs = raw.get("objections", [])
        if idx >= len(objs) or objs[idx].get("target") != claim_id:
            continue
        objections.append({
            "id": oid, "statement": objs[idx]["statement"], "evidence": objs[idx].get("evidence", []),
            "severity": objs[idx]["severity"],
        })
    return {
        "claim": claim_id,
        "supporting": {"statement": claim_entry.get("statement", ""), "support": claim_entry.get("support")},
        "opposing": sorted(objections, key=lambda o: o["id"]),
    }


def cmd_route(args):
    run_directory = resolve_run(args.run)
    round_num = int(args.round)
    verdict = _read_json(verdict_path(run_directory, args.phase, round_num))
    if verdict is None:
        raise ConductorError(f"no verdict.json for {args.phase} round {round_num}")
    status = verdict["status"]

    if status == "continue":
        result = {"action": "advance", "phase": args.phase, "next_round": round_num + 1}
    elif status == "premature":
        state = converge_mod.load_relay_state(state_dir(run_directory, args.phase))
        result = {
            "action": "perturbation_round", "phase": args.phase, "next_round": round_num + 1,
            "steelman_claim": _least_supported_load_bearing(state), "spawn_extra_adversary": True,
        }
    elif status == "oscillating":
        state = converge_mod.load_relay_state(state_dir(run_directory, args.phase))
        cases = [_case_package(run_directory, args.phase, state, cid, round_num) for cid in verdict.get("frozen", [])]
        result = {
            "action": "freeze_for_principal", "phase": args.phase, "next_round": round_num + 1,
            "frozen_claims": cases,
        }
    elif status in ("converged", "budget_exhausted"):
        if args.phase == "framing":
            result = {"action": "brief_review", "final_round": round_num, "status": status}
        else:
            result = {"action": "closing", "final_round": round_num, "status": status}
    else:
        raise ConductorError(f"unknown verdict status {status!r}")

    _append_audit(run_directory, {"event": "route", "phase": args.phase, "round": round_num, "action": result["action"]})
    print(json.dumps(result, indent=2))
    return 0


# ---------------------------------------------------------------------------
# brief-review / brief-freeze
# ---------------------------------------------------------------------------

def _next_brief_version(run_directory):
    briefs = sorted((run_directory / "brief").glob("v*.json"))
    nums = [int(p.stem[1:]) for p in briefs if p.stem[1:].isdigit()]
    return (max(nums) + 1) if nums else 0


def _assemble_brief_candidate(run_directory, final_round):
    """Scope-filling decision 2: structural tag-prefix routing of Framing claims into Brief
    fields. Never reads a claim's remaining text for MEANING, only for its declared, literal
    bracket-delimited section tag."""
    state = converge_mod.load_relay_state(state_dir(run_directory, "framing"))
    verdict = _read_json(verdict_path(run_directory, "framing", final_round)) or {}
    raw_by_round = _load_positions_by_round(run_directory, "framing", final_round)
    consensus = set(verdict.get("consensus", []))
    contested = set(verdict.get("contested", []))

    def _first_claim_record(gid):
        for r in sorted(raw_by_round):
            for pos in raw_by_round[r].values():
                for c in pos.get("claims", []):
                    if state["aliases"].get(f"{_owner_pid(raw_by_round, r, c)}|{c['id']}|{r}") == gid:
                        return c
        return None

    def _owner_pid(raw_by_round, r, claim):
        for pid, pos in raw_by_round[r].items():
            if claim in pos.get("claims", []):
                return pid
        return None

    brief = {
        "version": _next_brief_version(run_directory), "problem_statement": (run_directory / "problem.txt").read_text().strip()[:2000],
        "goals": [], "non_goals": [], "constraints": [], "success_criteria": [], "assumptions": [],
        "unknowns": [], "stakeholders": [], "questions_for_user": [],
    }

    for gid in sorted(state.get("claims", {}), key=_claim_num):
        entry = state["claims"][gid]
        statement = entry.get("statement", "")
        match = BRIEF_TAG_RE.match(statement)
        tag, body = (match.group(1), match.group(2)) if match else (None, statement)

        if gid in contested:
            objs = _case_package(run_directory, "framing", state, gid, final_round)["opposing"]
            brief["questions_for_user"].append({
                "question": f"Contested framing claim {gid}: {body}",
                "options": [gid, "reject"],
                "positions": [body] + [o["statement"] for o in objs],
            })
            continue
        if gid not in consensus:
            continue

        claim = _first_claim_record(gid) or {}
        if tag == "GOAL" or tag == "NON_GOAL" or tag == "STAKEHOLDER":
            brief[BRIEF_TAG_TO_LIST[tag]].append(body)
        elif tag in ("CONSTRAINT:HARD", "CONSTRAINT:SOFT"):
            brief["constraints"].append({"statement": body, "kind": tag.split(":")[1].lower(), "source": "inferred"})
        elif tag in ("ASSUMPTION:USER", "ASSUMPTION:INFERRED"):
            brief["assumptions"].append({
                "statement": body,
                "provenance": "user-confirmed" if tag == "ASSUMPTION:USER" else "inferred",
            })
        elif tag == "CRITERION":
            evidence = claim.get("evidence") or []
            observable = evidence[0]["ref"] if evidence else None
            procedure = claim.get("falsifier")
            if observable and procedure:
                brief["success_criteria"].append({"statement": body, "check": {"observable": observable, "procedure": procedure}})
            else:
                brief["questions_for_user"].append({
                    "question": f"No checkable success criterion given for: {body}",
                    "options": ["supply a check", "drop this criterion"],
                    "positions": [body],
                })
        else:
            brief["unknowns"].append(statement)

    return brief


def cmd_brief_review(args):
    run_directory = resolve_run(args.run)
    final_round = _max_round(run_directory, "framing")
    if final_round is None:
        raise ConductorError("no Framing rounds have run yet")
    brief = _assemble_brief_candidate(run_directory, final_round)
    _write_json(run_directory / "brief" / f"v{brief['version']}.json", brief)
    findings = validate_mod.validate_kind("brief", brief)
    ready = not findings and not brief["questions_for_user"]
    _append_audit(run_directory, {"event": "brief_review", "version": brief["version"], "ready": ready})
    print(json.dumps({"brief": brief, "schema_findings": findings, "ready_for_approval": ready}, indent=2))
    return 0


def cmd_brief_freeze(args):
    run_directory = resolve_run(args.run)
    approved = json.loads(Path(args.approved).read_text())
    approved = {k: v for k, v in approved.items() if k != "hash"}
    findings = validate_mod.validate_kind("brief", approved)
    if findings:
        raise ConductorError(f"approved Brief fails brief.json (PROC-3: every success criterion must carry a check): {findings}")
    if approved.get("questions_for_user"):
        raise ConductorError("approved Brief still carries unresolved questions_for_user (FR-FRM-3)")

    approved["hash"] = _sha256_json(approved)
    _write_json(run_directory / "brief" / "approved.json", approved, sort_keys=False)

    archive_root = run_directory / "_archive"
    archive_root.mkdir(parents=True, exist_ok=True)
    phase1_dir = run_directory / "phase1"
    if phase1_dir.exists():
        phase1_dir.rename(archive_root / "phase1")

    run_obj = _read_json(run_directory / "run.json")
    run_obj["status"] = "BRIEF_FROZEN"
    _write_json(run_directory / "run.json", run_obj)
    _append_audit(run_directory, {"event": "brief_freeze", "hash": approved["hash"]})
    print(json.dumps({"hash": approved["hash"], "archived": str(archive_root / "phase1")}, indent=2))
    return 0


# ---------------------------------------------------------------------------
# closing
# ---------------------------------------------------------------------------

def cmd_closing(args):
    run_directory = resolve_run(args.run)
    final_round = _max_round(run_directory, "solving")
    if final_round is None:
        raise ConductorError("no Solving rounds have run yet")

    roster = _roster(run_directory, "solving")
    ledgers_dir = closing_dir(run_directory) / "returns"
    have = {p.stem for p in ledgers_dir.glob("*.json")} if ledgers_dir.is_dir() else set()
    missing = sorted(set(roster) - have)
    if missing:
        print(json.dumps({"action": "await_ledgers", "missing": missing}, indent=2))
        return 0

    try:
        markdown, findings = ledger_mod.assemble_report(run_directory)
    except ledger_mod.LedgerAssemblyRefused as exc:
        raise ConductorError(f"Report assembly refused: {exc}") from exc

    run_obj = _read_json(run_directory / "run.json")
    out_path = Path(args.repo_root) / "docs" / "council" / f"{run_obj['run_id']}.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(markdown)
    # Also persisted under the run's OWN directory (never the committed copy's location, which
    # is `docs/council/` per ledger.py's own header): `provenance --check` (scope-filling
    # decision 5) treats "every artifact this run has persisted" as its corpus, and the committed
    # Report genuinely is one -- it was previously findable only at a repo-root path outside the
    # run directory entirely, so a provenance audit run against it had no witness copy to compare
    # against and would fail wholesale, on genuine output and tampered alike (ACC-14).
    (run_directory / "report.md").write_text(markdown)

    run_obj["status"] = "ABORTED" if run_obj.get("status") == "ABORTED" else "DONE"
    _write_json(run_directory / "run.json", run_obj)
    _append_audit(run_directory, {"event": "closing", "report": str(out_path), "status": run_obj["status"]})
    print(json.dumps({"action": "done", "report": str(out_path), "status": run_obj["status"], "findings": findings}, indent=2))
    return 0


# ---------------------------------------------------------------------------
# resume / status / abort
# ---------------------------------------------------------------------------

def _next_action(run_directory):
    run_obj = _read_json(run_directory / "run.json")
    if run_obj is None:
        raise ConductorError(f"{run_directory}: no run.json")
    status = run_obj["status"]
    if status in ("DONE", "ABORTED"):
        return {"action": "terminal", "status": status}

    phase = "solving" if status in (
        "BRIEF_FROZEN", "SOLVING_R0", "SOLVING_ROUND", "SOLVING_PERTURB", "SOLVING_FREEZE", "CLOSING",
    ) else "framing"

    if phase == "solving" and not roster_path(run_directory, "solving").exists():
        return {"action": "compose_team", "phase": "solving"}
    if phase == "framing" and not roster_path(run_directory, "framing").exists():
        return {"action": "compose_team", "phase": "framing"}

    if status == "BRIEF_REVIEW":
        return {"action": "await_principal_brief_decision"}
    if status == "BRIEF_FROZEN" and _max_round(run_directory, "solving") is None:
        return {"action": "advance", "phase": "solving", "next_round": 0}

    r = _max_round(run_directory, phase)
    if r is None:
        return {"action": "advance", "phase": phase, "next_round": 0}

    recipients = _active_recipients(run_directory, phase)
    have_returns = {p.stem for p in returns_dir(run_directory, phase, r).glob("*.json")}
    if not set(recipients) <= have_returns:
        return {"action": "await_returns", "phase": phase, "round": r, "missing": sorted(set(recipients) - have_returns)}
    if not field_dir(run_directory, phase, r).exists():
        return {"action": "relay", "phase": phase, "round": r}
    if not verdict_path(run_directory, phase, r).exists():
        return {"action": "verdict", "phase": phase, "round": r}
    verdict = _read_json(verdict_path(run_directory, phase, r))
    if verdict["status"] in ("converged", "budget_exhausted") and phase == "solving":
        return {"action": "closing", "final_round": r}
    if verdict["status"] in ("converged", "budget_exhausted") and phase == "framing":
        return {"action": "brief_review", "final_round": r}
    return {"action": "route", "phase": phase, "round": r}


def cmd_resume(args):
    run_directory = resolve_run(args.run)
    action = _next_action(run_directory)
    print(json.dumps(action, indent=2))
    return 0


def cmd_status(args):
    run_directory = resolve_run(args.run)
    run_obj = _read_json(run_directory / "run.json")
    lines = [f"run: {run_obj['run_id']}", f"status: {run_obj['status']}"]
    for phase in ("framing", "solving"):
        r = _max_round(run_directory, phase)
        if r is None:
            continue
        v = _read_json(verdict_path(run_directory, phase, r))
        if v:
            lines.append(
                f"{phase} round {r}: status={v['status']} agreement_rate={v['agreement_rate']} "
                f"unverified_load_bearing={len(v['unverified_load_bearing'])}"
            )
    print("\n".join(lines))
    return 0


def cmd_abort(args):
    run_directory = resolve_run(args.run)
    run_obj = _read_json(run_directory / "run.json")
    run_obj["status"] = "ABORTED"
    run_obj["paused_at"] = _now_iso()
    _write_json(run_directory / "run.json", run_obj)
    _append_audit(run_directory, {"event": "abort", "reason": args.reason})
    print(json.dumps({"status": "ABORTED", "reason": args.reason}, indent=2))
    return 0


# ---------------------------------------------------------------------------
# provenance
# ---------------------------------------------------------------------------

def _run_corpus_text(run_directory):
    run_directory = Path(run_directory)
    parts = list(TEMPLATES.values())
    for name in ("problem.txt", "report.md"):
        p = run_directory / name
        if p.exists():
            parts.append(p.read_text())
    for pattern in ("brief/*.json", "participants.json", "decisions.json", "known_answer.json"):
        for p in run_directory.glob(pattern):
            parts.append(p.read_text())
    for phase_dirname in ("phase1", "phase2", "_archive/phase1"):
        base = run_directory / phase_dirname
        if not base.is_dir():
            continue
        for p in base.rglob("*.json"):
            try:
                parts.append(p.read_text())
            except Exception:
                pass
    return "\n".join(parts)


def cmd_provenance(args):
    run_directory = resolve_run(args.run) if args.run else None
    corpus = _run_corpus_text(run_directory) if run_directory else "\n".join(TEMPLATES.values())
    normalized_corpus = " ".join(corpus.split())
    text = Path(args.check).read_text()

    unattributed = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        normalized = " ".join(stripped.split())
        if normalized not in normalized_corpus:
            unattributed.append(stripped)

    result = {"file": str(args.check), "clean": not unattributed, "unattributed_spans": unattributed}
    print(json.dumps(result, indent=2))
    return 0 if not unattributed else 1


# ---------------------------------------------------------------------------
# acc (acceptance fixtures)
# ---------------------------------------------------------------------------

ACC_IDS = [f"ACC-{i}" for i in range(1, 15)]

# spec-rsi's own "Agent verification" section names AC-C1-08 as a SEPARATE acceptance criterion
# (not one of the corpus's own fixed ACC-1..ACC-14, section 10.1) still needing a fixture harness
# "Council's own build (the wave that ships council-convene) must create" -- this ticket (#323) IS
# that wave. Kept in its own list, never folded into ACC_IDS, so `len(ACC_IDS)` and every reader
# of "all fourteen ACC-1..ACC-14 fixtures" (README, spec-rsi AC-C1-16) stays exactly fourteen;
# `acc --all` still runs it (PR #452 review, item 3: REQ-C1-08 zero-overlap continuation AND
# REQ-C1-10 both-teams Run metadata), `acc --id AC-C1-08` runs it alone.
EXTRA_ACC_IDS = ["AC-C1-08"]


def _load_acc_fixture(acc_id):
    fixture_path = FIXTURES_ACC_DIR / acc_id / "fixture.py"
    if not fixture_path.exists():
        raise ConductorError(f"no fixture at {fixture_path}")
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"acc_fixture_{acc_id.replace('-', '_')}", fixture_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _run_one_acc(acc_id):
    module = _load_acc_fixture(acc_id)
    conductor_module = sys.modules[__name__]
    try:
        passed, detail = module.run(conductor_module)
    except Exception as exc:  # a fixture that raises is a fail, never a crash of `acc --all`
        return False, f"raised {type(exc).__name__}: {exc}"
    return bool(passed), str(detail)


def cmd_acc(args):
    ids = ACC_IDS + EXTRA_ACC_IDS if args.all else [args.id]
    results = {}
    ok = True
    for acc_id in ids:
        passed, detail = _run_one_acc(acc_id)
        results[acc_id] = {"passed": passed, "detail": detail}
        ok = ok and passed
    print(json.dumps(results, indent=2))
    return 0 if ok else 1


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------

def _mk_position(round_, thesis="A thesis.", claims=None, agreement_vector=None, objections=None,
                  verifications=None, concessions=None, round0_contract=None):
    return {
        "round": round_, "thesis": thesis, "claims": claims or [],
        "agreement_vector": agreement_vector or {}, "abstain_reasons": {},
        "objections": objections or [], "verifications": verifications or [],
        "concessions": concessions or [], "what_would_change_my_mind": [], "open_questions": [],
        **({"round0_contract": round0_contract} if round0_contract else {}),
    }


def _mk_claim(local_id, statement, load_bearing=True, evidence=None):
    return {
        "id": local_id, "statement": statement, "confidence": 0.7,
        "evidence": evidence if evidence is not None else [{"kind": "derivation", "ref": "reasoning", "captured_at": "2026-09-04"}],
        "falsifier": "A falsifier.", "load_bearing": load_bearing,
    }


def selftest():
    import tempfile
    import shutil
    import io
    import contextlib

    failures = []
    tmp_root = Path(tempfile.mkdtemp(prefix="conductor_selftest_"))
    old_env = dict(os.environ)
    try:
        os.environ["CLAUDE_PLUGIN_DATA"] = str(tmp_root)
        os.environ.pop("RSI_RUN_ID", None)

        problem_path = tmp_root / "problem.txt"
        problem_path.write_text("Should the team adopt a blue-green deploy strategy?")

        def call(argv):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = main(["conductor.py"] + argv)
            return code, buf.getvalue()

        def call_with_stderr(argv):
            out_buf, err_buf = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
                code = main(["conductor.py"] + argv)
            return code, out_buf.getvalue(), err_buf.getvalue()

        code, out = call(["init", "--problem", str(problem_path), "--n", "3", "--seed", "42"])
        if code != 0:
            failures.append(f"init failed: {out}")
        run_directory = Path(json.loads(out)["run"])
        # `--config` omitted entirely: defaults apply silently (ticket #466, unchanged case).
        omitted_run_obj = json.loads((run_directory / "run.json").read_text())
        if omitted_run_obj["config"]["r_max"] != CFG_DEFAULTS["r_max"]:
            failures.append(
                f"init with --config omitted did not keep default r_max: {omitted_run_obj['config']['r_max']}"
            )
        os.environ["RSI_RUN_ID"] = run_directory.name

        # Negative control (#466): a --config value that is not a readable file (the exact repro,
        # inline JSON text instead of a file path) must be a named usage error, never a silent
        # fallback to CFG_DEFAULTS.
        code, out, err = call_with_stderr([
            "init", "--problem", str(problem_path), "--n", "3",
            "--config", '{"r_max": {"framing": 2, "solving": 2}}',
        ])
        if code == 0:
            failures.append("C-466 negative control: init --config accepted inline JSON text as a file path")
        elif "--config" not in err:
            failures.append(f"init --config bad-path error did not name --config: {err!r}")

        # Negative control (#466): a --config file that exists but holds invalid JSON must also be
        # a named error, never silently swallowed.
        bad_json_path = tmp_root / "bad_config.json"
        bad_json_path.write_text("{not valid json")
        code, out, err = call_with_stderr([
            "init", "--problem", str(problem_path), "--n", "3", "--config", str(bad_json_path),
        ])
        if code == 0:
            failures.append("C-466 negative control: init --config accepted a file containing invalid JSON")
        elif "--config" not in err:
            failures.append(f"init --config invalid-JSON error did not name --config: {err!r}")

        # Positive control (#466): a --config file that exists and holds valid JSON still applies
        # its overrides, unchanged behavior.
        good_json_path = tmp_root / "good_config.json"
        good_json_path.write_text(json.dumps({"r_max": {"framing": 2, "solving": 2}}))
        code, out = call([
            "init", "--problem", str(problem_path), "--n", "3", "--config", str(good_json_path),
        ])
        if code != 0:
            failures.append(f"init --config valid-file failed: {out}")
        else:
            overridden_run_dir = Path(json.loads(out)["run"])
            overridden_run_obj = json.loads((overridden_run_dir / "run.json").read_text())
            if overridden_run_obj["config"]["r_max"] != {"framing": 2, "solving": 2}:
                failures.append(
                    f"init --config valid-file override not applied: {overridden_run_obj['config']['r_max']}"
                )

        code, out = call(["stances", "--run", str(run_directory), "--phase", "solving", "--n", "3"])
        if code != 0:
            failures.append(f"stances failed: {out}")
        roster = json.loads(out)["roster"]
        pids = sorted(roster)
        if len(pids) != 3:
            failures.append(f"expected 3 participants, got {pids}")

        # Negative control: packet for solving must refuse while phase1/ carries real round
        # activity and was never archived (a genuinely empty phase1/ skeleton, the shape a
        # solving-only run leaves it in, must NOT trip this check -- proven by every packet call
        # below, which all run with phase1/ still present but empty).
        (run_directory / "phase1" / "rounds" / "0").mkdir(parents=True, exist_ok=True)
        code, out = call(["packet", "--run", str(run_directory), "--phase", "solving", "--round", "0", "--recipient", pids[0]])
        if code == 0:
            failures.append("C5 negative control: packet built for solving while phase1/ carried unarchived round activity")
        shutil.rmtree(run_directory / "phase1" / "rounds" / "0")

        for pid in pids:
            code, out = call(["packet", "--run", str(run_directory), "--phase", "solving", "--round", "0", "--recipient", pid])
            if code != 0:
                failures.append(f"packet round0 {pid} failed: {out}")

        positions = {
            pids[0]: _mk_position(0, claims=[_mk_claim("c1", "The service already blue-green deploys in staging.")]),
            pids[1]: _mk_position(0, claims=[_mk_claim("c1", "The service already blue-green deploys in staging.")]),
            pids[2]: _mk_position(0, claims=[_mk_claim("c1", "The service already blue-green deploys in staging.")]),
        }
        for pid, pos in positions.items():
            ret_path = tmp_root / f"{pid}_r0.json"
            ret_path.write_text(json.dumps(pos))
            code, out = call(["ingest", "--run", str(run_directory), "--phase", "solving", "--round", "0", "--recipient", pid, "--return", str(ret_path)])
            if code != 0:
                failures.append(f"ingest {pid} round0 failed: {out}")

        # Negative control: a malformed Position (missing falsifier) must be refused.
        bad_pos = _mk_position(0, claims=[{"id": "cx", "statement": "x", "confidence": 0.5, "evidence": [], "load_bearing": True}])
        bad_path = tmp_root / "bad.json"
        bad_path.write_text(json.dumps(bad_pos))
        code, out = call(["ingest", "--run", str(run_directory), "--phase", "solving", "--round", "0", "--recipient", "Pbad", "--return", str(bad_path)])
        if code == 0:
            failures.append("negative control: malformed Position (no falsifier) unexpectedly passed ingest")

        code, out = call(["relay", "--run", str(run_directory), "--phase", "solving", "--round", "0"])
        if code != 0:
            failures.append(f"relay round0 failed: {out}")

        code, out = call(["verdict", "--run", str(run_directory), "--phase", "solving", "--round", "0"])
        if code != 0:
            failures.append(f"verdict round0 failed: {out}")

        code, out = call(["resume", "--run", str(run_directory)])
        if code != 0:
            failures.append(f"resume failed: {out}")

        code, out = call(["route", "--run", str(run_directory), "--phase", "solving", "--round", "0"])
        if code != 0:
            failures.append(f"route failed: {out}")
    finally:
        os.environ.clear()
        os.environ.update(old_env)
        shutil.rmtree(tmp_root, ignore_errors=True)

    if failures:
        print("conductor selftest: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("conductor selftest: PASS")
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _build_parser():
    parser = argparse.ArgumentParser(prog="conductor.py")
    sub = parser.add_subparsers(dest="command")

    p_init = sub.add_parser("init")
    p_init.add_argument("--problem", required=True)
    p_init.add_argument("--n", type=int, default=None)
    p_init.add_argument("--seed", default=None)
    p_init.add_argument("--config", default=None)
    p_init.add_argument("--out-root", default=None)

    p_stances = sub.add_parser("stances")
    p_stances.add_argument("--run", default=None)
    p_stances.add_argument("--phase", choices=["framing", "solving"], required=True)
    p_stances.add_argument("--n", type=int, default=None)
    p_stances.add_argument("--extra-adversary", action="store_true")

    p_packet = sub.add_parser("packet")
    p_packet.add_argument("--run", default=None)
    p_packet.add_argument("--phase", choices=["framing", "solving"], required=True)
    p_packet.add_argument("--round", required=True)
    p_packet.add_argument("--recipient", required=True)
    p_packet.add_argument("--steelman-claim", default=None)

    p_ingest = sub.add_parser("ingest")
    p_ingest.add_argument("--run", default=None)
    p_ingest.add_argument("--phase", choices=["framing", "solving"], required=True)
    p_ingest.add_argument("--round", required=True)
    p_ingest.add_argument("--recipient", required=True)
    p_ingest.add_argument("--return", dest="return_file", required=True)

    p_relay = sub.add_parser("relay")
    p_relay.add_argument("--run", default=None)
    p_relay.add_argument("--phase", choices=["framing", "solving"], required=True)
    p_relay.add_argument("--round", type=int, required=True)

    p_verdict = sub.add_parser("verdict")
    p_verdict.add_argument("--run", default=None)
    p_verdict.add_argument("--phase", choices=["framing", "solving"], required=True)
    p_verdict.add_argument("--round", type=int, required=True)

    p_route = sub.add_parser("route")
    p_route.add_argument("--run", default=None)
    p_route.add_argument("--phase", choices=["framing", "solving"], required=True)
    p_route.add_argument("--round", type=int, required=True)

    p_br = sub.add_parser("brief-review")
    p_br.add_argument("--run", default=None)

    p_bf = sub.add_parser("brief-freeze")
    p_bf.add_argument("--run", default=None)
    p_bf.add_argument("--approved", required=True)

    p_closing = sub.add_parser("closing")
    p_closing.add_argument("--run", default=None)
    p_closing.add_argument("--phase", choices=["solving"], default="solving")
    p_closing.add_argument("--repo-root", default=".")

    p_resume = sub.add_parser("resume")
    p_resume.add_argument("--run", default=None)

    p_status = sub.add_parser("status")
    p_status.add_argument("--run", default=None)

    p_abort = sub.add_parser("abort")
    p_abort.add_argument("--run", default=None)
    p_abort.add_argument("--reason", required=True)

    p_prov = sub.add_parser("provenance")
    p_prov.add_argument("--check", required=True)
    p_prov.add_argument("--run", default=None)

    p_acc = sub.add_parser("acc")
    p_acc.add_argument("--id", default=None, choices=ACC_IDS + EXTRA_ACC_IDS)
    p_acc.add_argument("--all", action="store_true")

    sub.add_parser("selftest")
    return parser


COMMANDS = {
    "init": cmd_init, "stances": cmd_stances, "packet": cmd_packet, "ingest": cmd_ingest,
    "relay": cmd_relay, "verdict": cmd_verdict, "route": cmd_route,
    "brief-review": cmd_brief_review, "brief-freeze": cmd_brief_freeze, "closing": cmd_closing,
    "resume": cmd_resume, "status": cmd_status, "abort": cmd_abort, "provenance": cmd_provenance,
    "acc": cmd_acc,
}


def main(argv):
    parser = _build_parser()
    args = parser.parse_args(argv[1:])
    if args.command == "selftest":
        return selftest()
    if args.command not in COMMANDS:
        parser.print_usage()
        return 2
    try:
        return COMMANDS[args.command](args)
    except ConductorError as exc:
        print(f"conductor.py: FATAL {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
