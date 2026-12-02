# Ratified Design for RSI (wave 1: Council)

Date: 2026-09-03 · Grilled from `prd-rsi` v0.1.0 against the vendored requirements corpus
(`docs/source/council-requirements.md`, normative) and design sketch
(`docs/source/council-plugin-design.md`, illustrative) · owner rulings folded in dated 2026-09-03.
Hands off to: `spec-rsi`; this record's own Wave plan section (below) names the tickets that
build it.

## DECISION SPACE

A blind-relay deliberation plugin (`rsi`, member `council-*`) for problems with no cheap formal
verifier: *n* mutually blind, stance-diverse agents, a non-participating conductor, two phases
(framing, solving) joined by a principal-approved frozen Brief, convergence computed rather than
declared, dissent preserved as a first-class output. Open because the vendored corpus states the
mechanism in full but leaves several deployment-shape questions to this repo's own conventions:
where the plugin sits relative to `sdlc`, where run state and the final Report live, how the
conductor is invoked, and how wave 1's scope is bounded against the framework's own longer-term
shape (Apprentice/Ratchet/Cartographer beyond Council).

## AXES

**Structural:** plugin placement · run-state residency · Report residency · conductor invocation
surface · phase/team lifecycle · record typing · plugin layout · residency per member.
**Mechanism:** anonymization authority · convergence authority · verification quota · budget
model · attribution disclosure · failure-mode guards · cross-harness conductor fallback.

## DECISIONS

