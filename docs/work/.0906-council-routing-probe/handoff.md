---
id: T-0906
title: "Live routing probe: which council skill Claude Code picks for council-shaped asks"
type: chore           # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0906-t0906
worktree: ../sdlc-lite.worktrees/T-0906-t0906
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
Evidence of which council skill Claude Code picks for council-shaped asks with brand-design and rsi both enabled, in a dated report, so wrong picks (if any) can be fixed inside the plugin that owns them.

## Intent
- Do: in a throwaway project outside this repo, run `claude -p` with `--plugin-dir` for `plugins/brand-design` and `plugins/rsi` from this checkout (and `--setting-sources project` so user plugins stay out), once per ask, for at least six asks: three that belong to brand critique (for example "have the council review our brand voice guidelines", "get the named critics to score this identity system", "convene the design sub-council on our logo"), and three that belong to rsi deliberation (for example "convene a council to deliberate whether we should migrate to Postgres", "run a blind deliberation with a minority report on our pricing model", "I need a council to decide between two architectures with no clear test"). Record for each the ask, the skill invoked (from the session transcript or `--debug-file`), and whether that matches the owner in `docs/specs/council/engine.md` section 3 and 5.
- Non-goals: changing any skill or description; adding any reference between the two plugins.
- Done when: every criterion below holds.

## Context
- User decision, 2026-12-02: brand-design and rsi are strictly separate and never reference each other. A wrong pick is fixed later by tightening the owning plugin's own description without naming the other plugin; this ticket only measures.
- Which rsi skills are model-invocable: `docs/specs/council/engine.md` section 7 (the three rsi run commands set `disable-model-invocation: true`).
- Each `claude -p` run costs money; keep each prompt short and stop the session after the first skill pick (for example `--max-turns 2`).

## Constraints
- Write only `docs/reports/<date>-council-routing-probe.md` and a line in `docs/README.md` if its index lists reports; no edits under `plugins/`.
- No CHANGELOG edits.

## Acceptance criteria
- The report lists at least six asks with: the exact ask, the skill picked (or none), the expected owner, match yes or no, and a log path under `.sdlc/runtime/tasks/0906-council-routing-probe/`.
- Each wrong pick is listed as a one-line follow-up naming the owning plugin's skill whose description would change.
- `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors and `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L1 (sonnet) · base: 8be4a2f417b8
- Changed: see commits
- Commits: f10b354 T-0906: Live routing probe: which council skill Claude Code picks for council-shaped asks; e96cac7 T-0906: record lane T-0906-t0906
- Check: 1 Report lists at least six asks with ask, pick, expected owner, match, log path: pass
- Check: 2 Each wrong pick has a one-line follow-up: pass
- Check: 3 docs_check 0 errors and git diff --check clean: pass
- Follow-up: note: the report says the logs are "in the main checkout", but they sit... -> notes.md
