---
id: T-0915
title: "brand-design: file-brand records which kit authored every stamped output"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0915-t0915
worktree: ../sdlc-lite.worktrees/T-0915-t0915
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
Every output `file-brand` stamps (plugin, skill, mcp, project) records its provenance: the authoring plugin and version, the command and form, and when it was stamped, so an agentic repo can say what authored it without depending on it.

## Intent
- Do: in `plugins/brand-design/scripts/brand_stamp.py`, have `emit_plugin`, `emit_skill`, `emit_mcp` and `emit_project` (lines ~121, ~160, ~174, ~307) write one small provenance record into their output: `authored_by` (plugin `brand-design`, its version read from the plugin's own `.claude-plugin/plugin.json` relative to the script), `stamped_with` (`file-brand`, the form and its flags, e.g. `--linked`), `stamped_at` (UTC date), and the corpus layout version if the corpus records one. Pick one file name used by all four forms (for example `PROVENANCE.json` at the output root; in the `project` form, under the repo's `.claude/`) and state it once in `skills/file-brand/SKILL.md`. Extend the stamp's own verify step and the selftest so each form must carry a well-formed record, with a negative control. Record the change under "differs from source" in `plugins/brand-design/AGENTS.md`.
- Non-goals: copying any `brand-design` skill, agent or script into the output beyond what each form already emits; making the output need `brand-design` at run time; changing what each form emits otherwise.
- Done when: every criterion below holds.

## Context
- Rule this implements: `docs/specs/systems/taxonomy.md`, section 2, "An agentic repo is self-contained": it records its provenance (authoring plugin and version, and the skills that produced it) and carries only what it needs to operate itself; a newer authoring kit reaches it only through an explicit re-stamp.
- Today `brand_stamp.py` writes a `version` for the stamped plugin (`--version`, line ~524) but records nothing about which kit produced it (no `authored_by`, `generator` or `stamped_by` field anywhere, checked 2026-12-02).
- The `skill` form targets Claude chat (cloud) and carries no scripts; its record must be a static file it can bundle.
- `scripts/brand_lint.py` runs before ratifying; if it rejects unknown files at the root, teach it the provenance file name.

## Constraints
- The stamped content otherwise stays byte-identical to today's output for the same inputs (the selftest compares).
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `cd plugins/brand-design && python3 -I scripts/brand_stamp.py selftest` exits 0, covering all four forms with a provenance record each; a negative control (the record removed or its `authored_by.version` wrong in one form) fails the stamp's verify step.
- All 15 `plugins/brand-design/scripts/*.py` selftests exit 0.
- `skills/file-brand/SKILL.md` names the provenance file and its fields once; `plugins/brand-design/AGENTS.md` lists the change with T-0915.
- `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: c633c1014efb
- Changed: see commits
- Commits: e3c207f T-0915: brand-design: file-brand records which kit authored every stamped output; 92fed33 T-0915: record lane T-0915-t0915
- Check: 1 selftest covers all four forms with a provenance record and a negative control: pass
- Check: 2 all 15 scripts/*.py selftests exit 0: pass
- Check: 3 SKILL.md names the file and fields once; AGENTS.md lists the change with T-0915: pass
- Check: 4 check-packaging and diff --check: pass
- Follow-up: note: redck.py deviations printed no red-checkpoint line, so no process... -> notes.md
