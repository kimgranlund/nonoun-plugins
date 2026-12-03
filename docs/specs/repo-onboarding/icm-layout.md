# Full ICM folder contracts: migration design

The `docs/` tree moves from a nested `AGENTS.md` plus `CLAUDE.md` stub per folder to one root entry and a `CONTEXT.md` contract in each hub and working folder. The change ships in two releases so no repo onboarded with 1.0.21 breaks. The first release teaches every reader to accept `CONTEXT.md` beside `AGENTS.md` and writes nothing new: `docs_check.py`, `onboard.py check` (a folder holding a `CONTEXT.md` is reported `present`, never `missing`), `steps.py` skill routes and lane owners, `dispatch.py`, and the entry-name tuples. Today's `docs_check.py` rejects a `CONTEXT.md` with D-12 and D-7 errors, so this release has to come first. The second release adds the writer and an explicit `onboard.py migrate-context` command. The writer creates `CONTEXT.md` only in a repo whose `docs/layout.md` declares `## Folder contracts` with `- CONTEXT.md`. The command copies each folder's hand-written text into `CONTEXT.md`, verifies it, and only on `--apply` removes the old pair and writes that layout line. A repo that never runs the command keeps its layout, and its blocks stay `current`: the 1.0.21 template set is frozen as v1, and only a declared repo renders the v2 folder-contract set. Loading changes are small and named. On Claude Code, the folder entry that arrived on first read in a folder stops arriving, because no host loads `CONTEXT.md`, so the root entry's route and the planner's `### Read first` become the only ways in. On Codex nothing changes for sessions started at the root; a session started inside a `docs/` folder loses that folder's chain of entries. This repo's `docs/` migrates last, after both context skills state the rule (T-0914).

Status: design for review (T-0913, 2026-12-02). No code changes with it. It amends [the onboarding design](design.md) once its tickets land.

