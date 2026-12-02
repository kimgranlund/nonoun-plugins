# One council engine? brand-design council-rules and rsi Council

Design, ticket T-0902, 2026-12-02. The maintainer answered the open questions the same day; see [Decisions (2026-12-02)](#decisions-2026-12-02), which overrides any text below that disagrees with it.

## Decisions (2026-12-02)

The maintainer's answers to section 8, recorded in T-0905:

- Accepted: two engines, no merge. Tickets A to C run: A and B in T-0905, C (the routing probe) in T-0906.
- Ticket D is dropped. It would add cross-references between the plugins.
- No handoff of any kind. brand-design and rsi are strictly separate and never reference each other; the manual handoff in section 5 is struck. The boundary lives only in root `AGENTS.md` and [councils](../../references/councils.md).
- This repository is canonical for both plugins. The upstream copies are frozen at their import SHAs and edits land here only, so open question 1 no longer applies.
- `brand-judge` runs on `fable` and `medium`, as its body says. The frontmatter changed here and is recorded in brand-design's "Differs from source" list.

## 1. Answer in one paragraph

No. Keep two engines with the owners they have today. brand-design keeps `council-rules` and its instance `check-brand-council`, the engine for critiquing an artifact that already exists. rsi keeps Council, the engine for deliberating an open problem until a script says it converged or a Minority Report records the dissent. The two share a handful of principles: read blind before anyone sees a peer, a moderator that never judges, one retry and then drop, dissent kept as output. They share no data shape, no script and no run state. Merging them would mean editing two verbatim imports that each promise to stay identical to a different upstream repository, rewriting one engine's records into the other's schema, and giving up either brand-design's single-context mode or rsi's scripted enforcement. Nothing measured in this repository says users pay for having two. What should change is small and sits outside `plugins/`: a sharper ownership line in the root `AGENTS.md`, one repo reference that says which council answers which ask, and a live routing probe. The probe decides whether the skill descriptions need cross-references. Those would be local edits recorded in each plugin's "Differs from source" list, so they wait on a maintainer decision.

## 2. Sources read

- brand-design: `plugins/brand-design/skills/council-rules/SKILL.md` and `references/INDEX.md`, `blind-fanout-mechanics.md`, `severity-and-voting.md`, `synthesis-shapes.md`, `two-phase-model.md`, `role-agents.md`, `calibration-discipline.md`; `plugins/brand-design/skills/check-brand-council/SKILL.md` and `references/roster.md`; `plugins/brand-design/skills/make-council/SKILL.md` lines 1 to 50; agents `brand-judge.md`, `council-chair-agent.md`, `strategy-convener.md`; the docstrings of `plugins/brand-design/scripts/roster_check.py` and `plugins/brand-design/scripts/calibration_check_deliberation.py`; [brand-design guidance](../../../plugins/brand-design/AGENTS.md).
- rsi: `plugins/rsi/skills/council-protocol`, `council-frame`, `council-convene`, `council-solve`, `council-review` and `stance-catalog` (`SKILL.md` each); `plugins/rsi/docs/rsi-framework.md`; `plugins/rsi/docs/source/council-requirements.md` sections 1, 3 (ARC-1), S6 and 11; module docstrings of `plugins/rsi/scripts/conductor.py`, `relay.py`, `converge.py`, `stances.py`, `ledger.py`, `validate.py` and `hooks/deny_lateral.py`; `hooks/hooks.json`; agent frontmatter; [rsi guidance](../../../plugins/rsi/AGENTS.md).
- Rules: root [AGENTS.md](../../../AGENTS.md) "Purpose and ownership" and the [pillars](../sdlc/pillars.md).

`council-requirements.md` states intent. Where this document says what a council does today, it cites a skill, an agent, a script or a hook, and the requirements file only for the reason behind it.

## 3. False friends

The two engines use the same words for different things. Read the table in section 4 with these in mind.

| Word | brand-design council | rsi Council |
|---|---|---|
| Two phases | Phase 1 is a blind critique, phase 2 an optional deliberation round on the same artifact (`plugins/brand-design/skills/council-rules/references/two-phase-model.md:5-10`) | Framing produces a Brief, Solving solves it with a fresh team (`plugins/rsi/skills/council-convene/SKILL.md:20-22`, `:62-64`) |
| Moderator | The Chair, an LLM agent that routes, collects and rolls up (`plugins/brand-design/agents/council-chair-agent.md:23-26`) | The conductor, the skill body driving `conductor.py`, which authors no content (`plugins/rsi/skills/council-frame/SKILL.md:19-27`) |
| Severity | Four tiers on a finding: Critical, Major, Minor, Noise (`plugins/brand-design/skills/council-rules/references/severity-and-voting.md:5-10`) | Three levels on an objection: low, medium, high (`plugins/rsi/scripts/schema/position.json:112-115`) |
| Convergence | A synthesis prompt: which failure two or more critics named on their own (`plugins/brand-design/skills/council-rules/references/synthesis-shapes.md:8-13`) | A computed status from a script (`plugins/rsi/scripts/converge.py:17`) |

## 4. The two engines side by side

| Axis | brand-design council | rsi Council |
|---|---|---|
| Job | Adversarial critique of one artifact, ending in a verdict and the top revisions (`plugins/brand-design/skills/check-brand-council/SKILL.md:19-22`, `:203-212`) | A defendable solution to an underspecified problem with no cheap verifier (`plugins/rsi/docs/source/council-requirements.md:37-39`); not a general multi-agent framework (`:74`) |
| Roles | Named personas from a roster file, grouped into sub-councils (14 rows in `plugins/brand-design/skills/check-brand-council/references/roster.md:8-23`); one critic shell `brand-judge` runs every persona; the Chair moderates phase 2; four convener agents expose one sub-council each (`plugins/brand-design/skills/council-rules/references/role-agents.md:16-37`) | Stances sampled per run from eight postures (`plugins/rsi/skills/stance-catalog/SKILL.md:3-6`) with a diversity rule and exactly one adversary (`plugins/rsi/scripts/stances.py:5-9`); framer and researcher agents in a deep and a fast tier (`plugins/rsi/agents/framer-deep.md:1-12`); the conductor is not a participant (`plugins/rsi/docs/source/council-requirements.md:198-207`) |
| Blindness | Every critic dispatch goes out unnamed in the same turn, with the persona inlined, so no critic sees a peer (`plugins/brand-design/skills/council-rules/references/blind-fanout-mechanics.md:3-28`). Phase 2 strips critic names from the shared finding set but lets each critic see its own findings (`plugins/brand-design/skills/check-brand-council/SKILL.md:139-146`). The order holds by instruction. | `relay.py` turns Positions into per-recipient Fields with identities stripped, near-duplicates merged and order shuffled per recipient (`plugins/rsi/scripts/relay.py:2-16`). It rejects a Position that names a peer (`:10`). Dedupe uses Jaccard similarity at 0.92 (`:28`), not the cosine rule the requirements name. |
| Rounds | One blind pass, then at most one deliberation round (`plugins/brand-design/skills/check-brand-council/SKILL.md:135-154`) | Up to 3 Framing and 5 Solving rounds plus Closing by default (`plugins/rsi/scripts/conductor.py:264-266`), routed by `conductor.py route` (`plugins/rsi/skills/council-frame/SKILL.md:58-112`) |
| Convergence and resolution | A model writes five synthesis shapes (`plugins/brand-design/skills/council-rules/references/synthesis-shapes.md:1-43`). A third critic from the same sub-council settles a contested severity 2 to 1, otherwise it is logged hung (`plugins/brand-design/skills/council-rules/references/severity-and-voting.md:25-55`). The vote covers severity only. | `converge.py` computes agreement, Fleiss' kappa and one status by fixed precedence, reads no free text, and refuses a consensus on an unconfirmed load-bearing claim (`plugins/rsi/scripts/converge.py:2-26`, `:40-42`). Verification by a non-author is required every round (`plugins/rsi/skills/council-protocol/SKILL.md:58-81`). |
| Dissent | Productive tension, a stance disagreement reported verbatim and never voted away (`plugins/brand-design/skills/council-rules/references/synthesis-shapes.md:21-27`); hung votes reported as hung | A Minority Report, required when the run hits its budget with an open high-severity objection; `ledger.py` refuses to write a Report that lacks one (`plugins/rsi/scripts/ledger.py:18-24`) |
| Moderator powers | The Chair never judges, never revises a severity, never votes (`plugins/brand-design/skills/council-rules/SKILL.md:60-62`) | The conductor may only interpret principal replies and handle runtime errors (`plugins/rsi/docs/source/council-requirements.md:208`); every byte it emits traces to a persisted source, checked by `conductor.py provenance` (`plugins/rsi/skills/council-solve/SKILL.md:20-25`) |
| Retry rule | One re-dispatch, then UNMEASURED and named (`plugins/brand-design/skills/council-rules/references/blind-fanout-mechanics.md:30-37`) | One resubmit with the validator error, then drop (`plugins/rsi/skills/council-protocol/SKILL.md:34-37`) |
| Enforcement | Prose contracts in the skill and agents, `brand-judge` has no Agent tool (`plugins/brand-design/agents/brand-judge.md:3`), and `roster_check.py` validates the roster file (`plugins/brand-design/scripts/roster_check.py:2-21`). The plugin has no hooks (`plugins/brand-design/AGENTS.md:3`). | JSON schemas checked by `validate.py`, run by a `SubagentStop` hook (`plugins/rsi/scripts/validate.py:6-22`); `PreToolUse` hooks deny lateral messages and framer fetches (`plugins/rsi/hooks/hooks.json:15-38`); agents disallow `SendMessage` and `TeamCreate` (`plugins/rsi/agents/framer-deep.md:14`). `deny_lateral.py` and the `SubagentStop` validator both let a caller through when they cannot tell it is a participant (`plugins/rsi/hooks/deny_lateral.py:23-26`, `plugins/rsi/scripts/validate.py:15-17`). |
| Run state | Nothing on disk; the procedure collects returns in its own context and writes no run file (`plugins/brand-design/skills/council-rules/references/blind-fanout-mechanics.md:39-45`, `plugins/brand-design/skills/check-brand-council/SKILL.md:203-212`) | One run directory under `${CLAUDE_PLUGIN_DATA}/runs/<run-id>/`, resumable with `conductor.py resume` (`plugins/rsi/scripts/conductor.py:9-15`, `plugins/rsi/skills/council-frame/SKILL.md:29-42`) |
| Principal | The user names the artifact and supplies corpus context (`plugins/brand-design/skills/check-brand-council/SKILL.md:77-82`) | The user approves the Brief and decides frozen claims through `AskUserQuestion` (`plugins/rsi/skills/council-frame/SKILL.md:108-130`) |
| Run modes | Full mode with Agent fan-out, or a Project single-context mode where the model plays each persona in turn and the Chair is an in-context role (`plugins/brand-design/skills/check-brand-council/SKILL.md:190-201`) | Parallel agents on Claude Code; on a host without the agents, each participant is played serially, in a fresh sub-context when one exists (`plugins/rsi/skills/council-frame/SKILL.md:70-81`). Every step is a `python3 conductor.py` call over a run directory, so it needs a filesystem and Python (`plugins/rsi/skills/council-frame/SKILL.md:19-22`, `plugins/rsi/scripts/conductor.py:9-15`). |
| Hosts | Claude Code for agents; Codex gets the skills and no agents (`plugins/brand-design/AGENTS.md:35`) | Claude Code for agents and hooks; Codex gets skills only, no agents, no hooks (`plugins/rsi/AGENTS.md:35`) |
| Scripts and checks | `roster_check.py`; five `calibration_check_*.py` scorers with planted-defect fixtures and reverse and negative controls (`plugins/brand-design/skills/council-rules/references/calibration-discipline.md:22-42`), one for the deliberation round (`plugins/brand-design/scripts/calibration_check_deliberation.py:1-17`) | `conductor.py`, `relay.py`, `converge.py`, `stances.py`, `ledger.py`, `validate.py`, `run_dir.py` and four hooks, 12 files with a `selftest` (`plugins/rsi/AGENTS.md`, "Checks"); `council-review` audits a finished run with `ledger.py audit` (`plugins/rsi/skills/council-review/SKILL.md:24-58`) |
| Models | `brand-judge` runs on `fable` and `medium` (`plugins/brand-design/agents/brand-judge.md:4-5`), as its body says (`:21-24`); the frontmatter said `sonnet` and `high` until 2026-12-02 (Decisions); the Chair is `sonnet` and `medium` (`plugins/brand-design/agents/council-chair-agent.md:4-5`) | Framers and researchers in an `opus` tier and a `sonnet` tier (`plugins/rsi/agents/framer-deep.md:10`, `plugins/rsi/agents/researcher-fast.md:11`) |
| Sync rule | ~~Verbatim import, no content edits outside a sync~~ Canonical here since 2026-12-02, upstream frozen, edits land here only (`plugins/brand-design/AGENTS.md:7`, `:47`) | ~~Verbatim import, no content edits outside a sync~~ Canonical here since 2026-12-02, upstream frozen, edits land here only (`plugins/rsi/AGENTS.md:7`, `:39`) |

What they share is principle, not machinery. Both read blind before any exchange, both keep the moderator out of the judging, both retry once and then drop, and both treat disagreement as a result. In brand-design these are instructions to a model. In rsi most of them are code that refuses bad input.

## 5. Recommended shape

### Owner plugin

Two owners, as root `AGENTS.md:13-14` already says. brand-design owns the critique engine. rsi owns the deliberation engine. The boundary is the question being asked:

- "Is this artifact good enough, and what should change?" goes to brand-design's council, or to a new instance minted with `make-council` (`plugins/brand-design/skills/make-council/SKILL.md:1-26`).
- "What should we decide, when nothing can check the answer cheaply?" goes to rsi Council.

### What moves

Nothing moves between plugins. Three things are added outside `plugins/`:

1. The two ownership lines in root `AGENTS.md` gain the boundary above and a link to this file.
2. A repo reference, `docs/references/councils.md`, holds the ask-to-council table and the false friends from section 3~~, and the manual handoff in "Interface" below~~ (no handoff, see Decisions).
3. A dated routing probe in `docs/reports/` records which skill a live session picks for council-shaped asks with both plugins enabled.

~~Description cross-references inside the plugins come only if the probe shows a wrong pick and the maintainer allows local edits (open question 1).~~ Dropped: the plugins never reference each other (Decisions).

### What stays

- brand-design keeps `council-rules` with its nine references, `check-brand-council`, `make-council`, `make-critic`, the roster, `brand-judge`, the Chair, the four conveners, `roster_check.py` and the calibration scorers.
- rsi keeps the five `council-*` skills, `stance-catalog`, the four participant agents, every script, the schemas, the hooks and the run directory.

### Interface each consumer calls

| Consumer | Calls | Contract |
|---|---|---|
| A user or session wanting brand critique | `check-brand-council [sub-council or group] [artifact] [--deliberate]` | `plugins/brand-design/skills/check-brand-council/SKILL.md:39-65` |
| A fleet wanting one brand lens | `brand-design:strategy-convener` and its three siblings, dispatched by name | `plugins/brand-design/skills/council-rules/references/role-agents.md:3-14` |
| A user wanting a decision deliberated | `/council-convene`, or `/council-frame` then `/council-solve --brief <path>` | `plugins/rsi/skills/council-convene/SKILL.md:20-58`, `plugins/rsi/skills/council-solve/SKILL.md:27-34` |
| A user auditing a finished deliberation | `council-review`, which runs `ledger.py audit` | `plugins/rsi/skills/council-review/SKILL.md:24-58` |
| ~~A brand council that ends in a real choice~~ | ~~No call. The user copies the productive-tension entry into a Problem file and starts `/council-frame` on it~~ | ~~Manual handoff; the reference doc describes it~~ |

~~The last row is a handoff a person makes, not a call between plugins. brand-design's own sources keep cross-plugin borrowing to a named mention in prose, never a preload or a path into another plugin (`plugins/brand-design/skills/council-rules/references/two-phase-model.md:37-40`), and rsi keeps every hook command inside its own root (`plugins/rsi/AGENTS.md:41`). The handoff respects both.~~ Struck: no handoff between the two councils (Decisions).

### Against the pillars

brand-design ships 12 dated calibration transcripts under `plugins/brand-design/skills/check-brand-council/assets/calibration/runs/`, which record catches against planted defects, not cost or time. No rsi run report ships here (`plugins/rsi/AGENTS.md:11`), and no cost or routing record exists for either engine, so none of the effects below is measured.

- Cost. A brand phase 1 is one dispatch per seated critic, 2 to 5 for one sub-council and 14 for `full` by the roster, plus a few tie-breaks. An rsi run with defaults spawns 5 participants a round for up to 8 rounds plus Closing, so up to 45 spawns before respawns. Routing a brand critique through rsi would multiply spend for an ask that has no claims to verify.
- Quality. rsi's guarantees come from code: schemas, the relay, computed convergence, the ledger guards. Running rsi on brand-design's prose machinery drops them. Running brand critique on rsi's schemas drops the four-tier severity and the five synthesis shapes, and neither has a field on the other side.
- Resilience. rsi resumes from its run directory. brand-design can run in a single context with no filesystem. Neither mode survives a move onto the other engine.
- Performance. Two engines cost a routing choice. The probe in ticket C measures whether that choice goes wrong.

## 6. Rejected alternatives

### A. rsi owns one engine; brand critique becomes an rsi run

Brand critics would become stances, findings would become Position claims with falsifiers, and severity would map onto objections. Rejected for four reasons:

- The records do not fit. A brand finding has four severity tiers and a lens. An rsi objection has three levels (`plugins/rsi/scripts/schema/position.json:112-115`), and every claim needs a falsifier and a non-author verification (`plugins/rsi/skills/council-protocol/SKILL.md:26-29`, `:58-66`). rsi is for problems whose individual claims are checkable (`plugins/rsi/docs/source/council-requirements.md:43`). A taste judgment such as "this identity is a sticker" is not, so the only method left to verify it is `reasoning`, the weakest on rsi's method list (`plugins/rsi/skills/council-protocol/SKILL.md:68-71`), and the verification quota that is rsi's main defence adds little.
- rsi's own requirements rule it out. The corpus says Council is not a general multi-agent orchestration framework (`plugins/rsi/docs/source/council-requirements.md:74`).
- brand-design's Project single-context mode has no filesystem, and the conductor needs one (`plugins/rsi/scripts/conductor.py:9-15`).
- Both imports fork from upstream.

### B. brand-design owns one engine; rsi is rebuilt on council-rules

rsi would become another `make-council` instance with a stance roster. Rejected because it throws away the part of rsi that is code. Convergence by script (`plugins/rsi/scripts/converge.py:2-26`), the relay (`plugins/rsi/scripts/relay.py:2-16`), the ledger guards (`plugins/rsi/scripts/ledger.py:18-24`) and the hooks would turn into instructions to a model. rsi's framework names this as its central move, the conductor as a protocol and not a participant (`plugins/rsi/docs/rsi-framework.md:41-49`). This is the largest quality loss of the options.

### C. A new neutral plugin owns shared council machinery

Both plugins would depend on it. Rejected. The shared part is about five principles of prose, and there is no shared executable code to put in a plugin. A seventh plugin would make both plugins load another plugin's code to run at all. Today neither does: brand-design only names `harness:*` and `teamwork:*` skills, and the steps that dispatch them simply do not run without that plugin (`plugins/brand-design/AGENTS.md:42-43`), and rsi keeps its hooks inside its own root (`plugins/rsi/AGENTS.md:41`). It also splits ownership three ways where root `AGENTS.md` asks for one owner per concern, and it forks both imports.

### D. brand council joins rsi as an Apprentice member

rsi's framework invites new Apprentice, Ratchet or Cartographer members as sibling skill groups under `plugins/rsi/` (`plugins/rsi/docs/rsi-framework.md:51-52`), and a named-critic panel is an Apprentice with a jury and no forced verification. Rejected because it moves brand critique out of the plugin that owns brand work (root `AGENTS.md:13`) and breaks the brand persona files away from the brand corpus and the `*-facts` packs they cite.

## 7. Migration outline

Every ticket is L2 or smaller. Tickets A and B can run in parallel. ~~None edits `plugins/` except ticket D, which waits on open question 1. D depends on C.~~ Ticket D is dropped (Decisions).

| Ticket | Level | Files | Done when |
|---|---|---|---|
| A. Sharpen the two ownership lines | L1 | `AGENTS.md` | Lines 13 and 14 name "critique an artifact" and "deliberate an open problem" and link this file; `git diff --check` clean |
| B. Council routing reference | L2 | `docs/references/councils.md`, `docs/README.md` | The file has the ask-to-council table, the false friends and the manual handoff, each claim citing a plugin file; `docs_check.py` reports 0 errors |
| C. Live routing probe | L2 | `docs/reports/<date>-council-routing-probe.md` | A Claude Code session in a throwaway project with brand-design and rsi enabled runs at least six council-shaped asks; the report records the asks, the skill each picked, and the raw lines; ~~a wrong pick, if any, is filed as ticket D~~ |
| ~~D. Description cross-references (conditional)~~ Dropped | L2 | Descriptions of `check-brand-council`, `council-rules` and `council-review`, and the "Differs from source" list in both plugin `AGENTS.md` files | Each description names the other council in its "NOT for" clause; both lists record the change; `python3 scripts/check-packaging.py` exits 0; the brand calibration scorers' `selftest` and rsi's 12 selftests pass unmodified; the probe from C, rerun, picks right |

Among the council skills, the model can pick `check-brand-council`, `council-rules`, `make-council` and `council-review` on its own, plus the two model-only rsi skills (`plugins/rsi/skills/council-review/SKILL.md:14`, `plugins/brand-design/skills/check-brand-council/SKILL.md:13`). The three rsi run commands set `disable-model-invocation: true` (`plugins/rsi/skills/council-convene/SKILL.md:14`, `plugins/rsi/skills/council-frame/SKILL.md:13`, `plugins/rsi/skills/council-solve/SKILL.md:14`), so a user reaches them only by name and a wrong pick can only come from the first group. ~~That is why C probes before D edits.~~

### When to revisit

Reopen the merge question if any of these turns up in run records: `make-council` mints a second critique instance that needs computed convergence; rsi adds a mode that critiques an existing artifact; or the probe in C shows users reaching the wrong council often enough that descriptions do not fix it.

## 8. Open questions for the maintainer

Answered 2026-12-02; see [Decisions (2026-12-02)](#decisions-2026-12-02).

1. Local edits to the verbatim imports. Ticket D changes skill descriptions inside both plugins. Should those go upstream to `kimgranlund/claude-plugins` and `adiahealth/adia-harness`, or stay local and recorded in each "Differs from source" list?
2. The handoff from brand critique to rsi deliberation. Is a manual handoff enough, or do you want a scripted one later? A scripted one is a cross-plugin call, which both sources avoid today (section 5, "Interface").
3. The `brand-judge` model conflict. Its frontmatter says `sonnet` and `high`; its body says fable and medium (`plugins/brand-design/agents/brand-judge.md:4-5`, `:21-24`). Model values are your decision. Which one is right, and should the body be corrected upstream?
4. Is "no merge" the answer you wanted, or is there a driver this document did not see, such as a plan for more council instances or shared run records across both engines?