| # | Tag | Decision | Chosen | Cascade |
|---|---|---|---|---|
| C1 | [S] | Plugin placement | `rsi` ships as its own plugin, registered in the marketplace beside `sdlc`, never folded into `sdlc`'s own tree. | `adr-0002`'s peer-architecture precedent (design/ui peers, a harness peer) extends to a reasoning-framework peer; `sdlc` gains no new phase, no new gate class, for this. RSI cites `idr-0001` but does not inherit `sdlc`'s five-phase scope. |
| C2 | [M] | Run-state residency | Every run's working state (`run.json`, `brief/`, `stances/`, `phase1/`, `phase2/`, `report/` drafts) lives under `${CLAUDE_PLUGIN_DATA}/runs/<run-id>/`, never inside the governed repo's tree. | Matches design §14's verified platform fact (`${CLAUDE_PLUGIN_DATA}` persists across plugin updates, `${CLAUDE_PLUGIN_ROOT}` does not) and requirements FR-PER-2/INV-O-11 (no participant ever receives the run directory's path). A run's raw audit trail is recoverable by a human with filesystem access to plugin data, never by a participant. |
| C3 | [S] | Report residency | The FINISHED Report (requirements §2.1 Report entity: Brief, Solution, verification record, Ledgers, Minority Report, run metadata, verdict history) is committed to the governed repo as `docs/council/<run-id>.md`, once the run reaches `DONE` or `ABORTED`. | The repo's own history keeps every Council decision the way it keeps any other decision record; the run's WORKING state (C2) stays private plugin data throughout, only the finished artifact crosses into the repo. `council-review` (S8) reads the committed Report plus the plugin-data run directory for its audit. |
| C4 | [M] | Conductor invocation surface | The conductor is the BODY of a Command skill (`council-convene`, `council-frame`, `council-solve`), running in the MAIN SESSION, never a subagent. | Design §1 row 1 / §14: nested subagent spawning is an unverified platform fact (open issue #80036: general-purpose subagents may receive no Agent tool); fan-out from the top level is the one verified path. This decision is NOT contingent on that fact resolving either way, it is chosen regardless, so a future resolution of #80036 does not reopen it without a new ADR. |
| C5 | [M] | Team lifecycle and hard retirement | Team 1 (Framing) and Team 2 (Solving) are disjoint by construction (zero participant-id overlap); Team 1's state is archived to plugin data the moment the Brief is approved and NEVER appears in any Solving packet, filesystem path, or prompt. | Requirements INV-O-5, FR-ORC-7, PROC-4. The solving team meets the frozen Brief cold; anchoring on a framing-phase fight is structurally impossible, not merely discouraged. |
| C6 | [M] | Typed records are normative schemas, not sketches | Every inter-part message (Stance, Brief, Position, Field, Verdict, Position Change Ledger, Run configuration) is authored as a JSON Schema file under `scripts/schema/*.json`, matching requirements §7's data contracts field-for-field; the design sketch's YAML shapes (design §4) are illustrative only where they agree with §7, and §7 wins on any conflict per the corpus's own stated precedence. | `validate.py` (S3/REL) is schema-driven, never a hand-rolled shape check; a schema change is a versioned file change, reviewable independent of the scripts that read it. |
| C7 | [M] | Convergence rules, verbatim | Requirements §2.6 (defendable solution, consensus claim, converged, premature, oscillating, role-play, unsupported concession) plus design §7's worked formula (agreement matrix, θ/k thresholds, Fleiss' κ) together ARE `converge.py`'s specification, carried into this record as one decision rather than re-derived. | `FR-CNV-1..9` bind the engine's own prohibitions (never weighs argument quality, never alters the verification attribute, never emits `converged` with an unverified unlabeled load-bearing claim). A change to convergence math is a SPEC amendment against this decision, never a silent code change. |
| C8 | [M] | Failure guards are a traceability table, not prose | Every guard in requirements §9 (Failure modes -> requirements traceability) and design §8 is bound to the REQ ids that mitigate it and the ACC id that detects it (spec-rsi's own Acceptance section carries the live table); this record fixes the BINDING, not the guard text itself, which the vendored corpus already states verbatim. | A future session adding a guard must add it to requirements-corpus-shaped rows (symptom / detector / mitigating REQs), never as unbound prose in a skill body. |
| C9 | [S] | Plugin layout | `plugins/rsi/` ships design §9's layout verbatim for wave 1: `skills/council-convene`, `council-frame`, `council-solve`, `council-review`, `council-protocol`, `stance-catalog`; `agents/framer-deep.md`, `framer-fast.md`, `researcher-deep.md`, `researcher-fast.md`; `scripts/relay.py`, `converge.py`, `stances.py`, `ledger.py`, `validate.py`, `schema/*.json`; `hooks/hooks.json`; plus `docs/` (this compendium, vendored source) and `docs/council/` (committed Reports, C3). `commands/` is not used (design §9, legacy). | Framework-level documentation (the three RSI archetypes, the rate-limiter table) lands at `plugins/rsi/docs/rsi-framework.md`, cited by every Council member's own body, never restated per-member (PRD OUT-11). A future Apprentice/Ratchet/Cartographer member is a SIBLING skill group under the same `plugins/rsi/`, not a new plugin, unless a future ADR rules otherwise. |
| C10 | [S] | Residency per member | Every `SKILL.md` under `plugins/rsi/skills/` declares `species`, `tier`, `cadence` per `residency-rules` (this repo's own invariant, D8/idr-0004/idr-0005, inherited verbatim, not re-derived). Species assignment: `council-convene`/`-frame`/`-solve` are `procedure` (command-shaped, imperative); `council-review` is `procedure` (audit, zero-derivation verb); `council-protocol` and `stance-catalog` are `facts` (knowledge, `disable-model-invocation: false`, `user-invocable: false`, per design §10's own dial notation for these two). Tier: `routed` for the three Commands and `council-review` (on-demand, discovered by description); `paged` for `council-protocol`/`stance-catalog` when preloaded into an agent's own `skills:` frontmatter (the preload IS the citation). Cadence: `on-ratified-design-amendment` for every member (matches this record's own amendment discipline; a convergence-math or schema change is exactly such an amendment). | A member authored with no `species`/`tier`/`cadence` is rejected at authoring time the same way `check-residency` rejects one in `sdlc` (residency-rules' own invariant is repo-wide in spirit; `rsi` adopts it by citation, not by re-implementation, since `check-residency` itself is an `sdlc` gate script `rsi` does not fork). |
| C11 | [M] | Cross-harness conductor fallback | The Command skill body IS the conductor's full logic (per C4); on Codex, where a Claude-Code-native Command's `disable-model-invocation`/subagent-spawn semantics may differ, `author-cross-harness-plugins`' own `HARNESS-NOTES.md` names the degradation explicitly per member, and the conductor's own spawn step (parallel fan-out of *n* framer/researcher agents) is the one surface most likely to need a documented fallback (serial spawn where parallel is unavailable), never a silent behavior change. | Wave 1 ships the Claude Code adapter as primary; the Codex adapter is authored per `author-cross-harness-plugins`' surface-matrix classification (shared / adapted / host-only) at scaffold time, with any unavailable semantic named in `HARNESS-NOTES.md` rather than assumed away. |
| C12 | [S] | Budget model, wave 1 | Turn-based only: `n * maxTurns` per phase, `R_max` per phase (default 3 framing / 5 solving, plus one closing round), no dollar `cost_cap` enforcement. `run.json` schema (C6) still carries a `cost` field for forward compatibility; nothing in wave 1 reads or gates on it. | Requirements CFG-7/FR-BUD-1/6/7 (dollar accounting) are DEFERRED, not designed away: a later ADR wires real cost tracking without a schema break, since the field already exists, unread. |
| C13 | [S] | Attribution and cross-run memory, absolute | Never reveal sources = never reveal attribution or stance; evidence citations survive (closes design §1 row 10 / requirements OPEN-1). No cross-run memory: a run's Team is retired at phase end and never reused across runs (closes requirements OPEN-6 conservatively, narrower than the corpus's own proposed default of "only past Positions," which was itself scoped to WITHIN one run). Participant identity is never surfaced to another participant, at any point, in any phase; only the principal, only in the Report. | These three are PRD non-goals stated as absolute; loosening any one requires a new ADR against this record, never a per-member exception. |

