---
id: T-0902
title: "Design one council engine from council-rules and rsi Council"
type: spike           # feature | bug | chore | spike | idea
status: done     # proposed | ready | claimed | paused | blocked | done | dropped (build progress lives in /board)
size: L3             # L1 | L2 | L3 | L4 (L5 reserved)
priority: P2         # P1 | P2 | P3
depends: []          # T-NNNN, file:<path>, cap:<name>; e.g. [T-0002]
created: 2026-12-02
claimed_by: nonoun-author 2026-12-02
branch: lane/T-0902-t0902
worktree: ../sdlc-lite.worktrees/T-0902-t0902
router: .sdlc/AGENTS.md  # how to claim and close this ticket
---

## Question
Should `brand-design`'s council machinery (`council-rules`, `check-brand-council`, `make-council`) and `rsi`'s Council (`council-protocol`, `council-frame`, `council-convene`, `council-solve`, `council-review`) become one engine, and if so, which plugin owns it and what does each keep?

## Goal
A design document, `docs/specs/council/engine.md`, that answers the question with a recommendation and the alternatives it rejected, so a later ticket can build it. No code or skill changes.

## Context
- Read: `plugins/brand-design/skills/council-rules/SKILL.md` and its `references/INDEX.md` (and the references it lists as needed), `plugins/brand-design/skills/check-brand-council/SKILL.md`, `plugins/brand-design/agents/brand-judge.md`, `council-chair-agent.md`; `plugins/rsi/skills/council-protocol/SKILL.md`, the other four `council-*` skills, `plugins/rsi/docs/rsi-framework.md`, `plugins/rsi/docs/source/council-requirements.md`, and `plugins/rsi/scripts/conductor.py`, `relay.py`, `converge.py` docstrings.
- Known differences to start from: `council-rules` fans out blind to named personas, decides severity by 2-of-3 vote, has five synthesis shapes, and an optional chair-moderated deliberation round; rsi Council relays blind among stance-diverse agents through a non-participating conductor, computes convergence by script, keeps dissent as a Minority Report, and enforces no lateral communication with hooks.
- Ownership rules: root `AGENTS.md` "Purpose and ownership" (one owner per concern) and the four pillars in `docs/specs/sdlc/pillars.md`.
- Doc conventions: `docs/specs/AGENTS.md`.

## Constraints
- Write only `docs/specs/council/engine.md` (and a line in `docs/README.md` if its index lists specs). No edits under `plugins/`.
- No CHANGELOG edits.

## Acceptance criteria
- `docs/specs/council/engine.md` exists and has: a one-paragraph answer first; a comparison table of the two engines (roles, blindness, convergence, dissent, enforcement, run modes, hosts, scripts and checks) with file citations; the recommended shape (owner plugin, what moves, what stays, the interface each consumer calls); at least two rejected alternatives with reasons; a migration outline in tickets of level L3 or smaller; and open questions for the user.
- Every claim about current behaviour cites a file path, and a sample of three citations checks out against the files.
- `git diff --check` is clean and local links in the new doc resolve.

## Outcome

2026-12-02 · lane: solo L3 · verdict: closed by reason (delivered by the solo agent (level L3); one independent batched verifier passed before the merge; gate: full) · verifier: verifier-L2 (sonnet) · base: 5cbd865d6cd8
- Changed: see commits
- Commits: 3479669 T-0902: Design one council engine from council-rules and rsi Council; 862ee42 T-0902: record lane T-0902-t0902
- Check: 1 `docs/specs/council/engine.md` exists with the required parts: pass
- Check: 2 Every claim about current behaviour cites a file path, and a sample of three citations checks out: pass
- Check: 3 `git diff --check` is clean and local links resolve: pass
- Follow-up: note: docs/specs/AGENTS.md:5-14 was edited -> notes.md
- Follow-up: fix-now: docs/specs/council/engine.md:130 says "plus the two model-only rsi... -> notes.md
