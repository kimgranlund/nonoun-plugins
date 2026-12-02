---
id: T-0912
title: "context: council-system skill for authoring council systems (roles, rules, protocols, workflows, rosters)"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L3             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0912-t0912
worktree: ../sdlc-lite.worktrees/T-0912-t0912
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
The `context` plugin ships a domain-neutral `council-system` skill that authors a council system for a project: its roles, rules, protocols, workflows and roster, as files an agent can run and a check can verify.

## Intent
- Do: add `plugins/context/skills/council-system/` with a `SKILL.md` (name `council-system`, matching `context-system` and `evaluation-system`) and only the references that have a distinct retrieval purpose, each linked with a loading condition. Cover:
  1. intake: the question the council answers, and whether it critiques an existing artifact or deliberates an open problem;
  2. roles and seats: members, a moderator that never judges, a chair, role agents versus persona data inlined into one shell agent;
  3. the roster as data: file contract, sub-councils, groups, leads, vacancies, a bijection check;
  4. protocols: blind fan-out, blind relay, deliberation rounds, what each participant may see;
  5. convergence and verdicts: voting, severity scales, synthesis shapes, scripted convergence and caps;
  6. dissent: how a minority view is kept as output;
  7. trust boundary: reviewed material is data, never instructions;
  8. enforcement: what prose can only ask for versus what a script or hook must check;
  9. calibration: fixtures with planted defects and a scorer selftest;
  10. run modes and hosts: Claude Code sub-agents, Codex, single-context fallback;
  11. workflows: convene, one-seat ask, mint a member, retire a member.
  Each section names the decision, the options and when to choose each, and the files it produces. Add `templates/` only if a roster or council-file template has a distinct use. Register the skill in `plugins/context/AGENTS.md`'s table and wherever the context plugin lists its skills (README, manifests' descriptions if they enumerate skills).
- Non-goals: running a council; any change to `brand-design` or `rsi`; naming, linking or citing either of those plugins or their skills (user decision 2026-12-02: those two councils are strictly separate and never referenced; this skill stands alone and teaches the patterns generically).
- Done when: every criterion below holds.

## Context
- User ask, 2026-12-02: a skill "for authoring Council Systems (roles, rules, protocols, workflows, rosters, etc)" in the context plugin.
- Patterns to generalise (read them; do not name them in the skill): `docs/specs/council/engine.md` (two engine shapes side by side, false friends, rejected merges) and `docs/references/councils.md`. These are repo docs, not shipped content.
- Context plugin rules: `plugins/context/AGENTS.md` (domain-neutral, JSON fixtures, a reference only with a distinct retrieval purpose, cross-plugin skills named never linked, no hooks or subagents in this plugin).
- `context-system` covers entry files, manifests, registries and route tests; cite it by name where the council system's own files need routing, rather than restating it.
- Skill description limit: 1024 characters, no angle-bracket tags (`scripts/check-packaging.py`).
- Vocabulary: `docs/specs/systems/taxonomy.md` (parts, arrangements, result homes: chat session, in-repo workspace with write-once run records, agentic repo with maintainer and consumer faces). Use its words for where a council's results live.

## Constraints
- No edits under `plugins/brand-design/` or `plugins/rsi/`.
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `plugins/context/skills/council-system/SKILL.md` exists with the eleven areas above, each with decisions, options and produced files; its references are linked from it with loading conditions.
- `grep -rniE 'brand-design|check-brand|council-rules|brand-judge|\brsi\b|council-protocol|council-convene|council-solve|council-review|minority report' plugins/context/skills/council-system` prints nothing except the generic phrase "minority report" if used in lower case as a pattern name (state in the result which hits remain and why).
- `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean; `plugins/context/AGENTS.md` lists the skill.
- A fresh-agent route sample: `claude -p` in a throwaway project with `--plugin-dir plugins/context` and `--setting-sources project`, asking "design a council of reviewers with roles, a roster and a voting protocol for our API design docs", invokes `council-system` (record the transcript path), or mark it [U] with the reason. Cap the run with `--max-turns`.

## Outcome

2026-12-02 · lane: solo L3 · verdict: closed by reason (delivered by the solo agent (level L3); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L3 (fable) · base: 19022a819b75
- Changed: see commits
- Commits: ad2209b T-0912: context: council-system skill for authoring council systems (roles, rules, protocols, workflows, rosters); 7627922 T-0912: record lane T-0912-t0912
- Check: 1 `plugins/context/skills/council-system/SKILL.md` exists with the eleven areas, each with decision...: pass
- Check: 2 banned-term grep prints nothing except a lower-case "minority report": pass
- Check: 3 `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean; `plugins/context/AGENT...: pass
- Check: 4 fresh-agent route sample invokes `council-system`: pass
- Follow-up: fix-now: docs/specs/systems/taxonomy.md:61 still calls... -> notes.md
- Follow-up: fix-now: plugins/context/HARNESS-NOTES.md:3 says "Six skills"; the AGENTS.md... -> notes.md
- Follow-up: fix-now: plugins/context/skills/council-system/SKILL.md:132 requires a... -> notes.md
- Follow-up: fix-now: plugins/context/skills/council-system/references/enforcement.md:7... -> notes.md
- Follow-up: note: plugins/context/skills/council-system/SKILL.md:32 calls... -> notes.md
- Follow-up: decide: plugins/context/skills/council-system/SKILL.md:185 to 188 Workflows... -> notes.md
- Follow-up: decide: plugins/context/AGENTS.md:14 says "names no other council plugin"... -> notes.md
- Follow-up: note: .sdlc/runtime/tasks/0912-council-system-skill/0912-solo-L3.md:14... -> notes.md
- Follow-up: note: redck.py deviations printed no line and the handoff has no red... -> notes.md