## GROUNDING

- The vendored requirements corpus (`docs/source/council-requirements.md`) is normative per its
  own §0 companion statement; every decision above that touches mechanism cites the corpus
  section it binds to, never restates the mechanism prose itself.
- `adr-0002-self-sufficient-core`'s peer-architecture amendment (design/ui peers, a harness peer,
  each owning its own domain beside `sdlc`) is the precedent C1 extends: RSI is a peer, not a
  fork of `sdlc` and not a subordinate of it.
- `idr-0001` (locked): "no gate in the SDLC may depend on the agent's own report, on social
  review, or on a certifier that shares context with the generator." C4/C5's hard retirement and
  the conductor-as-protocol discipline (requirements P-1, ARC-1) are this same law applied to a
  deliberation framework's own internal structure, not only to `sdlc`'s build/review boundary.
- `residency-rules` (this repo's own invariant): the four-tier cost model and the mandatory
  `species`/`tier`/`cadence` declaration are cited verbatim by C10, never re-derived, since
  `rsi` is a sibling plugin subject to the same repo-wide authoring discipline CLAUDE.md states.
- `${CLAUDE_PLUGIN_DATA}` vs. `${CLAUDE_PLUGIN_ROOT}` persistence (design §14, verified against
  the Claude Code plugins reference) grounds C2 directly; no independent verification was run
  this wave, the design sketch's own verified-vs-unverified split is trusted as stated.
- Owner rulings dated 2026-09-03 (relayed via the design/requirements corpus assignment brief):
  never-reveal-sources scope, turn-based budget only, run/audit-trail residency, Report residency,
  conductor-as-main-session-Command. Each is folded into the decision it resolves above (C13, C12,
  C2, C3, C4) rather than left as an OPEN row, since each carries an explicit ruling, not a
  proposed default awaiting one.

## OPEN (deferred, each with its default)

- **Dollar `cost_cap` enforcement**, default: unread field in `run.json` (C12); wired in a later
  wave once a second RSI member needs cross-run cost comparison (PRD Open question 1).
- **Embedding-based dedupe availability** (requirements OPEN-5), default: deterministic
  text-normalization fallback only (`cosine >= 0.92` requires a deterministic on-device embedder
  this wave does not verify is available); revisit as a platform-fact check in a later wave.
- **Whether a future Apprentice/Ratchet/Cartographer member reuses Council's `scripts/`
  machinery or grows its own**, default: undecided, deferred until that member is actually
  designed (PRD Open question 3); C9's plugin-layout decision leaves room either way.
- **Whether `council-review`'s audit output feeds a framework-level metrics dashboard**,
  default: stays a per-run report, no dashboard commitment this wave (PRD Open question 4).
- **`n`'s bounds and default across future RSI members**, requirements CFG-1 (`n` in `[3, 9]`,
  default 5) is adopted verbatim for Council; whether a future non-Council member reuses the same
  bounds is undecided, deferred to that member's own design.

