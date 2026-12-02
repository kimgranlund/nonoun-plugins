---
id: T-0910
title: "brand-design: check-brand-council runs one named critic for 'What would Luke S think?'"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0910-t0910
worktree: ../sdlc-lite.worktrees/T-0910-t0910
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
Asking "What would Luke S think?" (or `/check-brand-council luke-s <artifact>`) runs exactly that one critic through `brand-judge` and returns his read, labelled as one critic, not a council verdict.

## Intent
- Do: in `plugins/brand-design/skills/check-brand-council/SKILL.md` "Parse the request", resolve the first token, or a critic named in the request, against `references/roster.md` handles (`luke-s`) and the display name in each persona file's first heading (`# Luke S. — ...`; match case-insensitively, with or without the trailing period); on a match, fan out one unnamed `brand-judge` dispatch with that persona inlined; skip voting and the cross-critic synthesis shapes; output the critic's findings verbatim under a line that says it is one critic's read; refuse `--deliberate` for one seat with a one-line reason; allow any `active` handle in any sub-council, including `creative`. Update `argument-hint`, the description's trigger phrases ("what would <critic> think", "ask <critic> about this") and the Run modes and Output sections. Record the change under "differs from source" in `plugins/brand-design/AGENTS.md`.
- Non-goals: persona agents; changes to `brand-judge`, `roster.md` or the persona files; any reference to the other council plugin.
- Done when: every criterion below holds.

## Context
- Today the description already lists "what would Luke S. say about this" as a trigger (SKILL.md line ~8), but "Parse the request" (lines ~39-66) accepts only sub-council names and `## Groups` entries, defaults to `strategy`, and stops on any other token, so a single critic cannot be convened.
- Why personas are data, not agents: one `brand-judge` shell keeps tools, model, severity and the trust boundary in one place (`agents/brand-judge.md`); the roster is data (`roster.md`, `scripts/roster_check.py`). Keep that.
- A handle not in the roster, or a `VACANT` or inactive row: report the valid handles and stop, as the parser does for unknown tokens.
- Names stay handles and display names only; the private `.name-map.md` is never read.
- Live routing evidence for the council skills: `docs/reports/2026-12-02-council-routing-probe.md` (T-0906) and its method.

## Constraints
- The existing sub-council, group, `creative` and `advisory` paths behave exactly as today.
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `SKILL.md` documents the one-critic path (handle or display name), its output label, and the `--deliberate` refusal; `argument-hint` names the handle form.
- All 15 `plugins/brand-design/scripts/*.py` selftests exit 0; `python3 scripts/check-packaging.py` exits 0 (description under 1024 characters); `git diff --check` is clean.
- A live sample: `claude -p` in a throwaway project with `--plugin-dir plugins/brand-design` and `--setting-sources project`, asking "What would Luke S think of this tagline: <one line>?", invokes `check-brand-council` and makes exactly one `brand-judge` dispatch (count the Agent tool calls in the transcript); record the transcript path, or mark it [U] with the reason. Cap the run with `--max-turns`.
- `plugins/brand-design/AGENTS.md` lists the change with T-0910.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 18a00fcad526
- Changed: see commits
- Commits: 3a56466 T-0910: brand-design: check-brand-council runs one named critic for 'What would Luke S think?'; 21d8113 T-0910: record lane T-0910-t0910
- Check: 1 SKILL.md documents the one-critic path (handle or display name), its output label, the `--deliber...: pass
- Check: 2 All 15 brand-design selftests exit 0; `check-packaging.py` exits 0; `git diff --check` clean: pass
- Check: 3 Live sample: `claude -p` invokes `check-brand-council` and makes exactly one `brand-judge` dispat...: pass
- Check: 4 `plugins/brand-design/AGENTS.md` lists the change with T-0910: pass
- Follow-up: note: plugins/brand-design/skills/check-brand-council/SKILL.md is 18,087... -> notes.md
- Follow-up: note: plugins/brand-design/skills/check-brand-council/SKILL.md... -> notes.md
- Follow-up: note: the --deliberate refusal and unknown-handle paths are documented... -> notes.md
