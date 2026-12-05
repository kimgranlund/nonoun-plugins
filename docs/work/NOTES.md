# Notes

`tickets.py close` appends follow-ups that did not become tickets.

## Standing maintainer rulings

- 2026-10-09: maintainer decision (T-0419): conductors may refresh managed blocks of docs/**/AGENTS.md in their own repo under the narrow rule in `plugins/sdlc-lite/skills/onboard/SKILL.md` (Standing authorization). Anything else (root AGENTS.md, template change, new file, `--force`, other repos) is reported to the maintainer with the diff.
- 2026-10-10: maintainer decision: the L4 full-chain cost replay (docs/reports/2026-10-09-l4-full-chain-cost-replay.md, verdict: allow chunked solo for L3/L4 with at most 4 chunks) stays a report; no build ticket. Revisit when a solo run is priced (K-001) and n is above 2. The scope-vs-tests lint (T-0416) and the delta verifier (T-0417) were both decided "do not build".
- 2026-10-17: maintainer decision: the tests-gate pilot (T-0496) ends; every ticket keeps one independent verifier, and `tests_gate: pilot` is removed from `.sdlc/config`. The T-0530 (`.sdlc` root in lanes.py) and T-0467 (overlap definitions) caveats are dropped as unused paths.

## Lean work records (maintainer decisions 2026-10-13)

- 2026-10-13: maintainer: objective is to complete the task, update the ticket, and hand off a clean merge-ready worktree, with minimal documentation. A closed ticket keeps `handoff.md` plus an Outcome section (what changed, checks run, verdict). Attempt and dispatch JSON, `runs.jsonl`, `base-sha` and `skips.md` move to a gitignored runtime folder; cost reports read it locally.
- 2026-10-13: maintainer: stop by default: filer drafts (PR body, changelog), dated `docs/reports` files per ticket, side files in task folders (`process-deviations.md`, `refusals.jsonl`, `red-checkpoint.jsonl`, `hints.md`), and any file a role or skill writes at the top of `.sdlc/` or the project root (fleet-retro answers go in a message). `docs/reports` stays for releases and retros.
- 2026-10-13: maintainer: design first (architect), build in waves, ship as 0.23.0. Queued T-0529, T-0530, T-0534 wait for the design, which says whether each is kept, merged or dropped.

## Decisions (maintainer, 2026-10-14, /ask)
- Codex live named-agent exchange (T-0507, T-0316): deferred past 0.23.0, stays UNVERIFIED in release notes.
- ui-designer per-mode write gate: declined; the role contract and check.py guard are enough until a mis-edit is observed.
- `/compact` `--write-handoff` live check (T-0465): left off for now.

## Live caveats and open decisions

- T-0519 note: the Pareto read behind the 2026-10-12 model decisions comes from third-party Artificial Analysis summaries, is unverified, and has no copy in `docs/reports/`; no replay ran.
- T-0520 note: The live run used the legacy `run.sh` Claude branch. The generated `ui-designer-L<n>` agents, the sub-agent dispatch path, and the Codex host have no live evidence.

## T-0636: work_root t13: migrate this repository to docs/work (2026-10-19)

- note: check.sh was not run by this verifier; the conductor's separate run is the evidence for that part of #1.
- note: `docs/reports/2026-10-12-ceremony-audit.md` has one `.sdlc/.0356-...` path turned into an absolute GitHub permalink; its sha was not checked.

## T-0657: steps.py review reports red criteria already green at base (2026-10-20)

- note: my throwaway worktree is removed and its scratch dirs cleaned (a combined rm command was denied by the permission system, so the rm of `/Users/kimgranlund/Projects/nonoun/sdlc-lite.worktrees/tmp/0657-verifier-L2` and the scratch dir under /var/folders may remain; the worktree itself is gone from `git worktree list`).

## T-0652: Outcome gains an optional Lessons line (2026-10-20)

- note: plugins/sdlc-lite/scripts/tickets.py:3268 collapses runs of whitespace in each lesson (`" ".join(x.split())`), so a multi-line lesson becomes one line. The handoff does not state this behavior.
- note: the selftest covers only the `--reason` route. The default and `--filer` routes go through the same `outcome()` wrapper at tickets.py:3491-3494 and were not exercised live.

## T-0645: dispatch.py advance runs record, prune, next and prepare in one call (2026-10-20)

- note: plugins/sdlc-lite/scripts/dispatch.py advance(): a solo dispatch prints `next: a solo ticket...` and skips the prune and TaskStop step, though the Intent does not mention solo dispatches (fanout.py prep solo dispatches are a stated non-goal).

## T-0656: settle --forward refuses while a lane attempt is running (2026-10-20)

- note: plugins/sdlc-lite/scripts/fanout.py:5111 the existing comment `# negative control: a red gate keeps main where it is ...` now sits above the new T-0656 block, not above the `settle-fwd-red` case it describes.
- note: plugins/sdlc-lite/scripts/fanout.py:2701 no selftest covers the `lanes.discover` branch of running_roles (a marker in a lane worktree whose `into` is the integration branch). Only the integration-worktree marker is tested.
- note: plugins/sdlc-lite/scripts/fanout.py:2648 the running check only runs on the diverged path that calls settle_forward. A `--forward` settle that is already a fast-forward skips it. This fits the Goal, since that path does not move the integration branch.

## T-0653: Roadmap renders an Open follow-ups section from NOTES.md (2026-10-20)

- note: plugins/sdlc-lite/scripts/tickets.py:2518 `FOLLOW_RE` is a `fullmatch` on a `- ` prefixed line, so an indented or `*` bullet in NOTES.md is not counted; matches the `append_notes` writer format, so no action needed.

## T-0671: onboard entry text agrees with the docs table on where plans go (2026-10-20)

- note: redck.py deviations printed no process deviation lines. The artifacts dir has no builder-*.md, so I took the builder's claims from the handoff `## Outcome` and checked each one myself.
- note: /Users/kimgranlund/Projects/nonoun/sdlc-lite.worktrees/tmp/0671-verifier-L2/.owner.json is still there. The prefix's rm -rf was denied and the file belongs to the harness. Both throwaway worktrees were removed with `git worktree remove`.

## T-0646: Every role writes its result file and ends with a one-line pointer (2026-10-20)

- note: `plugins/sdlc-lite/scripts/hook-selftest.sh:471` and `:521` still use the old "Your final message is saved verbatim as y." in their fixture prompts. This is harmless because no hook parses that string, but the fixtures no longer match what `prepare` emits.

## T-0654: fanout.py sync brings a lane up to date with the integration branch (2026-10-20)

- note: `redck.py deviations` printed no `process deviation:` lines, and the criteria carry no `(red)` tag.
- note: `fanout.py:3017` and `:3022` (cmd_sync): when `--regen` runs, `git add -A -- <hash_bound specs>` stages every change under those globs, including untracked files the regen command creates. This matches "stages its output". The `sync` gate runs only after the commit, as specified.

## T-0648: prepare appends the repo skills for a step's file scope (2026-10-20)

- note: the handoff Outcome says `solo_run.py selftest` exits 0; I ran it and it printed `solo_run selftest: PASS`. The solo brief line itself (solo_run.py:201-204) has no dedicated selftest case, and criterion 1 does not require one.
- note: the dispatch.py selftest takes longer than 5 minutes under load; a loaded host may need a foreground timeout of 600000 ms.

## T-0667: record --agent-id reads the final message from the transcript (2026-10-20)

- decide: plugins/sdlc-lite/skills/build/SKILL.md and 12 other skills (fix, agent, architect, dig, file, scout, research, verify, bench, fleet-retro, review-traces, plan/references/steps.md) still say "with the sub-agent's final message on stdin", per the builder's Outcome; this needs a follow-up ticket to align them with conductor.md:41.
- note: the scratch dir /var/folders/n0/b1pq09652mbd8kncmz8tgkvc0000gn/T/sdlc-lite/sdlc-lite-0a5e021b/0667-verifier-L2 still holds the mutation copies (plug, plug2, *.out); the permission system denied rm there.

## T-0655: prepare checks lane guidance against main and named guidance paths (2026-10-20)

- note: the `redck.py deviations` run printed no `process deviation:` lines, and criterion #1 is not marked `(red)`.
- note: the harness denied `rm -rf` of the scratch dirs `tmp:0655-verifier-L2` and `/var/folders/n0/b1pq09652mbd8kncmz8tgkvc0000gn/T/sdlc-lite/sdlc-lite-0a5e021b/0655-verifier-L2`; the throwaway worktree `neg` was removed with `git worktree remove`, only the plain scratch repos `r` and `r-lane` remain in the second path.

## T-0673: Skills say record reads the transcript, not the final message on stdin (2026-10-20)

- note: plugins/sdlc-lite/skills/agent/SKILL.md:36 tells the solo `record` call to add "`--transcript` when you have it". That is still optional and correct, but the guidance differs from the other skills; item 41 does not match it because it has no `<dispatch_file> --` form.
- decide: the handoff's Non-goals ("any script change") contradict criterion 2 as written, because item 41 had to change. Future tickets that reword a check-enforced phrase should name the check in Do.

## T-0670: close verdict reason matches the recorded lane (2026-10-20)

- note: plugins/sdlc-lite/scripts/tickets.py:3552 also refuses `delivered by the solo agent` when the recorded lane is `fix` (or any other value that maps to `full`), slightly wider than the Do's solo vs full/lean wording; no criterion covers it and no producer writes that combination today.

## T-0674: prepare refuses a guidance path that is missing everywhere, not only in the lane (2026-10-20)

- note: plugins/sdlc-lite/scripts/dispatch.py:77 the header paragraph now breaks after "An" with a short line, so it is ragged next to its neighbours. This is cosmetic only.

## T-0669: Dispatch and skip records go to the records dir, not the work root (2026-10-20)

- note: plugins/sdlc-lite/scripts/tickets.py:3846-3852 the post-rename `moved += move_records(d, every=True)` plus `d.rmdir()` is unreachable through close: `d.rename(dot)` removes `d`, so `move_records` returns [] on `not d.is_dir()`. I removed the call in the throwaway worktree and tickets.py selftest still passed. The undotted-leftover move is exercised only by a direct `move_records(left, every=True)` call in the selftest. Close's real effect is the pre-rename move of `*.dispatch.json` / `*.attempt.json`; leftovers created after a close are handled only by check's new warning.
- note: the criterion 2 close case puts the dispatch record in the ticket folder itself (pre-rename), not in a separate undotted sibling; it satisfies the criterion text and bites, but does not model a leftover sibling.

## T-0661: Verifier brief carries a base..end diff range per built step (2026-10-20)

- note: `plugins/sdlc-lite/scripts/dispatch.py` selftest case (b) asserts the stash stack in a fresh temporary repo whose stack is empty, so `before == after` would also hold for a stash-and-pop implementation; the real-repo stash count (1 before and after) and the code read cover it.
- note: `plugins/sdlc-lite/scripts/dispatch.py` around line 113, the module-docstring sentence on `end-sha` was inserted mid-paragraph before "Every brief carries a Report file line", leaving that line over-long; cosmetic only.

## T-0675: close drops follow-ups whose leading file path matches a filed ticket's slug (2026-10-20)

- note: plugins/sdlc-lite/skills/ticket/SKILL.md:51 says a follow-up is a duplicate on "normalized title or slug"; the slug comparison now skips leading path-like words, which that sentence does not mention.
- decide: plugins/sdlc-lite/scripts/tickets.py:3777 the path-skip regex also strips a leading word like `Node.js`, and the shorter key (e.g. `src/x.py: fix bug` -> `fix-bug`) can now match an unrelated ticket folder slugged `fix-bug`; narrow, but a new false-duplicate path.

## T-0676: repo_skill_routes reads markdown-link and nested AGENTS.md prose skill routes (2026-10-20)

- note: T-0676-t0676:plugins/sdlc-lite/scripts/steps.py:182 the lint help text line has grown to about 180 characters ("... else against the repo root. A step whose scope allow-list ..."), well over the neighboring lines' wrap width; cosmetic only.
- note: during verification I briefly copied a mutated steps.py into the repo scripts dir and removed it straight away; `git status --short` was empty afterward, so the tree is unchanged.

## T-0680: lanes.py open --into an integration branch writes the claim and lane record there, not on main (2026-10-20)

- decide: plugins/sdlc-lite/scripts/lanes.py:69: the docstring line "A path already dirty before the open ..." is now 187 characters, joined onto the added text instead of re-wrapped like the surrounding ~120-column lines.
- note: the builder's Open item stands. `lanes.py close` removes `branch:` lines only from the main checkout's root, so a record written in an integration tree is not removed by close (possible follow-up ticket).

## T-0678: record judges a result by the plugin version that prepared it (2026-10-20)

- decide: `/Users/kimgranlund/.claude/plugins/cache/sdlc-lite/sdlc-lite/0.28.1/scripts/redck.py deviations` printed no process deviations.
- decide: Selftest mutation runs take several minutes each (three sequential runs exceeded the 600 s foreground cap).

## T-0683: merge_union config: land union-merges listed paths behind one light gate (2026-10-20)

- decide: plugins/sdlc-lite/scripts/fanout.py:1719: the force-full-gate-class behavior on a union land (`gate: full (union-merged)`, gates chosen at line 1735) has no selftest case; no criterion names it, so it is unverified by a run.

## T-0688: dispatch.py advance handles ticket-level completions (2026-10-20)

- decide: plugins/sdlc-lite/scripts/dispatch.py:2013: the L1 solo close line, the ui-designer branches (`next: <verdict>` / `stop: changes-required`) and the "other role keeps `next: <hint>`" branch have no selftest case; read-only inspection only, `results.key_value` for ui-designer is keyed on `## Mode` (results.py:81, 307) so `verdict_word == 'review'` matches. note: not a criterion.
- decide: Scratch dir /var/folders/n0/b1pq09652mbd8kncmz8tgkvc0000gn/T/sdlc-lite/sdlc-lite-0a5e021b/0688-verifier-L2 (a copy of the plugin plus selftest logs) could not be removed: the permission layer denied `rm -rf` on it. note: harmless, outside the repo; the detached worktree was already removed.

## T-0694: lanes.py ready warns once per session and runs --notify-cmd on pin (2026-10-20)

- note: plugins/sdlc-lite/scripts/lanes.py:1716 `if notify_cmd: pass` followed by `elif` reads awkwardly; `if not notify_cmd:` wrapping the two branches would say the same thing.
- note: plugins/sdlc-lite/scripts/lanes.py:191 the docstring line ending `(T-0694); any other refused send prints ...` runs well past the surrounding wrap width.

## T-0692: lane_setup config commands run by lanes.py open (2026-10-20)

- note: docs/specs/sdlc-lite/lane-lifecycle.md:220 still says a failed setup records `setup: failed rc=<n>`. The record now appends ` (<cmd>)`, and the spec does not mention repeated lines.
- note: the contract changed from `config()['lane_setup']` as a str or None to a list. `git grep lane_setup` and `git grep "'setup'"` across plugins/ and scripts/ find no consumer outside lanes.py, and fanout.py selftest passes.

## T-0682: solo_run.py briefs carry Report file and pointer lines, and record reads the solo report file (2026-10-20)

- note: the throwaway scratch dirs `tmp:0682-verifier-L2` and `/var/folders/n0/b1pq09652mbd8kncmz8tgkvc0000gn/T/sdlc-lite/sdlc-lite-0a5e021b/0682-verifier-L2` hold only leftover logs; the negative-control worktree itself was removed, but `rm` was denied in this session so the two dirs remain.
- note: no builder-*.md report existed in the artifacts dir, and `redck.py deviations` printed no `red-checkpoint` line.

## T-0691: accept --tickets T-1,T-2 on lanes.py open, fanout.py land and tickets.py claim (2026-10-20)

- note: /var/folders/n0/b1pq09652mbd8kncmz8tgkvc0000gn/T/sdlc-lite/sdlc-lite-0a5e021b/0691-verifier-L2/ holds my scratch logs and a copied scripts dir (`mut/`); `rm -rf` there was denied by the permission layer, so it is left behind. The throwaway worktree was removed with `git worktree remove`.

## T-0685: record --agent-id ignores short heading-less stdin when the transcript holds a complete result (2026-10-20)

- note: tmp:0685-verifier-L2 may remain as an empty directory; the worktree was removed with `git worktree remove --force` but `rm -rf` of the prefix dir was denied by the permission hook.

## T-0681: merging main into an integration branch regenerates .sdlc/AGENTS.md and ROADMAP.md (2026-10-20)

- decide: `settle --forward` was refactored (`settle_forward` now calls `merge_into_integration`); its messages, commit subject and exit codes read as unchanged in the diff and the existing T-0489 selftest cases still pass in the green selftest run.

## T-0686: record prints a repo-relative Review record line; lint warns on absolute home paths in criteria (2026-10-20)

- decide: plugins/sdlc-lite/scripts/steps.py:1746: `ABS_HOME_RE` copies the `tickets.ABS_PATH_RE` pattern as a literal, not an import, so the two can drift. The handoff said to reuse the pattern, and this is acceptable.

## T-0687: document merge.lock land queueing and add fanout.py queue (2026-10-20)

- decide: plugins/sdlc-lite/scripts/fanout.py:1297 (MergeLock): the holder file is written after the flock is taken and removed before release, so a land killed with SIGKILL leaves a stale file; `queue` reports it as `stale holder`, as the Constraints require.

## T-0689: fanout.py prep --integration reuses an existing integration worktree (2026-10-20)

- note: plugins/sdlc-lite/scripts/fanout.py:2398 adds a main-checkout refusal to land_preflight, but no selftest case covers it. The reuse control only exercises the prep refusal.
- note: plugins/sdlc-lite/scripts/fanout.py:2402 has land_preflight reuse whichever non-main worktree holds the integration branch. Prep is gated by reuse_integ, while land has no flag of its own (the handoff asked for this).

## T-0679: scripts warn once on stderr when a newer plugin version is installed (2026-10-20)

- note: scripts/check-packaging.py fails on plugins/sdlc-lite/skills/fanout/SKILL.md (18631 characters, limit 18,000) on both the tree and base 5032b547 with the identical message, so it is inherited and not a criterion here; main fixed it in T-0687.

## T-0690: dispatch.py status finds attempts in step folders and the records dir (2026-10-20)

- note: plugins/sdlc-lite/scripts/board.py:249 now also receives orphaned `step-*/` attempts from `dispatch.status(rd, True)`, though its guard at board.py:247 still returns early when the records dir itself holds no `*.attempt.json`; display-only, no criterion covers it.
- note: no builder-*.md report was in the artifacts dir; the handoff Outcome section served as the builder claim, and every claim was checked independently above.

## T-0693: briefs carry a Ports line from lanes.py port (2026-10-21)

- note: plugins/sdlc-lite/scripts/dispatch.py:384 `ports_line` returns '' when no port is found, so a brief for a tree without a lane port keeps the old prompt byte for byte. This was checked by reading the code (the `%s` slot gets ''), and the selftest negative controls also show no `Ports:` line.

## T-0684: settle a deferred: conductor held criterion so land reads it as pass (2026-10-21)

