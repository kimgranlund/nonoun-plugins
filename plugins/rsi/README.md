# `rsi`, reflective, verified, multi-agent deliberation

RSI is the framework this marketplace uses for problems with no cheap formal verifier: a design
decision, a research question, a strategy call, a tradeoff analysis. A single agent working such
a problem alone produces one convincing answer checked only by the agent that produced it, and a
panel that reads each other's reasoning collapses toward agreement without checking whether the
agreement is correct. RSI names three archetypes an instance can compose, an Apprentice
(self- or jury-critique), a Ratchet (a verification loop with an executable check), and a
Cartographer (diversity over a position space), and states the rate-limiter each carries so a
member built on one compensates for it rather than repeating its failure mode at scale
(`docs/rsi-framework.md`). Wave 1 is Council: blind-relay deliberation among *n* stance-diverse
agents, a non-participating conductor, convergence computed by script rather than declared, and
dissent preserved as a Minority Report. `rsi` is a peer of `sdlc`, never a part of it.

## Install

```
/plugin marketplace add adiahealth/adia-harness
/plugin install rsi@adia
```

Codex loads the same tree through `.codex-plugin/plugin.json` (see `HARNESS-NOTES.md` for the
per-harness degradation ledger once the conductor Commands land). The repo-root `README.md` is
the operator entry file for the whole marketplace; this file carries only what is plugin-internal.

## Status