Contents: [Decisions](#decisions-2026-12-02) · [Terms](#terms) · [Readers and writers](#readers-and-writers) · [CONTEXT.md shapes](#contextmd-shapes) · [What stops loading](#what-stops-loading) · [Upgrade path](#upgrade-path) · [Standing authorization](#standing-authorization) · [Ticket split](#ticket-split) · [Open questions](#open-questions)

## Decisions (2026-12-02)

The maintainer's answers to the open questions, which override any text below that disagrees:

1. Plugin entries: keep `plugins/*/AGENTS.md` and their stubs as the one exception. Plugin roots are package boundaries, so the rule is "no nested `AGENTS.md` except plugin roots", and the line `onboard.py:433` ships to consumers stays valid.
2. `.sdlc/AGENTS.md`: rename to `.sdlc/CONTEXT.md` (ticket T9 below), with a permanent forwarding `AGENTS.md` for the write-once handoffs that cite `router: .sdlc/AGENTS.md`.
3. Mailbox and supervisor: move `.sdlc/messages/AGENTS.md` and `.sdlc/supervisor/`'s pair to `CONTEXT.md` (ticket T10), with a forwarding file for old messages, which are run records and are never rewritten.
4. Skill-internal entries: rename `context-fog-of-war`'s `AGENTS.md` and `updates-log/AGENTS.md`, and `closed-loop-run`'s `updates-log/AGENTS.md`, to `CONTEXT.md` (ticket T11), recording each against its upstream source notes.

Added tickets: T9 (L3, after T6), T10 (L3, after T6), T11 (L1, any time; not in parallel with another `plugins/context` lane).

## Terms

- Folder contract: a folder's own routing and rules file. Legacy form: `AGENTS.md` plus a `CLAUDE.md` holding `@AGENTS.md`. Full ICM form: `CONTEXT.md` alone.
- Hub folder: `docs/` itself, and a home or topic whose contract links child folders' contracts (`docs/specs/`).
- Working folder: a folder holding two or more documents directly or through subfolders it does not hand to a child contract (`docs/specs/repo-onboarding/`). A folder with one document gets no contract; its parent links the document, as today (`ENTRY_THRESHOLD`, `onboard.py:588`).
- Declared repo: `docs/layout.md` has a `## Folder contracts` section listing `- CONTEXT.md`. An undeclared repo keeps the legacy form. Today's parser skips an unknown `##` section, so a 1.0.21 plugin reads a declared layout without error (`onboard.py:150`: an unknown `##` heading sets `section = None`).
- Run records stay write-once ([taxonomy](../systems/taxonomy.md)): closed ticket folders, `.sdlc/runtime/`, reports and their evidence folders are never rewritten by a migration, so a citation inside them may go stale.

## Readers and writers

Found by `git grep -n -E "AGENTS\.md|CLAUDE\.md"` over code and by targeted greps over prose, at `ea7b82e7`. "Change" names the ticket in [the split](#ticket-split). Root-only uses are listed when they share a tuple with nested use.

| Where | R/W | What it does with a nested entry | Change |
|---|---|---|---|
| `plugins/sdlc/scripts/onboard.py:335` | R | `IMPORTS`: the stub import a `CLAUDE.md` must hold | T4: no stub for `CONTEXT.md` |
| `plugins/sdlc/scripts/onboard.py:356` | R | `_entry_paths`: every tracked `AGENTS.md` and `CLAUDE.md` | T2: add `CONTEXT.md` (link check) |
| `plugins/sdlc/scripts/onboard.py:383` | R | `resolve_entries`: an `AGENTS.md` without a `CLAUDE.md` importing it is `no-import` | T2: a `CONTEXT.md` needs no sibling |
| `plugins/sdlc/scripts/onboard.py:423` | W | Root block: "Read the docs entry" linking `docs/AGENTS.md` | T4: `docs/CONTEXT.md` when declared |
| `plugins/sdlc/scripts/onboard.py:442` | W | `CLAUDE_TEMPLATE`, the `@AGENTS.md` stub | T4: not rendered when declared |
| `plugins/sdlc/scripts/onboard.py:492` | W | `docs/AGENTS.md` "Adding a document" step 3: link a new document in the folder's `AGENTS.md` | T4: names the folder contract |
| `plugins/sdlc/scripts/onboard.py:567` | W | `TOPIC_AGENTS_TEMPLATE` | T4: hub and working `CONTEXT.md` templates |
| `plugins/sdlc/scripts/onboard.py:586` | R | `NOT_DOCUMENTS`: entry names are not documents | T2: add `CONTEXT.md` |
| `plugins/sdlc/scripts/onboard.py:687` | W | `render_templates`: root stub, then `docs/AGENTS.md` and `docs/CLAUDE.md` (`:704`, `:707`), topic pairs (`:715`, `:717`), home pairs (`:731`, `:733`), child links to `<sub>/AGENTS.md` (`:691`, `:698`, `:723`) | T4 |
| `plugins/sdlc/scripts/onboard.py:794` | R | `build_model`: a home has an entry when `docs/<home>/AGENTS.md` is frozen-free or exists | T2 (link the existing `CONTEXT.md`), T4 |
| `plugins/sdlc/scripts/onboard.py:1113` | R | `_size_note`: 60 lines for `docs/AGENTS.md`, 30 for nested | T4: same targets for `CONTEXT.md` |
| `plugins/sdlc/scripts/onboard.py:1268` | R | `route_warnings` via `steps.agents_files` | T3 |
| `plugins/sdlc/scripts/onboard.py:1311` | R | `run_check` exits 1 unless every planned file is `current` or `present`, or on a `resolve_entries` problem | T2: a folder with a `CONTEXT.md` gets no planned `AGENTS.md`/`CLAUDE.md` and reports `present` |
| `plugins/sdlc/scripts/onboard.py:1505` | R | Selftest: `STUB`, `BASE_FILES`; gates `gate_nested_entries` (`:1687`), `gate_entry_resolver` (`:1861`) | T2, T4: both layouts, one negative control each |
| `plugins/sdlc/scripts/docs_check.py:63` | R | `ENTRY_FILES` feeds D-2 (`:323`), D-12 (`:386`), the document filter and `WORK_LOOSE_MD` (`:98`) | T1: add `CONTEXT.md` |
| `plugins/sdlc/scripts/docs_check.py:84` | R | `ECOSYSTEM_NAMES`: UPPERCASE names D-12 allows | T1: add `CONTEXT.md` |
| `plugins/sdlc/scripts/docs_check.py:375` | R | D-11: the entry line target applies to `AGENTS.md` only | T1 |
| `plugins/sdlc/scripts/docs_check.py:440` | R | D-7: a folder with two or more documents and no `AGENTS.md` or `CLAUDE.md` is an error | T1: `CONTEXT.md` satisfies it |
| `plugins/sdlc/scripts/docs_check.py:451` | R | D-13 `index()`: reads `<folder>/AGENTS.md` links; the message at `:476` names it | T1: read `CONTEXT.md`, else `AGENTS.md`; name the file found |
| `plugins/sdlc/scripts/docs_check.py:880` | R | Selftest fixtures `docs/AGENTS.md`, D-13 case (`:923`), D-14 case (`:926`) | T1 |
| `plugins/sdlc/scripts/tickets.py:2973` | W | `WORK_ROOT_TEMPLATE`, the work root's entry block (`docs/work/AGENTS.md` here) | T6 |
| `plugins/sdlc/scripts/tickets.py:3012` | W | `router_files`: `<work root>/AGENTS.md` and `CLAUDE.md` (`:3021`), `.sdlc` sub-routers | T6 for the work root only |
| `plugins/sdlc/scripts/tickets.py:3145` | W | `write_router`: appends `@AGENTS.md` to each managed `CLAUDE.md` (`:3165`) | T6 |
| `plugins/sdlc/scripts/tickets.py:3174` | R | `router_problems`: `no @AGENTS.md import` (`:3187`) | T6 |
| `plugins/sdlc/scripts/tickets.py:2902` | W | `BY_HAND_TEMPLATE` (`.sdlc/by-hand.md`): "follow `docs/AGENTS.md`" | T6 |
| `plugins/sdlc/scripts/steps.py:1777` | R | `agents_files`: every `AGENTS.md`, feeding `repo_skill_routes` (`:1791`) and `dispatch.py:451` | T3: add `CONTEXT.md` |
| `plugins/sdlc/scripts/steps.py:4197` | R | `agents_owner`: nearest `AGENTS.md` decides lane owners (`:4333`) | T3: `CONTEXT.md` also marks an owner, so lane choices do not shift |
| `plugins/sdlc/scripts/dispatch.py:787` | R | `GUIDANCE_FILES` and the backticked guidance-path refusal in a lane | T3: add `CONTEXT.md` to the refusal list |
| `plugins/sdlc/scripts/inventory.py:34` | R | `ENTRY_NAMES`: never an orphan | T1 |
| `plugins/sdlc/scripts/reorg.py:103` | R | `ENTRY_NAMES`: refuses to move an entry; a bare name is not a citation | T1 |
| `plugins/sdlc/scripts/evals.py:87` | R | `NOT_EVALS` in `docs/work/evals/` | T1 |
| `plugins/sdlc/scripts/verify_scope.py:414` | R | Selftest fixture `docs/specs/AGENTS.md` and its stub | T1 |
| `plugins/sdlc/scripts/plan_check.py:1198` | R | `COMPACTION_ENTRY`: root files only | none |
| `plugins/sdlc/agents/planner.md:59` | R | Entry files section: the nearest non-root `AGENTS.md` of each changed file, and skill routes from any `AGENTS.md` (`:61`); handoff template line `:95`; generated copies `planner-L1.md:98` to `planner-L3.md:98` and the Codex TOMLs | T3, then `claude_roles.py generate` and `codex_roles.py generate` |
| `plugins/sdlc/skills/handoff-format/references/step-handoff-rules.md:27` | R | Read first: the nearest non-root `AGENTS.md` | T3 |
| `plugins/sdlc/skills/handoff-format/SKILL.md:174` | R | The same rule, short form | T3 |
| `plugins/sdlc/skills/chain/references/lean-chain.md:5` | R | Lean condition: one nearest `AGENTS.md` owner | T3: "folder contract owner" |
| `plugins/sdlc/agents/ui-designer.md:24` | R | Skills "that AGENTS.md routes" | T3: "a folder contract" |
| `plugins/sdlc/agents/factory.md:28` | R | Standing rule for `docs/**/AGENTS.md` blocks | T7 |
| `plugins/sdlc/skills/onboard/SKILL.md:3` | R | Description names `AGENTS.md, CLAUDE.md`; rule at `:46`; standing authorization at `:49` | T7 |
| `docs/specs/repo-onboarding/design.md:22` | R | Decisions "Navigation model: Progressive Context, ICM is not used" and "Entry file name" (`:23`); Files table (`:36`); Rules (`:63`); How roles reach an entry (`:70`) | T4 rewrites these |
| `docs/references/layered-context-pattern.md:54` | R | Codex sees only the root entry from the root | T4: add the `CONTEXT.md` line |
| `plugins/context/skills/context-system/references/routing/entry-files.md:45` | R | "A nested entry covers its own scope"; Placement row at `:57` | T-0914 |
| `plugins/context/skills/icm-architect/references/core.md:68` | R | Entry naming; umbrella form keeps sub-workspace `CLAUDE.md` (`references/forms.md:55`) | T-0914 |
| `plugins/context/skills/context-fog-of-war/scripts/audit.py:26` | R | Audits `**/AGENTS.md` and `**/CLAUDE.md` as guide files | Open question 4 |
| `plugins/context/skills/context-system/scripts/check_links.py:15` | R | Host-named files are never orphans | T1: add `CONTEXT.md` |
| `plugins/sdlc/scripts/messages.py:848`, `supervisor.py:378` | W | Mailbox and watcher pairs | Open question 3 |
| `plugins/sdlc/scripts/check.py:948` | R | Reads `plugins/sdlc/AGENTS.md` for the solo phrase | Open question 1 |

Searched with no hit: `scripts/check-packaging.py` (its only `CLAUDE` matches are `${CLAUDE_PLUGIN_ROOT}`, lines 65, 79, 100), and `docs/specs/doc-standards/` (it holds its own entry pair and no rule about nested entries). The conductor's pre-finish `git checkout -- .sdlc/AGENTS.md docs/work/AGENTS.md docs/work/ROADMAP.md` lives in no tracked file; the only hit is this ticket's handoff. After T6 the list reads `docs/work/CONTEXT.md` in place of `docs/work/AGENTS.md`, and T8's report says so for the conductor's notes.

## CONTEXT.md shapes

Both shapes keep the 1.0.21 ownership model. The managed block belongs to the script and is replaced on refresh. Text outside the markers is written once, on create, and never again. Markers stay `sdlc:managed`, and the template set moves to v2.

Hub folder (`docs/specs/CONTEXT.md`):

```markdown
# specs

<purpose: what this folder holds and what it never holds; starter placeholder on create>

<!-- sdlc:managed:start v2 sha256:<H> -->
## Contents

- [README.md](README.md)
- [repo-onboarding/](repo-onboarding/CONTEXT.md)
- [systems/](systems/CONTEXT.md)
<!-- sdlc:managed:end -->
```

`docs/CONTEXT.md` is the top hub. Its managed block is today's `DOCS_AGENTS_TEMPLATE` (homes table, Which home, Adding a document, Contents). Step 3 changes to: link the document in its folder's `CONTEXT.md`, outside the managed block.

Working folder (`docs/specs/repo-onboarding/CONTEXT.md`), the ICM stage contract fitted to a documents folder:

```markdown
# repo-onboarding

One job: <the subject these documents specify, in one sentence>.

## Reads
- <the contracts a change here follows, as paths>

## Writes
- <which documents belong here and their naming; what goes elsewhere>

## Check
- `python3 <plugin-root>/scripts/docs_check.py`

<!-- sdlc:managed:start v2 sha256:<H> -->
## Contents

- [design.md](design.md)
- [icm-layout.md](icm-layout.md)
<!-- sdlc:managed:end -->
```

Rules for both:
- The generated Contents list is the managed block and sits last. Every hand-written section sits above it.
- A hand-written line survives regeneration in four ways. Setup writes outside the markers only when creating the file (upsert row 1). A hand-written link to a document anywhere outside the block counts for D-13, as it does today. An edit inside the block is upsert row 4, reported and kept unless `--force`. A file that has no block gets one appended (row 8), and its bytes stay identical.
- Migrated folders get no starter placeholders. Their old hand-written text is the text outside the block.
- Size targets are unchanged: 60 lines for `docs/CONTEXT.md`, 30 for the rest. They are reported, never trimmed.
- No `CLAUDE.md` stub, and no `@` import of a `CONTEXT.md` anywhere. A parent `@`-import would load every child at once ([prior probe](../../reports/nested-entry-file-loading.md)).

## What stops loading

Live probes ran 2026-12-02, one trial per arm, on a fixture with three folders: a 1.0.21 pair, `CONTEXT.md` only, and `AGENTS.md` only. A never-read file served as the negative control. Method and logs are in `.sdlc/runtime/tasks/0913-icm-layout-design/probes/README.md`.

Claude Code 2.1.334 (`InstructionsLoaded` hook log `.sdlc/runtime/tasks/0913-icm-layout-design/probes/claude-instructions-loaded.jsonl`):
- [V] The root `CLAUDE.md` and its `@AGENTS.md` load at session start (positive control), so a route in the root entry still reaches every task.
- [V] Today, the first read in a folder with a pair loads that pair and the parents' pairs (`nested_traversal` plus `include`, triggered by `docs/specs/legacy/a.md`). This is what goes away: the `docs/` "Adding a document" procedure and the folder's own text no longer arrive on their own.
- [V] A `CONTEXT.md` is not loaded on a read beside it, in one trial: the hook logged no event, and its canary was absent from the answer (`.sdlc/runtime/tasks/0913-icm-layout-design/probes/claude-probe.stream.jsonl`).
- [V] An `AGENTS.md` without a `CLAUDE.md` is not loaded on a read beside it either (same trial). This repo's `docs/goals/AGENTS.md` and `docs/kpi/AGENTS.md` already behave this way.
- [U] After compaction, a nested entry is dropped until its folder is touched again (documented, `plugins/context/skills/context-system/references/routing/hosts/claude-code.md:28`; not probed). Once nothing loads on its own, this no longer matters.
- [V] Side finding: with the fixture in the session's own temp folder (`/private/tmp/claude-501/...`), the host loaded no project entry at all, root included (`claude-attempt1-instructions-loaded.jsonl`, `claude-attempt2-instructions-loaded.jsonl`). Place probes elsewhere.

Codex CLI 0.166.0 (rollouts `.sdlc/runtime/tasks/0913-icm-layout-design/probes/codex-rollout-01a23829-16d2-76f1-a16a-78214065e7e0.jsonl` and `codex-rollout-01a23829-54d4-78f1-b738-025b9c0bd4e3.jsonl`):
- [V] From the root, only the root `AGENTS.md` is injected. Reading files in nested folders injects nothing. Roles start at the root or a lane root, so nothing changes for them.
- [V] Started in `docs/specs/legacy/`, Codex injects the root, `docs/` and `legacy/` `AGENTS.md`. After migration, such a session gets only the root entry.
- [V] Codex injects neither `CLAUDE.md` nor `CONTEXT.md`.
- [U] Codex's `project_doc_fallback_filenames` setting might make it read `CONTEXT.md` along the root-to-cwd chain. Not probed, and the design does not rely on it.

Consequence: a folder contract reaches an agent through three paths, all host-neutral. The root block routes "Read the docs contract before adding or moving a document", linking `docs/CONTEXT.md`. Each hub's Contents links its children. The planner's `### Read first` names the nearest non-root contract (T3). The onboarding design already chose host-neutral routing for roles (`design.md:70`); interactive sessions lose the auto-load, and the root route replaces it.

## Upgrade path

For a repo onboarded with 1.0.21 (`onboard.py`, `docs_check.py` and `tickets.py` are byte-identical from v1.0.21 to `ea7b82e7`):

1. Dual-read release (T1 to T3). Nothing is written. Every reader accepts either form in any folder. Where both exist, D-13 reads the union of their links. `onboard.py check` plans no `AGENTS.md` or `CLAUDE.md` for a folder that holds a `CONTEXT.md` and labels that folder `present`. A legacy repo reports exactly what it reports today.
2. Writer release (T4 to T7), at least one release after step 1. Template sets get their own versions: the 1.0.21 set is frozen as v1, and the folder-contract set (root block linking `docs/CONTEXT.md`, the `CONTEXT.md` shapes) is v2. A later change bumps only the set it changes. An undeclared repo still renders v1 byte for byte, so its blocks stay `current` with no refresh. `onboard.py check` adds one stderr line, `legacy layout: onboard.py migrate-context --dry-run shows the move`, without changing its exit code. In a declared repo, a host still on an older plugin sees the v2 root block as `newer` (row 3) and leaves it alone.
3. `onboard.py migrate-context --dry-run` prints the plan per folder: source pair, target `CONTEXT.md`, the hand-written bytes to carry, case-folded collisions (an existing `context.md` refuses), a root managed block edited by hand that links a path to be removed (refuses: the refresh would leave it), and every referrer of the paths to be removed (`rename_refs.py plan` machinery).
4. `onboard.py migrate-context --apply [--rewrite-refs]` is the explicit command. Per folder, in order:
   - Copy: write `CONTEXT.md` from the text outside the old block, verbatim, plus a fresh managed block. A block with an unknown marker prefix (`sdlc-lite:managed` in `docs/other/AGENTS.md`) counts as hand-written text.
   - Verify: the carried bytes hash equal to the source's text outside the block, and every link target in the old file is linked in the new one. On a mismatch it stops, keeps both files, and exits 1.
   - Remove: only after the folder verifies, delete `AGENTS.md`, and delete `CLAUDE.md` only when its content is exactly the stub (managed `@AGENTS.md` block or a bare import line). A `CLAUDE.md` with other text keeps that text, loses only the import line, and is reported. A `CLAUDE.md` that is a symbolic link to the folder's `AGENTS.md` is listed in the plan and removed with the pair.
   - Last, it writes `## Folder contracts` / `- CONTEXT.md` into `docs/layout.md`. An interrupted run can leave `check` red, for example a root block that still links a removed `docs/AGENTS.md`; a rerun resumes to the declared, `check`-clean state (T-0921 selftest).
5. Never touched: frozen paths unless named with `--path` (a home contract such as `docs/reports/AGENTS.md`), a report's evidence folder (`docs/reports/supervisor-live-run/AGENTS.md` stays), the work home's record folders, closed ticket folders, and `.sdlc/`. `--rewrite-refs` skips the same write-once set, so their old citations may dangle.
6. No command deletes a consumer's entry file without `--apply`. Neither setup, nor check, nor the standing rule runs `migrate-context`.

Version skew after migration: a host on a 1.0.21-era plugin fails `docs_check.py` ([V] D-12 on `CONTEXT.md` and D-7 on contract-only folders, `.sdlc/runtime/tasks/0913-icm-layout-design/probes/docs-check-skew.log`). Its `onboard.py check` reports each folder's `AGENTS.md` as `missing`; this is read from `plan()`, not probed. Its setup without `--init` writes nothing. Rule: migrate only once every host working the repo runs the dual-read release. `migrate-context --dry-run` prints that minimum version.

## Standing authorization

Replaces `plugins/sdlc/skills/onboard/SKILL.md:49` to `:56`:

> ## Standing authorization: managed-block refresh
>
> Maintainer decision 2026-10-09, amended for folder contracts. A factory may refresh stale managed blocks in its own repository without asking, under this rule and nothing broader:
> 1. Run `onboard.py check`, then `onboard.py setup --dry-run`.
> 2. If the diff touches only `<!-- sdlc:managed:start -->` blocks inside folder contracts under `docs/` (`docs/**/CONTEXT.md`, or in a repository whose `docs/layout.md` declares no `## Folder contracts`, `docs/**/AGENTS.md` and the `CLAUDE.md` stubs beside them), run `onboard.py setup --yes` and commit the result in that repository. This replaces the step 3 question.
> 3. Never run setup when the dry-run shows the root entry, a template version change, a new managed file, or a deleted one. Never pass `--init`, and never `--force` over a hand-edited block. Never run `onboard.py migrate-context`, with or without `--apply`: moving to folder contracts and removing an entry file take the maintainer's explicit command. Never run `tickets.py migrate-size --apply` under this rule. Never run it in another repository.
> 4. Otherwise report to the maintainer with the dry-run diff and stop.

Replaces `plugins/sdlc/agents/factory.md:28`:

> - A stale managed block in a `docs/` folder contract of your own repo (`docs/**/CONTEXT.md`, or `docs/**/AGENTS.md` before migration) → refresh it only under the standing rule in `skills/onboard/SKILL.md` (Standing authorization); migration and anything else go to the maintainer.

## Ticket split

In order; each is L3 or smaller. T-0914 (both context skills, already filed) runs beside T1 to T3, shares no file with them, and lands before T8.

| # | Title | Size | Scope | Done when |
|---|---|---|---|---|
| T1 | docs_check and entry tuples dual-read `CONTEXT.md` | L2 | `docs_check.py` (`:63`, `:84`, `:375`, `:440`, `:451`), `inventory.py:34`, `reorg.py:103`, `evals.py:87`, `check_links.py:15`, `verify_scope.py:414`, their selftests | On the probe fixture, D-12 on `icm/CONTEXT.md` and D-7 on `icm/` disappear, while D-7 on the contract-free `docs/specs/` stays (the negative control). A legacy fixture's findings are unchanged |
| T2 | onboard check reads `CONTEXT.md` | L2 | `onboard.py` `NOT_DOCUMENTS`, `_entry_paths`, `resolve_entries`, `plan()` (a folder with a `CONTEXT.md` plans no pair and is `present`), `build_model` links an existing `CONTEXT.md`, selftest gates | `onboard.py selftest` covers a `CONTEXT.md` folder reported `present` with exit 0; negative control: the same folder with neither file is `missing` |
| T3 | Skill routes, lane owners, Read first and lane guidance accept `CONTEXT.md` | L2 | `steps.py:1777`, `:4197`; `dispatch.py:787`; planner, ui-designer, handoff-format texts; regenerate agents | `steps.py` and `dispatch.py` selftests cover a `CONTEXT.md` route and owner; `claude_roles.py` and `codex_roles.py` freshness checks pass |
| T4 | onboard writes `CONTEXT.md` in a declared repo; v2 folder-contract template set | L3 | `onboard.py` templates, `render_templates`, `_size_note`, layout `## Folder contracts`, `setup --init` declares new repos; `design.md` and `layered-context-pattern.md` rewritten | Selftest: an undeclared repo renders the 1.0.21 files byte for byte, stamps included. A declared repo renders both shapes and no stub |
| T5 | `onboard.py migrate-context` (copy, verify, remove) | L3 | New subcommand, its gates, `rename_refs.py` reuse | Selftest per step 4 above. A hand-written line and an `sdlc-lite` block survive. A tampered copy stops with both files kept. Without `--apply` nothing is written |
| T6 | tickets.py writes the work root's `CONTEXT.md` when declared | L2 | `tickets.py:2973`, `:3012`, `:3145`, `:3174`, `:2902` | `tickets.py selftest` covers both forms. `router_problems` raises no `no @AGENTS.md import` for a declared work root |
| T7 | Standing authorization and onboard skill text | L1 | `onboard/SKILL.md`, `factory.md:28` | The quoted text above is in place; `check.py` passes |
| T8 | Migrate this repo's `docs/` | L2 | `migrate-context --apply --rewrite-refs` over `docs/` (`docs/work/evals/` and `docs/work/proposals/` included), then once more with `--path docs/reports/AGENTS.md` for the frozen home's contract; referrers in `plugins/sdlc/AGENTS.md:61`, `.sdlc/AGENTS.md` hand text, `docs/planning/docs-schema/design.md:144` | `docs_check.py` 0 errors, `onboard.py check` all current or present, `tickets.py check` clean. `git ls-files docs/AGENTS.md docs/CLAUDE.md 'docs/**/AGENTS.md' 'docs/**/CLAUDE.md'` prints only the two files in `docs/reports/supervisor-live-run/` |

Ticket ids: T1 `T-0917`, T2 `T-0918`, T3 `T-0919`, T4 `T-0920`, T5 `T-0921`, T6 `T-0922`, T7 `T-0923`, T8 `T-0924`, T9 `T-0925`, T10 `T-0926`, T11 `T-0927`. Added during the build: `T-0929` (hub links each home's `CONTEXT.md`), `T-0930` (declared `.sdlc` loose ends), `T-0931` (migrate edge cases), `T-0932` (one declaration reader in `roots.py`).

Releases: T1 to T3 ship in one release; T4 to T7 ship in a later one; T8 runs after that release is installed here.

## Open questions

Costs are counted at `ea7b82e7`. None of these is in the plan. Each keeps its pair until someone decides.

1. Six plugin entries, `plugins/{sdlc,context,design,dev-tools,rsi,brand-design}/AGENTS.md` plus stubs (21 to 75 lines; 3 to 10 tracked files cite each, outside reports and closed tickets). Readers: `check.py:948`, the root block line `onboard.py:433` ("the Lanes section of the plugin's `AGENTS.md`", shipped to consumers), `.claude/agents/nonoun-author.md:12`, and the root route table. They ship inside each plugin, so the path is consumer-visible. Moving them is one L2 ticket and a template bump. Keeping them means the rule is "no nested `AGENTS.md` under `docs/`", not "anywhere". Lane owners hold either way after T3.
2. `.sdlc/AGENTS.md` plus stub, and the `.sdlc` sub-routers (`tickets/`, `work/`, `notes/` from `tickets.py:3023`). There are 725 tracked handoffs with `router: .sdlc/AGENTS.md`, 10 of them open, and closed ones are write-once. The router is stamped at `tickets.py:3252` and pathed at `roots.py:158`, and the allow lists at `tickets.py:951`, `:969` and `:4485` name it. Renaming takes an L3 ticket and a permanent forwarding file, which is itself a nested `AGENTS.md`. On Claude Code the stub loads the router for a session started at or below `.sdlc/` ([V]: the probe, started inside it, logged `.sdlc/CLAUDE.md` at `session_start` by walk-up), and on a first read under `.sdlc/` from the root ([U], documented `nested_traversal`, `claude-code.md:28`). Removing it costs factories that load. Recommendation: keep it as a generated router.
3. Mailbox and watcher: `.sdlc/messages/` (10 files, tracked here), written by `messages.py:848`. Every message records `protocol: .sdlc/messages/AGENTS.md` (`messages.py:316`), and old messages are records. Prompts at `supervisor.py:748` repeat the path, and `check.py:792` requires it in `messenger.md`. `.sdlc/supervisor/` gets its own pair (`supervisor.py:378`), a sixth entry the brief did not name. Moving them is an L3 ticket across `messages.py`, `supervisor.py`, the messenger agent and `check.py`, plus dual-path protocol reading for old messages.
4. Skill-internal entries: `plugins/context/skills/context-fog-of-war/AGENTS.md` (31 lines), its `updates-log/AGENTS.md` (30), and `plugins/dev-tools/skills/closed-loop-run/updates-log/AGENTS.md` (31). None has a stub, so Claude Code already never loads them ([V], the `AGENTS.md`-only arm). They act as plain documents. Renaming each is L1 once its upstream source notes allow it. Separately, `context-fog-of-war`'s `audit.py:26` audits `**/AGENTS.md` as guide files, and `diagnostics.py:201` treats only `SKILL.md`, `AGENTS.md`, `CLAUDE.md` and `README.md` as guidance, so both would miss `CONTEXT.md` in a consumer repo. That is an L1 reader fix T-0914 excludes, so it needs its own ticket or a T-0914 amendment.
5. `plugins/context/skills/icm-architect/assets/templates/CLAUDE.md` is a shipped starter, not a live entry: no change.