## RATIFIED DESIGN

**Structure.** One plugin, `rsi`, registered in the marketplace beside `sdlc` (target names,
`rsi@adia`, interim `rsi@adia-harness` until the marketplace rename lands). Wave 1 ships Council
in full: two Command skills for the phases plus one full-run Command (`council-frame`,
`council-solve`, `council-convene`), one audit Procedural (`council-review`), two Knowledge
skills (`council-protocol`, `stance-catalog`), four agents (`framer-deep/fast`,
`researcher-deep/fast`), five scripts (`relay.py`, `converge.py`, `stances.py`, `ledger.py`,
`validate.py`) plus JSON schemas, and `hooks/hooks.json` per design §12. A framework-level
document (`plugins/rsi/docs/rsi-framework.md`) states the three RSI archetypes and their
rate-limiters once, cited by every member, never restated.

**Mechanisms.** The conductor runs as a main-session Command skill body, never a subagent (C4);
it authors no opinion, only routes on machine-computed Verdicts and renders principal-facing
content verbatim from persisted artifacts (requirements FR-ORC-13..20, the closed judgment
surface). Anonymization (`relay.py`) and convergence (`converge.py`) are pure functions of
persisted state, config, and seed (requirements ARC-2, ARC-3, C6/C7 above). Two teams, hard
retirement at the Framing-to-Solving boundary (C5); a frozen, hashed Brief is the only artifact
Team 2 ever receives from Team 1. Every round carries a mandatory verification quota; a claim's
verification status moves only by a Verification result or an evidence-linked Concession, never
by agreement alone (requirements P-8). Consensus is not mandatory: `budget_exhausted` produces a
majority Solution plus a Minority Report, never a forced unanimity (requirements P-5). Attribution
(stance, model, participant identity) is revealed only in the committed Report, only to the
principal (C13); evidence citations survive redaction, since without them verification, and the
Ratchet embedded in every round, is gone. Run state lives in `${CLAUDE_PLUGIN_DATA}` for the
run's own working lifetime (C2); the finished Report lands in the governed repo at
`docs/council/<run-id>.md` (C3). Budget is turn-based only in wave 1 (C12).

## Validation

- Both-planes: 8 [S] / 5 [M] decisions, pass.
- Grounding: every decision traces to a requirements-corpus section, a design-sketch section, an
  owner ruling dated 2026-09-03, or an existing repo invariant (`idr-0001`, `adr-0002`,
  `residency-rules`), pass.
- Corpus precedence: no decision above contradicts the requirements corpus's own MUST/SHALL text;
  where the design sketch and the corpus differ (e.g. design's YAML sketches vs. corpus §7's own
  schemas), the corpus wins per C6, pass.
