---
id: T-0908
title: "sdlc session agents talk in the nonoun-author format, from one checked source"
type: feature        # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L3             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0908-t0908
worktree: ../sdlc-lite.worktrees/T-0908-t0908
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Goal
`sdlc:factory`, `sdlc:hybrid` and `sdlc:live` talk to the user in the format the repo's `nonoun-author` agent uses (`.claude/agents/nonoun-author.md`, `## Output`), on Claude Code and Codex, and the `sdlc-feed` output style says the same thing, all from one source that a check keeps in step.

## Intent
- Do: (1) write the shared talk rules once as the body of `plugins/sdlc/output-styles/sdlc-feed.md` between `<!-- sdlc:talk:start -->` and `<!-- sdlc:talk:end -->` markers; (2) put an identical marked block in the `## How you talk` section of `plugins/sdlc/agents/factory.md`, `hybrid.md` and `live.md`, keeping each agent's own lines (status source) outside the block; (3) add a check to `plugins/sdlc/scripts/check.py` (or the script it already uses for agent checks) that fails when any copy differs from the style's block, with a negative control; (4) regenerate the Codex agents (`python3 plugins/sdlc/scripts/codex_roles.py generate`) so their bodies carry the block; (5) make `.claude/agents/nonoun-author.md` `## Output` hold the same block plus its repo-only items (the wave table, `docs/references/visual-anchors.md`), checked the same way; (6) make the anchor list's one authority the shipped block, and turn `docs/references/visual-anchors.md` into the repo's examples table that cites it.
- Non-goals: `force-for-plugin` on the style; talk rules for pipeline roles or for any other plugin's agents; changing the board renderer.
- Done when: every criterion below holds.

## Context
- The block's content is `nonoun-author`'s nine Output rules, made repo-neutral: first line is the answer; status in one or two lines ("Nothing to do until <X> reports." is complete); one emoji anchor first on a line with item and reason, at most 8 per reply, the closed set 🟢 done, 🟡 attention, 🔴 blocked, ⏳ waiting, 👉 next action, ❓ decision, 🔁 retry, 🏆 win, 🚀 shipped, 🔀 merged, 🎫 filed, 🧹 cleaned, ⚠️ likely problem, 🛑 stopped by a rule, 🐛 defect, 🔑 needs your authorization, 📊 metric, 💰 cost, ⏱️ time, 🧪 experiment; decisions through AskUserQuestion with 2 to 4 options, recommendation first; one fact per sentence of at most 20 words, ids and paths in backticks, [U] for unchecked; numbers with units and a source, "unverified" for a check that did not run; exactly one next action on the last line after 👉 when work remains; no em dashes, preamble, recaps or closing offers; analysis answers first, then reasoning under headers. Keep the existing sdlc-feed points that still hold (paths instead of pasted results, at most three bullets from a result file) inside the block.
- Per agent, outside the block: factory and hybrid keep "status is the `/sdlc:board` render, never a hand-made table"; live has no board. The repo's `nonoun-author` keeps its wave table.
- Claude Code documentation (code.claude.com/docs/en/output-styles.md, sub-agents.md, checked 2026-12-02): `force-for-plugin: true` overrides the user's own `outputStyle`, so it stays off; whether an output style is applied when a session runs as `--agent` or the `agent` setting is not documented, so the agent bodies must carry the rules; output styles do not reach Agent-tool sub-agents; agent frontmatter has no output-style field. Codex has no output styles, and its session agents are generated from the agent bodies (`plugins/sdlc/scripts/codex_roles.py`).
- Other plugins: `context` and `dev-tools` ship no agents or styles; `design`, `brand-design` and `rsi` agents are sub-agents whose output goes to the parent, so they get no talk block. Confirm by grep and record it in the sdlc `AGENTS.md` note below.
- Add a short note to `plugins/sdlc/AGENTS.md` (or the reference it points to for agents) on where the talk rules live, why not `force-for-plugin`, and the check.

## Constraints
- Model, effort and tool lines in the agents stay as they are.
- `sdlc-feed` keeps `keep-coding-instructions: true` and its name.
- No CHANGELOG edits, no version bumps.

## Acceptance criteria
- The four copies (three sdlc agents and `nonoun-author.md`) hold a block byte-identical to the one in `sdlc-feed.md`; the new check passes, and a negative control (one changed character in one copy) fails it.
- `python3 plugins/sdlc/scripts/codex_roles.py generate --check` passes after regeneration, and the factory, hybrid and live Codex agents contain the block.
- `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exits 0; `git diff --check` is clean.
- A live sample: `claude -p --agent sdlc:factory` (plugin from this checkout via `--plugin-dir`, throwaway project, one status-style prompt) gives a reply whose first line is the answer and whose last line starts with 👉 when work remains; record the transcript path, or mark it [U] with the reason.
- `docs/references/visual-anchors.md` cites the shipped block as the authority for the set.

## Outcome

2026-12-02 · lane: solo L3 · verdict: closed by reason (delivered by the solo agent (level L3); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L3 (fable) · base: 152764ae2123
- Changed: see commits
- Commits: 43dfee9 T-0908: sdlc session agents talk in the nonoun-author format, from one checked source; dd90fe7 T-0908: record lane T-0908-t0908
- Check: 1 The four copies (three sdlc agents and `nonoun-author.md`) hold a block byte-identical to the one...: pass
- Check: 2 `python3 plugins/sdlc/scripts/codex_roles.py generate --check` passes after regeneration, and the...: pass
- Check: 3 `bash plugins/sdlc/scripts/check.sh --changed` exits 0; `python3 scripts/check-packaging.py` exit...: pass
- Check: 4 A live sample: `claude -p --agent sdlc:factory` (plugin from this checkout via `--plugin-dir`, th...: pass
- Check: 5 `docs/references/visual-anchors.md` cites the shipped block as the authority for the set: pass
- Follow-up: decide: plugins/sdlc/scripts/reply_lint.py:48 keeps its own tuple of the 20... -> notes.md
- Follow-up: decide: plugins/sdlc/output-styles/sdlc-feed.md:20 is the nearest rule left... -> notes.md
