# Context maintenance

Read [repository guidance](../../AGENTS.md) first. This plugin ships context skills: authoring, routing diagnosis, mapping and workspace design. It is not a lifecycle runtime or execution engine.

| Skill | Use | Source (2026-10-25) |
|---|---|---|
| `context-system` | Vocabulary, domain models, manifests and registries, entry files and routes, fresh-agent route tests and controlled statements; replaces the retired progressive-context, context-routing-review, knowledge-modeling, knowledge-organization-system (vocabulary layer) and controlled-natural-language (statements layer) skills (added 2026-11-12) | `/Volumes/kimba/.claude/skills/context-system` (2026-11-15) |
| `context-fog-of-war` | Explain context-routing decisions from traces; audit guidance contracts | `~/.claude/skills/context-fog-of-war`; local change 2026-12-02 (T-0927): upstream `AGENTS.md` and `updates-log/AGENTS.md` are `CONTEXT.md` here (skill-internal notes, no host loads them); local change 2026-12-02 (T-0928): `scripts/audit.py` guide discovery and `scripts/diagnostics.py` guidance reads include `CONTEXT.md` |
| `generative-systems` | Generative systems grounded in authoritative kits, contracts and assets | `~/.claude/skills/generative-systems` |
| `system-atlas` | Whole-system workflow diagrams, machinery inventory and enforcement matrix | `~/.claude/skills/system-atlas` |
| `icm-architect` | ICM workspaces: folder structure as agent architecture | `~/.claude/skills/icm-architect` (upstream in its `SOURCE`); local change 2026-12-02 (T-0914): cites `context-system`'s folder-contracts rule in `SKILL.md`, `core.md`, `forms.md` and `system-map.md` instead of upstream nested entry files (Umbrella sub-pipelines and `map/` use `CONTEXT.md`, no `map/` entry twins) |
| `evaluation-system` | Evidence-gated evaluation: case sets with gold provenance and variants, graders, per-slice metrics with intervals, coverage, per-direction accuracy and calibration, and version-pinned gates; `validate_suite.py` and `run_suite.py`, owning the Case, Grader, Suite, Run and Gate schemas (added 2026-11-01) | Authored here (T-0833) from `docs/specs/new-skills/evaluation-system.md` |
| `classify-and-resolve` | Typed classify-and-dispatch pipelines: a rule, observed-evidence, decision-model and human cascade (model steps are `decision-questions` question sets) with an unclassified route, resolver contracts under an autonomy matrix guarded by evaluation gates, and a taxonomy feedback loop; `validate_pipeline.py`, `logs_to_cases.py` and `unclassified_report.py` (added 2026-11-01) | Authored here (T-0835) from `docs/specs/new-skills/classify-and-resolve.md` |
| `council-system` | Authoring council systems: intake, seats, roster as data with a bijection check, protocols and visibility, convergence and verdicts, dissent, trust boundary, enforcement, calibration, run modes per host, and the convene, one-seat ask, mint and retire workflows; a roster and council-file template, no scripts (added 2026-12-02) | Authored here (T-0912); domain-neutral, names no other council plugin |
| `corpus-kit` | Kit-authoring (taxonomy level 3) for plugins that build, evaluate and export a managed corpus: intake, the corpus model, the kit's jobs and the part carrying each, the result home, stamping with a provenance record, hosts, upgrades, and a review checklist; references for the corpus model, stamping and hosts, and the checklist, no scripts (added 2026-12-02) | Authored here (T-0916); domain-neutral, names no other corpus plugin |
| `decision-questions` | Bounded questions for a decision model: shapes, domain-scoped options with authored KOS contrast, threshold and compare decision modes, a checker, suggester, voter role ladder behind per-question gates; `validate_questions.py`, `compile_questions.py`, `make_eval_cases.py` and a fixture adapter (added 2026-11-01) | Authored here (T-0839) from `docs/specs/new-skills/decision-questions.md` |

## context-system

- Keep `skills/context-system/SKILL.md` and its references domain-neutral. The earlier `capability-contracts`, `evidence`, `sdlc`, `a2ui`, `browser-harness`, `workflow-stages` and `performance-contract` references live under `references/routing/earlier/` and stay reachable from the routing guide line that links them; live docs link into them. Host adapters live under `references/routing/hosts/`.
- Fixtures and templates are JSON (`vocabulary.json`, `rules.json`, `decision-question.rules.json`); `scripts/datafile.py` still reads a YAML file when PyYAML is installed. The registry is a profile (`profile.json`, `schemas/profile.schema.json`).
- Preserve evidence-bound assessments and qualification for a named reuse scope. Do not turn descriptive lifecycle views into mandatory stored states.
- Use existing project records; avoid duplicate tickets, plans, registries, or assessments. Keep examples explicitly illustrative and project decisions in repository design docs.
- Add a reference only when it has a distinct retrieval purpose. Link it from the skill with a clear loading condition.

## All skills

- Each skill keeps its own maintenance notes where it has them (`context-fog-of-war/CONTEXT.md` and its `updates-log/CONTEXT.md`); skill-internal notes are `CONTEXT.md`, never `AGENTS.md`.
- A link to a skill in another plugin is written by name (`design:ui-geometry` and the file path), never as a relative link.
- Do not ship `.DS_Store`, `__pycache__`, `node_modules`, symlinks or dated evidence trees. `generative-systems/resources/reports/` stays in the user-level folder; links into it are code spans.
- Keep host manifests consistent. This plugin requires no model mapping, subagents, hooks, or SDLC dependency.

For any change, inspect changed links, run `python3 scripts/check-packaging.py` from the repository root (identity, skill sizes, relative links), validate the skill with the available skill validator, and run `git diff --check`. Run a skill's own tests when its scripts change: `python3 -B -m unittest discover -s tests` in `context-fog-of-war`, `context-system`, `evaluation-system`, `classify-and-resolve` and `decision-questions`, `python3 -B scripts/test_atlas_renderer.py` in `system-atlas`. The SDLC runner/hook suite is unnecessary unless that implementation also changes.
For substantive workflow changes, evaluate a realistic request against the revised guidance and report observed behavior separately from structural validation.
