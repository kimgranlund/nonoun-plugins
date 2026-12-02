---
id: T-0905
title: "Record the council decisions: two separate engines, this repo canonical, brand-judge on fable/medium"
type: chore           # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0905-t0905
worktree: ../sdlc-lite.worktrees/T-0905-t0905
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
The user's 2026-12-02 council decisions are recorded where agents and maintainers read them, and the one model change they made is applied.

## Intent
- Do: (1) root `AGENTS.md` ownership lines for brand-design and rsi name their jobs (brand-design critiques an existing artifact; rsi deliberates an open problem) and state that the two are strictly separate and never reference each other; (2) add `docs/references/councils.md`, a maintainer reference with the ask-to-council table and the false friends from `docs/specs/council/engine.md` section 3, without any handoff between the two, and list it in `docs/README.md` and `docs/references/AGENTS.md` if that index lists references; (3) add a "Decisions (2026-12-02)" section to `docs/specs/council/engine.md` and strike ticket D and the manual-handoff text there; (4) in `plugins/brand-design/AGENTS.md` and `plugins/rsi/AGENTS.md`, say this repo is canonical, the upstream copies are frozen at their import SHAs, edits land here only, and the plugin never names or links the other council plugin; (5) set `plugins/brand-design/agents/brand-judge.md` frontmatter to `model: fable` and the matching effort line `medium`, as its body already says, and record it under "differs from source".
- Non-goals: any skill description change; any reference from one plugin to the other; the routing probe (T-0906).
- Done when: every criterion below holds.

## Context
User decisions, 2026-12-02 (verbatim choices): "Accept, run A to C"; "Here is canonical"; brand-judge "fable / medium (body)"; handoff: "Brand and RSI should be strictly separate and not reference each other".
- Design: `docs/specs/council/engine.md` (sections 1, 3, 5, 7, 8). Its ticket A is item (1) here, ticket B is item (2), ticket C is T-0906, ticket D is dropped (it would add cross-references).
- `brand-judge.md` lines ~3-5 (frontmatter: sonnet, high) and ~21-24 (body: fable, medium). Check the effort key name the other agents use (`effort:`) and keep the body text as is.
- Shipped content in both plugins has no cross-reference today (grep checked by the conductor); keep it so.

## Constraints
- No edits to any skill `SKILL.md` or skill description in either plugin.
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `grep -rniwE 'rsi|council-(protocol|convene|frame|solve|review)' plugins/brand-design --include='*.md' --include='*.json' | grep -v '^plugins/brand-design/AGENTS.md'` prints nothing, and `grep -rniE 'brand-design|check-brand|council-rules' plugins/rsi | grep -v '^plugins/rsi/AGENTS.md'` prints nothing; each plugin's `AGENTS.md` states the no-reference rule without naming the other plugin's skills.
- `head -6 plugins/brand-design/agents/brand-judge.md` shows `model: fable` and effort `medium`.
- `docs/references/councils.md` exists, cites plugin files for each claim, and has no handoff section; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors.
- `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 7d9f5ab1f138
- Changed: see commits
- Commits: 463f9ac T-0905: Record the council decisions: two separate engines, this repo canonical, brand-judge on fable/medium; 8c016e8 T-0905: record lane T-0905-t0905
- Check: 1 Cross-reference greps and no-reference rule: pass
- Check: 2 brand-judge frontmatter: pass
- Check: 3 councils.md and docs_check: pass
- Check: 4 Packaging and whitespace: pass
- Follow-up: decide: plugins/brand-design/README.md:97: version-history line still says... -> notes.md
- Follow-up: decide: No red criteria in the handoff; redck.py deviations printed no... -> notes.md