`conductor.py` + `council-convene`/`council-frame`/`council-solve` (ticket #323, version 0.1.8)
close Wave 1: the deterministic, non-LLM half of the round protocol (init, team composition,
packet assembly, ingest/validate/respawn, resume, provenance audit) composes `stances.py`,
`relay.py`, `converge.py`, `ledger.py`, and `validate.py` directly, and the three Command skills
carry the one LLM act each protocol step needs (spawning framer/researcher agents) as standing
instructions over that same conductor. All fourteen ACC-1..ACC-14 acceptance fixtures
(`scripts/fixtures/acc/`, REQ-C1-16) are independently runnable and green. This is the first
point a full Council run executes end to end, Framing through a committed Report. The build order
is the Wave plan section of `docs/ratified-design-rsi.md`; Wave 1 is now built.

## Members

- `skills/council-convene`: Command, runs Framing through Solving to a committed Report over one
  raw Problem, composing `council-frame` then `council-solve` end to end with an `AskUserQuestion`
  Brief-approval checkpoint between the two legs (#323).
- `skills/council-frame`: Command, runs Framing alone to a principal-approved, frozen Brief and
  stops; never solves. The conductor never authors Brief content itself, every field traces to a
  participant's own tag-routed claim text or the principal's own verbatim answer (S1.1) (#323).
- `skills/council-solve`: Command, runs Solving alone from an already-approved, frozen Brief to a
  committed Report; refuses outright without one. Fresh team, zero participant-id overlap against
  any Framing team (REQ-C1-08) (#323).
- `scripts/conductor.py`: the deterministic, non-LLM half of the round protocol every Command
  skill's body drives: `init`/`stances`/`packet`/`ingest`/`relay`/`verdict`/`route`/
  `brief-review`/`brief-freeze`/`closing`/`resume`/`status`/`abort`/`provenance`/`acc`, composing
  `stances.py`/`relay.py`/`converge.py`/`ledger.py`/`validate.py` directly (D2, never subprocess).
  Turn-based budget stays `R_max`-authoritative (C12); `budget_exhausted` is a first-class
  terminal status, never a silent truncation. Its own `selftest`, plus `conductor.py acc --id
  ACC-N`/`--all` (#323).
- `scripts/fixtures/acc/`: ACC-1 through ACC-14, one self-contained fixture per acceptance-corpus
  id (REQ-C1-16), each independently invocable and independently reporting pass/fail; a shared
  `_common.py` harness (isolated `CLAUDE_PLUGIN_DATA`, `conductor.py` CLI wrapper, Position/Ledger
  builders) (#323).
- `skills/council-protocol`: the round contract every blind participant works under: the Position/
  Field schemas by citation, the three hard gates (never address another participant, exactly one
  Position record, never concede without a claim id and evidence), stance-as-prior discipline,
  survival-is-legal, the mandatory verification assignment (`rubber_stamp` on reasoning-only
  confirmation of an executable falsifier), what a participant never receives. Knowledge,
  preloaded into every framer/researcher agent, never user-invoked (#322).
- `skills/stance-catalog`: the eight postures, the diversity constraint, the phase-1 framing bias.
  Knowledge, conductor-only. Cites `scripts/data/postures.json` and `scripts/stances.py` rather
  than restating either (#318).
- `skills/council-review`: audits a FINISHED run: unlinked concessions, unverified load-bearing
  claims in the Solution, premature-consensus rounds, `role_play` flags, whether a Minority Report
  was warranted and present, whether the committed Report still matches its own run directory.
  Procedural, routed, composes `scripts/ledger.py audit`'s own typed findings table, never
  re-derives (#321).
- `scripts/data/postures.json`: the eight-posture catalog as data (FR-STG-7), not code: name,
  one-line description, default move, evidence standard, declared-blind-spot template(s),
  converges-when condition, allowed risk appetite per posture (#318).
- `scripts/stances.py`: samples and re-checks a Team's diversity-constrained Stance set
  (`stances.py sample --n N --seed S`, `stances.py check <dir-or-file>`), pure stdlib,
  deterministic for a given `(n, seed, model_split, phase, diversity_min, attempts)`, fails loud
  after `CFG.stance_attempts` exhausted samples rather than ever returning a degraded set (#318).
- `scripts/relay.py`: Blind Relay (ARC-2), persisted Positions to one anonymized, deduplicated,
  per-recipient-shuffled Field each (`relay.py build`), reusing `validate.py`'s own schema+cap
  engine; its own `selftest` (#319).
- `scripts/fixtures/relay/`: the positive Positions (`positions_3/`, `positions_5/`) and the
  canary fixture (`canary/`) `relay.py selftest` builds rounds from (#319).
- `scripts/schema/`: the seven typed-record JSON Schemas (draft 2020-12): `stance.json`,
  `brief.json`, `position.json`, `field.json`, `verdict.json`, `run.json` (#317), `ledger.json`
  (#321, corpus section 7.6, the Position Change Ledger).
- `scripts/validate.py`: schema plus free-text-cap validation for one record
  (`validate.py <kind> <file>`, kinds `stance`/`brief`/`position`/`field`/`verdict`/`run`/`ledger`),
  the `SubagentStop` hook path (`validate.py hook`), and its own `selftest` (#317, extended #321).
- `scripts/run_dir.py`: shared run-directory resolution (`RSI_RUN_ID` env var, else the newest
  `${CLAUDE_PLUGIN_DATA}/runs/<run-id>/`) used by `validate.py hook` and every hook below (#317).
- `scripts/converge.py`: the Convergence Engine (ARC-3), Position history to one Verdict per round
  (`converge.py verdict`): agreement matrix, `agreement_rate`, Fleiss' kappa,
  consensus/contested/unverified-load-bearing/refuted/retired/frozen sets, `role_play`/
  `unsupported_concession`/`rubber_stamp` flags, next-round verification assignments, status by
  precedence `budget_exhausted > oscillating > premature > converged > continue`; deterministic,
  its own `selftest` (#320).
- `scripts/ledger.py`: the Ledger Assembler (ARC-10), the authoritative Closing-time link-check
  (INV-O-6, ACC-6) every concession and survival a Position Change Ledger carries, and the
  committed Report writer (`ledger.py report`, `docs/council/<run-id>.md`): Brief, Solution
  (consensus/assumption/decided claims only, INV-O-7), the full verification record, every
  participant's Ledger, a Minority Report on `budget_exhausted` with an open high-severity
  objection (REQ-C1-05), verdict history, run metadata (attribution, revealed here only, C13), and
  the metrics block (REQ-C1-17). `ledger.py audit` is `council-review`'s own machine half: diffs a
  committed Report against a fresh re-assembly and emits a typed findings table. Deterministic,
  its own `selftest` with red-then-green negative controls (#321).
- `scripts/fixtures/ledger/`: the Position histories and authored Ledgers `ledger.py selftest`
  builds its scenarios from: `scenario_a` (a real concession, a real survival, an open
  high-severity objection that never resolves) and `scenario_b` (`budget_exhausted` with an open
  high-severity objection, the ACC-5 legitimate-dissent shape) (#321).
- `agents/framer-{deep,fast}.md`, `agents/researcher-{deep,fast}.md`: the four blind
  participants (ARC-5 Framer, ARC-6 Researcher), model tier per name (deep = opus, fast = sonnet),
  `council-protocol` preloaded via `skills:` (the preload is the citation, no restatement),
  `disallowedTools: Write, Edit, SendMessage, TeamCreate`; researchers add `Bash`/`WebSearch`/
  `WebFetch`, framers drop `Bash`/`WebSearch` and use `WebFetch` only on a Problem-named URL
  (#322); framers additionally teach the bracket-tag convention (`[GOAL]`, `[CRITERION]`, ...)
  `brief-review` routes on mechanically, since `position.json` carries no Brief-section field
  (#323).
- `hooks/hooks.json`: `SubagentStop` -> `validate.py hook`; `PreToolUse` (`SendMessage|TeamCreate`)
  -> `hooks/deny_lateral.py`; `PreCompact` -> `hooks/checkpoint.py`; `SubagentStart` ->
  `hooks/spawn_log.py` (#317).
- `docs/council/`: where a finished run's Report is committed, `<run-id>.md`, written by
  `ledger.py report` (`ratified-design-rsi` C3).

## Compendium

Read in this order when authoring or reviewing a member:

1. `docs/rsi-framework.md`, the three archetypes and their rate-limiters, cited never restated.
2. `docs/prd-rsi.md`, Outcomes OUT-01..11, Non-goals (the fence), Agent verification.
3. `docs/ratified-design-rsi.md`, decisions C1..C13, the Wave plan, and any dated amendment.
4. `docs/spec/spec-rsi.md`, approved SPEC v1.0.0, REQ-C1-01..17 and the Acceptance table.
5. `docs/source/council-requirements.md` (normative where the records above are silent) and
   `docs/source/council-plugin-design.md` (illustrative), vendored and frozen.

## Releases

Newest first, one line per shipped version; the release gate reads the top line.

v0.2.8 · 2026-09-04 · #567 deny_lateral.py and deny_framer_fetch.py inherited a stale, finished-but-unarchived council run via run_dir.py's mtime fallback when RSI_RUN_ID was unset, wrongly denying an unrelated session sharing CLAUDE_PLUGIN_DATA; a new resolve_run_dir_strict() (RSI_RUN_ID-explicit only) now backs both hooks' own caller-attribution decision, logging callers unchanged.
v0.2.7 · 2026-09-04 · #529 deny_lateral.py's PreToolUse guard was session-wide, denying SendMessage/TeamCreate for every session with rsi enabled, not only council participants: it now mirrors deny_framer_fetch.py's caller-attribution pattern (hook-input shortcut, then a live phase1/phase2 spawns marker, else fail-open) across both framers and researchers.
v0.2.6 · 2026-09-04 · #548 rsi checkpoint.py and spawn_log.py selftests swap stdin, no pipe hang, approved by adia-harness-review-v18
v0.2.5 · 2026-09-03 · ledger.py Report generation emits docs/ YAML frontmatter (#475): `assemble_report()` opens every committed Council Report with the docs/ frontmatter block root CLAUDE.md's Document conventions require (`doc-type: council-report`, `id`, `status: final`, `date` from `run.json`'s own persisted `created_at`, `owner`, `scope`, `audience`), guarded at runtime by `_assert_report_frontmatter` and inspectable via `check_report_frontmatter`; the #454 record (`run-20260904043805-00e8d1.md`) retroactively regenerated with the same shape now that #470 has landed it on main.
v0.2.3 · 2026-09-04 · live Council run record for ticket #454 (run-20260904043805-00e8d1): ACC-10 hook probes PASS, design-14 per-spawn model override CONFIRMED, ACC-2 literal FAIL (0.538 vs 0.383) tracked as #469; docs-only, version bumped by the conductor at landing.
v0.2.2 · 2026-09-04 · stances.py diversity_score_min negative control (#458, gap from #318 found by reviewer v18 on PR #452): `selftest` gains a set pairwise-distinct on every other rule yet scoring below CFG-9's 0.60 mean-diversity floor (0.5139, fails only `diversity_score_min`) and a sibling just above it (0.6111, clean), proving the rule fires on score alone; red-then-green proven via a sabotaged copy of the comparison. (0.2.1 claimed by concurrent PR #466's own queue slot.)
v0.2.1 · 2026-09-03 · conductor.py init --config refuses a non-file value by name (#466): a `--config` value that is not a readable file (e.g. inline JSON text passed by mistake instead of a path) or a readable file with invalid JSON is now a named `ConductorError`, never a silent fallback to CFG_DEFAULTS; `--config` omitted entirely and a readable file with valid JSON are both unchanged.
v0.2.0 · 2026-09-03 · spec-rsi v1.0.1 amendment + CFG-1 cap by name (#372): ratifies the mean-pairwise-categorical-distance diversity score (already shipped in `stances.py`, no code change) and caps CFG-1's council size at 8, the posture catalog's own size, per FR-STG-2's postures-pairwise-distinct rule making corpus CFG-1's literal `n<=9` bound structurally unreachable; `stances.py sample` now refuses `n > 8` by name, citing CFG-1, before any sampling attempt, rather than exhausting `CFG.stance_attempts`.
v0.1.9 · 2026-09-03 · migrate to the Claude-native skills tree (#411, adr-0007, citing adr-0006 as precedent): every skill's `disable-model-invocation`/`user-invocable`/`argument-hint` folds into its own root `skills/<name>/SKILL.md` frontmatter, `plugins/rsi/adapters/claude/skills/` retired in full, `plugin.json`'s `skills` field now `./skills/`.
v0.1.8 · 2026-09-03 · conductor.py + council-frame/council-solve/council-convene (#323): the deterministic non-LLM half of the round protocol (init, packets, ingest/validate/respawn, verdict, route, resume, provenance audit) driving stances.py/relay.py/converge.py/ledger.py, with the three Command skills carrying the one LLM act per step (agent spawn) as standing instructions; all 14 ACC-1..ACC-14 fixtures green; framer agents teach the Brief tag-prefix convention.
v0.1.7 · 2026-09-03 · validate.py enforces FR-VER-2's verification artifact cap (str(40) | ref, ref-exempt for a URL/path/run-or-V-C-O-id/evidence-shaped JSON, #400); converge.py role_play selftest drops a dead or-True ternary; ledger.py Defense (FR-LED-5) now lists only verification events that moved a claim status, never every attempt (decision 3).
v0.1.6 · 2026-09-03 · ledger.py + council-review (#321): the Ledger Assembler's authoritative Closing-time link-check (INV-O-6, ACC-6) over every concession and survival a Position Change Ledger carries, the committed Report writer (docs/council/<run-id>.md, Solution/Defense/Minority Report/metrics), and council-review (Procedural, routed) composing ledger.py audit's own typed findings table; converge.py's own role_play selftest fixture fixed (a leaked loop variable was collapsing three intended claims into one).
v0.1.5 · 2026-09-03 · council-protocol + agents (#322): the blind participant's round contract filled in (Position/Field schemas by citation, three hard gates, stance-as-prior, mandatory verification assignment, what a participant never receives) plus the four framer/researcher agents (deep/fast model tiers, council-protocol preloaded, read-only tool grants, no lateral channels).
v0.1.3 · 2026-09-03 · relay.py (#319): the Blind Relay (ARC-2, S3/REL) turning persisted Positions into anonymized, deduplicated, per-recipient-shuffled Fields, reusing validate.py's schema+cap engine and the FR-REL-11 denylist; deterministic (ACC-8), its own selftest with canary-leak (ACC-1) and five negative controls.
v0.1.2 · 2026-09-03 · stances.py + stance-catalog (#318): the eight-posture catalog as data (scripts/data/postures.json), a pure-stdlib stances.py sampling and re-checking a Team's diversity-constrained Stance set (pairwise-distinct postures, pairwise-distinct top-2 priority_order, a mean-pairwise-categorical-distance diversity score, >=2 model tiers, exactly one adversary, phase-1 framing bias) with a red-then-green selftest per constraint, and a filled-in conductor-only stance-catalog Knowledge skill.
v0.1.1 · 2026-09-03 · schemas, validate.py, hook wiring (#317): six draft 2020-12 JSON Schemas under scripts/schema/ field-for-field with requirements corpus section 7, a pure-stdlib validate.py (schema plus free-text caps, a SubagentStop hook path, its own selftest with red-then-green negative controls), and hooks/hooks.json wiring SubagentStop/PreToolUse/PreCompact/SubagentStart.
v0.1.0 · 2026-09-03 · scaffold (#316): manifests, marketplace registration, framework doc, two knowledge-skill outlines, schema and agent placeholders.
