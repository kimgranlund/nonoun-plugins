---
id: T-0946
title: "Rename the marketplace and repo to nonoun-work"
type: chore           # feature | bug | chore | spike | idea
status: done        # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-04
claimed_by: nonoun-author 2026-12-04
branch: lane/T-0946-t0946
worktree: ../sdlc-lite.worktrees/T-0946-t0946
router: .sdlc/CONTEXT.md  # how to claim and close this ticket
---

## Goal
The marketplace is named `nonoun-work` (install ids `<plugin>@nonoun-work`) and every live file points at the GitHub repo `kimgranlund/nonoun-work` instead of `kimgranlund/nonoun-plugins`.

## Intent
- Do:
  1. Set `"name": "nonoun-work"` in `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json` (keep parity). Plugin names stay as they are.
  2. Replace `nonoun-plugins` with `nonoun-work` and `<plugin>@nonoun` with `<plugin>@nonoun-work` in every live tracked file (manifests `homepage`/`repository`, READMEs, skills, references, evals, planning docs). Also marketplace commands such as `marketplace update nonoun` or `marketplace upgrade nonoun`.
  3. `plugins/sdlc/scripts/plugin_min.py`: `CACHE` defaults to `~/.claude/plugins/cache/nonoun-work/sdlc` and falls back to `~/.claude/plugins/cache/nonoun/sdlc` when the new one does not exist (hosts mid-migration); `UPDATE` names `nonoun-work`. Add a regression case for the fallback; update the module docstring.
- Non-goals: no GitHub rename, no local folder rename, no changelog edit, no version bump. Do not edit history: released `CHANGELOG.md` sections, `docs/reports/`, closed ticket folders `docs/work/.NNNN-*`.
- Done when: the criteria below pass.

## Context
- Measured on main: 19 live files name `nonoun-plugins`; 35 files name `<plugin>@nonoun`; `plugin_min.py` lines 18, 42 and 44 hardcode `nonoun`.
- Installed hosts today record the marketplace as `nonoun` from `kimgranlund/nonoun-plugins`; after release each host removes `nonoun` and adds `kimgranlund/nonoun-work`. The conductor writes that upgrade note.

## Acceptance criteria
- `python3 -c "import json;assert all(json.load(open(f))['name']=='nonoun-work' for f in ('.claude-plugin/marketplace.json','.agents/plugins/marketplace.json'))"`
- `git grep -l 'nonoun-plugins' | grep -vE '^(CHANGELOG\.md|docs/reports/|docs/work/\.|docs/work/0946-)'` prints nothing.
- `git grep -lE '[a-z-]+@nonoun([^-a-z]|$)' | grep -vE '^(CHANGELOG\.md|docs/reports/|docs/work/\.|docs/work/0946-)'` prints nothing.
- `git grep -nE 'marketplace (update|upgrade|remove) nonoun([^-]|$)|cache/nonoun/' | grep -vE '^(CHANGELOG\.md|docs/reports/|docs/work/\.|docs/work/0946-)'` prints only the `plugin_min.py` fallback line and its selftest.
- A regression case for the cache fallback, next to the existing `SDLC_PLUGIN_CACHE` cases (`dispatch.py selftest` or `plugins/sdlc/scripts/run-selftest.sh`), passes and fails when the fallback is removed (show the mutant run).
- `python3 scripts/check-packaging.py`, `python3 plugins/sdlc/scripts/codex_roles.py generate --check` and `bash plugins/sdlc/scripts/check.sh --changed $SDLC_BASE_SHA` exit 0; `git diff --check` is clean.

## Constraints
- No em dashes. Do not touch history files listed in Non-goals.

## Outcome

2026-12-04 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 48804ac88574
- Changed: see commits
- Commits: 2a92cf6 T-0946: Rename the marketplace and repo to nonoun-work
- Check: 1 both marketplace manifests name `nonoun-work`: pass
- Check: 2 no `nonoun-plugins` in live files: pass
- Check: 3 no `<plugin>@nonoun` in live files: pass
- Check: 4 marketplace commands and `cache/nonoun/` only in `plugin_min.py`: pass
- Check: 5 fallback regression case passes and fails without the fallback: pass
- Check: 6 gates: pass
- Follow-up: note: this build has no builder report solo lane, so I took no claims... -> notes.md
- Follow-up: note: the diff has one added line containing an em dash the mermaid... -> notes.md