- decide: plugins/sdlc-lite/scripts/steps.py:2877 `owner_settled_hold`: a Criteria line that `results.criteria_states` cannot parse (for example `- #2 y FAILED no evidence`, no `: fail. Evidence:`) is ignored, so a result with such a line plus a settled `deferred:` hold reads as `pass` (probe returned True, and `results.py validate` accepts the file). The gap is the existing parser's, and a validated verifier result normally has no such line; decide: whether `settle-held` or `owner_settled_hold` should refuse a result with unparsed Criteria lines.
- decide: plugins/sdlc-lite/scripts/dispatch.py:1883: evidence with no `## Verdict` heading is accepted unchecked (only a review record's Verdict is judged); that matches the handoff but any existing repo-relative file settles a hold.
- decide: Cleanup: the throwaway worktree was removed with `git worktree remove`; `rm -rf` of the empty prefix dir `tmp:0684-verifier-L2` was denied by the permission system and may remain empty.

## T-0696: A settled hold must not pass a result with an unparsed criterion line (2026-10-21)

- note: plugins/sdlc-lite/scripts/steps.py:2886 the guard treats any bullet under ## Criteria that CRITERION_RE does not match as unparsed, so an indented sub-bullet under a criterion would also block a settled hold. That errs toward not settling, which is the safe direction.
- note: /var/folders/n0/b1pq09652mbd8kncmz8tgkvc0000gn/T/sdlc-lite/sdlc-lite-0a5e021b/0696-verifier-L2 still holds the probe scratch files (rm was denied). The throwaway worktree has been removed.

## T-0698: Lane roles run heavy test suites through gate_lock run (2026-10-21)

- decide: plugins/sdlc-lite/agents/builder.md:14: the command path `${CLAUDE_PLUGIN_ROOT}` is now unquoted (needed for the literal match in criterion 1); a plugin root containing spaces would split the argument. note: accepted by the ticket Outcome.

## T-0697: gate_lock admits by load from a CPU-count default when policy sets no max_load (2026-10-21)

- fix-now: docs/specs/sdlc-lite/gate-lock-admission.md:208 still says "the cap is off unless the operator sets it", now stale: absent max_load is the CPU-count default.
- note: plugins/sdlc-lite/scripts/gate_lock.py:1466 the case_rr "over the load cap with a grant held" check is vacuous against cap removal: every entry needs 6 compute units and the held grant uses 1, so capacity alone refuses them (mutant D left case_rr GREEN). Likewise "then the cap holds" after b3 is held by capacity, not the cap. The real-process case_load_idle carries this proof instead.
- note: docs/specs/sdlc-lite/gate-lock-admission.md:213 the Reason bullet does not say `status --json` `over` is now true only while a grant or legacy holder is held (gate_lock.py:795).

## T-0701: settle --forward says when it skipped its gates (2026-10-21)

- note: plugins/sdlc-lite/scripts/fanout.py:2836 Conductor check on plain `settle fanout/x` (no `--forward`, no `--gate`), run by both the base a8680df4 script and the build script on identical probe repos. When the branch already contains main, both printed `lane still open: ... (not a plugin lane: ...)` and exited 1. When the branch had diverged, both printed `fanout: fanout/x is not a fast-forward of main: ...` and exited 2. Output, exit code and resulting main were the same.
- note: plugins/sdlc-lite/scripts/fanout.py:2819 `--forward` with no `--gate` does not fast-forward, at base or in the build. Both exit 2 with `settle --forward needs at least one --gate CMD ...; nothing merged`, and main stays where it was, for the ahead case and the diverged case alike. This refusal comes before the changed condition, so the build leaves it as it was.

## T-0703: A resumed sub-agent reports back to the conductor (2026-10-21)

- note: plugins/sdlc-lite/scripts/dispatch.py:971-974 answers the conductor's question about the two flags. The old `report-written-unrecorded` fires only for state running or orphaned with a non-empty report, whatever the mtime. The new `report-unrecorded` fires for any state except completed and failed, but only when the report is newer than the attempt record. Running or orphaned with a newer report prints both tokens. Running or orphaned with an older report (for example a report left by an earlier attempt or written before an attempt-record rewrite) prints only the old one. Only the new token covers interrupted and limit-stopped. That is the T-0703 case: `recover` rewrites the attempt to interrupted (dispatch.py:753), so the old flag goes quiet when a resumed agent later writes its report. A merge would need one rule for the older-report case, which the old flag reports and the new one skips by design.
- note: plugins/sdlc-lite/agents/conductor.md:43 names both the SendMessage-to-main resume message and `report-unrecorded` in the recovery paragraph.

## T-0702: Lane agents ran find / for hours despite block-disk-scan (2026-10-21)

- decide: plugins/sdlc-lite/hooks/_role.sh:57: `^solo-|-solo$` gives a user teammate named `solo-notes` or `my-solo` the solo role (and its blocks). Documented in the header comment and acceptable; any prefix or suffix `solo` part matches by design.
- decide: The claim that a teammate's hook payload `agent_type` equals meta.json `agentType` was not captured live by the builder and I did not capture it either; the Outcome labels it inferred.

## T-0700: fanout prep counts other lanes and the load before opening lanes (2026-10-21)

- decide: plugins/sdlc-lite/scripts/fanout.py (load_cap): the ledger-unreadable and `--force` branches have no selftest case beyond the busy, force and quiet cases; the unreadable-ledger path is unobserved. note: no criterion requires it.

## T-0705: dispatch.py status prints one unrecorded-report flag (2026-10-21)

- note: docs/references/sdlc-internals.md:29 the added clause "so a running attempt with a report prints it once)" closes a parenthesis that has no opening one in that sentence.

## T-0699: fanout prep warns when a gate runs a test runner with no worker cap (2026-10-21)

- note: plugins/sdlc-lite/skills/fanout/references/land.md:15 says the warning fires "for each `--gate`", but the code (fanout.py:2240) also checks `--light-gate`. The fanout.py docstring at line 43 names both.

## T-0706: Read-only roles may write in their brief's scratch dir (2026-10-21)

- note: plugins/sdlc-lite/hooks/block-role-write.sh:34-43: I ran adversarial probes directly against the built hook as a planner Write against the real scratch root sdlc-lite-0a5e021b. These were denied (rc=2): a `<root>x` prefix sibling, `<root>-sibling`, another repo's scratch dir (agent-ui-7439b17c), a `<sd>/../../agent-ui-7439b17c` escape, `<root>/..`, the root itself, `<root>/`, `<sd>/..`, a symlink dir pointing outside, a dangling symlink to an outside file, a relative symlink out, a symlink to /etc, a relative path, `./p.md`, `~/p.md`, an upper-case spelling of the root, a repo file, Edit and NotebookEdit inside, an embedded-newline path, and an empty path. These were allowed (rc=0): inside, nested `.txt`, `/private/var` spelling, `<sd>/./pd/../p.md`.
- note: plugins/sdlc-lite/hooks/block-role-write.sh:36: the hook fails closed. With python3 off PATH a scratch Write gave rc=2, and the same PATH plus python3 and git gave rc=0. A hooks dir next to an empty scripts dir (no wtroot.py) gave rc=2, a wtroot.py that raises gave rc=2, and a real wtroot.py copy gave rc=0. In each failure case it falls through to the `.md` result-path rule.
- note: plugins/sdlc-lite/hooks/block-role-write.sh:33: the root is keyed on the hook input's `cwd` (fallback $PWD). A session whose cwd is outside any repo gets a root `$TMPDIR/sdlc-lite/<dir>-<hash>`, which is still under `$TMPDIR/sdlc-lite`. With cwd `/` and no cwd field, a Write to this repo's scratch was denied (rc=2). It also relies on the hook process TMPDIR matching the dispatching Bash's TMPDIR. Here both are /var/folders/n0/.../T/.
- note: plugins/sdlc-lite/hooks/block-role-write.sh:41: a self-looping symlink inside the root is allowed (realpath returns it unresolved). The OS cannot resolve it either, so this is not an escape. A symlink swapped in after the check (TOCTOU) needs Bash, and a read-only role with Bash can already write files.
- note: cleanup of my probe files was refused by the permission system. These leftovers remain: tmp:0706-verifier-L2/out (an empty dir) and /var/folders/n0/b1pq09652mbd8kncmz8tgkvc0000gn/T/sdlc-lite/sdlc-lite-0a5e021b/0706-verifier-L2 (stdout logs, probe.sh, symlinks, fake hooks copy). I removed the throwaway worktree.
- note: redck.py deviations printed no `process deviation:` lines for this artifacts dir.

## T-0708: Hooks treat an unset SDLC_TMP_WORKTREES as the fallback prefix (2026-10-21)

- note: conductor check (run.sh headless role): with SDLC_ROLE=verifier and SDLC_TMP_WORKTREES=<prefix> exported and no agent_type, the built hooks give `rm -rf "$SDLC_TMP_WORKTREES/scratch"` and `"${SDLC_TMP_WORKTREES}/scratch"` rc=0 with permissionDecision allow, and `git worktree add --detach "$SDLC_TMP_WORKTREES/base" HEAD` and `git worktree remove --force "$SDLC_TMP_WORKTREES/base"` rc=0, the same results as the base hooks. No previously working headless path is refused. `varset` comes from `${SDLC_TMP_WORKTREES:+1}` in the hook process (block-role-rm.sh:112, block-stray-worktree.sh:338), not from the fallback `$prefix`.
- note: plugins/sdlc-lite/adapters/claude/hooks.json:10,13 registers both hooks as direct commands with no env wrapper, so they inherit the Claude Code process environment, the same one the role's Bash tool starts from. This was established by reading the registration and observing the env in this sub-agent's Bash (SDLC_TMP_WORKTREES unset). No live host run of the new hooks was made, because the session loads the installed 0.28.1 cache.
- note: plugins/sdlc-lite/hooks/block-stray-worktree.sh still allows `git worktree remove --force "$SDLC_TMP_WORKTREES/base"` for a sub-agent with the variable unset (rc=0 before and after). The shell runs it as `git worktree remove --force /base`, which git rejects for an unregistered path, so it is harmless and out of this ticket's scope.
- decide: the verifier agent instructions (rule 3, `git worktree add --detach "$SDLC_TMP_WORKTREES/base" HEAD`) still teach the variable form, which a dispatch.py prepare sub-agent now has refused. That brief text belongs to T-0707 (a Non-goal here).
- note: the throwaway prefix tmp:0708-verifier-L2 and the scratch dir still hold only their dispatch `.owner.json`. `rm -rf` of either directory was denied by permissions. The worktree and my scratch logs were removed.

## T-0710: Fix four verifier-flagged doc and test gaps (2026-10-21)

- note: redck.py deviations printed no process deviation lines for this artifacts dir; no criterion is marked (red).

## T-0707: Briefs say to write worktree and rm paths literally (2026-10-21)

- note: plugins/sdlc-lite/scripts/dispatch.py:1313 says the guard hooks "refuse the command". That holds for `$T` and `$S`, but the first verifier showed that block-stray-worktree.sh:237 and block-role-rm.sh:92 expand a literal `$SDLC_TMP_WORKTREES` and let it through. The hook side is T-0708.

## T-0709: Role definitions name the brief's literal throwaway prefix, not SDLC_TMP_WORKTREES (2026-10-21)

- note: plugins/sdlc-lite/scripts/dispatch.py:1310 dispatch briefs say `Throwaway worktrees only under <literal prefix>`. The new "the throwaway prefix your brief names" / `"<throwaway prefix>/base"` wording matches that line. T-0707 (3c47b09f, on main but not in this lane's base) changes the brief to "never through a shell variable such as $T, $S or $SDLC_TMP_WORKTREES". The definitions only say the variable may be set and never tell a role to use it, so the two agree. `git merge-tree --write-tree main 98ff10b9` merges cleanly.
- decide: plugins/sdlc-lite/scripts/run.sh:710 passes the prefix to a run.sh-launched role only as the `SDLC_TMP_WORKTREES` env var; the run.sh prompt has no throwaway-prefix line. A role launched that way with a brief that names no prefix has to infer from the parenthetical that the variable's value is its prefix.
- note: The throwaway worktrees were removed with `git worktree remove`. `rm -rf` was denied for the empty prefix dir tmp:0709-verifier-L2 and for the scratch dir /var/folders/n0/b1pq09652mbd8kncmz8tgkvc0000gn/T/sdlc-lite/sdlc-lite-0a5e021b/0709-verifier-L2, which holds two selftest logs.

## T-0711: run.sh prompts name the literal throwaway prefix (2026-10-21)

- note: plugins/sdlc-lite/scripts/run.sh:43 the new header comment sentence was appended to an existing line, making it 257 characters where the surrounding header lines wrap near 115.
- note: redck.py deviations printed no process-deviation lines; the artifacts dir holds no builder-*.md (solo lane), so the builder claims were checked against the Outcome section of the handoff.

## T-0712: Briefs say record removes the throwaway prefix and scratch dir (2026-10-22)

- decide: plugins/sdlc-lite/agents/builder.md:20 says "`dispatch.py record` removes the prefix after the run". For a run.sh-launched role (the Codex sdlc-builder-l*.toml), nothing calls dispatch.py record. run.sh's own `cleanup_worktrees` (plugins/sdlc-lite/scripts/run.sh:581-591, called from on_exit at :679 on every exit) removes the prefix instead. The instruction "do not rm -rf it" is still correct, but the line names the wrong mechanism. A neutral wording would fix it, for example "the runner (`dispatch.py record` or `run.sh`) removes the prefix after the run".

## T-0715: Plan review lines in a tracked handoff use repo-relative paths (2026-10-22)

- note: plugins/sdlc-lite/scripts/steps.py:4398 the `amend` and `record_criterion_amends` (steps.py:3542) paths are wrapped in repo_relative but no selftest case drives them; only record_plan_review and record_review_override are exercised.
- note: plugins/sdlc-lite/scripts/steps.py:3279 an `invalid result: <path>` line from print_action is not passed through repo_relative; only the reason and read: lines are.

## T-0714: Review-fix resume refreshes the recorded end tree and keeps the report header (2026-10-22)

- decide: plugins/sdlc-lite/scripts/dispatch.py:1868: decide: `record --update` accepts any completed attempt of any role, not only a resumed builder or ui-designer, and checks only report format; a hand-edited verifier fail rewritten to pass would be accepted and get a fresh `result_sha256` in the attempt (runs.jsonl keeps the original sha, and nothing compares the sha to the file today, so this adds no new capability over editing the file). Consider restricting `--update` to builder and solo, or leaving the old sha in the attempt.
- decide: plugins/sdlc-lite/scripts/dispatch.py:2210: note: the new `stop: changes-required ...` relay text has no selftest assertion; a wording drift between `advance` and conductor.md would not be caught.

## T-0713: fanout.py land leaves lane-close bookkeeping uncommitted in the primary checkout (2026-10-22)

- note: plugins/sdlc-lite/scripts/lanes.py `commit_clear` into a non-main `into` with no integration tree commits on whatever branch the main checkout has checked out; same as ctx.main in every case this repo uses, so no action.

## T-0716: gate_lock run stops a gate whose process tree exceeds a memory cap (2026-10-22)

- fix-now: plugins/sdlc-lite/scripts/gate_lock.py:641-646 the SIGKILL loop reuses the pre-drain `pids` sample, which always includes `child.pid`; `drain_group` has already reaped the child via `child.poll()`. Observed probe: `os.kill(pid=74335, sig=9) is_child=True child.returncode_at_kill=-15`, so the watchdog signals a pid it already reaped, and any group member that died and was reaped by init during the up-to-10 s drain is signalled too; a pid recycled in that window would be an unrelated process. Re-sample `tree_rss` after the drain (or skip `child.pid` and pids no longer descended from the tree) before the SIGKILL loop.
- note: plugins/sdlc-lite/scripts/gate_lock.py:631-636 there is no sampler thread; `wait_watched` is a synchronous `child.wait(timeout=step)`. Under the default cap (32768 MB here) gates exited with their own code: `sleep 3; exit 7` rc 7 in 3.19 s, `exit 0` rc 0, `sleep 0.2; exit 5` rc 5, `kill -TERM $$` rc 143, and with the default 2 s step `sleep 0.1; exit 4` rc 4 in 0.29 s, `status` then `no holders`.
- note: plugins/sdlc-lite/scripts/gate_lock.py:608-628 `tree_rss` walks only ppid descendants of the child, so no process outside the tree at sample time is counted or targeted; the only stray-kill path is the stale pid list in the note above.

## T-0726: steps.py split sets SDLC_TMP_WORKTREES for guard and red spans (2026-10-22)

- note: plugins/sdlc-lite/scripts/steps.py:1042-1053 Conductor check: the temp dir is removed when a span fails or times out. Observed by running a probe of `split --only 1` outside git with TMPDIR pointed at scratch. In all four cases (red guard exit 3, guard timeout at 1s, a green (red) span refusal, a (red) span timeout) the span saw a `split-spans-*` dir, the dir was gone afterwards, and no `split-spans-*` was left behind. Inside git, `span_tmp(<tree>)` made `tmp:split-spans-*` and removed it both on a normal exit and after an exception was raised.
- note: plugins/sdlc-lite/scripts/steps.py:1031-1039 Conductor check: a caller's own SDLC_TMP_WORKTREES is overridden on purpose. With the caller's env set to `/caller/own/prefix`, every probed span saw the fresh `split-spans-*` dir instead. The dir sits under wtroot.tmp_root, the same prefix the role hooks allow.
- note: plugins/sdlc-lite/scripts/steps.py:4251,4397,4653,3697 and redck.py:209, specgate.py:164, traces/rerun.py:115 still call `run_guard`/`red_first` without `tmp`, so `swap`, `amend`, `widen`, `review-red`, `redck` and `specgate` spans keep the inherited SDLC_TMP_WORKTREES. The ticket's Non-goals and Outcome scope these out. If a span there uses the same pattern, the issue would come back, so a follow-up ticket may be wanted.
- note: plugins/sdlc-lite/scripts/steps.py:5367 The selftest runs from a task dir outside git, so it exercises only the fallback to the system temp dir. The in-git wtroot.tmp_root branch was checked only by the direct `span_tmp` probe above.

## T-0730: traces.py detect skips evidence logs, fanout lanes and declared preview worktrees (2026-10-22)

- note: plugins/sdlc-lite/scripts/traces/detectors/hygiene.py `_evidence_dirs` also skips docs/reports/ because it is a default `reports` home in docs_check.DEFAULT_HOMES; this matches the Outcome's "each docs/layout.md home of kind reports" and is not named by a criterion.

## T-0731: gate_lock status explains a load-cap stall (2026-10-22)

- note: plugins/sdlc-lite/scripts/fanout.py:2254 `load_cap` calls `gate_lock.status_data`, which now also runs `ps` (up to the 15 s timeout at plugins/sdlc-lite/scripts/gate_lock.py:483) when the load is over the cap and the queue is not empty. `stall` is an additive key that neither fanout.py nor report.py:1009 reads, and `outside_cpu` fails open, so neither breaks. The only cost is the possible delay.
- note: plugins/sdlc-lite/scripts/gate_lock.py:464 `outside_cpu` catches every `Exception`. That is broad, but the path is display-only and admission never calls it.

## T-0727: steps.py split reports missing dependencies as an environment error (2026-10-22)

- decide: plugins/sdlc-lite/scripts/steps.py:1096 treats a module-not-found line as an environment error whenever the tree root has no node_modules. A Node repo with no dependencies, or a guard whose missing module is a local file the step creates, is then reported as `environment error` with an `npm ci` hint that cannot fix it, and the split never reaches a plan defect. Also requiring a package.json would narrow this.
- note: the Goal names "guard or red span", but split --only runs only (guard) spans (steps.py:796 guard_spans), so only guards are classified.

## T-0728: Planner runs each new-behavior criterion red at base before returning (2026-10-22)

- fix-now: plugins/sdlc-lite/agents/planner.md:29 the new line writes the worktree path as a bare `<tmp>` placeholder. The conductor wanted the literal throwaway prefix from the brief, per T-0709. Rules 3, 8 and 11 (planner.md:31, :40, :43) still use the same `<tmp>` form, which T-0709 left as is, so the line matches its neighbors. No handoff criterion names this. A one-word follow-up across rules 1, 3, 8 and 11 would be `"<throwaway prefix>/base"`, as rule 13a (planner.md:47) already has it.
- note: plugins/sdlc-lite/agents/planner.md:29 the new line does not conflict with the read-only rule or the no-deletes rule. Rule 11 (planner.md:43) already allows a `git worktree add --detach` copy "within rule 1's read-only limits". The new line never asks the planner to remove the worktree, so rule 15 (planner.md:51) still holds.
- note: plugins/sdlc-lite/agents/planner.md:29 the new "last action" sentence comes before the existing "Before returning, dry-run each step's `(guard)` commands" sentence in the same rule, so it is unclear which runs last. This is harmless because both are base runs.
- note: docs/work/0728-planner-red-at-base-check/handoff.md Outcome quote paraphrases the parenthetical ("detached worktree copy of HEAD") and then states the exact in-file wording. It is not a verbatim quote.
- note: redck.py deviations printed no `process deviation:` lines. The ticket has no `(red)` criteria.

## T-0717: dispatch.py prepare uses the handoff base: line for Base sha (2026-10-22)

- decide: plugins/sdlc-lite/scripts/dispatch.py:3086-3094: the new ready-ref case writes a `base:` line into the handoff and restores it afterwards, which is fine; if a later selftest case ever reads that handoff while the line is present, it would break, so keep the restore adjacent.
- decide: Red-checkpoint deviation check printed no `process deviation:` line.

## T-0720: fanout.py land finds a verifier result recorded by prepare --tree (2026-10-22)

- decide: plugins/sdlc-lite/scripts/fanout.py:2550: decide: the new main-checkout fallback in branch_verdict is bound to the ticket slug but not to the current build (no sha or timestamp check). A pass left in main's records dir by an earlier attempt (for example a land that carried a pass into main and then failed its gate) is accepted when a fresh lane for the same ticket holds no verifier and none is committed on the branch. A newer lane-copy or branch result outranks it, a different ticket cannot collide, and the other fallbacks have the same property inside one lane, so it matches the criteria but is the stale-result window the conductor asked about.
- decide: plugins/sdlc-lite/scripts/fanout.py:2543: decide: the fallback weakens selftest coverage of `copy_lane_records`. Removing that call at 5587b51f leaves `fanout selftest: PASS`, because land_ticket's carry_records puts the same records in main and the new fallback reads them. The same removal at 83a3a4e6 fails `case 23 land records copy` and `case 23 land carry`. The records-copy negative control (`SDLC_SELFTEST_NO_RECORDS_COPY=1` now also skips the carry) still passes and still refuses, so it did not weaken; the positive case for the integration copy path did.

## T-0724: Lanes never stage .claude/settings.local.json (2026-10-22)

- note: plugins/sdlc-lite/scripts/lanes.py:1374 Conductor ask (idempotent, never rewrites): I ran a probe with the built lanes.Fixture. It wrote `# user comment\nmy-private.txt` (no trailing newline) to the common info/exclude, then opened 3 lanes. The result was `# user comment\nmy-private.txt\n.lane.json\n.claude/settings.local.json\n`: exactly one settings line, the original lines kept as a prefix, and the main checkout status stayed clean.
- note: plugins/sdlc-lite/scripts/lanes.py:1514 Conductor ask (a repo that tracks the file): `git check-ignore` reports a tracked path as not ignored, so the exclude line is still appended to the common info/exclude. The probe showed this has no effect on tracking: the file stays in `ls-files`, the lane checks out the tracked content, an edit in the lane is still staged by `git add -A`, and the main checkout status stays clean.
- decide: plugins/sdlc-lite/scripts/lanes.py:1514 The exclude is added only at `lanes.py open`. Lanes opened before this change, and checkouts where land or settle run without a prior open, get no line. The Goal's "land or settle tolerate it being untracked" is not covered by any criterion and was not tested.

## T-0729: Builders record a pre-edit red run for each (red) criterion (2026-10-22)

- decide: plugins/sdlc-lite/agents/builder.md:10 says to record "before any edit, a new test ... included" and that "a record taken after any edit is stored as retrospective", but plugins/sdlc-lite/skills/handoff-format/references/step-handoff-rules.md:15 and redck.py split_prelude (redck.py:142) let a handoff `tests:` line declare a regression test the build writes first, which records as pre-edit with a sha256 prelude. A builder following the new line records the (red) span before that test exists (red only because the file is missing) and skips the T-0395 prelude binding. Consider adding "except a test the handoff declares on a `tests:` line".
- note: redck.py deviations on the artifacts dir printed nothing (rc=0); this ticket has no `(red)` criterion.

## T-0736: split's environment error requires declared dependencies (2026-10-22)

- note: conductor probes were run directly against `steps.missing_deps` on fixture trees, comparing the built code with the reverted code. Scoped package `@scope/pkg` (ESM "Cannot find package") and `@scope/pkg/sub` (CJS) with declared deps both give `no node_modules` (env error). The same scoped package with no declared deps gives None (plan defect). An absolute path under `/node_modules/` gives env error. An absolute local path `/lane/src/x.mjs`, a `../lib/x` path, a malformed package.json, and a package.json holding a list all give None. With node_modules present the result is None.
- note: plugins/sdlc-lite/scripts/steps.py:1116 the `command not found` branch is unchanged by the diff. The probe gives `a command is not installed` on exit 127 and None on exit 1. The selftest case `(T-0727) a red guard that exits 127 with "command not found" is an environment error` passes.
- decide: plugins/sdlc-lite/scripts/steps.py:1090 `declares_deps` reads only the tree-root package.json. A monorepo whose root package.json holds only `workspaces`, with dependencies declared in `packages/app/package.json` and no node_modules, now classifies a missing `vitest` as a plan defect (None). The reverted T-0727 code classified it as an environment error, and a root `npm ci` would fix it. A root that holds `workspaces` plus any devDependency still classifies as an environment error. This matches the ticket Goal as written ("a package.json with dependencies or devDependencies"). Counting a non-empty `workspaces` key as declared dependencies would cover the workspaces-only root.
- note: plugins/sdlc-lite/scripts/steps.py:1086 the regex no longer matches a bare `ERR_MODULE_NOT_FOUND` line that has no `Cannot find module/package '<name>'` text. Node's ESM and CJS loaders print both, so this has no practical effect.

## T-0718: dispatch.py advance reverifies at the failing verifier level (2026-10-22)

- note: plugins/sdlc-lite/scripts/dispatch.py:2179 a newest verifier result whose verdict is `inherited red` (not `fail`) falls back to the ticket default level; no criterion covers that case.

## T-0725: lanes.py open takes the merge lock before committing to integration (2026-10-22)

- decide: Deadlock trace, no self-wait: the setup of `fanout.py prep` and `run` is the only in-repo `open_lane` call that passes `into=` (fanout.py:1268). It passes `root=` explicitly, so `explicit_root` is true and `rtop == top`, which takes no lock (lanes.py:1555, the `if rtop != top` guard). It also runs before any MergeLock is taken. `land`, `settle`, `cover`, `roll` and `queue` never call `open_lane` or `lanes.py open`. Only prep's printed `tree:` line and the user run `lanes.py open`. `solo_run.py:585` opens without `--into`, so also no lock. `fanout.py selftest` exits 0 (`fanout selftest: PASS`), covering the cases that call `lanes.py open` around land.
- decide: Lock ordering: `lanes.lock` is released (end of its `with` at lanes.py:1513 to 1529) before `merge.lock` is waited on, so open never holds `lanes.lock` while blocked behind a land. Land's close paths take `lanes.lock` but only after the merge lock is released, so there is no inversion.
- decide: Stale lock: flock is released by the kernel on process death. I held `merge.lock` in a child, wrote a `.holder` file naming its pid, SIGKILLed it, and `fanout.MergeLock` acquired in 0.00 s. fanout.py:6132 also has a selftest for a stale holder.
- decide: lanes.py:62-64 (module docstring): the added line runs past the surrounding wrap width, and the sentence is split mid-clause. Cosmetic only.
- decide: `integration_lock` waits without a timeout or a message, so an open behind a hung land blocks silently. This matches how land and queue treat the lock and the ticket asks for waiting, so no change is needed unless a progress line is wanted.

## T-0722: fanout.py land reads merge_gate from the integration tree (2026-10-22)

- note: plugins/sdlc-lite/scripts/fanout.py:1753 Security angle asked by the conductor: the lane being merged cannot set its own gate class. gate_class runs inside merge_gate_close under the merge lock, after the tracked-dirty refusal (fanout.py:1745-1749) and before `git merge` (its docstring: "Called before the merge, so HEAD is the pre-merge commit"), so it reads the integration tree's pre-merge `.sdlc/config`; the preflight light_refusal (fanout.py:2487-2488) likewise runs before any merge.
- note: plugins/sdlc-lite/scripts/fanout.py:1076 A lane that edits `.sdlc/config` brings a path outside the ticket root, so it lands under the full --gate unless light_scope already covers `.sdlc/config`. Once landed, a weakened `merge_gate`/`light_scope` does lower the class for later lands on that integration branch (that is the ticket's intent). Main stays protected by cover running the full --gate set at the integration tip and settle --require-covered refusing a fast-forward without a green ledger entry for that tip (fanout.py docstring, settle and cover sections); that holds only when settle is run with --require-covered.
- decide: plugins/sdlc-lite/scripts/fanout.py:1745 The dirty check uses `--untracked-files=no`, so an untracked `.sdlc/config` placed in the integration worktree (not committed) would be read by config_root/gate_class. Only fanout writes that worktree, so the risk is low; a repo that wants it closed could require the config file to be tracked at integration HEAD.
- note: plugins/sdlc-lite/scripts/fanout.py:2487 As the Outcome says, an integration branch with no worktree still reads main's config (config_root falls back to root when `where is None`).

## T-0721: fanout.py land closes a second lane ticket whose commits an earlier land merged (2026-10-22)

- decide: plugins/sdlc-lite/scripts/fanout.py:2551: decide: a solo L1 or full-lane ticket that committed nothing itself, sharing a lane with a landed sibling, now closes `commits carried by merge <sha>` with no verifier check (land cannot tell its commits from the sibling's). Same trust as a normal L1 or full land, but an empty sibling is closed on the sibling's work. Consider a follow-up ticket if that is not wanted (e.g. require the ticket's folder or commits to appear in the carried merge).
- decide: plugins/sdlc-lite/scripts/fanout.py:2551: note: `roll_ticket` keeps the same `no changes` short-circuit (builder's Open item, out of scope).

## T-0719: dispatch.py record --no-result closes a stalled solo as failed (2026-10-22)

- note: plugins/sdlc-lite/scripts/dispatch.py:2113 (conductor check): if a solo already wrote its report, `--no-result` does not discard it. The live probe gave rc=0, `solo report: <path>` / `solo recorded; live marker cleared`, and left the report content unchanged (`## Report\nreal\n`). The existing report wins.
- decide: plugins/sdlc-lite/scripts/dispatch.py:972 (conductor check): the closed solo attempt does not show `failed` in `dispatch.py status`. `status` lists only `*.attempt.json` files, and a solo dispatch has none (T-0350). So the live probe printed `no attempts in <dir>` before and after, on both the base and built trees. The solo's runs.jsonl row also still reads `exit_code: 0` and `cost_usd: null` after the `--no-result` close. The only record of "failed" is exit 1 plus the stdout and stderr text. The ticket's criteria do not require a durable failed state, so this is a follow-up, not a fail.

## T-0723: land drops a lane's stale open folder of a ticket closed on integration (2026-10-22)

- decide: plugins/sdlc-lite/scripts/fanout.py:1652 decide: data-loss probe. `drop_stale_open` removes an open folder whenever a closed folder with the same number sits in the index, whatever the open copy holds. In a scratch repo an open `0002-t2` with an extra file and different handoff text was dropped (`D .sdlc/0002-t2/extra.md`, `D .sdlc/0002-t2/handoff.md`). Edits to an open folder do not normally reach this path. A real merge of main's rename into a lane that edited the open handoff keeps the edits in `.0009-t/handoff.md` (checked in a scratch repo), and a rename with too little similarity stops at a modify/delete conflict before the drop. A deliberate re-add that differs from the closed copy is dropped. The content stays in the merge's second parent.
- decide: plugins/sdlc-lite/scripts/fanout.py:1652 decide: the drop is reported only in `merge_gate_close` (land). The other callers (fanout.py:3087 settle, :3314 sync, lanes.py:1116 lanes forward) pass no `dropped` list, so the drop is silent there, although the handoff Outcome says every caller gets it.
- decide: plugins/sdlc-lite/scripts/fanout.py:1660 fix-now: the glob `{trel}/*/handoff.md` matches across slashes and the code keys on `parent.name` only. A nested folder breaks it in two probes. A closed `.sdlc/archive/.0004-y` makes an unrelated top-level open `.sdlc/0004-z` get dropped (`dropped ['.sdlc/0002-t2', '.sdlc/0004-z']`). A nested open `.sdlc/archive/0003-x` beside a closed `.sdlc/.0003-c` makes `git rm -r .sdlc/0003-x` fail with `pathspec ... did not match` and raise Refuse. Ticket folders are direct children of the ticket dir, so this needs a nested NNNN-named folder, which is unlikely. Restricting to `{trel}/*/handoff.md` with a depth check, or comparing `parent.parent`, would close it.
- decide: The same-work-root requirement holds. `drop_stale_open` only looks under `tickets.ticket_dir(root)`, so in the probe a closed `docs/work/.0005-w` did not drop an open `.sdlc/0005-q`, and `docs/work/0005-w` was not touched.

## T-0737: A carried close needs a commit that names the ticket (2026-10-22)

- note: plugins/sdlc-lite/scripts/lanes.py:1246: `lanes.py ready` commits `{tid}: {title}`, so a normal lane commit satisfies the new subject check. A hand-made lane commit whose subject omits the id will now land as `no changes` and stay open, even when the merge carried it.

## T-0738: Stale open folder drop refuses when the open copy holds edits (2026-10-22)

- note: plugins/sdlc-lite/scripts/fanout.py:1825 the outcome string changed from `merge conflict` to `merge conflict: <detail>`. I found no reader that matches the old exact string: `git grep` over plugins/ and scripts/ found only substring checks (fanout.py selftest `'merge conflict' in ...`), `== 'merged'` tests (fanout.py:2095, 2741, 2767, 3436; report.py:1211; land_lanes fanout.py:2695/2708), the traces `_outcome_signal` (RED_RE `^red: ...`, DIRTY, WIP_CELL prefixes; hygiene.py:166) and prose. Other merge_generated callers (fanout.py:3150 settle, :3377 sync, lanes.py:1116 forward) already treat any non-None tuple as a conflict and abort, and none calls drop_stale_open directly, so its new tuple return type has no other caller.
- note: plugins/sdlc-lite/scripts/fanout.py:1683 a normal close (front matter rewrite plus an appended `## Outcome`, then the rename) is not flagged: case 23 (T-0723) runs a real land and close and still drops the copy. A probe over this repo's own history found 297 versions of open handoffs from first-parent main. For 287 of them, the body is a prefix of the closed body.
- decide: plugins/sdlc-lite/scripts/fanout.py:1683 the other 10 versions belong to 5 tickets (T-0641, T-0642, T-0676, T-0707, T-0716). Their handoff body was changed inside the lane, for example a replan in T-0716. A stale copy of such a ticket re-added from main would now refuse even though the closed copy supersedes it. This is what the Goal says, because the text differs. Comparing with the open folder's state at the merge base, which the Intent also allows, would avoid that refusal. The refusal is safe because the merge aborts and nothing is lost.

## T-0739: A stale open copy that matches a committed version is dropped (2026-10-22)

- note: plugins/sdlc-lite/scripts/fanout.py:1682 replay of the T-0738 finding. In a throwaway worktree at 6f4c760d (2990 commits), I staged each open handoff version from first-parent HEAD beside its closed folder and called the built `open_adds`. There are now 303 versions. The T-0738 body-prefix rule still refuses 10 of them, the same 5 tickets (T-0641, T-0642, T-0676, T-0707, T-0716, two versions each). With the history check, all 10 are dropped (`adds=[]`). This replay partly confirms itself, because those versions come from HEAD's history, but it shows that path-limited `git log` does not prune them.
- note: plugins/sdlc-lite/scripts/fanout.py:1683 the cost is bounded. Each stale open folder gets one `git log --raw` over the two folder pathspecs, not one per file per commit. Each flagged file gets one `rev-parse`. On this repo each `open_adds` call took about 0.10s.
- decide: plugins/sdlc-lite/scripts/fanout.py:1683 the log uses default history simplification (no `--full-history`). Suppose a merge is TREESAME to one parent for these paths. Then a version that only the other parent's commits held is pruned and would still refuse. That is the safe direction (the merge aborts and nothing is lost), and no observed version in this repo was affected.

## T-0744: dispatch.py advance and record accept the solo dispatch file prep writes (2026-10-22)

- decide: plugins/sdlc-lite/scripts/dispatch.py:2215 for an L2 or L3 prep solo, advance_solo prepares the ticket verifier against `handoff`, which `solo_record` sets to the main checkout's handoff (fanout.py:2180), not the sub-agent worktree; observed in the e2e run (verifier prompt `Handoff:` names the main-checkout path). The builder's Outcome already flags it as open; a new ticket.

## T-0741: fanout.py prep names every ticket it leaves out (2026-10-22)

- note: plugins/sdlc-lite/scripts/fanout.py:2359 Conductor question answered: the base version does print `prep: load 1000.0 over 3: opening 1 of 2 lanes` as the second stdout line in the issue's 2-lane scenario (observed run); the issue simply did not quote it, and it never named T-0002.
- note: plugins/sdlc-lite/scripts/fanout.py:2362 `load_cap` is the only place prep removes a lane after preflight (`git grep "ctx\['lanes'\] ="` has one hit). Preflight (fanout.py:840-870) refuses with exit 2 for done/dropped status, unknown ids, duplicates, and `--max-lanes` overflow; claimed tickets and `depends:` are not filtered; planned-scope overlap refuses via `refuse_overlap`. A budget hold prints `blocked: budget gate` under the ticket's own line. No other silent drop path found.
- decide: plugins/sdlc-lite/scripts/fanout.py:2295 the new `not planned: T-0002 (load cap ...)` line shares the words `not planned` with the existing `overlap (planned scope): not planned, checked at merge time: T-0001`, which means "no planned scope" rather than "no lane"; a reader scanning for dropped tickets may confuse the two.
- note: the selftest reproduces with 3 lanes rather than the issue's 2; the same mechanism, and the 2-lane shape was checked by hand above.

## T-0740: Solo lanes in host worktrees commit and report where land reads (2026-10-22)

- decide: plugins/sdlc-lite/scripts/fanout.py:2654: land's host-lane commit uses wip_commit (`git add -A` excluding only logs, locks and .running) inside lane_wt, the worktree where the host branch is checked out, gated on kind solo and branch `worktree-T-NNNN-solo` or `worktree-agent-*`. It cannot touch another tree. It does stage any untracked, non-ignored junk in that lane (`.claude/settings.local.json` is ignored in this repo's .gitignore, but not necessarily in a consumer repo). This is the same behavior as the existing wip commits at fanout.py:1507 and :1979. decide: whether a consumer repo needs an exclude.
- decide: plugins/sdlc-lite/scripts/dispatch.py:2108: host_report_copy cannot pick another ticket's report. The fallback searches the same relative path, which names the ticket id (`<id>-solo.md`). It returns None when more than one worktree holds a copy.
- decide: plugins/sdlc-lite/scripts/fanout.py:2272: merge overlap with T-0744 is real. T-0744 (already on main, 1566168e) added `artifacts_dir` through a helper at fanout.py:~2177. `git merge-tree main 59014ab9` reports `CONFLICT (content)` in fanout.py. dispatch.py auto-merges. The merge must keep one `artifacts_dir` entry in the solo dispatch file, not two.

## T-0742: The light gate set runs with dependencies installed (2026-10-22)

- decide: plugins/sdlc-lite/scripts/fanout.py:1210-1216 An install folded into a combined full gate (`--gate 'npm ci && npm test'`) is neither split nor run twice (light_installs returns [] for it, as the conductor asked), but the light set then still runs without node_modules and fails rc=127. deps_note (fanout.py:1204-1205) gives no warning either, because a gate does install. Probed with light_installs/deps_note on a package.json repo: `['npm ci && npm test'] + light ['npm run typecheck']` gives [] and no note.
- note: plugins/sdlc-lite/scripts/fanout.py:1884 A non-Node repo is untouched: the prepend runs only when the integration tree has package.json and no node_modules, and deps_note returns '' with no package.json at the start commit (probe on a plain repo: no note for any gate mix). An existing node_modules in a reused integration tree skips the install.
- note: plugins/sdlc-lite/scripts/fanout.py:1188 INSTALL_ONLY accepts flags only (`npm ci --prefer-offline`, `pnpm install`, bare `yarn`), so `npm install foo` is not treated as an install-only gate.

## T-0746: dispatch.py prune lists only agents that still exist (2026-10-22)

- decide: plugins/sdlc-lite/scripts/dispatch.py:1641 the comment "A queued solo is a background agent that has finished" and the note text "finished background agent" overclaim: a solo spawned as a named in-process teammate (as this repo's conductor does) is still live when queued by `--add`, and TaskStop succeeds on it. The line does not tell the conductor to skip TaskStop (it keeps `TaskStop task_id=` and only says a 'No task found' failure is safe to ignore, then `--done`), so behavior stays correct; consider wording such as "if it was a background agent, a 'No task found' failure ... is safe to ignore".

## T-0745: prepare prints no warning for the normal lane-start base of a ticket verifier (2026-10-22)

- note: I did not run a live `prepare` against a real `.claude/worktrees/<id>-solo` tree: the verifier hook refuses the worktree setup needed and a host record would write into the shared lanes root. The selftest uses the real `lanes.host_record` writer and the real `prepare` entry point in a temporary repo, and the negative control proves it bites.

## T-0748: A re-verify after a lane merges main keeps the ticket's build base (2026-10-22)

- decide: plugins/sdlc-lite/scripts/dispatch.py:3251: the changed T-0376 case is a correct new expectation, not a weakened one. It still asserts the builder gets the lane HEAD and now asserts the verifier gets the fork point (`dver['base_sha'] == fork`). The code change is gated on `role == 'verifier'`, so a builder prepare is unchanged. With the fix reverted this case fails.
- decide: plugins/sdlc-lite/scripts/dispatch.py:3396 and :3404: the two changed T-0745 cases are correct. They now expect `floor3` (the merge point), and `floor3 != start3` is asserted, so lane3 did merge main and the cases cannot pass vacuously. They still assert `'nothing recorded' not in err`, so a recorded start stays quiet. Both fail with the fix reverted.
- decide: T-0717: no named-`base:` case was touched, and all of them are green in the full selftest.

## T-0747: advance prepares a prep solo's verifier on the lane worktree (2026-10-22)

- note: plugins/sdlc-lite/scripts/dispatch.py:2307 the verifier brief's handoff is now the lane copy, whose records dir lacks the prep dispatch json, so base resolution prints `nothing recorded for this step: Base sha is the lane start ...` on stderr. The picked base is still the prep HEAD in both probes, so this is a misleading message, not a wrong base.

## T-0749: One owner-tree rule and helper for sdlc records (2026-10-24)

- decide: plugins/sdlc-lite/scripts/wtroot.py:_lane_rec: decide: the host-record root ignores `lanes_root:`, but `lanes.config` (lanes.py:373) honours it and `dispatch.lane_record_base` finds host records through `lanes.discover`, so it follows `lanes_root:`. With `lanes_root:` set the helper finds no host lane and falls back to primary. This is latent until T-0750 routes dispatch through the helper. Recommend fixing it as the first change in T-0750, together with collapsing the `lane_record_base` lookup, rather than reopening T-0749; there is no regression today because no caller uses the helper.
- decide: plugins/sdlc-lite/scripts/wtroot.py:309 and the config row of the table: note: the #58 note says `wtroot._config_root` reads the current tree. It reads `worktree_root:` from the main checkout (`main_top`) in a non-bare repo and has nothing to do with `merge_gate`, so the clause is inaccurate; it is harmless prose, but T-0751 should reword it.
- decide: API coverage for T-0750 to T-0752: the kinds those tickets name (records, base-sha, end-sha; config, lane-close; branch, worktree) all exist in `OWNERS`. The helper returns only a tree, so callers still join `order.records_dir` or `.sdlc/config` themselves; that is enough for the three tickets as written.
- decide: No `is_lane` or integration-tree-exists signal is exposed apart from `owner_trees`; T-0751 will need `owner_trees(...)['integration']` where `config_root` takes `integ_exists`, which is available.

## T-0752: lanes.py and steps.py read and write records through the owner-tree helper (2026-10-24)

- decide: Conductor check (existing selftests unchanged): the 257cf42c..28278a1d diff holds no hunk in the lanes.py selftest. The steps.py selftest diff is one added block and removes nothing. No existing assertion was edited.
- decide: Conductor check (plain solo flow): in a throwaway repo I ran the new `lanes.py open smoke --kind solo --ticket T-0001`. It recorded `branch:` and `worktree:` in main and committed `T-0001: record lane T-0001-smoke`. `close --discard` of the locked lane was refused (`locked: me T-0001`) identically by the base 257cf42c script and the built one. After `git worktree unlock`, `close` removed the tree and cleared both lines in main (`closed T-0001-smoke (ancestor)`), the same effect the T-0713 selftest cases pin. I did not run `finish` live; the lanes selftest `finish` cases pass unchanged.
- decide: plugins/sdlc-lite/scripts/lanes.py:1431: a host lane under a custom `lanes_root:` still resolves to primary until T-0750, as the Outcome states; not a defect for this ticket.

## T-0735: Audit for run.sh-era assumptions in prepare-launched roles (2026-10-24)

- decide: plugins/sdlc-lite/scripts/dispatch.py:1374: the SDLC_BASE_SHA fix is an instruction, not a mechanism. Observed: with the variable unset, `test -z "$(git diff --name-only "$SDLC_BASE_SHA" -- plugins 2>/dev/null)"` exits 0 (vacuous pass) while the bare `git diff` exits 128 `bad revision ''`. A role that ignores the line still passes such a criterion vacuously.
- decide: a `steps.py lint` rule could flag a criterion span that names `$SDLC_BASE_SHA` without a `${SDLC_BASE_SHA:?}` guard or an `export SDLC_BASE_SHA=` in the span, which would make the planner write the guard instead of relying on the brief; steps.py:6084 already has a lint case for this variable (that it is not flagged as a pinned sha), so the hook point exists. Not filed by the builder.
- note: criterion #2 (c), the block-role-rm.sh case, was verified by diff reading plus the shared base run, not an isolated red run.

## T-0751: fanout.py reads config and records through the owner-tree helper (2026-10-24)

- decide: plugins/sdlc-lite/scripts/wtroot.py:308-309: the OWNERS `config` row still names `config_root` and `fanout.py run light_refusal`, now stale. The Outcome flags it and T-0750 owns the file, so this is not a fail.
- decide: plugins/sdlc-lite/scripts/fanout.py:1060-1076: `owner_dirs` lets a lane record's tree win over a `lane=` argument, and `lane.dir`/`ctx['lane_wt']` only fills a None slot. If two worktrees list one ticket in their lane records, the record's tree is picked. Not reachable in the selftests; note: low risk.

## T-0750: dispatch.py reads and writes records through the owner-tree helper (2026-10-24)

- decide: dispatch.py:1033 and :1616: probe in a scratch repo (a lane record listing T-0900, `prepare builder L1` then `record` then `prepare verifier L1`, all from the main checkout, no --tree): Artifacts dir, Report file, dispatch file, base-sha, end-sha and runs.jsonl all land in the lane twin and agree, and the verifier's Diff range reads the builder's end-sha, so no role is misrouted; the brief's Tree line still names main, which only affects where the role works. But `dispatch.py status .sdlc/w` from main then prints `no attempts` while the lane twin shows the running verifier, so status and recover (and steps.py next / plan_done until T-0752) cannot see these attempts from the handoff dir the conductor passed. decide: route status and recover through owned_records, or tell the conductor to pass the lane twin, in T-0752 or a follow-up.
- decide: plugins/sdlc-lite/scripts/wtroot.py:386: owner_trees now takes the current linked tree as the lane for a ticket no lane record lists. Probe: with cwd an integration worktree or a role's throwaway worktree and an unlisted ticket, owner_tree('records') returns that worktree (with a live lane it returns the lane). In dispatch the tree argument is run_tree or the handoff's own checkout, never the bare cwd, so a prepare there already recorded in that tree before this change; only a main-checkout handoff with --tree <integration or throwaway> moves from primary to that tree, which is the table's intent. note: no misfire found in the build; the helper alone would misfire for a caller passing a bare cwd.
- decide: plugins/sdlc-lite/scripts/dispatch.py:3285-3290, 3457: the moved T-0381 and T-0748 fixtures keep their assertions and only move the recorded base-sha to the lane twin (lbase, l4base); the bypass control fails four of them, so they still bite the read side.
- note: runs recorded in primary before this change are not read for base-sha or end-sha when a lane lists the ticket (only ticket_minutes unions them), so an in-flight verifier right after upgrade falls back to the lane start.

## T-0753: Solo briefs give no exported SDLC_BASE_SHA for criteria that name it (2026-10-24)

- note: plugins/sdlc-lite/scripts/dispatch.py:1381 the prepare brief now composes its sentence through `base_export()`; the dispatch.py selftest literal at dispatch.py:3132 still asserts the T-0735 text (`ok: T-0735 the brief has the builder export SDLC_BASE_SHA ...`), and `python3 plugins/sdlc-lite/scripts/dispatch.py selftest` printed `dispatch selftest: PASS`, rc=0.

## T-0754: steps.py lint flags a criterion that names SDLC_BASE_SHA without a guard (2026-10-24)

- note: plugins/sdlc-lite/scripts/steps.py:1517 the guard accepts `export SDLC_BASE_SHA=$OTHER &&` (any other variable), which is empty when `$OTHER` is unset; only a self-read value is refused.
- note: plugins/sdlc-lite/scripts/steps.py:544 with `:` in BUILTINS, prose spans that open with `: ` now count as command spans (e.g. `: <why>` in plugins/sdlc-lite/skills/handoff-format/references/step-handoff-rules.md:7, `: fail. Evidence:` in docs/work/NOTES.md:191); a criterion line holding such a prose span would now be linted with `bash -n` (`: <why>` does not parse). No open plan or handoff criterion holds one today.

## T-0755: steps.py next and plan_done read step records from the tree that owns them (2026-10-24)

- decide: plugins/sdlc-lite/scripts/steps.py:581: note: `records_of` is lane-wins-whole, so a task-level call (lane holds step-1 only) and a step-level call for a step recorded only in primary can see different trees; amend/widen write `step_handoff(d)`, which may resolve to the primary handoff through `tree_twins` when the lane twin has none. Both need records split across trees, which T-0750 no longer produces; no criterion covers it.

## T-0762: settle does not count a removed host lane as open (2026-10-24)

- decide: plugins/sdlc-lite/scripts/lanes.py:3378: note: the committed `host removed` case has no companion for a removed host tree whose branch is NOT an ancestor of the integration branch; I probed it by hand and it holds the tree open (correct), but a future edit dropping the ancestor test would pass the selftest. Consider adding that control.

## T-0756: A host-worktree solo brief asks for no git sync (2026-10-24)

- decide: plugins/sdlc-lite/scripts/fanout.py:2211: decide: the refusal message names only the push; a stale `origin/*` ref (remote ahead of the tracking ref) makes it fire when HEAD is already on the real remote, and the suggested push is rejected non-fast-forward when the remote is ahead. Adding "or `git fetch` if the remote already has it" would help.
- decide: plugins/sdlc-lite/scripts/fanout.py:2211: note: for a base on a non-main branch the message suggests `git push origin HEAD:main`, which pushes that branch to main; correct for what the host cuts from, but worth a human read before running.

## T-0760: dispatch.py advance does not route a blocked solo as done (2026-10-24)

- note: plugins/sdlc-lite/scripts/dispatch.py:2304 the match is case-insensitive and needs no colon, so a first line such as `Blocked on nothing; unblocked` also reads as blocked (probe returned that line); the contract shape is `blocked: <question>`, so anchoring on `blocked:` or the `solo blocked` pointer would be tighter.
- note: redck.py deviations printed no process deviation lines for this artifacts dir.

## T-0764: prep and record print no sweep lines for other repos (2026-10-24)

- decide: plugins/sdlc-lite/scripts/dispatch.py:1475 `record` still prints one `unmarked:` line per own-repo folder, with no summary line (observed: two lines for u-a and u-b). The Goal says "at most one summary line for this repo", and only `lanes.sweep` (the prep path) collapses them.
- decide: plugins/sdlc-lite/scripts/wtroot.py:250 (`sweep`, unchanged) removes a dead-owner folder past the limit in another repo's scratch dir, and both record and lanes sweep print `removed <other repo path>`. This happens at base too and is the documented design ("every repo's scratch dir"), so "never delete another repo's folder" holds only for unmarked folders.
- fix-now: docs/references/sdlc-internals.md:169 still says the sweep lists an unmarked folder, without saying that only this repo's own folders are named now (T-0764).

## T-0757: The verifier of a host lane diffs against the commit the host cut the worktree from (2026-10-24)

- note: Conductor probes run against a scratch repo with an origin bare remote and a host worktree under `.claude/worktrees/w1`, calling `dispatch.build_base(role='verifier')`. (a) origin moved ahead and was fetched, lane unmerged: base stays the cut point (6cf45a0c60ad), not origin's new head. (b) lane merged origin/main after the cut: base becomes the merge point (d6c1151f10e9 = origin/main), so the two rules agree and the diff holds only the lane's own commits. A handoff `base: <sha>` line still wins (returned the named sha, named flag True). `host_fork` returns '' for the non-host worktree, so a lanes.py lane under `../<repo>.worktrees` is unaffected; the existing lane cases (T-0546, T-0748) stay green in the full selftest.
- note: plugins/sdlc-lite/scripts/dispatch.py host_fork is placed before the recorded-base branch, so in a host worktree it also overrides a recorded `base-sha` for a verifier. This is the intended T-0757 behavior (the solo brief's Base sha line still names prep's base, the Open item in the handoff).

## T-0759: A host-lane solo brief names one report path (2026-10-24)

- note: conductor question 1 (can the solo Write a relative path): the Report file line says "write your report to exactly this path with the Write tool" with a relative path, but the same brief's write instruction (fanout.py:574-575, SOLO_SUBAGENT_PROMPT) says `write the report to <rel> under your worktree root (the directory you start in)`, so the brief does tell the solo what to resolve it against; the absolute path is still left for the solo to compose.
- note: conductor question 2 (solo-report check with a relative path): observed in a scratch tree mimicking the worktree layout, `results.py solo-report .sdlc/runtime/tasks/t1/T-0001-solo.md --handoff .sdlc/t1/handoff.md` run from that root gives rc=1 on a report missing the span's exit line and rc=0 on a full one; the brief's `--handoff` is also worktree-relative (fanout.py:2220), so both paths resolve from the solo's starting directory.
- note: conductor question 3 (block-role-write hook): plugins/sdlc-lite/hooks/block-role-write.sh exits 0 for any role not in SDLC_READONLY_ROLES (plugins/sdlc-lite/hooks/_role.sh:34 lists scout researcher architect archaeologist planner plan-reviewer verifier filer), so a solo's Write passes untouched.
- note: docs/work/0759-solo-report-path-one/handoff.md Outcome says case 30c was "the only miss" in its negative control; reverting only the fix line also fails case 22, so that control must have reverted case 22's update too. The criterion holds either way.

## T-0761: settle without --forward leaves main where it is (2026-10-24)

- note: plugins/sdlc-lite/scripts/fanout.py:125 says "--forward only adds the diverged case (merge main in, run the gates)", but with --forward a fast-forward branch is gated too (T-0701, settle_forward at fanout.py:3197-3221); skills/fanout/SKILL.md:31 likewise ties "gate it" to the diverged case only. The cmd_settle docstring and sdlc-internals.md:206 state the T-0701 case correctly.
- note: the new T-0761 case overlaps case 28's `fanout/ff` assertion (both fail under the same mutation); it adds only the `settled: ... is in main` output check.

## T-0763: dispatch status and steps next from main see a host lane's records (2026-10-24)

- note: the case 30b selftest assertion was not seen red with the guard removed through the full fanout selftest (about 9 minutes per run); the guard-removed behavior was observed directly with the probe above (base moves, false line prints), which is the same condition the assertion checks.

## T-0758: The land command prep prints names the branch the host actually made (2026-10-24)

- note: plugins/sdlc-lite/scripts/fanout.py:2615 prints `landing the host branch <b>` for `roll` too (observed in the R2 roll probe), where the action is a roll onto main, not a land.
- note: the probe's fanout/h holds two `T-0001: Ticket t1` commits. One is the host branch's own commit. The other is land committing the report the probe left uncommitted in the host tree (T-0740 behavior), so it is expected and not a T-0758 defect.

## T-0771: board.py renders a done ticket as closed and lets a later verifier pass win (2026-10-24)

- note: `steps.py next` keeps the inherited-red-before-verifier ordering (builder reports it as a deliberate follow-up, T-0766 editing that route); the board and `steps.py next` can now disagree for that case until the follow-up lands.
- note: no selftest case pins a done ticket with a `step-*/*.running` marker in board.py itself; the guard is covered only by the fleet_status selftest.

## T-0766: An inherited red from an earlier step of the same lane routes back into the task (2026-10-24)

- decide: plugins/sdlc-lite/scripts/steps.py:3342: note: the safety claim holds. Every new return None path (merge with a parent on `into`, no lane record, no base-sha, git error, base an ancestor of `into`) falls back to the pre-ticket `inherited`. A wrong `lane red` needs a base off `into` with no merge-from-`into` between the fork point and the base yet a main-born red; `lanes.py` and `fanout.py` contain no rebase, so lane trees take `into` only by merge, and the one residual (a lane commit made after a resync still reads `inherited`) errs the conservative way.
- decide: plugins/sdlc-lite/scripts/board.py:149: note: carried from verifier-L2.md, still true: the board renders a builder Status `inherited red` with the ask-the-user wording whatever `steps.py next` prints, so a `lane red` step shows the old wording.

## T-0769: land reads the ticket status where it closed it (2026-10-24)

- note: plugins/sdlc-lite/scripts/lanes.py:944 Conductor check, this repo's solo-into-main flow: for a lane with `into` main, `wtroot.owner_trees` finds no integration tree (it excludes primary), so `closer` is the main checkout and status is read there as before; the existing `claim still open` selftest case (lanes.py:2924-2942, solo lane into main) still passes with exact output `closed <leaf> (ancestor)` then `ticket still open: T-2`.
- note: plugins/sdlc-lite/scripts/lanes.py:996-1003 Fallback order is the owner tree resolved before the lane tree is removed, else the worktree whose branch is `into`, else main, and a ticket id absent from that tree is read in main. The lane tree itself (which keeps the open copy, #59) is never the read tree: it is removed before the read and owner_trees names it only as `lane`. A tree reads `done` only when a close commit or edit happened there, so a stale tree cannot read a really open ticket as done.
- decide: plugins/sdlc-lite/scripts/lanes.py:988 The reverse edge: a ticket closed by hand in main while the integration tree still reads it claimed now prints `ticket still open` (main is consulted only for ids the integration tree lacks). Before the change main's `done` won. No criterion covers it; an unlikely order, since land closes on the integration branch first.

## T-0774: dispatch.py record tries the transcript before stdin and never blocks (2026-10-24)

- decide: plugins/sdlc-lite/scripts/dispatch.py:2397 After the first bytes, each later chunk waits only `wait/5` (0.2s), so a producer that stalls more than 0.2s mid-stream gets cut off without any warning. Probe in scratch dir (`slow.py 0 0.3 | probe.py`) on a 324016-byte message: read_stdin returned 162008 bytes and the writer got BrokenPipe. If the cut lands inside a result's last section, that part could pass validation as a complete result. A writer whose first byte comes after 1s reads as empty, which is loud: exit 2 with no result, or the transcript is used. The conductor's documented forms are unaffected. Each was read whole with matching sha256: `< file` (324016 bytes), `printf '%s\n' "$msg" |` (40/40 trials, and 20/20 under 40 busy loops on 20 cores), `cat file |` (10/10 under load). `</dev/null` and closed stdin read empty. No current doc or skill pipes a slow producer into record (git grep over plugins and docs).
- note: plugins/sdlc-lite/scripts/dispatch.py:4317 The new selftest cases are bounded by `pr.wait(timeout=20)` plus a kill, so they cannot hang the suite. On a heavily loaded host, a record that takes longer than 20s would turn into a FAIL, not a hang. The cases passed inside gate_lock --nice here.

## T-0781: steps.py next lets a later verifier verdict win over an inherited-red build (2026-10-24)

- note: plugins/sdlc-lite/scripts/steps.py:3396 the build_status -> build_status_or_none swap cannot hide a real blocked build: b's status is non-None at that line (the None case returns at steps.py:3373), and build_status (steps.py:3177) returns the same value for done/blocked and only raised for inherited, which is the path this ticket now lets through. Confirmed by a 75-sequence matrix comparing steps.next_action with board.step_row over builder {done, blocked, inherited} x verifier {pass, fail, inherited red, no verdict} in orders B, B>V, done>V>B, B>V>V: 0 category mismatches at a0c4f56b (the one textual diff is `stop` vs `stop · no verdict x2`, same route) versus 11 inherited-builder mismatches at the base sha.
- note: contract dependents of next_action run green: fanout.py selftest PASS, board.py selftest PASS, `python3 -m traces.selftest` exit 0 (from plugins/sdlc-lite/scripts); dispatch.py:2282 consumes only action names, and no new action name was added.

## T-0775: land merges a lane runs.jsonl into the primary one instead of overwriting it (2026-10-24)

- note: fanout.py:1708 `move_closed_records` copytree(old, new, dirs_exist_ok=True) still overwrites files at the new records dir, runs.jsonl included, if that dir already exists on a numbered-mode rename; not reachable in the observed flow, left alone by the builder, candidate follow-up only if it is ever seen.
- note: fanout.py:1968 `shutil.copytree(src, folder, dirs_exist_ok=True)` for a legacy (folder-borne) records ticket could overwrite folder/runs.jsonl; guarded by the folder being untracked in the integration tree.

## T-0773: Lane commits never add a node_modules symlink; open warns when lane_setup is unset (2026-10-24)

- note: plugins/sdlc-lite/scripts/lanes.py:1427 add_exclude is idempotent. Five calls with NODE_MODULES left exactly one `/node_modules` line in info/exclude (probe.py in the scratch dir).
- note: plugins/sdlc-lite/scripts/lanes.py:257 `/node_modules` is anchored at the top. A probe showed a top-level symlink hidden from status and `git add -A`, while a nested `pkg/node_modules` symlink was still listed and staged. Nested packages are neither affected nor protected.
- decide: plugins/sdlc-lite/scripts/lanes.py:1584 the line goes into the shared common-dir info/exclude, so it applies to the main checkout and every worktree. Edits to tracked files in a tracked top-level node_modules still show as `M`. A new untracked file inside that tracked directory is now hidden, which only matters for a repo that tracks node_modules without a `.gitignore` entry for it.
- note: plugins/sdlc-lite/scripts/fanout.py:2819 builds a full `lanes.Ctx` on each host-lane land just to read `.common`. The cost is small, but the selftest does not measure it.

## T-0767: tickets.py close keeps no absolute path outside the repo (2026-10-24)

- note: plugins/sdlc-lite/scripts/tickets.py:3357 `path_bases` now returns three values. I checked every caller with `git grep`: fanout.py:3475 passes the tuple through `bases=` (it now also gets the outside-path rewrite), tickets.py:3803 falls back to a 2-tuple `([], [])` that `*rest` accepts, and steps.py:895 calls `relative_paths(text, top)`. `fanout.py selftest` and `steps.py selftest` both PASS with rc=0 on the built tree.
- note: plugins/sdlc-lite/scripts/tickets.py:3390 I ran `relative_paths` probes on the built tree. These stay absolute: /tmp, /var/folders, /opt, /private/tmp, `https://github.com/Users/...`, `file:///Users/...`, `~/...` and `/Users/kimgranlund2/...`. A sibling path becomes `../../../Projects/other/x.py`, and a /Users plugin-cache path becomes `../../../.claude/...`.
- decide: plugins/sdlc-lite/scripts/tickets.py:3397 `_outside_paths` also rewrites home paths inside backtick spans and ``` fences in a verifier note (probe: `` `<home>/Projects/other/tick.py` `` became `` `../../../Projects/other/tick.py` ``). This matches how `_inside_paths` already treats in-repo paths and the repo's absolute-path standard, but a fenced example that is meant to show an absolute path changes meaning.
- note: plugins/sdlc-lite/scripts/tickets.py:3392 the docstring says the home directory itself is left alone. A bare `<home>` is left alone, but `<home>/` with a trailing slash becomes `../../../`.

## T-0772: Ticket and lane commands leave no tracked file dirty in the integration tree (2026-10-24)

- decide: plugins/sdlc-lite/scripts/fanout.py:1883-1896: decide: notes.md is in the auto-commit set because `generated_files` returns it alongside the roadmap and router files. The commit is not destructive (the content stays in git history, and the old behaviour was to refuse). The tree it applies to is `<lanes-dir>/integration`, a plugin-managed worktree that `tickets.py close` appends to, not the primary checkout, so a half-edited hand-written notes.md is unlikely there. Keeping notes.md in the set is acceptable; drop it from the set only if a person is expected to edit notes.md inside the integration worktree.
- decide: docs/work/0772-integration-bookkeeping-clean/handoff.md: the Goal is met for what the title and the land refusal name (no tracked file left dirty in the integration tree). The undone `skips.md` move only leaves an untracked file on main when `steps.py lane` runs in the primary checkout; no tracked file is left dirty, and the Outcome gives a sound reason (about ten writers and readers, so moving only `record_lane` would split the file). Note: the suggested follow-up ticket, one skips.md location helper for every writer and reader, is not yet filed.
- decide: plugins/sdlc-lite/scripts/fanout.py:1886-1889: note: the `tickets.Fail` fallback (`gen = {}`) makes an unreadable layout fall back to the old refusal, which is the safe direction.

## T-0776: steps.py next works on a solo ticket task folder (2026-10-24)

- note: plugins/sdlc-lite/scripts/steps.py:3283 and :3317 call `dispatch.solo_dispatch` (dispatch.py:2154) and `dispatch.solo_blocked` (dispatch.py:2335) directly and do not copy their logic. `bool(j.get('verifier'))` mirrors how `advance_solo` (dispatch.py:2346) reads a null verifier as an L1 solo.
- note: `import dispatch` is local to `solo_report`/`solo_ticket_action` and creates no import cycle. dispatch imports steps only inside functions, and none of its module-level imports import steps. Importing dispatch does not put `steps` in sys.modules, and the solo path does not load steps a second time (`-X importtime` shows dispatch once and no `steps`). A step-dir `next` (scratch step-1 with `level: L2`) prints `build L2` and never imports dispatch. On the solo path dispatch costs about 14 to 38 ms.
- note: plugins/sdlc-lite/scripts/tickets.py:2396 also has a `solo_report(d)`, which finds the report from a runs.jsonl `role: solo` row. The live036b shape has no such row, so the steps.py helper of the same name reads the dispatch record instead. The two names collide only by name.

## T-0782: block-disk-scan does not refuse a heredoc body (2026-10-24)

- fix-now: docs/references/claude-hooks.md:31 still says the hook "fails closed, scanning the raw text, on a heredoc"; it now cuts terminated heredoc bodies first, so the reference is stale (AGENTS.md: the affected reference is updated in the same change).
- note: plugins/sdlc-lite/hooks/block-disk-scan.sh:49-85 evasion probe (base 8b232fc8 vs build, SDLC_ROLE=solo). Still blocked at build: `bash -s <<'EOF'` with the search in the body, `sh <<EOF`, `cat <<A <<B` (two heredocs on one line), a here-string `python3 - <<< "...find /..."`, and a search on the command line after the heredoc.
- decide: plugins/sdlc-lite/hooks/block-disk-scan.sh:53 now allows these shapes that base refused: an interpreter running its heredoc body (`python3 - <<'EOF'` with `os.system('find / -name x')` or `subprocess.run('find / ...', shell=True)`, `perl <<'EOF'` with `system(...)`, `node <<'EOF'` with `execSync(...)`, `cat <<EOF | python3`), `xargs find <<EOF` with `/` in the body, `$(cat <<EOF\nfind / -name x\nEOF\n)` and `echo $(cat <<EOF ...)` command substitution, and `source /dev/stdin <<EOF` or `. /dev/stdin <<EOF`. The interpreter cases follow from the ticket Goal, because python3 code and python3 data look the same to the hook. Base never covered a list-argument `subprocess.run(['find', '/', ...])` either, so scans run from inside an interpreter were already a gap. For a guard against accidental slow scans that is acceptable. The two shapes that run the body as shell with no shell word, `$(cat <<EOF ...)` and `source` or `.` of /dev/stdin, could be closed by treating `$(`, a backtick, `source` and `.` as evaluator words in the stripper's SHELL_WORD. Nobody writes those by accident, so this is low priority.

## T-0765: steps.py amend and swap can retag a red-at-base criterion to guard (2026-10-24)

- decide: plugins/sdlc-lite/scripts/steps.py:1106 (base_sha) with :4512 (red_green_at_base): decide: the base the proof runs at is still builder-writable. Observed: a step handoff `base:` line naming an older ancestor (or a rewritten `base-sha` file) is accepted by base_sha when it is an ancestor of HEAD, and no hook protects either file (warn-handoff-edit.sh only warns; block-role-write.sh exempts the builder). In a scratch repo where `flag.txt` exists at ancestor A, is deleted at the real base B and restored by the build, `test -f flag.txt` is red at B (an honest run refuses: "not green at base ... (exit 1)"), but with `base: A` added to the step handoff `steps.py amend` retagged it to `(guard)` and exited 0. What stops it: only that the retagged span must also be green now (a forged base with a span red now is refused as "(guard) red now"), so the forgery needs a span that is red at the real base, green at an older commit and green after the build, and the `base:` line already governs every span's SDLC_BASE_SHA at the same trust level. A cheap hardening, if wanted: take the retag base only from the dispatch-recorded base-sha, or require the named base to equal it.
- decide: plugins/sdlc-lite/scripts/steps.py:3517 and :4708 (amend_retag): note: `next` offers `amend` for a retag pair without running the proof (forged green line only: `next` prints `amend L2`, then `amend` refuses with a plan defect). With the replan spent the refusal goes to the user, which matches the docs route; the proof stays in `amend` alone by design.

## T-0770: settle --forward exits 0 after advancing main with lanes still open (2026-10-24)

- fix-now: plugins/sdlc-lite/skills/fanout/SKILL.md:75 still says settle prints `lane still open` with exit 1 when it cannot close, with no mention of the new exit-0 `settled: main advanced; integration kept (lanes open: ...)` line; references/main.md was updated but the skill body the conductor reads first was not.
- note: plugins/sdlc-lite/agents/conductor.md:57 and plugins/sdlc-lite/skills/run-plan/references/run-rules.md:37 describe settle as always removing the integration tree; with lanes open it now exits 0 and keeps the tree, so a later settle or sweep is needed to retire it (the old exit 1 also kept it, so no caller reads it wrong).
- note: plugins/sdlc-lite/scripts/lanes.py:1374-1379 `finish` now continues to its close step instead of stopping at `settle` when other lanes are open into the integration branch; the integration tree stays, so the `ldir` rmtree guard skips it, and lanes.py selftest stays green.

## T-0780: Give the fanout skill room under its size limit (2026-10-24)

- note: plugins/sdlc-lite/skills/fanout/references/lane-lifecycle.md:9 still says an integration tree with uncommitted tracked changes is refused as `integration dirty` and does not mention the T-0772 bookkeeping exception. SKILL.md:37 states it, but the moved paragraph was stale already at base.
- note: plugins/sdlc-lite/skills/fanout/SKILL.md:58 mentions a `stop: blocked` after a solo report inside the full-ticket item, but full tickets run /chain builders, not a solo, so the clause fits item 3 better.

## T-0768: fanout.py land names the gate log and failing line on red (2026-10-24)

- fix-now: plugins/sdlc-lite/scripts/fanout.py:82 the land docstring still says `red: <gate> rc=<n>`; line 331 and `references/land.md` give the new form.
- fix-now: docs/references/sdlc-internals.md:190 still says a red gate appends the npm hint to `red: <gate> rc=<n>`; the land line now carries ` (log <path>)` and an optional `: <line>` before the hint.
- fix-now: plugins/sdlc-lite/scripts/fanout.py:1976 `glog.read_text(...)` reads the whole gate log into memory before scanning it from the end; a bounded tail read would find the same last failing line with bounded memory.
- note: plugins/sdlc-lite/scripts/traces/sources/fanout.py:39 the tail group `\(log [^)]*\)` fails to match a log path that contains `)`; lanes paths do not today.

## T-0778: settle names the push and the leftover host branches (2026-10-24)

- note: plugins/sdlc-lite/hooks/block-publish.sh:29 matches `git push` text even when it is only a mention, whenever the command falls back to the raw scan: a shell word such as `bash` anywhere in the command, or interpreter inline code such as `python3 -c`. My own probe command (`printf ... | SDLC_ROLE=solo bash plugins/sdlc-lite/hooks/block-publish.sh` with `git push origin main` in its JSON) was refused with `Blocked for sdlc role 'verifier': publishing is the user's call.` This fits the builder's account that its commit was refused because the Outcome text held a push command. The Outcome now says "naming the remote update" instead (handoff.md Outcome). I did not find the builder's transcript, so I could not quote the builder's own refusal.
- note: plugins/sdlc-lite/scripts/fanout.py:3270 compares only against `remote_default` (origin/HEAD, else origin/main or origin/master). A settle on a branch other than the remote default therefore prints no push line. That matches what T-0756 prep checks.

## T-0779: The host-lane solo brief says which criteria the sandbox blocks (2026-10-24)

- note: plugins/sdlc-lite/scripts/dispatch.py:4776 `dispatch.py selftest` fails one case, `T-0763 two prep solos in flight, before advance` (next rc 0 `solo L2`, the case expects rc 1), with 613 ok lines; it fails identically with host_unrun disabled, the case has no solo report so it never reaches the T-0779 branch, and main's d7f1537f (not in this lane) updates exactly that expectation to `n0rc == 0 and n0.startswith('solo L2')`. Unrelated to T-0779; clears when main merges in.
- fix-now: plugins/sdlc-lite/agents/conductor.md:41 still says after an L1 solo dispatch.py advance prints `next: close`, without the T-0779 exception (an L1 report holding `not run (host sandbox)` now prepares an L1 verifier).
- fix-now: plugins/sdlc-lite/skills/chain/references/step-rules.md:7 says `(an L1 solo prints close)` for `steps.py next`, without the T-0779 `verify L1` route.
- fix-now: docs/references/sdlc-internals.md:192 says the unrun criterion is left `for the verifier to run` but does not say an L1 solo now gets an L1 verifier for it.
- note: plugins/sdlc-lite/scripts/results.py:349 `host_unrun` matches the substring anywhere in the report, so prose that quotes the marker also routes an L1 solo to a verifier; this errs toward an extra verifier, never a missed one.

## T-0777: land overlap ignores lanes already landed and removed (2026-10-24)

- note: plugins/sdlc-lite/scripts/lanes.py:737 `evaluate` now calls the shared `landed_and_gone`, and its behavior is unchanged. On the built tree, `python3 plugins/sdlc-lite/scripts/lanes.py selftest` exited 0 and printed `ok: host removed: ...` and `ok: mutant HOST-GONE: without the ancestor test ...`. In a throwaway worktree I replaced only the `merge-base --is-ancestor` clause inside `landed_and_gone` with `True`. The selftest then exited 1 with `FAIL: host removed unmerged: ... want agent-z alone holding the integration tree open, got 0: closed wave-1 (ancestor)`, so dropping the ancestor test still fails the case.
- note: The added `not Path(path).is_dir()` in `landed_and_gone` does nothing extra in `evaluate`, which already gates on `not o['exists']`. git grep finds no other caller and no other HOST-GONE needle outside lanes.py, apart from closed ticket text.
- note: `python3 plugins/sdlc-lite/scripts/dispatch.py selftest` on this lane exited 1, with a single FAIL in the `T-0763 two prep solos in flight` case. That is the stale expectation main fixed in d7f1537f after this lane branched. The build does not touch dispatch.py.

## T-0783: The fanout skill says when a sub-agent round needs main pushed (2026-10-24)

- note: plugins/sdlc-lite/skills/fanout/SKILL.md:75 the old conductor-wide "Never push" in section 5 is now tool-scoped ("`fanout.py` never pushes") plus "never push unasked" for the next-round case; the conductor-wide rule still lives in plugins/sdlc-lite/agents/conductor.md:51 and :63, so nothing a conductor relies on is lost.
- note: plugins/sdlc-lite/skills/fanout/references/main.md:11 "(push now, or stop here, recommended first)" reads ambiguously as to which option is recommended; "push now (recommended), or stop here" would be clearer.
- note: plugins/sdlc-lite/skills/fanout/references/main.md:11 says a second round "needs main on the remote first", while the T-0756 refusal (plugins/sdlc-lite/scripts/fanout.py:2256) fires only when a lane holds a solo-tier ticket; accurate for sub-agent rounds, slightly broader than the script.

## T-0785: steps.py next from main sees a solo report that is still only in the lane (2026-10-24)

- note: stale-record question, `steps.py:3296-3303`: the main checkout is consulted only when the lane twin's records dir holds no solo dispatch record, then the newest record by mtime is chosen, as before. A re-dispatch's prepare writes its record in main too, so the newest attempt wins. The report is read from the twin first and main's copy second, so an older main copy cannot shadow a newer lane report. It uses mtime, not order.py, as the existing code did.
- decide: `dispatch.py record` leaves the solo dispatch record in main, because prepare wrote it there before any lane existed (the host record is rebound only at record time, `dispatch.py:2185`), while T-0750 routes later records to the owner twin. Moving the record into the twin is a larger change across prepare and record and is outside this ticket. The reader-side fix is enough for the observed bug, but it is a workaround for that write-side split. Consider a separate ticket.

## T-0784: land overlap ignores a removed lane from an earlier round (2026-10-24)

- note: plugins/sdlc-lite/scripts/fanout.py:5740 Four selftest cases are labelled `case 23` (the T-0285, T-0777, T-0784 and T-0689 cases, at lines 5442, 5716, 5740 and 5763), so the case number does not identify the case. The ticket id in each label does.
- note: plugins/sdlc-lite/scripts/lanes.py:20 The API line lists `landed_and_gone` but not its new optional `commit` argument. The docstring at lanes.py:440 covers it.

## T-0787: steps.py lane writes skips.md in the tree that owns the ticket (2026-10-25)

- decide: plugins/sdlc-lite/scripts/steps.py:1110-1120: decide: readers do not find skips.md lines written in the old location. `skips_path` returns the lane twin whenever its folder exists, not when the file exists. A probe (main checkout plus a lane listing T-0004, main's `skips.md` holding `- lane: full ...`, `step cap approved: plan.md: me: why`, `lane override: solo`, uncommitted, none in the lane) printed `step_cap_approved ... False`, and `steps.py lane` ignored the old override and wrote only to the lane's `skips.md`. This affects only in-flight tickets whose old lines are uncommitted in main (committed ones are in the lane's copy too); the effect is a re-decided lane or a re-asked approval, not data loss. A fallback to the main file when the lane twin lacks it, for reads, would close it.
- decide: plugins/sdlc-lite/scripts/steps.py:1110-1120: note: the integration-tree case meets the Goal. `skips_path` redirects only a task folder in the main checkout (`main_top == top`); a folder in the lane or in an integration worktree keeps its own file, so `fanout.py land` there still writes its own copy by design, and the Goal (main stays clean when `steps.py lane` runs from main) holds. `fanout.py` has its own `skips.md` path builders (fanout.py:2589) outside this helper and outside criterion 2's scope; not changed.

## T-0733: dispatch.py wait blocks until a role result lands (2026-10-25)

- note: conductor check done. `codex_roles.py generate --check` prints `Codex agent definitions verified` (rc 0) and `claude_roles.py generate --check` prints `Claude agent definitions verified (23 files)` (rc 0), so the new conductor.md line and the regenerated sdlc-conductor-l1.toml agree. The Claude agent definitions are unchanged by the diff; only the Codex toml carries the line.

## T-0786: The solo dispatch record lives in the tree that owns the solo's records (2026-10-25)

- note: plugins/sdlc-lite/scripts/dispatch.py:1646 `prune_solo_name` still picks the newest solo `*.dispatch.json` by `st_mtime`, against the order.py rule in plugins/sdlc-lite/AGENTS.md:25. It is outside the handoff's named `steps.solo_report` scope; the same-name copies this change makes in the twin do not change its result.

## T-0732: Project hook for a required review role between build and verify (2026-10-25)

- decide: dispatch.py `advance_solo` reruns the review after a verifier fail (no order.py rank for solo reports); the Outcome's Limitation line records it as a follow-up.

## T-0789: repository charter for four plugins (2026-10-25)

- note: AGENTS.md:31 the new Read for the task row for design and dev-tools links nothing yet by design; T-0791 and T-0792 should replace it with links to each plugin's AGENTS.md.

## T-0793: rename the progressive-context plugin to context (2026-10-25)

- note: `.github/workflows/release-check.yml` names no plugin path, so CI triggers need no change.

## T-0792: new dev-tools plugin from the user-level machine and harness skills (2026-10-25)

- note: `plugins/dev-tools/skills/closed-loop-run/SKILL.md:106` (also lines 170, 174, 210) now only says "Read references/taxonomy-and-hardening.md before acting"; the cause-class rule and the evaluator-integrity MUST rule are one hop away, so a model that skips the read loses them. Accepted trade for the size limit.
- note: `scripts/check-packaging.py` link scan now masks inline code spans too; a real link written inside backticks would no longer be checked. Intentional per the Outcome.
- note: `plugins/dev-tools/AGENTS.md` and `.claude-plugin/plugin.json` are consistent with the root `AGENTS.md`, which still says "Progressive Context (to be renamed `context`, T-0793)"; the rename landed on main, so the merge will touch those lines.

## T-0791: new design plugin from the user-level design skills (2026-10-25)

- note: docs/reports/broken-links-allowlist.md:7 on conductor choice (1): none of the 56 allowlisted links targets a sibling skill. 35 dangle inside their own skill (historical entries written from the skill root, five already missing in the sources, one to the dropped `resources/reports/`), 21 point at a `Projects/ui-kit` checkout on the author's Mac (10 resolve outside the plugin, 11 land on `skills/Projects/`, which `check_design` skips as non-kebab by design). Allowlisting with reasons is acceptable: the Done-when constrains cross-skill links, and rewriting historical source prose is outside the Intent.
- decide: plugins/design/skills/base-ui/references/pre-differential/skill-entry-history.md:43 whether the 21 `Projects/ui-kit` links across base-ui and wireframe-review should become plain text in the sources, so the allowlist shrinks and the plugin stays identical to them.
- note: plugins/design/skills/ui-kit-inspector/examples/README.md:9 on conductor choice (2): the merge is sound. The source SKILL.md was 38,926 characters, over the 18,000 limit, so it could not ship as a skill under #1 without a rewrite; it now ships as a 17,196-character README with routes from ui-kit-inspector SKILL.md:100, 8 SKILL.md files are discovered, and `npm test` passes 3 of 3 on Node v24.18.0.
- note: scripts/check-packaging.py:67 on conductor choice (3): `check_design` has an observed positive (0 errors) and seven observed negative controls (a to g above), each one error naming the mutated file; the non-kebab first-segment skip is a stated heuristic, so a link whose first segment is a capitalised folder is never gated.
- note: scripts/check-packaging.py:30 the hardcoded catalog set `{'sdlc-lite', 'progressive-context', 'design'}` goes red on main once T-0792 (dev-tools) and T-0793 (`context` rename) land; for the integrator.
- fix-now: README.md:3 says "Two independently installable plugins" above the table this change grew to three rows (README.md:9); the Outcome defers it to the integrator, but the line is stale in the same file this change edits.
- note: docs/references/plugin-compatibility.md:19 describes `check-packaging.py` without the design link check, and lines 15 to 17 say "both" plugins.
- note: plugins/design/skills/make-figma-agent-connector/intent.md:2 and evals/audit-report.md:34 still name `~/.claude/skills/`; historical records, SKILL.md:27 itself is fixed.
- note: plugins/design/skills/wireframe-review/scripts/export-type-snapshot.mjs:1 and generate-token-index.mjs:11 carry `Run ../base-ui/scripts/...` in error strings written from the skill root; identical in the source, not runtime paths.
- note: plugins/design/skills/component-variants/ui-kit.lock.json:1 and wireframe-review's lock pin a base-ui identity that does not match the shipped kit, so `component-variants/scripts/check-build.mjs` fails in source and plugin alike; pre-existing, named in the Outcome.

## T-0790: move the context skills into the context plugin (2026-10-25)

- note: `git diff --check` against base flags only copied files: `plugins/context/skills/system-atlas/assets/vendor/mermaid-11.12.0.min.js` (29 hits; its sha256 `07e37dfa...43c4b` matches `assets/vendor/manifest.json:7`, so a whitespace repair would break the pin), the OFL text in `context-fog-of-war/assets/shell.html` (2), and one new-blank-line-at-EOF in `context-fog-of-war/assets/fragment.html`, `references/viewer.md`, `references/investigation.md`, `references/exposure.md`, `references/discovery.md`. `diff -rq` shows all of these except `investigation.md` byte-identical to `~/.claude/skills/context-fog-of-war` and `~/.claude/skills/system-atlas`; `investigation.md` differs only in its one link-to-code-span line. Acceptable for unchanged copied content: the ticket's non-goal forbids rewriting the skills, and the user-level sources carry the same bytes.
- note: source parity holds: `system-atlas`, `icm-architect` (vs `~/.claude/skills/<name>`) and context-routing-review (vs its `/Volumes/kimba/.codex/skills/` source, since merged into `context-system`) are byte-identical excluding `.DS_Store` and `__pycache__`; `context-fog-of-war` differs in 2 files and `generative-systems` in 10 files, every hunk a link turned into plain text plus a code span (the 27 + 17 link fixes the Outcome lists); `resources/reports/` (12 MB) is left out as stated.
- decide: `plugins/context/skills/context-fog-of-war/AGENTS.md:31` requires an `updates-log/YYYYMMDD-<slug>/changelog.md` entry per change set; this move edited `references/investigation.md` and `references/learnings/contract-audit.md` and `updates-log/` is byte-identical to the source (newest entry `20261025-source-project-sync` covers the source-side sync, not these two edits). Either record the change set or state in `plugins/context/AGENTS.md` that packaging-only link edits are exempt.
- note: progressive-context `references/contracts.md:28` (now `plugins/context/skills/context-system/references/routing/contracts.md`) `[view](./src/review.ts)` is an unresolved relative link inside a fenced example, present at base in the unchanged skill; check-packaging skips fenced blocks, so no action.
- note: `plugins/context/skills/icm-architect/SKILL.md:3` description carries em dashes (upstream RinDig text, MIT per `SOURCE`; non-goal forbids rewriting).
- note: the routing judge picked `icm-architect` outright for "map this repo" (its literal trigger), where the Outcome reports a tie with `system-atlas`; no bearing on the Done-when, which only forbids overlap with progressive-context (since merged into `context-system`).
- note: no `builder-*.md` exists in the artifacts dir; the solo's claims were taken from the handoff Outcome and checked as above.

## T-0795: check.py item 42 rejects ../ links that stay inside the skill folder (2026-10-28)

- note: plugins/sdlc-lite/scripts/check.py:180 docstring still lists "a planted `../`" among negative controls; still accurate because that control (`../sdlc-lite/SKILL.md` from the skill root) leaves the folder.

## T-0798: steps.py lint cited-path refusal does not name the [creates:] marker (#84) (2026-10-28)

- note: plugins/sdlc-lite/scripts/steps.py:2249 the hint is left off when a superseded-report fix is shown (`'' if holders`), which the Outcome states; that branch has no T-0798 case of its own, though the existing superseded-report cases still pass.

## T-0788: advance on a solo reruns the pre-verify review after a verifier fail (2026-10-28)

- note: plugins/sdlc-lite/scripts/dispatch.py:2334 conductor question on the stated limitation: acceptable for the ticket goal. `reviewed_fingerprint` scans only `Path(dispatch_file).parent`, the ticket's own records dir, so "another solo run" means a rerun for the same ticket; the fingerprint binds the sorted hit path names plus each file's content hash, so a match means the reviewer approved byte-identical content of the same path set, which is what the Expected section asks ("the earlier passing review still covers the reviewed paths"). Only pass and pass-with-notes reviews count, matching the ui-designer verdict vocabulary (agents/ui-designer.md:51).
- note: plugins/sdlc-lite/scripts/dispatch.py:4970 the inside-paths case passes with the fix reverted too (it always reviews then); it guards against an over-broad skip rather than the fix itself, which is consistent with the criterion naming only the first case as the red one.

## T-0796: interrupted and stale-running attempts go unnoticed until a person looks (2026-10-28)

- decide: Conductor check: `attempt_state_at` (dispatch.py:829-836) only adds `orphaned` when `attempt_state` is `running` and `ticket_closed(task)` (status done or dropped, handoff.md with front matter). An open ticket, a missing handoff, or a handoff without status gets the unchanged `attempt_state` result, so recover cannot mark an open-ticket attempt interrupted. The selftest negative control (`the same attempt reads running while its ticket is open`) and the existing `recover --root --open recovers an open ticket's orphan and leaves a closed ticket's attempt running` stay ok.
- decide: plugins/sdlc-lite/scripts/dispatch.py:1099 and :1167: `wait` and the agent-name state lookup still use `attempt_state`, so a closed-ticket running attempt reads running there. note: outside the ticket's stated scope (`status`, `recover`, over-budget lines).

## T-0797: tickets.py close deletes skips.md and other ticket-folder files (#83) (2026-10-28)

- note: the conductor asked about the Goal. For the #83 cases it holds: `git show --stat 5bc34f77` shows `skips.md | 9 ---------`, so the deleted file was tracked, and a tracked `skips.md` now stays in the closed folder (selftest git branch, tracked list includes `skips.md`). An untracked `skips.md` still moves to the records dir (tickets.py:2306). It was never committed, so no close commit can show it deleted, but the literal Goal ("keeps every file in the ticket folder") reads wider than the build. The Expected and the criteria scope it to the committed case, and the Outcome lists it under Open.
- decide: the untracked-moves branch is covered only by the selftest's no-git fallback (`sk.is_file() == (not have_git)`), so on a host with git the T-0560 move of an untracked `skips.md` has no case.
- fix-now: plugins/sdlc-lite/scripts/tickets.py:3604 close docstring still says "move_skips moves a task-folder skips.md into the records dir (T-0560)" without the untracked-only qualifier. The usage text at :135 was updated, but the Outcome says the close docstring was.
- note: docs/specs/sdlc-lite/design.md:5 "plus `skips.md` until a fanout close moves it" is now true only for an untracked skips.md.
- note: fanout.py selftest (a close dependent) was started under gate_lock but did not finish inside the 600 s cap, so I stopped it. It stays unverified by me. The builder reports PASS, and case 23 at fanout.py:5632 has no skips.md.

## T-0799: verifier scope diff: a small solo ticket is verified from its diff and recorded checks, not a full reread (2026-10-28)

- decide: plugins/sdlc-lite/scripts/dispatch.py:739: independence holds. The scoped verifier still runs every criterion command itself, reads the base..review diff, and re-runs one red-first case in its own worktree, with the same model tier as before. The tradeoff is breadth: it no longer reads neighbors outside the diff, and rule 2 (trace contract dependents) is not exempted in the Scope text, so a scoped verifier may still run it.
- decide: plugins/sdlc-lite/scripts/dispatch.py:739: the gate can over-apply `Scope: diff` in three ways. (a) A mixed criterion line (prose plus any command span) counts as a command criterion, since `line_spans` only needs one span. (b) Only the L1/L2 size and criteria shape are checked, so an L2 cross-cutting ticket with all-command criteria is still diff-scoped; the escalate path is the only guard. (c) "The handoff's named scope" is undefined for handoffs with no Files/Scope section, so the verifier must infer it. decide: whether to require a named scope or file list in the handoff before applying Scope: diff.
- decide: plugins/sdlc-lite/scripts/dispatch.py:732: `escalate: full` is recognised only by prepare (it turns Scope off for the next verifier). No solo or conductor doc says to re-dispatch a verifier without a build. Check the solo agent text so a `fail` carrying `escalate: full` is not treated as a build defect that triggers a rebuild. note: left for the conductor's judgment.
- decide: A real dry-run prepare on this ticket's own handoff (criterion 1 is prose-heavy) printed no Scope: diff line, which is consistent with the gating.

## T-0800: one command opens and one finishes a solo lane: claim, record from the transcript, prune, land, close, background backup (2026-10-28)

- decide: T-0800-t0800:plugins/sdlc-lite/scripts/lanes.py:1283 a failed background backup is silent. Before, a failed push stopped finish with exit 1 and `backup: stopped`. Now the only trace is `exit <code>` at the end of `<git common dir>/sdlc-backup.log`, and nothing reads that log (grep finds no reader; the selftest checks only the success path). Since the backup is the only off-machine copy of main between releases, I judge a silent failure not acceptable as the long-term state; it is acceptable for this ticket only because the stated Do asks for non-blocking. A follow-up should make the next `finish`, `lanes.py list` or the board print the previous log's `exit` line when it is non-zero.
- note: T-0800-t0800:plugins/sdlc-lite/scripts/lanes.py:1371 `--solo-agent-id` has no selftest case. It shares `agent_flags` with the verifier path, which is covered, and dispatch.py record accepts the same flags for both roles, so the risk is low. The solo is not pruned by finish; the land queues it.
- note: T-0800-t0800:plugins/sdlc-lite/scripts/lanes.py:1363 a rerun after the verifier was recorded but `prune --done` failed skips that verifier (its attempt is no longer running), so it never leaves the prune queue. Edge case; it needs a manual `dispatch.py prune --done`.
- note: the lanes selftest takes roughly 2 to 3 minutes per run, and the backup case waits up to 60 s for the push to land, so a loaded host may flake that case.

## T-0801: measure single session vs solo lane with the diff-scoped verifier on 5 L1 tickets (2026-10-28)

- decide: docs/reports/2026-10-28-speed-experiment.md Verdict: the Question requires both verifiers to fail the control or "the control does not discriminate"; the full verifier passed, so by the ticket's own wording the control did not discriminate for the full arm. The report says "one control is one sample" and could name the full-verifier pass as a second, independent reason for reject.
- decide: docs/reports/2026-10-28-speed-experiment.md "What it does not show": the "10 to 21 minutes (T-0796, T-0798)" verifier durations are not checkable from this tree (no run records for those tickets here); treat as unverified.
- decide: b6 `verifier-L1.attempt.json`: an aborted first diff-control dispatch (status `running`, no result) exists; the report's "6 diff-scoped runs" counts only the completed `-2` run.

## T-0803: a full verifier passes a build whose fix-now note says the Goal is not met (2026-10-28)

- note: plugins/sdlc-lite/agents/verifier.md:33 still says "the Verdict is `fail` only for a red criterion or a defect rule 2 names"; the new line 41 rule reads as a red (vacuous) criterion, so they agree, but a reader may see tension. No live verifier run on the T-0801 control was made (builder says so too); the change is wording only.

## T-0802: a failed background backup push is silent after T-0800 (2026-10-28)

- decide: plugins/sdlc-lite/scripts/lanes.py:1338 the Goal's parenthetical "and `lanes.py finish` itself when the push already ended" is not implemented: the log is read only before this run's own push, so a finish never reports its own push failure; the Outcome section records this choice and no criterion requires it.
- note: plugins/sdlc-lite/scripts/lanes.py:1338 a failed log keeps every later finish (including ones without --backup) at exit 1 until a new push rewrites the log; the Outcome states this as intended, with no explicit clear or acknowledge path.

## T-0804: lanes.py open --claim leaves the claim uncommitted in a repo that lands locally while main tracks an upstream (2026-10-28)

- decide: plugins/sdlc-lite/scripts/lanes.py:4069 note: the local half of `case_open_claim_upstream` does not assert the `record lane` commit or the `branch:` line in main, so the record-commit half of the change is only covered indirectly (clean main plus lane copy claimed). A one-line assertion would pin it; decide whether to add.

## T-0805: tickets.py claim refuses over an unrelated ticket's depends: id held only in a lane worktree (2026-10-29)

- note: redck.py deviations printed no `process deviation:` lines; no `(red)` criterion exists in the handoff.
- note: the scratch repro covers the claim path only. The release and branch warning appends, and the `write_claim` filter that `lanes.py open` uses, are reached through the lanes selftest and the existing tickets selftest cases, which pass.

## T-0808: A conductor's pinned old plugin scripts keep running after an upgrade (2026-10-29)

- note: plugins/sdlc-lite/scripts/plugin_min.py:136 `in_cache` limits the refusal to scripts under the plugin cache, so a source checkout and the repo's own `plugins/sdlc-lite` path only warn; the handoff's Expected clause "unless an explicit flag allows it" is met by SDLC_ALLOW_STALE_PLUGIN=1, which the dispatch selftest covers.

## T-0811: Completed attempts that overran their time budget are never reported (2026-10-29)

- note: redck.py deviations printed no process deviation lines.

## T-0812: Decide diff-scope verifier: drop the revert step or turn it off by default (2026-10-29)

- note: `redck.py deviations` printed no `process deviation:` line, and the handoff has no `(red)` criterion.
- note: `plugins/sdlc-lite/scripts/dispatch.py` `verifier_scope_diff` resolves `.sdlc/config` from the handoff path upward via `os.path.abspath`, so a relative handoff path depends on the caller's cwd; the selftest and a repo-root `prepare` call are fine.

## T-0813: onboard declares the conductor agent in .claude/settings.json (2026-10-29)

- note: docs/specs/repo-onboarding/design.md does not mention the settings declaration (the builder already flagged it as a follow-up).

## T-0814: New repos keep tickets in .sdlc/tickets/ (2026-10-29)

- note: the steps.py and proposals.py selftests and check.sh were not run by this verifier; the builder reports steps.py and proposals.py selftests green. `git diff --check` against the base sha is clean.

## T-0815: Direct and hybrid session agents beside the conductor (2026-10-30)

- note: plugins/sdlc-lite/adapters/codex/models.json:12-13 give the direct and hybrid Codex rows the conductor's gpt-6-astra medium. The ticket named no model, so the builder recorded them as inherited in eval 0012. Model and effort defaults are a user decision, and the user may override.
- note: plugins/sdlc-lite/agents/conductor.md:87-89 adds only the prose Modes section, so conductor behavior is unchanged as the Constraints require. Do item 1 and the Constraints are met: direct.md carries the offer-`/verify`-once rule and the conductor's publish and push rules.

## T-0819: Rename sdlc-lite to sdlc, conductor to factory, direct to live; marketplace nonoun (2026-10-30)

- decide: plugins/sdlc/scripts/migrate-worktrees.sh:233,282,284: criterion 1 is green only because of this uncommitted edit; at commit 686b2f5b the migrate-worktrees job is red (the builder's run and base 2896f0eb agree). Decide before landing: commit the fix under its own ticket or ticket id, or the lane lands with a red gate.
- decide: plugins/sdlc/scripts/hook-selftest.sh:616: `inbox-sdlc-lite-codex` keeps the old plugin name as a fixture peer name; harmless, rename if you want zero residue.
- decide: Open tickets T-0816 and T-0818 and the docs/work ledgers still use the old names, as the builder noted.

## T-0817: One sessions.jsonl row per session so retros compare modes (2026-10-30)

- note: the handoff names `plugins/sdlc/hooks/hooks.json` as the registration file, but the repo keeps it in `plugins/sdlc/adapters/claude/hooks.json` (claude-hooks.md:3 forbids a shared hooks/hooks.json); the builder registered it in the right place.
- note: no live SessionEnd run was observed (the builder says so); whether the real hook input carries `agent_type` is unverified, and `mode` falls back to the project settings `agent` key, then `none`.
- note: the fleet_collect cases "--since drops an older session" and "no sessions file" also pass against a stub that returns an empty by_mode; only the aggregation case discriminates.

## T-0816: onboard --mode picks conductor, hybrid or direct (2026-10-30)

- decide: plugins/sdlc/scripts/onboard.py:76: the handoff Goal says "default stays conductor"; after T-0819 the default is `sdlc:factory` (the renamed conductor, plugins/sdlc/agents/factory.md), so the default is unchanged in substance. note: no action.
- decide: Red-first order was not separately replayed; `redck.py deviations` printed no `red-checkpoint` line, and the negative variants prove the new cases can fail.

## T-0818: Spawn gate and lane path tests for direct and hybrid sessions (2026-10-30)

- note: Do item 2 (_role.sh no-role case for live/hybrid) was not added; builder states existing resolver CASES already cover it (docs/references/claude-hooks.md:7 lists live and hybrid as session agents).

## T-0821: lanes.py who, overlap warning, and ticketless land for live lanes (2026-10-30)

- decide: plugins/sdlc/scripts/lanes.py (finish_ticketless): the `--verifier-agent-id` accept path for a hash_bound lane (transcript_verdict) has no selftest case, as the builder reported; the criteria do not ask for it.
- decide: Live run in the lane tree: `lanes.py who` printed `factory v open fanout lane .../.worktrees/fanout40/v` and `lanes.py list --overlap plugins/sdlc/scripts/lanes.py` printed nothing, both exit 0.

## T-0823: Cross-harness plugin standard: a doc-standards card and a current compatibility reference (2026-10-30)

- note: docs/specs/doc-standards/plugins.md:27 and docs/references/plugin-compatibility.md:16 describe the `design` validator result as `$ARGUMENTS` only; the run also reports `${CLAUDE_PLUGIN_ROOT}` and a missing `allow_implicit_invocation: false` in the same skill, and the sdlc run reports "hooks are configured for Claude but not both harnesses" and two model-only visibility warnings. The claims about context and dev-tools (clean) and the sdlc `${CLAUDE_PLUGIN_ROOT}` finding are accurate; the summaries understate the rest.

## T-0825: Import MacBook base-ui changes into the design plugin (2026-10-30)

- note: nothing was written to /Volumes/kimba; the verifier only read it.

## T-0824: Import MacBook context-fog-of-war changes into the context plugin (2026-10-30)

- note: the builder's include/exclude claims match the sources. The Codex copy differs from the repo only in the investigation.md and contract-audit.md links, the CHANGELOG.md "replay1/0/1" spacing, and the Maison `project:` and `/Users/kimba/...` `backup:` front matter lines in the 20261029 changelog. The repo keeps the newer links, the fixed spacing, and the 20261029 changelog without those two lines. The added lines contain no Maison, kimba, /Volumes or .openai text and no em dashes. `agents/openai.yaml` is unchanged.

## T-0826: Import MacBook mathematical-design-system changes into the design plugin (2026-10-30)

- note: references/current-system.md and the Maison geometry capture were deliberately left out; the report already records the follow-up idea of importing it as a separate versioned snapshot.

## T-0827: Live mode picks a branch and a lane, and cleans up after merge (2026-10-30)

- note: plugins/sdlc/agents/live.md `## Branch and checkout`: "main tracks a remote" is stated as prose and not machine-checked; lane_landing handling lives in lanes.py, consistent with the handoff wording.

## T-0829: Ship the progressive-context rewrite, keeping the old references reachable (2026-10-31)

- note: SKILL.md differs from the SMB source by one added line (97-98) that links the earlier references. No other file differs: `diff -rq` against the source shows only the kept references and `.DS_Store`.
- note: The `(red)` deviation check (`redck.py deviations`) printed nothing, and no criterion is marked `(red)`.

## T-0831: Add the knowledge-organization-system (KOS) skill to the context plugin (2026-11-01)

- note: `references/growth.md:97-190` walkthrough (empty repo, Stage 0, Stage 1 with diffs and validator output) and the three-domain examples in `references/model.md:79-141` and `references/growth.md:52-96` satisfy the brief's Definition of done. Not a listed criterion, so I read it and did not run it; the builder reports it ran the YAML examples.
- note: SKILL.md "The model" field list overlaps the field table in `references/model.md:20-33`. It is a short summary rather than a copy, but the brief says no content is duplicated across files.
- note: Live activation of the trigger tests in a fresh host session was not run by the builder or by me; the checks above are structural.

## T-0832: Add the controlled-natural-language (CNL) skill to the context plugin (2026-11-01)

- note: Live fresh-session trigger evaluation of the 15 prompts was not run; the criterion only requires the list.

## T-0833: Add the evaluation-system skill to the context plugin (2026-11-01)

- note: the Stage 3 gate-demo registry lives in `fixtures/template-gates.yaml` rather than `templates/gates.yaml`, a recorded assumption in the solo report; not a criterion defect.

## T-0834: Convert the KOS and CNL trigger tests to evaluation-system suites (2026-11-01)

- note: `plugins/context/CHANGELOG.md:10` (the existing T-0832 entry) still says references cover "trigger tests", and the T-0831 entry at line 11 says the same. These describe the earlier release state and are now stale next to the new Changed line; optional to reword.
- note: both new suites mark the 10 activating cases `source: synthetic`, which gives a `synthetic-majority` warning (exit 0). Adding production or regression cases is a later follow-up.

## T-0835: Add the classify-and-resolve skill to the context plugin (2026-11-01)

- note: `plugins/context/skills/classify-and-resolve/templates/pipeline.yaml` does not pass against the KOS `templates/vocabulary.yaml` (the criterion's primary form). It passes only with the starter `templates/scheme.yaml`, which the criterion allows and the report names. Scheme `intake` is not in the KOS template.

## T-0836: Add the excludes field to knowledge-organization-system (2026-11-01)

- note: references/model.md Exclusions section mentions that `decision-questions` compiles these entries; the brief says the same (docs/specs/new-skills/knowledge-organization-system.md:23) and no compiler is built, so it is consistent with the Non-goals.

## T-0837: Add the decision-question doc type to controlled-natural-language (2026-11-01)

- note: plugins/context/skills/controlled-natural-language/templates/decision-question.rules.yaml sources are "Replace with ..." placeholders, which is the template convention; the linter raises no `no-source` warning on them.
- note: plugins/context/skills/controlled-natural-language/references/patterns.md "Decision model: decision questions" states which rules are checked by the linter and which by eye, as the handoff required.

## T-0838: Add gold provenance, variants, coverage, calibration and stale gates to evaluation-system (2026-11-01)

- decide: plugins/context/skills/evaluation-system/references/model.md: `basis` is a warning rather than the brief's error, and the CHANGELOG records why (logs_to_cases.py writes no basis). This follows the handoff's allowance; the builder's follow-up idea (make logs_to_cases.py write `basis`) is worth a ticket.
- decide: plugins/context/CHANGELOG.md: gate registries without `pinned_target_version` now fail validation. `git grep` finds no other in-repo registry outside evaluation-system, so nothing else breaks.
- note: `convention-in-judgment-gate` and `stale-gate` messages were observed on the broken fixture only; I did not mutate the validator to confirm each rule's negative control beyond the unit tests (the unittest suite passes and test_stale_and_uncalibrated_gates_need_their_inputs checks the absent-input case).

## T-0839: Add the decision-questions skill to the context plugin (2026-11-01)

- note: `evals/trigger-activation.suite.yaml:27` and `:123` use the vendor names Jev and TypeSafe, and so does the vendor-neutrality regex test. The handoff limits vendor names to `decision-models.md` and `evidence.md`, but the brief's own trigger and non-trigger lists need them; SKILL.md stays clean (grep finds no vendor name).
- note: the live trigger-activation run was not done (the builder says it needs a fresh host session); the suite is structurally valid only, which is all the criterion asks.

## T-0840: Update the classify-and-resolve cascade for observed evidence and decision-questions (2026-11-01)

- note: `templates/log.schema.json:36` makes `level` required on Classification records, so older logs without it now fail the schema check. The builder flagged this; it matches the brief spine, and `fixtures/sample-log.jsonl` was updated.

## T-0841: Import the hct-palettes update and the ui-geometry skill into design (2026-11-12)

- note: CHANGELOG.md:1 plugins/design/CHANGELOG.md is a new file, and the root CHANGELOG.md does not link to it. The builder deferred this to the release ticket.
- note: the builder's report shows the earlier `node --test scripts/` span failing on Node 24. The handoff already carries the amended `node --test` span, which passes.

## T-0842: Port the ui-kit-inspector example onto ui-geometry (2026-11-12)

- note: examples/inspector-panel/examples/test.mjs (browser suite, goldens moved to n = 14) was not run; playwright-core is not installed here. I only ran `node --check` on it (ok). No criterion names it.
- note: geometry.test.mjs compares panelGeometry to derive() rows, and panel-geometry.js uses the same crisp/system functions, so the oracle is not fully independent. The identity asserts (h = S + 2I, T = 2I, d = 2I) and the negative control still bite.

## T-0843: Port component-variants off base-ui onto a trimmed own kit (2026-11-12)

- note: plugins/design/skills/component-variants/scripts/geometry.mjs:11 pins the dials (n 14, kappa 0.75, kappa-card 0.5, card 4) as constants and every px value comes from derive output (geometry.mjs:34-36), matching the "never copied numbers" constraint. Dial values are a design choice the handoff did not specify.
- note: the head is merge commit b3c44154 (main merged into the lane); the criteria were run on that tree.

## T-0844: Port wireframe-review off base-ui onto a trimmed own kit (2026-11-12)

- decide: plugins/design/skills/wireframe-review/assets/fonts/ibmplexmono/OFL.txt:1 and assets/fonts/bricolagegrotesque/OFL.txt:21: `git diff --check ab93a573 HEAD` reports about 94 trailing-whitespace lines (CRLF and trailing spaces in vendored licence text; the builder said the file hash is in the font manifest). The criterion's `git diff --check` is clean in the committed tree, so this passes by the letter. decide: add a `.gitattributes` `-whitespace` rule for these files, or accept.
- decide: plugins/design/skills/wireframe-review/assets/foundation/maison/geometry.css: 72 values carry float noise, e.g. `--m-cell-sm-md-chip-height: 22.000000000000004px`. The file is byte-stable, so criterion 3 holds, but rounding in generate-geometry.mjs would make it cleaner. decide: round derive px to a fixed precision.
- decide: The builder lists several suites as already red at baseline (implementation-ownership, corpus-graph, component-context, workflow-controller, generate-icons --check, build-sheets, check-shell). I did not re-run them because no criterion names them.

## T-0845: Remove base-ui and mathematical-design-system from design (2026-11-12)

- note: .sdlc/runtime/tasks/0845-remove-base-ui-mds/0845-solo-L2.md reports a `blocked: plan defect` from before the replan; the handoff's criterion 2 now carries the scoped pathspec and the tree satisfies it. Remaining base-ui hits in records and other plugins are T-0847.

## T-0846: Style the component-variants select caret on the compiled select__root wrapper (2026-11-12)

- note: redck.py deviations printed no process deviation lines.

## T-0848: Rename the design skill hct-palettes to ui-colors (2026-11-12)

- note: docs/README.md:63 still says `hct-palettes` in the 1.0.6 release line; this is history, kept on purpose.

## T-0847: Drop base-ui and mathematical-design-system references from other plugins and wireframe-review's catalog check (2026-11-12)

- note: plugins/design/skills/wireframe-review/scripts/check-catalog-boundary.mjs:9 and :14 were not run on real built sheets (the selftest does not cover this script). The diff is a small owner-equality change with a regex-asserted negative control; I read it but did not execute it. The builder reported the same limitation.
- note: plugins/context/skills/context-fog-of-war/assets/shell.html cannot be rebuilt from build_shell.py (builder report), so the `base-ui-source` stamp at :3638 stays as frozen history.

## T-0849: Import the context-system skill into context (2026-11-12)

- note: redck.py deviations printed no process deviation lines (no `(red)` criteria).

## T-0850: Retire progressive-context, knowledge-modeling and context-routing-review (2026-11-12)

- note: `docs/specs/generative-constructs/progressive-context-plugin.md:270` and `docs/work/NOTES.md:695,705,707` were reworded to drop the backticks around the old names, which satisfies the grep but leaves the old names in prose; acceptable as dated history, no action.

## T-0851: Retire knowledge-organization-system and controlled-natural-language into context-system (2026-11-12)

- note: red-checkpoint deviation check printed no `process deviation:` lines.
- note: docs/specs/new-skills/{knowledge-organization-system,controlled-natural-language}.md each gained the retired-note line. Their prose mentions of the old names stay as written, as the handoff says. They have no markdown links to the deleted folders.

## T-0854: Update context-system from the MacBook copy (2026-11-15)

- note: plugins/context/skills/classify-and-resolve/references/growth.md:78 and the other `vocabulary.yaml` examples still use YAML names; the builder says datafile.py reads YAML, so it works, but the docs lag the source's JSON convention.

## T-0852: Update ui-geometry and ui-colors from the MacBook copies (2026-11-15)

- note: `git grep massimo -- plugins` finds only the changelog line that explains the rename; no stale preset references remain.

## T-0853: Import six ui-* skills into design (2026-11-15)

- decide: plugins/design/skills/ui-frameworks/kit/icons/phosphor/LICENSE:1: imported CRLF line endings make `git diff --check <base>` exit 2 (see #5); note: a future range-based whitespace gate would need a `.gitattributes` exemption for this path.
- decide: plugins/design/skills/ui-interaction-dev/SKILL.md and ui-showcase-bento/SKILL.md: note: say `node --test scripts/`, which exits 1 on Node 24; plain `node --test` is green; imported text left as authored, the builder named the working form in AGENTS.md.
- decide: plugins/design/skills/ui-frameworks/scripts/tokens.mjs and icons.mjs: note: read sibling skills from `~/.claude/skills` or `SKILLS_DIR`, not the plugin tree; imported behaviour, unchanged.

## T-0855: Resync four ui-* skills from the MacBook copies (2026-11-15)

- note: `plugins/design/AGENTS.md` ui-explore-variants row names `6e5d784`, not the ticket's `79ce3f9`; the source moved during the build. The diff criterion passes against the live source today, and a later source commit would turn it red.

## T-0856: Resync five ui-* skills from the MacBook copies (2026-11-19)

- note: the solo report says "blocked: plan defect" on `git diff --check`. The handoff's replan already excludes `plugins/design/skills/ui-frameworks` from that criterion, so the block no longer applies and the criterion passes as written.
- note: the ui-explore-variants `node scripts/check.mjs <project-with-playwright>` run was not performed (no Playwright project in the tree) and is not a criterion. This is the only unverified item the solo report names.

## T-0862: ui-frameworks finds sibling skills inside the plugin (2026-11-19)

- note: with SKILLS_DIR set but lacking a file, the resolver falls through to the plugin folder and `~/.claude/skills` rather than failing; the error appears only when no place has the file. This matches the handoff's resolution order.
- note: the user should take the same change upstream to the MacBook source of ui-frameworks (builder report says so).

## T-0863: Run the ui-explore-variants browser check with Playwright (2026-11-19)

- note: redck.py deviations printed no `process deviation:` lines; the ticket has no `(red)` criteria.

## T-0858: check.sh --changed runs only the jobs a diff touches (2026-11-19)

- note: plugins/sdlc/scripts/check.sh option parsing for `--changed` prints `nothing to check (base HEAD)` with a base suffix; it still contains the string the criterion names.
- note: the throwaway worktree tmp:0858-verifier-L2/base was left for dispatch.py record to remove.

## T-0864: When gated checks queue for capacity on an idle machine, the operator sees how to raise the capacity, and a ca (2026-11-19)

- decide: plugins/sdlc/scripts/gate_lock.py:980: the `HINT-STATUS` marker has no mutant control of its own, but the capacity case asserts the status text row and the `--json` key, so removing it would fail that case.
- decide: plugins/sdlc/scripts/gate_lock.py (`next_head`): `schedule` now uses a function extracted from its inline head selection; the FIFO, priority and round-robin selftests pass unchanged.

## T-0857: New repos keep tickets in docs/tickets (2026-11-19)

- decide: plugins/sdlc/scripts/onboard.py (`ticket_root_change`): a repo that already has docs/layout.md with the default `work/` home but no `.sdlc/config` gets `work_root: docs/tickets`; observed in scratch repo r2, `docs_check.py` then reports `D-1 docs/tickets/` and `D-12 docs/tickets/ROADMAP.md` errors after the first ticket. The builder flagged this as an untested edge; no criterion covers it.
- note: the selftest compares against `ONBOARD_CONFIG_LINE` rather than the literal `work_root: docs/tickets`, so changing the constant's value alone is caught only through the docs/tickets/ path and block-text checks (it was caught, see #1).

## T-0859: Roles run the checks for their change, once, never the full suite mid-ticket (2026-11-19)

- decide: plugins/sdlc/agents/solo.md:18: Run-verbatim reads "exactly as written (this run is the check run above, not a second one) (the same text, not a paraphrase)", two adjacent parentheticals. note: merge them into one.
- decide: plugins/sdlc/skills/fanout/SKILL.md:39: "a role inside a lane runs ... the full check.sh through the same machine-wide queue" now sits beside the new rule that roles do not run the full check.sh mid-ticket. note: reword as "a role that a criterion tells to run the full check.sh runs it through the queue" if the ambiguity matters.
- decide: plugins/sdlc/agents/builder.md:16 and plugins/sdlc/agents/verifier.md:24: the queue sentence moved from "A full test suite" to "A criterion's full suite", which narrows the gate_lock requirement for a role that runs a full suite another way. note: only if that was not intended.

## T-0879: specgate allows a later step to repeat an earlier step's check (2026-11-19)

- note: `redck.py deviations` printed no process deviation lines (the ticket has no `(red)` tagged criterion).
- note: the new inside-one-step check at specgate.py keeps `(guard)` and `Merge` exemptions unchanged; the selftest's guard cases still pass.

## T-0865: `gate_lock.py status` shows, for each admitted and queued job, the commit it tests, its working directory and (2026-11-19)

- note: `plugins/sdlc/scripts/gate_lock.py` `run_top` runs `git rev-parse` with `timeout=10`, while `behind_branch` uses the 3 s default. This is harmless, and the design said only that the stale check uses a short timeout.

## T-0868: Two sessions can exchange findings through the mailbox in a light, parseable shape, and either side can list w (2026-11-19)

- note: plugins/sdlc/scripts/messages.py:3705 the `COMMANDS` dict line now runs longer than its neighbors (`'findings': cmd_findings, 'register': ...`); cosmetic only.
- note: the finding-state reply gate (`reply_state` on the receiver's reply) is not exercised for a reply from a third party; the code at messages.py:1559 checks sender and receiver. The selftest has no case for it.

## T-0860: Cut check.sh wall time by sharding its slowest selftests (2026-11-19)

- note: the `shards.py check` scratch-copy control needs the scripts beside the copy (the path is `<check.sh dir>/../scripts` resolved via the copy's location only when it sits in a `scripts/` dir), so a bare copy in an arbitrary dir fails for the wrong reason; fine for the real check.
- note: T-0858 `check_select.py` must map each sharded script to all its shard jobs (solo report open item).

## T-0867: After `steps.py split --supersede`, every prior-report link in a step handoff, the folded `### Notes` included (2026-11-20)

- note: in attempt 3, the exit code of the check.sh run was read from its `22 jobs ok` summary line. zsh `time` hid `PIPESTATUS`.

## T-0880: gate_lock default capacity scales with the host (2026-11-20)

- note: docs/specs/sdlc/gate-lock-admission.md:231 documents that there is no per-run capacity flag, while the handoff Context lists "explicit flag" first in the override order; the implemented order is policy.json, SDLC_GATE_CAPACITY, derived, consistent with the handoff's Do and criteria.

## T-0870: Live mode's documented lane flow works without a ticket: open a registered lane, see it in overlap and list, m (2026-11-20)

- decide: plugins/sdlc/scripts/lanes.py open (`--kind live` with `--into <branch>`): the builder reports `finish --no-ticket` stops on a lane whose into is not main, so the #100 command (`--into ui-kit-migration`) opens and readies but does not finish. The handoff criteria do not test it; a follow-up ticket is the builder's proposal.
- note: plugins/sdlc/agents/live.md:42 still says "Claim a ticket (`tickets.py claim`) when the work matches one", which fits a solo lane, not a live lane that refuses `--ticket`.
- note: docs/references/sdlc-internals.md:145 still lists lanes.py as serving "fanout, integration and solo worktree lanes".

## T-0869: A verifier prepared in a lane that merged its integration branch gets a Base sha that keeps the integration br (2026-11-20)

- decide: plugins/sdlc/scripts/run.sh:527-533: `run.sh` still takes the floor against the main checkout HEAD only (the new `into` rule is `dispatch.py` only, stated in the `sdlc-internals.md` entry); the handoff Constraints ask for a parity case if the base logic is shared. decide: a follow-up ticket for the `run.sh` floor if `run.sh` lanes merge integration branches.

## T-0861: check.sh reruns only failed or affected jobs after a fix (2026-11-20)

- note: the Constraint (a job that never ran green is never reported as passed) holds: check_select.py `rerun` keeps any queued job whose record rc is not 0 or absent, and a rerun record stores per-job sha and tree. The full-tier release rule text in AGENTS.md and nonoun-author.md rule 11 was read, not run.

## T-0871: When a landed host agent worktree is still locked by the harness, the close output says so and gives a removal (2026-11-20)

- note: no `redck.py deviations` lines were printed; the handoff has no `(red)` criterion.

## T-0876: In a Claude session, a commit or merge that touches a configured risky path reminds the agent once per change (2026-11-20)

- note: plugins/sdlc/scripts/hook-selftest.sh:1272 `trap 'rm -rf "$wrt"' EXIT` replaces the earlier EXIT trap at line 501 (`rm -rf "$wtmp"`), so that earlier temp dir is no longer removed on exit. Combine the two into one trap.
- note: additionalContext delivery to the model is unconfirmed by a live probe; the doc states this (claude-hooks.md:70), as the handoff allowed.

## T-0881: gate_lock keeps one slot for jobs that declare a short duration (2026-11-20)

- note: the installed plugin copy (1.0.2) has no `--expect`, so the verifier gated check.sh through it without a declared duration; unrelated to the build.
- note: undeclared gates lose one default need of room (one at a time on capacity 6), as the builder reported and CHANGELOG states; this follows the handoff's rule.

## T-0878: fanout land keeps a committed skips.md tracked in the closed ticket folder (2026-11-20)

- note: the leftover untracked `docs/work/<NNNN>-<slug>/skips.md` after `lanes.py finish` is not fixed here; the builder says it comes from `lanes.py` carry_records (lanes.py:1500-1511), not the fanout land close path. It is a candidate for a new ticket.

## T-0872: Landing a ticketless lane with `lanes.py finish --no-ticket` can never commit conflict markers, resolves confl (2026-11-20)

- decide: plugins/sdlc/scripts/lanes.py:1639: the marker guard covers `finish --no-ticket` only; ticketed `finish` and `fanout.py land` are unchanged, which matches the Non-goals reading. The builder flagged it as an open question.
- decide: plugins/sdlc/scripts/lanes.py:1818: `lane_regenerate` and `lane_after_land` run through `sh`, while `land_gate` runs through `bash -c`; documented in the Finish section, so decide: whether to unify.

## T-0873: `lanes.py status` answers 'is anything stuck or about to collide' for every open lane in one table (2026-11-20)

- note: plugins/sdlc/scripts/lanes.py case_status: the docstring says "a commits it twice-ahead"; the case commits keep.txt and a2.txt (two commits), so it reads fine, no change needed.
- note: no em dashes in the added lines (checked with grep on the diff).

## T-0877: A session agent that calls sdlc scripts from an older cached version is told so, and refused for state-changin (2026-11-20)

- note: messages.py count/read/ack/wait are not in READ_ONLY, so a stale `messages.py count` refuses with exit 2; this matches the ticket's fixed read-only set, and the builder reported a related follow-up on the messages-run.py launcher (plugins/sdlc/scripts/messages.py:3845).

## T-0874: The lead can claim paths for one lane, and every lane sees who owns a path before it creates or changes it (2026-11-20)

- note: plugins/sdlc/scripts/lanes.py store shape is `{glob: [{lane, path, mode, at}]}`, not the handoff's `{glob: {lane, mode, at}}`; the builder reported why (two append claims on one glob must both survive), and no criterion pins the shape.
- note: the diff adds no commit-time enforcement (CHANGELOG states claims are advisory), matching the Constraint.

## T-0875: A lane cannot land or mark ready a change to a path another lane owns, and a user can wire the same check as a (2026-11-20)

- note: plugins/sdlc/scripts/lanes.py `claims_stop` skips the check when the lane tree is clean and its branch is already in into, so a rerun after the land does not recheck; matches the docstring.

## T-0882: design: import the 11 designer agents from the MacBook (2026-11-24)

- note: plugins/design/.codex-plugin/plugin.json and .claude-plugin/plugin.json descriptions match each other (parity kept); the Codex one says "(Claude Code only)" for agents, which is accurate.

## T-0883: ui-colors: family anchors, role-name checks, one bright-hue verdict, families.mjs (2026-11-25)

- note: the author's reported digest failure (`neutrals: default run byte-identical to the recorded digest`) did not reproduce here, on the lane or on main.

## T-0888: ui-geometry: an unknown --preset fails with a raw ENOENT (2026-11-25)

- note: redck.py deviations printed no process deviation lines; no (red) criteria in the handoff.

## T-0886: ui-colors: warm text steps 11 and 12 read brown at the default targets (2026-11-25)

- note: docs/work/0886-ui-colors-warm-text-brown/handoff.md Context lists default orange 11 `#842c00`, 12 `#270600`; the current generator gives `#7e3b00`, `#502200`, which the doc records correctly.

## T-0884: ui-colors: step 10 of a cusp-bright solid barely changes in dark (2026-11-25)

- note: `references/system.md` still says "Then 74 negative controls" in the check.mjs section while the run reports 136 controls; the count was stale before this change (not introduced here).

## T-0885: ui-colors: bundle the full Radix scales and add compare radix (2026-11-25)

- note: contrast modes (light-contrast, dark-contrast) do not report ΔE 0 at a pinned step 9 (teal 1.49 and 26.85), because those modes move colours by design. check.mjs pins only light and dark (extraModes: false), so this is untested but consistent with the doc's "reported only" scope.

## T-0889: ui-colors: P3 that uses P3 (anchor p3 option, usage report, families --from-p3) (2026-11-25)

- note: docs/reports/2026-11-24-ui-colors-radix-match.md records an open decision, whether the `effectively sRGB` warning should count visible swatches (ΔE over 2) instead of all swatches outside sRGB. With the plain count, the user's own request never warns.

## T-0890: ui-colors: a pinned step 9 drifts in the contrast modes (2026-11-26)

- note: plugins/design/skills/ui-colors/references/system.md:494 says "Then 74 negative controls" while check.mjs now runs 150; stale before this build (it adds two controls), not introduced here.
- note: the dark-contrast fix lands orange lighter (`#ffa16e`, ΔE 12.86), not brown; it stays above the "within ΔE 10" bar so the move is recorded, which the criterion allows.

## T-0891: Skill descriptions break claude.ai limits: angle brackets and over 1024 chars (2026-11-27)

- note: plugins/sdlc/skills/build/SKILL.md:4 and run-plan/SKILL.md `argument-hint` still hold `<...>`; the claude.ai panel only flagged `description`, and the new gate checks only `description`.

## T-0892: ui-colors: named-color DTCG reference from CSS colors or the Encycolorpedia API (2026-11-27)

- note: plugins/design/skills/ui-colors/SKILL.md:89 the paragraph trim is unrelated to named colors (likely to stay under the SKILL.md size limit); harmless but unlisted in the handoff.
- note: the live API fetch path (`fromApi` request branch in named.mjs) was not exercised, since the URL is fixed and the criteria forbid a network call in check.mjs; the cache and no-token paths were observed.

## T-0893: ui-colors: opt-in re-base of accent ramps on an anchored page colour (2026-11-27)

- note: plugins/design/skills/ui-colors/SKILL.md:60 dropped "Light and dark are generated separately, never inverted" from the Defaults paragraph to stay under the size limit. The invariant remains at SKILL.md:32 (checked in the base too), so no invariant is lost.
- decide: with pageTint and an ink anchor, `dim` takes the anchored dark page's tone and comes out like `dark` (the solo report flags this; the system.md text says it overrides dim's 14). The conductor decides whether that matters.
- note: pageTint overrides an explicit `toneMax` or `darkTone` (documented in system.md), and a light page under tone 84 exits 1, as that toneMax does without the key.

## T-0895: sdlc:ask asks in rounds of 4, up to 20 questions per turn (2026-11-27)

- note: check.sh --changed is vacuous on an uncommitted tree ("nothing to check (base HEAD)"); check.py was run directly instead.

## T-0894: ui-colors: pageTint with an ink anchor collapses dim onto dark (2026-11-27)

- note: `references/system.md` line 366 now says dim's page is the ink's dark page lifted to dim's tone at the same OKLCH hue and chroma, and the sentence about "dim's 14" being overridden is gone, as the constraint required.

## T-0896: ui-colors: families.mjs manifest gains pairings and per-step data (2026-11-28)

- note: redck.py deviations printed no process deviation lines; the ticket has no (red) criteria.

## T-0897: Import brand-design 0.11.9 as the fifth plugin (2026-12-02)

- decide: plugins/brand-design/.gitattributes:2: note: unlisted repo-only file, accepted as a disclosed way to meet the `git diff --check` criterion without touching verbatim content.
- decide: docs/references/plugin-compatibility.md: note: the builder's validation evidence (catalog-removal control exit 1, 15 selftests, 36 validator errors) matches my own runs.

## T-0898: Import rsi 0.2.8 from adia-harness as the sixth plugin (2026-12-02)

- note: `plugins/rsi/.claude-plugin/plugin.json:3` and `plugins/rsi/.codex-plugin/plugin.json` `interface.displayName` still say "Adia RSI", and the Claude manifest `repository` still points at `adiahealth/adia-harness`. Neither is excluded by criterion 2 and both are recorded in `plugins/rsi/AGENTS.md`; the owner may want to decide whether to rename.
- decide: the `SubagentStop` hook (`plugins/rsi/scripts/validate.py hook`) blocks every non-council sub-agent return once rsi is enabled (reproduced: 17 blocks in my run), which will disturb sdlc roles in any session with rsi installed. The import keeps source verbatim and documents it; a follow-up ticket to scope it as `deny_lateral.py` is (source `#529`) is worth filing.

## T-0899: rsi: SubagentStop validate hook blocks every sub-agent outside a council run (2026-12-02)

- note: plugins/rsi/scripts/validate.py:556-563 attribution via the `phase2/spawns` marker stays true for the rest of a run (documented limitation in deny_lateral.py), so a non-participant that stops during a live council run with no `agent_type` field would still be validated; council behavior is otherwise unchanged as the ticket requires.

## T-0900: brand-design: make-council and make-critic checker steps work without the harness plugin (2026-12-02)

- note: `plugins/brand-design/skills/make-critic/SKILL.md:116` is now a long unwrapped line (the Run modes sentence runs past the surrounding ~100-column wrap); cosmetic only.

## T-0901: Codex live check of brand-design and rsi (2026-12-02)

- note: `python3 scripts/check-packaging.py` also passes on the built tree.
- note: `plugins/rsi/AGENTS.md` still states its hooks are Claude only; the solo report files this as a follow-up (hook discovery by convention), not fixed here per the Non-goals.

## T-0903: brand-design: brand-corpus MCP does not start under Codex (2026-12-02)

- fix-now: `T-0903-t0903:README.md:11` still says "the `brand-corpus` MCP (Claude Code only)", and the builder fixed the same phrase in `.claude-plugin/marketplace.json`. Update it to match the new host scope.
- note: `T-0903-t0903:CHANGELOG.md:17` says the MCP is Claude Code only. That is a historical entry and the ticket forbids CHANGELOG edits, so leave it.
- note: Whether Claude Code still launches the MCP is [U], unchanged by construction, because `.mcp.json` and the Claude manifest have no diff. I did not run a fresh Claude session.
- note: I read the live Codex logs but did not rerun Codex, to avoid touching the shared `~/.codex`. I reran only the server over stdio.

## T-0902: Design one council engine from council-rules and rsi Council (2026-12-02)

- note: `docs/specs/AGENTS.md:5-14` was edited. This is the managed index, kept current by onboarding tooling, but the handoff did not list it. Decide whether the constraint should name it.
- fix-now: `docs/specs/council/engine.md:130` says "plus the two model-only rsi skills", but the lines it cites (`council-review/SKILL.md:14`, `check-brand-council/SKILL.md:13`) show `disable-model-invocation: false`. That means model-invocable, not model-only. `council-protocol` is also false at `SKILL.md:13` and is not counted. The sentence is confusing and its count is probably wrong.

## T-0904: rsi: Codex loads hooks/hooks.json that the docs and check-packaging call Claude-only (2026-12-02)

- note: `plugins/rsi/README.md:121` and `plugins/rsi/README.md:157` and the `deny_framer_fetch.py:4` docstring still name `hooks/hooks.json`; recorded in AGENTS.md as read-as `adapters/claude/hooks.json`, so no change needed now.
- decide: the solo report names two follow-ups, dev-tools `references/codex.md` and `validate_cross_harness.py` (say Codex discovers root `hooks.json` and cannot resolve `${CLAUDE_PLUGIN_ROOT}`, which Codex 0.166.0 contradicts live), and `docs/specs/doc-standards/plugins.md:21` naming only sdlc's hooks path. They belong in new tickets.
- note: the Claude hooks firing live was not exercised beyond manifest and loader debug lines (`09-claude-live-hooks.log`); the move is a pure rename, so this is adequate.

## T-0905: Record the council decisions: two separate engines, this repo canonical, brand-judge on fable/medium (2026-12-02)

- decide: plugins/brand-design/README.md:97: version-history line still says "brand-judge -> sonnet+high"; it is dated history in a verbatim file and the handoff bars the edit, so leave it, or record it with `decide:` if a reader could take it as current.
- decide: No `(red)` criteria in the handoff; `redck.py deviations` printed no process deviation.

## T-0906: Live routing probe: which council skill Claude Code picks for council-shaped asks (2026-12-02)

- note: the report says the logs are "in the main checkout", but they sit in this lane's artifacts dir; same relative path, harmless.

## T-0907: dev-tools: codex.md says Codex cannot expand CLAUDE_PLUGIN_ROOT and discovers only root hooks.json (2026-12-02)

- note: `--selftest` is not accepted (only bare `selftest`); pre-existing usage, unchanged.

## T-0909: brand-design: drop dead agent frontmatter from critic persona files and the persona template (2026-12-02)

- note: plugins/brand-design/skills/make-council/references/roster-and-chair-wiring.md:42 keeps front matter guidance for real agent files, correctly out of scope per replan 1.

## T-0910: brand-design: check-brand-council runs one named critic for 'What would Luke S think?' (2026-12-02)

- note: plugins/brand-design/skills/check-brand-council/SKILL.md is 18,087 bytes (`wc -c`), builder reports 17,899 characters; the packaging check passes, but headroom under the 18,000 limit is about 100 characters, so the next edit there needs trimming.
- note: plugins/brand-design/skills/check-brand-council/SKILL.md description has one over-long line (the "NOT rubric scoring" line), cosmetic only.
- note: the `--deliberate` refusal and unknown-handle paths are documented but not live-sampled (builder disclosed this); no criterion requires it.

## T-0908: sdlc session agents talk in the nonoun-author format, from one checked source (2026-12-02)

- decide: plugins/sdlc/scripts/reply_lint.py:48 keeps its own tuple of the 20 anchors, and line 17 names `docs/references/visual-anchors.md` as their home. The tuple equals the block's set today, and no check ties it to the block.
- decide: plugins/sdlc/output-styles/sdlc-feed.md:20 is the nearest rule left for two lines the build dropped from the style and the agents: "Never narrate what you are about to do ... or what you are not doing" and "One status line per item". Rule 9 covers preamble only. `git grep` over all tracked files finds neither line any more.

## T-0911: sdlc: talk block restores two dropped rules; reply_lint.py reads its anchor set (2026-12-02)

- note: `reply_lint.py` exits 2 at import time when the talk block is unreadable, so any importer (`parse_replies`, `score_reply`) gets `sys.exit(2)` instead of an exception. `grep` found no importer in plugins, scripts or `.claude`.

## T-0915: brand-design: file-brand records which kit authored every stamped output (2026-12-02)

- note: redck.py deviations printed no `red-checkpoint` line, so no process deviation applies.

## T-0912: context: council-system skill for authoring council systems (roles, rules, protocols, workflows, rosters) (2026-12-02)

- fix-now: docs/specs/systems/taxonomy.md:61 still calls `context:council-system` "planned"; the skill now exists.
- fix-now: plugins/context/HARNESS-NOTES.md:3 says "Six skills"; the AGENTS.md table now lists nine (stale before this build too).
- fix-now: plugins/context/skills/council-system/SKILL.md:132 requires a dissent record when a run closes at a cap; references/protocol.md:90 says `capped` or `split`. The two should agree.
- fix-now: plugins/context/skills/council-system/references/enforcement.md:7 says "no check in the last column", but that table's last column is "Typical home" (the check is column 3) and the template matrix at templates/COUNCIL.md:54 ends in "Failure mode".
- note: plugins/context/skills/council-system/SKILL.md:32 calls templates/roster.json "A blank roster"; the file is a filled API design review example with five seats.
- decide: plugins/context/skills/council-system/SKILL.md:185 to 188 (Workflows) gives no condition for having or skipping an entry point, and "when to choose" coverage is uneven elsewhere (the three moderator forms at L85, validator and tool denial at L141-142). The Intent asks for it per option; the criterion does not.
- decide: plugins/context/AGENTS.md:14 says "names no other council plugin"; it names neither plugin, but the user decision was that the two councils are never referenced.
- note: .sdlc/runtime/tasks/0912-council-system-skill/0912-solo-L3.md:14 gives the transcript path under the main checkout; that file is byte-identical to the artifacts-dir copy, and both predate the final SKILL.md edit.
- note: `redck.py deviations` printed no line and the handoff has no `(red)` criterion, so no process deviation applies.

## T-0913: Design the Full ICM folder-context migration: readers, writers, CONTEXT.md shape, upgrade path, ticket split (2026-12-02)

- note: `docs/specs/repo-onboarding/icm-layout.md:203` says `.sdlc/messages/` has 10 tracked files, but `git ls-files .sdlc/messages` lists 9.
- note: `docs/specs/repo-onboarding/icm-layout.md:202` says 725 tracked handoffs carry `router: .sdlc/AGENTS.md`. `git grep -l` over `*.md` finds 722, or 714 outside `docs/reports`. The "10 open" figure was not re-derived. These are approximate and do not change the cost conclusion.
- note: The probe fixture sits in the main checkout's git-ignored runtime folder, and the logged paths point there. The files are present under the lane tree's task folder, so the doc's relative citations resolve.

## T-0916: context: corpus-kit, a kit-authoring skill for plugins that build and manage a corpus (2026-12-02)

- decide: plugins/context/skills/corpus-kit/SKILL.md:82 asks for the kit's authorship line ("authored with `context:corpus-kit`"), as do :39 and :54, yet both live plans on the final text (`behave-2.result.md` and my rerun) omit it; the handoff Context wants a guided kit to record which skill authored it.
- decide: docs/specs/systems/taxonomy.md:84 the `context` row still says "authoring skills" and :81 says "domain skills", the level names section 4 replaced with System and Knowledge; `docs/README.md:12` also says "authoring skills".
- note: plugins/context/skills/corpus-kit/SKILL.md:3 the description is 1021 of 1024 characters, so the next wording change can trip check-packaging.

## T-0914: context: context-system and icm-architect state one Full ICM folder-context rule (2026-12-02)

- note: `redck.py deviations` printed no process deviation lines.
- note: The Full ICM text covers all required points: one root entry, a `CONTEXT.md` per working and hub folder, no nested entry files, the plugin-root exception, and why route rows are needed (Claude Code never loads a nested `CONTEXT.md`; Codex loads only the `AGENTS.md` chain), entry-files.md:48-67.
- note: The em dashes in the diff's added lines (icm-architect SKILL.md principle 2, core.md:68, forms.md Defining moves, forms.md tree comment) are carried over from upstream lines. The new entry-files.md text adds none.

## T-0927: ICM T11: Rename skill-internal AGENTS.md notes to CONTEXT.md (2026-12-02)

- note: plugins/sdlc/scripts/check.sh --changed printed "nothing to check (base HEAD)" because the build is staged, not committed, so that gate selected no checks for this diff.
- note: plugins/context/skills/context-fog-of-war/updates-log/20261016-open-items/changelog.md:10 still names updates-log/AGENTS.md; it is a write-once past record, left as is.

## T-0917: ICM T1: docs_check and entry tuples dual-read CONTEXT.md (2026-12-02)

- note: `plugins/sdlc/scripts/docs_check.py` `TOP_FILES` is removed (replaced by a per-run `top_files`). `git grep TOP_FILES` over plugins and scripts finds no remaining reader.

## T-0918: ICM T2: onboard check reads CONTEXT.md (2026-12-02)

- note: `plugins/sdlc/scripts/onboard.py` gate_entry_resolver `good` dict has one very long line (the `ctx/CONTEXT.md`/`mixed/...` entries); cosmetic only.

## T-0919: ICM T3: Skill routes, lane owners, Read first and lane guidance accept CONTEXT.md (2026-12-02)

- note: `git grep agents_files` shows one dependent outside steps.py, `plugins/sdlc/scripts/onboard.py:1277` (`route_warnings`), which now also scans `CONTEXT.md`. The design lists it under T3. The `check.sh --changed` run covers it and passed.

## T-0922: ICM T6: tickets.py writes the work root's CONTEXT.md when declared (2026-12-02)

- note: plugins/sdlc/scripts/tickets.py:3209 the `router_problems` docstring line is over 120 columns; cosmetic only.
- note: a second mutation (removing the `if name == 'AGENTS.md'` stub guard) was started but stopped when it ran slowly, so that guard's bite is not observed; the first control and the `router_problems == []` assertion cover the declared-form behavior.

## T-0920: ICM T4: onboard writes CONTEXT.md in a declared repo; v2 folder-contract template set (2026-12-02)

- decide: `plugins/sdlc/scripts/onboard.py:810` in a declared repo `docs/CONTEXT.md` links a home that has a `README.md` to that README (observed `- [guides/](guides/README.md)`), so `docs/guides/CONTEXT.md` has no link from the top hub. `docs/references/layered-context-pattern.md:55` now states this, but `docs/specs/repo-onboarding/design.md:84` still lists "each hub's Contents linking its children" as a way in. Raised at attempt 1; T-0921 does not cover it.
- note: `plugins/sdlc/scripts/onboard.py:1308` a 1.0.21 tree whose `docs/layout.md` gains `## Folder contracts` by hand: `setup --yes` without `--init` restamps the root block v2 before `docs/CONTEXT.md` exists (`check` then prints `missing docs/CONTEXT.md` and `broken-link AGENTS.md: docs/CONTEXT.md`); `setup --init` creates the four `CONTEXT.md` beside the kept v1 pairs, deletes nothing, and `check` exits 0. Re-observed on this build.
- note: `docs/references/sdlc-internals.md:119` still says `onboard.py check` points to `steps.py routes` "when an AGENTS.md names a repo skill"; since this build the warning also fires for a `CONTEXT.md` and names the file.

## T-0925: ICM T9: Rename the .sdlc router to .sdlc/CONTEXT.md with a forwarding AGENTS.md (2026-12-02)

- fix-now: plugins/sdlc/skills/handoff-format/SKILL.md:104 the front matter example still reads `router: .sdlc/AGENTS.md   # stamped by new` with no word on the declared form; the file is at 17999 of 18000 characters, so the edit needs a trim elsewhere.
- decide: plugins/sdlc/scripts/onboard.py:445 the shipped root block says "The `.sdlc/AGENTS.md` Folder layout lists what may sit at the top"; in a declared repo that file is the forwarder and the Folder layout section is in `.sdlc/CONTEXT.md`. It still resolves through the forwarder link; changing it bumps a template set.
- decide: plugins/sdlc/scripts/tickets.py:7075 on the switch to declared, hand-written text in `.sdlc/AGENTS.md` stays in the forwarder and is not carried into `.sdlc/CONTEXT.md` (observed). This repo's `.sdlc/AGENTS.md` has hand text that T8 lists as a referrer, so T8 or the maintainer decides whether it moves.
- note: plugins/sdlc/scripts/tickets.py:3269 declaring folder contracts makes `tickets.py check` exit 1 (`CONTEXT.md: router block missing`, `AGENTS.md: forwarder block stale`, `by-hand.md: router block stale`) until one `tickets.py roadmap` or another writer command runs; observed in all four declared fixtures. T8's `tickets.py check` clean needs that run after the migration writes the layout line.
- decide: plugins/sdlc/scripts/tickets.py:3086 under `layout: topics` in a declared repo the legacy `.sdlc/work/` and `.sdlc/notes/` `AGENTS.md` and `CLAUDE.md` pairs stay on disk with their old managed blocks and are no longer checked (observed: both forms present, `check` rc 0). Nothing removes them, since `migrate-context` covers `docs/`.
- note: plugins/sdlc/scripts/tickets.py:964 `CONTEXT.md` is now allowed at the top of `.sdlc` in an undeclared repo too (`ROOT_ALLOWED`, `TOP_ALLOWED`, `SDLC_LOOSE_MD`), while the undeclared router text does not list it.
- note: docs/references/sdlc-internals.md:196 and plugins/sdlc/scripts/wtroot.py:331 still say roles read `.sdlc/AGENTS.md`; true for an undeclared repo, and through the forwarder for a declared one.

## T-0929: onboard: a declared docs/CONTEXT.md links each home's CONTEXT.md, not its README (2026-12-02)

- note: red-checkpoint deviation check printed no `process deviation:` lines; no `(red)` criteria in the handoff.

## T-0926: ICM T10: Move the mailbox protocol and the supervisor pair to CONTEXT.md with a forwarder (2026-12-02)

- decide: plugins/sdlc/scripts/messages.py:876 `protocol_of` follows the declaration, not the files on disk. In a repo declared after its mailbox exists, an `expire` no-reply notice (`messages.py:1366`) is stamped `.sdlc/messages/CONTEXT.md` before any send, reply or roadmap has written that file. Observed: the notice in `new/alice/` held `protocol: .sdlc/messages/CONTEXT.md` while `ls .sdlc/messages/CONTEXT.md` said no such file. By code, not by a watcher run, the wake prompt at `plugins/sdlc/scripts/supervisor.py:1110` names the same missing file in that window. The next send or reply closes it.
- decide: plugins/sdlc/scripts/messages.py:621 a reader one release back refuses a `CONTEXT.md`-stamped message, and its `list` then fails for the whole mailbox (observed: pre-build `messages.py list` on the declared mailbox printed `protocol is not .sdlc/messages/AGENTS.md`). The design's skew rule (docs/specs/repo-onboarding/icm-layout.md:173) asks only for the dual-read release (T1 to T3), which does not read the new value, so a shared mailbox needs every host on this release before the repo is declared.
- note: plugins/sdlc/skills/agent/SKILL.md:31 and plugins/sdlc/scripts/tickets.py:2933 still name `messages/AGENTS.md`; in a declared repo that path is the forwarder, so both resolve (tickets.py belongs to T-0930).
- note: plugins/sdlc/scripts/supervisor.py:384 a legacy `.sdlc/supervisor/` pair in a repo that becomes declared is kept and no longer refreshed, with no forwarder (the design names a forwarder for the mailbox only), so the old `AGENTS.md` goes stale beside `CONTEXT.md`.
- note: .sdlc/runtime/tasks/0926-icm-t10-move-the-mailbox-protocol-and-the-superv/0926-solo-L3.dispatch.json:1 the artifacts dir held no builder or solo result file, so this verdict rests on the diff against base 249242a1 and the runs above; `redck.py deviations` printed nothing.

## T-0921: ICM T5: onboard.py migrate-context (copy, verify, remove) (2026-12-02)

- decide: plugins/sdlc/scripts/onboard.py:1962 with a hand-edited root block, `migrate-context --apply` exits 0, declares the layout and removes `docs/AGENTS.md`, but leaves the v1 root block (stderr `edited AGENTS.md: the managed block was edited by hand; left unchanged`). `check` then exits 1 with `edited AGENTS.md` and `broken-link AGENTS.md: docs/AGENTS.md`. It already exited 1 (`edited AGENTS.md`) before the run. Decide whether apply should refuse up front or exit 1 here.
- decide: plugins/sdlc/scripts/onboard.py:1825 a `CLAUDE.md` that is a symbolic link to `AGENTS.md` is left dangling after the move, with no line in the plan or on stderr, and `check` stops reporting it (observed: apply rc 0, link target gone, check rc 0).
- fix-now: plugins/sdlc/scripts/onboard.py:3389 the gate asserts the kept text of `docs/guides/CLAUDE.md` but not the stderr line `kept docs/guides/CLAUDE.md: it holds other text; removed only its @AGENTS.md import` (design step 4, Remove: "and is reported"); the CLI run printed it, so one assertion closes this.
- note: plugins/sdlc/scripts/onboard.py:1687 `_verify` accepts a link to another folder's `CONTEXT.md` in place of any old link into that folder, which is looser than the design's "every link target in the old file is linked in the new one". Hand-written links stay covered by the hash check, so only old block links take this path.
- note: plugins/sdlc/scripts/onboard.py:1213 a v1 repo whose `docs/layout.md` was deleted still gets the hint, but the named command exits 1 with `docs/layout.md is missing; run onboard.py setup --init first` (check already exits 1 there).
- note: plugins/sdlc/scripts/onboard.py:1895 the dry run prints the carried text as a byte count and a hash, not the text; design step 3 says "the hand-written bytes to carry".
- decide: plugins/sdlc/scripts/onboard.py:1518 `DUAL_READ_AFTER = '1.2.0'` is hard-coded; confirm the minimum-version wording at release (the builder's open item).
- decide: plugins/sdlc/scripts/onboard.py:1953 on this repo the dry run lists 14 Markdown referrers that `--rewrite-refs` would rewrite; the builder reports they include CHANGELOG.md release entries and spec prose that describes v1 paths. T8 should review that diff.

## T-0923: ICM T7: Standing authorization and onboard skill text (2026-12-02)

- note: plugins/sdlc/skills/onboard/SKILL.md:27 adds a bullet that describes `--init` writing the v2 folder-contract set. This is in T7's file scope (the design row cites the SKILL.md description and rule), but it describes T4-era writer behavior. Confirm that behavior has landed before this release ships.
- note: when the build is committed, `check.sh --changed` with no base checks nothing. To make that criterion meaningful, name the base sha in it.

## T-0930: Declared repos: carry .sdlc router hand text, fix stale router mentions (2026-12-02)

- note: the handoff-format `roadmap.md` and `notes.md` lines lost "never hand-edited" and "never a ticket" to make room under the 18000-character cap (plugins/sdlc/skills/handoff-format/SKILL.md:40-41); an accepted trade the ticket allowed.

## T-0931: migrate-context: edited root block, symlinked CLAUDE.md, kept-stub report (2026-12-02)

- note: the case 3 gate asserts the exact `kept docs/guides/CLAUDE.md: ...` stderr line, as the handoff's Expected asks.
- note: the `legacy-bytes` and undeclared-repo gates still pass in the selftest, so undeclared repos keep their 1.0.21 bytes.

## T-0932: onboard.py reads the folder-contracts declaration through roots.py (2026-12-02)

- note: plugins/sdlc/scripts/onboard.py:391 `declared(layout)` still tests `CONTRACT in layout.contracts`; the declaration comes from roots via `_parse_layout_text`, so it is one reader, but the criterion wording "onboard.declared calls it" holds only indirectly.

## T-0933: migrate-context minimum names the writer release, not 1.2.0 (2026-12-02)

- note: plugins/sdlc/scripts/onboard.py:1522 MIN_VERSION_LINE still says "whose readers accept CONTEXT.md", which undersells the router and mailbox reason now in the comment.

## T-0934: brand-design: a stamp records the corpus stage it was taken at (2026-12-03)

- fix-now: `.claude/agents/brand-liaison.md`, `.claude/scripts/`, `.claude/skills/`, `.mcp.json` (lane root): stray untracked project-stamp output from a builder run; delete them before the lane is committed or landed so they do not ship.
- note: `bash plugins/sdlc/scripts/check.sh --changed` selects no jobs for plugins/brand-design paths, so criterion 3's check.sh clause cannot go red here; the selftest and packaging check carry the real coverage.

## T-0937: brand-design: a corpus records its layout and kit version (2026-12-03)

- note: `plugins/brand-design/skills/brand-corpus/references/corpus-architecture.md:196` adds a `00-meta` layer name next to the existing `00-sources` layer, but the "The layers, in full" section still lists only `00-sources`. The maintainer decision named `00-meta`, so this is not a defect.
- note: `redck.py deviations` printed no process deviations; the criteria carry no `(red)` marker.

## T-0935: brand-design: name the layers that never leave the maintainer face (2026-12-03)

- note: `check.sh --changed` selected no jobs, so exit 0 there is vacuous for this diff; the real evidence is the selftest and packaging check.

## T-0939: brand-design: the corpus MCP never serves the private layers (2026-12-03)

- note: brand_corpus_mcp.py `_is_private` now lowercases the name, so brand_stamp.py also skips `.NAME-MAP.md` style names (stricter than before, consistent with the intent).

## T-0938: lanes.py finish: refuse to land files outside the ticket's scope at the repo root (2026-12-03)

- decide: plugins/sdlc/scripts/lanes.py:1504-1512: the `--no-ticket` (ticketless) finish path returns before the new guard, so a live lane can still land stray host-loaded root files; the ticket scope (handoff scope lines) does not cover it.
- decide: plugins/sdlc/scripts/lanes.py:1370: a path counts as named when the handoff mentions it anywhere, including a Repro or Context line, so a handoff that merely quotes `.mcp.json` as an example would permit it; matches the stated "unless the handoff lists it" rule.

## T-0936: brand-design: an upgrade command for a corpus on an older layout (2026-12-03)

- decide: plugins/brand-design/scripts/corpus_upgrade.py:436 the real run needs `--apply`, and a run with no flag is a dry run, as in `corpus_migrate.py`. The handoff names only `--dry-run`; the builder flagged this, and the maintainer may want the real run as the default.
- decide: plugins/brand-design/scripts/corpus_upgrade.py:228 an `os.remove` failure in the removal phase is not caught. The run ends in a traceback with some originals removed and the manifest still on the old layout, and a re-run refuses (`the upgrade would write 09-review/audit-q2.md, which already exists or is planned twice`), so recovery is by hand. No bytes are lost, and no shipped step moves files yet.
- note: plugins/brand-design/scripts/corpus_upgrade.py:223 the cleanup after a failed verify also removes an empty target directory that existed before the run (`09-review/` in the probe), so the corpus is not exactly as it was in that case.
- note: plugins/brand-design/scripts/corpus_upgrade.py:377 the selftest cannot tell "manifest last" from "manifest written between verify and removal": that mutation stays green. The built order was confirmed by the trace only.
- note: plugins/brand-design/scripts/corpus_upgrade.py:110 for a folder corpus with no manifest, `corpus_migrate.detect` counts `08-evaluation/.name-map.md` as a layer asset when it works out the convention, and stats it (name and stat, never opened), which is slightly short of the docstring's "never listed".
- note: plugins/sdlc/scripts/check.sh:14 `--changed` selects no job for brand-design paths, so that gate cannot go red for this diff.

## T-0940: corpus_upgrade.py: a failed removal stops cleanly and a rerun resumes (2026-12-03)

- note: plugins/brand-design/scripts/corpus_upgrade.py:154 the resume rule now accepts a destination that is byte-identical to its source, which relaxes the T-0936 "planned path exists" refusal for that case.

## T-0924: ICM T8: Migrate this repo's docs/ (2026-12-03)

- decide: docs/goals/CONTEXT.md:10 the v2 Contents block repeats the hand list at lines 7 to 9, and docs/kpi/CONTEXT.md:12 does the same; in docs/other/CONTEXT.md:12 it repeats the legacy `sdlc-lite:managed` block at lines 5 to 11. Replan 1 left these out. Trim them?
- decide: docs/work/CONTEXT.md:1 a legacy `sdlc-lite:managed` block (lines 1 to 7) still stands above the generated one, with stale stage counts (`done 777` at line 6, `done 902` at line 13). It is the same kind of block replan 1 removed from `.sdlc/by-hand.md`. Remove it?
- note: docs/specs/doc-standards/CONTEXT.md:6 the hand line for `plugins.md` now sits above the block, after an extra blank line at 5, and the v2 block lists `plugins.md` too, so the hand line repeats it.
- note: docs/work/0924-icm-t8-migrate-this-repo-s-docs/handoff.md:44 in the Claude Code shell `grep` is a function that runs ugrep 7.8.4, and `grep -v -E ... >/dev/null` returned 1 on input with selected lines, so the negated span with grep's stdout discarded exited 0 on a tree that printed `missing`. As written, and under `command grep`, the span exits 1 there. Run it as written.
- note: docs/work/0924-icm-t8-migrate-this-repo-s-docs/handoff.md:1 `tickets.py check` warns that T-0924 is open while commit 492639fd on origin/main starts with `T-0924:` and suggests closing it as delivered. That commit is `T-0924: record the post-T-0931 dry run`, a handoff edit, not this build.
- decide: .sdlc/CONTEXT.md:74 the hand line names `plugins/sdlc-lite/scripts/run.sh` and `plugins/sdlc-lite/adapters/codex/models.json`, and no `plugins/sdlc-lite` folder exists (the plugin is `plugins/sdlc`). The path predates this build, which changed only the evals link on that line. Fix the path?

## T-0943: docs: drop hand lists the generated Contents now repeat (2026-12-04)

- note: docs/other/CONTEXT.md:5 the removed block was a legacy `sdlc-lite:managed` v1 block, not hand text; removing it is in the spirit of the Goal and the v2 managed block is untouched.

## T-0946: Rename the marketplace and repo to nonoun-work (2026-12-04)

- note: this build has no builder report (solo lane), so I took no claims from one and checked the diff and criteria directly.
- note: the diff has one added line containing an em dash (the mermaid paragraph in a README or doc, old and new line identical apart from the rename). It is a pre-existing em dash, so the rename did not introduce it.
