---
id: T-0916
title: "context: corpus-kit, a kit-authoring skill for plugins that build and manage a corpus"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L3             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: [T-0912]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0916-t0916
worktree: ../sdlc-lite.worktrees/T-0916-t0916
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
The `context` plugin ships `corpus-kit`, a kit-authoring skill (taxonomy level 3) that guides building a corpus kit: a plugin whose job is to build, evaluate and export a managed corpus, and to stamp it into a self-contained agentic repo or installable kit.

## Intent
- Do: add `plugins/context/skills/corpus-kit/SKILL.md` and only references with a distinct retrieval purpose, each linked with a loading condition. The skill owns these decisions, each with options, when to choose each, and the files it produces:
  1. intake: what the corpus is about, who maintains it, who consumes it, what is private;
  2. the corpus model: layers and their load order, a retained sources layer, naming, maturity stages, per-document provenance (contributors, sources);
  3. the kit's jobs and which part carries each: build (authoring skills and maker agents), evaluate (rubrics, a council), export (stamping), access (a read-only MCP), checks (lint and provenance scripts with selftests);
  4. the result home: in-repo workspace versus agentic repo, its maintainer and consumer faces, and sharing as an explicit step;
  5. stamping: the forms (plugin, skill, MCP, self-operating project), a provenance record in every output, verify before ratify, and supersede rather than rewrite after stamping;
  6. hosts: Claude Code, Codex, a single-context chat project, and what each form can carry there;
  7. upgrades: a newer kit reaches an existing corpus only through an explicit command, and never rewrites hand-written content;
  8. a checklist that reviews an existing corpus kit against 1 to 7.
- Cite by name, never restate: `context:icm-architect` (workspace layout), `context:context-system` (entry files, author and consumer modes, route tests), `context:council-system` (the evaluation council), `context:evaluation-system` (graders and gates), `dev-tools:author-cross-harness-plugins` (packaging the kit for both hosts).
- Update records: the `plugins/context/AGENTS.md` skill table; `plugins/context/HARNESS-NOTES.md` (hand-written; its "Six skills" is stale, correct the count); the kit-authoring row (level 3) of `docs/specs/systems/taxonomy.md` section 4 to name `context:corpus-kit` (replan 1, conductor, 2026-12-02: the maintainer renamed the levels to 1 Knowledge, 2 System, 3 Kit-authoring while this ticket ran; the conductor applied the rename in the lane).
- Non-goals: scripts in the skill (it tells the kit author to write the kit's own checks); UI kits; editing any other plugin.
- Done when: every criterion below holds.

## Context
- Vocabulary and rules: `docs/specs/systems/taxonomy.md` (kits and instances; result homes; an agentic repo is self-contained and records provenance; skill levels; stamping; names to avoid).
- The one worked corpus kit, to generalise from (read; do not name it in shipped text, per the precedent T-0912 set and the self-contained rule): `plugins/brand-design/` — `skills/brand-corpus/SKILL.md` and `references/` (corpus-architecture, resolution-ladder, stamping, mcp-wiring), `skills/file-brand/SKILL.md`, `scripts/brand_stamp.py` (provenance, T-0915), `scripts/corpus_migrate.py`, `scripts/corpus_provenance.py`, `scripts/brand_lint.py`, `scripts/brand_corpus_mcp.py`, and `.codex-mcp.json` (T-0903).
- "Kit" is already used for UI kits (`design:ui-frameworks`, `design:ui-kit-inspector`) and by `generative-systems` ("authoritative kits"); the description needs a NOT-for clause for UI kits and for single instances (`icm-architect`) and councils (`council-system`).
- Self-contained both ways: the skill works with only `context` installed; a kit it guides records which skill authored it and needs no `context` at run time.
- Run after T-0912 lands and not in parallel with T-0914; all three edit `plugins/context`.
- Description limit 1024 characters, no angle brackets (`scripts/check-packaging.py`).

## Constraints
- No edits outside `plugins/context/` and `docs/specs/systems/taxonomy.md`.
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `plugins/context/skills/corpus-kit/SKILL.md` covers the eight areas with decisions, options and produced files; references are linked with load conditions; `grep -rniE 'brand' plugins/context/skills/corpus-kit` prints nothing.
- Retrospective: walk the checklist (area 8) over `plugins/brand-design` as it was at tag `v1.0.20` (`git show v1.0.20:<path>` or a detached worktree); record in the result which checklist items flag each of these four known defects, or that the checklist misses it: a step that needs a plugin the kit does not ship (fixed in T-0900), an MCP command Codex cannot resolve (T-0903), a documented trigger the procedure rejected (T-0910), and stamped outputs without provenance (T-0915). A miss means the checklist gains the item that would have caught it.
- Behavioural run: one live `claude -p` session with `--plugin-dir plugins/context`, `--setting-sources project`, a non-brand subject (for example "plan a kit that builds and exports a product research corpus as an installable plugin"), capped at `--max-turns 12` so it reaches a plan; record the transcript path and whether the plan covers areas 1 to 7.
- Routing: that session's first skill call is `corpus-kit`; plus three near-miss asks (an ICM workspace for one folder, a review council, and a UI component kit with `--plugin-dir plugins/design` also loaded) that must not pick `corpus-kit`; record each pick.
- `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` reports 0 errors; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L3 · verdict: closed by reason (delivered by the solo agent (level L3); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L3 (fable) · base: 31405009a82f
- Changed: see commits
- Commits: ba1aed3 T-0916: context: corpus-kit, a kit-authoring skill for plugins that build and manage a corpus; 2962da0 T-0916: record lane T-0916-t0916
- Check: 1 `plugins/context/skills/corpus-kit/SKILL.md` covers the eight areas with decisions, options and p...: pass
- Check: 2 Retrospective over `plugins/brand-design` at tag `v1.0.20`, recording which checklist items flag ...: pass
- Check: 3 Behavioural run: one live `claude -p` session with `--plugin-dir plugins/context`, `--setting-sou...: pass
- Check: 4 Routing: that session's first skill call is `corpus-kit`; three near-miss asks must not pick it; ...: pass
- Check: 5 `python3 scripts/check-packaging.py` exits 0; `python3 plugins/sdlc/scripts/docs_check.py` report...: pass
- Follow-up: decide: plugins/context/skills/corpus-kit/SKILL.md:82 asks for the kit's... -> notes.md
- Follow-up: decide: docs/specs/systems/taxonomy.md:84 the context row still says... -> notes.md
- Follow-up: note: plugins/context/skills/corpus-kit/SKILL.md:3 the description is... -> notes.md
