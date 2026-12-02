---
id: T-0899
title: "rsi: SubagentStop validate hook blocks every sub-agent outside a council run"
type: bug             # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L2             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P1         # P1 | P2 | P3
depends: [T-0898]          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0899-t0899
worktree: ../sdlc-lite.worktrees/T-0899-t0899
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
With `rsi` enabled, a sub-agent that is not a council participant (an sdlc role, a plain `Agent` spawn) returns normally; council participants are still validated as Positions. The marketplace shows `rsi` without Adia branding.

## Repro
1. Enable `rsi` (and `sdlc`) in a throwaway project and spawn any plain sub-agent outside a council run.
2. Read the session debug log: T-0898's live check is at `.sdlc/runtime/tasks/0898-rsi-plugin/live-hook/debug.log` (main checkout).

## Expected
`SubagentStop` -> `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/validate.py" hook` validates only a returning council participant (`framer-*`, `researcher-*`) during a council run, and allows every other return, failing open like `hooks/deny_lateral.py` and `hooks/deny_framer_fetch.py`.

## Actual
21 lines in that log of the form `Hook SubagentStop (SubagentStop) success: {"decision": "block", "reason": "validate.py: subagent return does not parse as a single JSON record: does not parse as JSON: Expecting value: line 1 column 1 (char 0)"}`: a plain sub-agent was blocked 21 times until it returned a Position JSON. Every sdlc role return would be blocked the same way.

## Context
- `plugins/rsi/scripts/validate.py` (`hook` mode, docstring lines ~1-30) has no participant scoping. `plugins/rsi/hooks/deny_lateral.py` (docstring lines 1-40) already scopes its deny with an attribution signal: a non-empty, unarchived `phase1/spawns/` or `phase2/spawns/` in the active run dir as the primary signal, the hook event's `agent_type` / `agent` / `subagent_type` field as the second, and fail-open when neither attributes the caller. Reuse that logic (import or share a helper), do not write a third copy.
- Source ticket in adia-harness for the sibling fix: `#529`. This is the same gap in the third hook.
- Manifests: both `plugins/rsi/.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` keep `displayName` "Adia RSI" and the Claude manifest's `repository` points at the private `https://github.com/adiahealth/adia-harness`. Set `displayName` to "RSI" and `repository` to `https://github.com/kimgranlund/nonoun-plugins` (the user dropped Adia branding from the manifests in T-0898).
- This is the first edit to rsi code after the verbatim import: add it to the "differs from source" list in `plugins/rsi/AGENTS.md` and remove the matching known limitation there.

## Constraints
- Council behaviour for real participants is unchanged: a participant's malformed return is still blocked.
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- `cd plugins/rsi && python3 -I scripts/validate.py selftest` exits 0 and includes new cases: a `SubagentStop` event from a non-participant with no active run is allowed (no `"decision": "block"` on stdout); a participant's malformed return during a run is still blocked.
- A negative control: with the scoping removed (a scratch copy), the non-participant case fails the selftest.
- All 12 rsi selftests exit 0 (`python3 -I <file> selftest` for each script and hook that has one).
- A live check in a throwaway project with `rsi` and `sdlc` enabled: a plain sub-agent's `SubagentStop` produces no block line in the debug log (give the log path), or the result marks it unverified with the reason.
- Neither rsi manifest contains "Adia" or `adiahealth`; `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.

## Outcome

2026-12-02 · lane: solo L2 · verdict: closed by reason (delivered by the solo agent (level L2); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 68d6359d9ad7
- Changed: see commits
- Commits: 1c5a623 T-0899: rsi: SubagentStop validate hook blocks every sub-agent outside a council run; f4964b9 T-0899: record lane T-0899-t0899
- Check: 1 selftest exits 0 with new cases: pass
- Check: 2 negative control: pass
- Check: 3 all 12 rsi selftests exit 0: pass
- Check: 4 live check: pass
- Check: 5 manifests, packaging, diff check: pass
- Follow-up: note: plugins/rsi/scripts/validate.py:556-563 attribution via the... -> notes.md