- Convergence: stopped when remaining forks were either owner-ruled (folded in, not left open) or
  genuinely deferrable to a later RSI member's own design (the OPEN table), pass.
- Non-goal integrity: C13's three absolutes (attribution, cross-run memory, participant identity)
  match the PRD's own Non-goals verbatim, no drift between the two records, pass.
- Handoff: `spec-rsi` can be authored directly from this record's Decisions table plus the
  requirements corpus's own REQ/FR ids, with no further grilling round, pass.

## PRD deltas this ratification implies

None. `prd-rsi` v0.1.0's Outcomes, Non-goals, and Context/constraints were authored WITH this
ratification's owner rulings already folded in (this design and the PRD were produced in the same
pass), so no delta section is owed the way `ratified-design-adia-sdlc-harness.md`'s own D1
supersession needed one. A future amendment to this record (a convergence-math change, a budget
model change) earns its own dated section below, per this repo's append-only convention for
decision records, and states explicitly whether it also requires a `prd-rsi` delta.

## Wave plan

Per SPEC v1.8.0 REQ-W13-05, a standalone plan file retires: forward-looking build sequencing
lives here, as a section of the record it builds toward, not as a mirrored file. Eight tickets,
chained by Blocked-by so a builder session can `sweep-backlog`/`claim` them in dependency order.
Every `size: big` ticket cites `spec: spec-rsi` (v1.0.0) in its own `## Links` section;
`size: small` tickets are spec-lock-exempt per this repo's own convention but still cite the SPEC
and this record for traceability. Filed against `adiahealth/adia-harness` GitHub Issues (this
repo's ruled backend, D11) via `adapter_ci.py`, as #316 through #323.

Docs root finding (reported, not fixed here): `check_spec_lock.py`'s docs-root resolution
(`finish_work_flow.resolve_docs_root`) accepts exactly ONE `docsRoot` override string appended to
the caller's own default, and this repo's `claim`/`dispatch-build` convention hardcodes that
default to `plugins/sdlc/docs` when self-governing (`report_state.py`'s own convention, cited
in `claim/SKILL.md` step 3). A `size: big` ticket below citing `spec: spec-rsi` will fail
resolution unless the docs-root search also covers `plugins/rsi/docs`, and a THIRD plugin
(`research`, designed in a sibling seat the same night) needs a third root the same mechanism
cannot carry today: `docsRoot` is a single string, not a list. This is a structural gap in
`check_spec_lock.py`/`finish_work_flow.py`, not something this record or `.claude/workflow.json`
can paper over with a single override; it needs its own decision (likely: resolve the docs root
from the ticket's own repo path or `spec:`/`adr:`/`lld:` citation prefix, or widen `docsRoot` to
accept a list) before ticket #316 below can spec-lock cleanly against multiple sibling plugins in
the same repo. Named here so the owner or the `sdlc`-side seat can pick it up; not edited by this
seat per its own charter.

### Tickets

1. **Scaffold: manifests, `plugin.json`, README stub, framework doc** (size: small, filed as #316).
   `plugins/rsi/.claude-plugin/plugin.json` and its Codex mirror (`author-cross-harness-plugins`
   convention); register `rsi` in both marketplace manifests
   (`.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json`) beside `sdlc`, per
   `CLAUDE.md`'s "adding a plugin" rule; `plugins/rsi/README.md` per `readme-schema.md`'s section
   order (install pointer up to the root README, getting-started, filing instructions, a
   generated-inventory marker once `make_inventory.py` is extended to walk a second plugin);
   `plugins/rsi/docs/rsi-framework.md` (REQ-C1-11: the three RSI archetypes, their rate-limiters,
   cited not restated by any later ticket's members). This design's own commit already lands
   `plugins/rsi/docs/{prd,ratified-design}-rsi.md`, `docs/spec/spec-rsi.md`, and
   `docs/source/{council-plugin-design,council-requirements}.md`; this ticket does not re-author
   them, it wires the plugin AROUND them. Also extends `naming.manifest.json`'s `verb_lex` (or
   registers an equivalent exemption) for `convene`/`frame`/`solve`, none of which are in the
   current lexicon. This is a `naming-audit` finding this ticket must close before ticket #323's
   Commands land, named here so it is not discovered late. Blocked-by: none. Links:
   `ratified-design: ratified-design-rsi` (C1, C9), REQ-C1-11.

2. **Schemas, `validate.py`, hook wiring** (size: big, filed as #317). `scripts/schema/{stance,
   brief,position,field,verdict}.json` realizing this record's C6 and requirements §7 field-for-
   field; `scripts/validate.py` (schema check for one participant return, D2 shape: one script,
   called by both the `SubagentStop` hook and a CI/selftest path); `hooks/hooks.json` per design
   §12 (`SubagentStop` -> validate with resubmission fallback per design §14's unverified
   blocking-semantics fact; `PreToolUse` deny on `SendMessage|TeamCreate`; `PreCompact` checkpoint
   write; `SubagentStart` spawn-log append). Negative-control fixtures: a Position missing a
   required field, a Position exceeding a free-text cap (thesis > 3 sentences, a claim statement
   > 40 words), a claim with no falsifier. Blocked-by: #316. Links: `spec: spec-rsi` (REQ-C1-14,
   REQ-C1-15's lateral-channel deny, corpus FR-REL-1/6/11, FR-DEL-11).

3. **`stances.py` + `stance-catalog`** (size: big, filed as #318). Samples and validates a Team's
   stance set per requirements §2.6/FR-STG-1..7 and this record's C10; the eight-posture catalog
   (design §3.2/requirements §3.2) as data, not code; the diversity constraint (pairwise-distinct
   posture and priority top-2, categorical distance, model-tier spread, exactly one `adversary`);
   fail-loud after `CFG.stance_attempts` (default 5) exhausted samples, never a degraded set.
   `stance-catalog` ships as a Knowledge skill, conductor-only, `species: facts`, per this record's
   C10. Blocked-by: #317 (needs the Stance schema). Links: `spec: spec-rsi` (REQ-C1-07), AC-C1-07.

4. **`relay.py`** (size: big, filed as #319). Positions -> per-recipient Fields: schema
   validation, global claim ID assignment (persisted mapping, conductor-only), dedupe (cosine
   >= 0.92 with the deterministic text-normalization fallback per this record's OPEN row),
   identity strip, per-recipient shuffle seeded from `(run seed, round, recipient)`, free-text
   cap enforcement as a validation failure (never a silent truncation), the naming/second-person
   denylist (requirements FR-REL-11). `relay(positions, seed)` byte-identical on rerun (ACC-8's
   own Relay half). Blocked-by: #317. Links: `spec: spec-rsi` (REQ-C1-03), AC-C1-03.

5. **`converge.py`** (size: big, filed as #320). Position history -> Verdict per requirements
   §2.6/§7's own formula and this record's C7 (convergence rules carried verbatim): agreement
   matrix, `agreement_rate`, Fleiss' kappa, consensus/contested/unverified-load-bearing sets,
   `stable_rounds`, status precedence `budget_exhausted > oscillating > premature > converged >
   continue`; verification-target assignment (unverified then least-supported, round-robin);
   `role_play` and `unsupported_concession` flags; never reads statement text for meaning
   (FR-CNV-6, a structural guard, not just a style rule). Blocked-by: #319 (consumes Relay's
   Field shape). Links: `spec: spec-rsi` (REQ-C1-04, REQ-C1-06, part of REQ-C1-07), AC-C1-04,
   AC-C1-06.

6. **`ledger.py` + `council-review`** (size: big, filed as #321). Position Change Ledger
   validation (every concession link-checked against a claim that actually moved status,
   requirements INV-O-6); Solution assembly from consensus/assumption/decided claims; the
   Defense section composed only from Ledgers and Verdicts, zero conductor-authored sentences
   (FR-LED-5); Minority Report assembly on `budget_exhausted` (REQ-C1-05); the committed Report
   writer (`docs/council/<run-id>.md`, this record's C3) with the metrics block (REQ-C1-17).
   `council-review` (Procedural species, `false`/`true` per design §10) audits a finished run:
   unlinked concessions, unverified load-bearing claims in the Solution, premature-consensus
   rounds, role-play flags, whether the Minority Report was warranted. Blocked-by: #320 (needs a
   real Verdict history to assemble against). Links: `spec: spec-rsi` (REQ-C1-01, REQ-C1-05,
   REQ-C1-10, REQ-C1-17), AC-C1-01, AC-C1-05, AC-C1-10, AC-C1-17.

7. **`council-protocol` + agents** (size: big, filed as #322). `council-protocol` (Knowledge,
   `false`/`false`, preloaded into every framer/researcher via `skills:` frontmatter): the
   Position/Field schema contracts, the three hard gates (no addressing other participants;
   exactly one Position record, prose is discarded; no concession without claim id + evidence),
   stance-as-prior discipline, survival-is-legal, the mandatory verification assignment.
   `agents/framer-{deep,fast}.md` and `agents/researcher-{deep,fast}.md` per design §11 (model
   tier pairs, `disallowedTools: Write, Edit, SendMessage, TeamCreate` for researchers; framers
   additionally carry no WebFetch unless the Problem text names a URL). Blocked-by: #318
   (stance-catalog informs what a packet's stance field looks like), #317 (schemas/hooks the
   agents' own returns are validated against). Links: `spec: spec-rsi` (REQ-C1-12, corpus
   ARC-5/ARC-6 prohibitions), AC-C1-12.

8. **`council-frame` / `council-solve` / `council-convene` conductor skills** (size: big, last,
   filed as #323). The three Command skills (`disable-model-invocation: true`, `user-invocable:
   true`) whose BODY is the conductor per this record's C4: the full round protocol (requirements
   §5.2), Brief review and freeze (§5.1's `BRIEF_REVIEW`/`BRIEF_FROZEN`), the hard
   Team-1-to-Team-2 retirement boundary (REQ-C1-08), `premature`/`oscillating`/`budget_exhausted`
   routing (FR-ORC-9/10/11), resume from any persisted state (REQ-C1-09), and the provenance
   discipline (REQ-C1-02: every principal-facing render traces to a persisted artifact or the
   versioned template, checked by ACC-14 adversarially). `council-convene` composes
   `council-frame` then `council-solve` end to end; `council-solve` refuses without an
   `approved.json` `--brief`. Requires the full acceptance-fixture suite (REQ-C1-16, all fourteen
   ACC ids independently runnable) to be green before this ticket closes, since it is the first
   point a full run can actually execute end to end. Blocked-by: #319, #320, #321, #322 (needs
   Relay, Convergence Engine, Ledger Assembler/review, and the protocol/agents all in place to
   conduct a real round). Links: `spec: spec-rsi` (REQ-C1-02, REQ-C1-08, REQ-C1-09, REQ-C1-13,
   REQ-C1-14, REQ-C1-15, REQ-C1-16), AC-C1-02, AC-C1-08, AC-C1-09, AC-C1-13, AC-C1-14, AC-C1-15,
   AC-C1-16.

### Dependency chain

```
#316 (scaffold)
  -> #317 (schemas/validate/hooks)
       -> #318 (stances)         -> #322 (protocol/agents) -\
       -> #319 (relay)           -> #320 (converge)          \-> #323 (convene/frame/solve)
                                    -> #321 (ledger/review) /
```

Tickets #318 and #319 both depend only on #317 and may build in parallel; #322 depends on both
#318 and #317; #320 depends on #319; #321 depends on #320; #323 depends on #319, #320, #321, and
#322 as its own join point.
