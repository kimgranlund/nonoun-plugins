---
doc-type: adr
id: adr-0007-claude-native-skills-tree-rsi
status: accepted
date: 2026-09-03
owner: rsi
dri: Kim
decision-refs: ticket-411, adr-0006-claude-native-skills-tree
supersedes: null
scope: app
audience: human, planner, builder, reviewer
---
# adr-0007-claude-native-skills-tree-rsi

## Context

adr-0006-claude-native-skills-tree ruled that `plugins/sdlc/skills/<name>/SKILL.md` becomes that
plugin's one Claude-native source of record, retiring the `adapters/claude/skills/<name>/SKILL.md`
body-twin convention `author-cross-harness-plugins` otherwise teaches: the two Claude-only
invocation dials (`disable-model-invocation`, `user-invocable`, plus `argument-hint` where
declared) fold directly into the shared root frontmatter instead of living on a byte-identical
body copy. adr-0006 explicitly scoped itself to `plugins/sdlc/` only, naming `plugins/research/`
and `plugins/rsi/` as separate follow-up rulings (tracked as ticket #410 and this ticket, #411),
not a decision already made for them.

Verified rsi's own actual tree state before ruling (never assumed to match sdlc's shape): every
one of rsi's six skills (`stance-catalog`, `council-convene`, `council-frame`, `council-review`,
`council-solve`, `council-protocol`) had a root `plugins/rsi/skills/<name>/SKILL.md` carrying
`species`/`tier`/`cadence`, and a body-identical `plugins/rsi/adapters/claude/skills/<name>/SKILL.md`
twin carrying `disable-model-invocation`/`user-invocable`/`argument-hint` (not uniform per skill,
each one checked individually) instead. A full diff confirmed every pair's body byte-identical,
frontmatter-only divergence, the exact shape adr-0006 found for sdlc pre-migration.
`plugins/rsi/adapters/` held nothing besides `claude/skills/`.

`check_residency.py`'s `adapter_root_twin` negative control (adr-0006 (d)) is a path-shape check,
not hardcoded to sdlc; run directly against `plugins/rsi` before this migration it already FAILed
clean on the 6 adapter SKILL.md files by name. `make_inventory.py`'s `collect_skills()` fallback
(adr-0006 (e)) is generic per `plugin_root`; verified directly against `plugins/rsi` post-migration
it reads the folded dials correctly with zero code change (rsi's skills are not yet included in
the README's own Full inventory section at all -- that section's generator is sdlc-only today,
a separate, larger extension rsi's own ratified design already names as forward work, out of
scope here). `em_dash_sweep.py`'s `STRUCTURAL_DIRS`/`_STRUCTURAL_LITERAL_DIRS` never carried an
rsi-shaped entry (only sdlc's own `report-*` skills, which rsi does not ship).

## Decision

The same ruling adr-0006 made for `plugins/sdlc/` now applies to `plugins/rsi/`, by this ADR's
own independent ruling, citing adr-0006 as precedent rather than silently inheriting its text:

(a) `plugins/rsi/skills/<name>/SKILL.md` is the one Claude-native source of record for all six
rsi skills. Each skill's own adapter-twin invocation dials fold into its own root frontmatter at
the same values; every skill body stays byte-for-byte unchanged.

(b) `plugins/rsi/adapters/claude/skills/` is deleted in full (`git rm -r`), including the now-empty
`adapters/claude` and `adapters` parent directories. `plugins/rsi/hooks.json` and
`plugins/rsi/hooks/hooks.json` are unaffected, a separate convention this ADR does not touch.

(c) `plugins/rsi/.claude-plugin/plugin.json`'s `skills` field moves from
`./adapters/claude/skills/` to `./skills/`, matching adr-0006's own trailing-slash form for sdlc.

(d)-(f) `check_residency.py`'s `adapter_root_twin` negative control, `make_inventory.py`'s
`collect_skills()` fallback, and `em_dash_sweep.py`'s `STRUCTURAL_DIRS`/`_STRUCTURAL_LITERAL_DIRS`
already generalize across any plugin root by design; none needed a code change to cover rsi's
post-migration layout correctly, confirmed by running each directly rather than assumed.

(g) This record is filed under `plugins/rsi/docs/adr/`, a new decision corpus for this plugin
(rsi had none before), rather than under `plugins/sdlc/docs/adr/`: rsi is a peer plugin with its
own PRD/ratified-design/spec corpus already, and its own decisions belong beside them. The id
continues the repo's single ADR sequence (`adr-0007`, the next free number off `origin/main`
after sdlc's own `adr-0001` through `adr-0006`) rather than restarting at `adr-0001` under this
plugin, so an `adr-NNNN` citation stays unambiguous repo-wide regardless of which plugin's docs
tree it physically sits under.

## Consequences

A future rsi skill edit touches exactly one file, no second body to hand-sync. Any external
reference to `plugins/rsi/adapters/claude/skills/<name>/SKILL.md` breaks with no compatibility
shim, the same "loud break, named fix" posture adr-0005 and adr-0006 already established.
`plugins/research/`'s own retirement, if the owner rules the same way, stays tracked separately
(#410), not decided here.

## Alternatives considered

- **Silently copy adr-0006's own text as if it already ruled on rsi.** Rejected: adr-0006's own
  Context explicitly named #410/#411 as separate rulings, not a foregone conclusion; this record
  re-derives the decision against rsi's own actual tree state (verified, not assumed identical).
- **File this as an amendment to `plugins/rsi/docs/ratified-design-rsi.md` instead of a new ADR.**
  Considered: rsi's ratified design carries no existing decision row about the Claude-adapter-twin
  layout to amend (its own `C11` covers cross-harness fallback semantics, a different question),
  so there is no prior row for this to supersede. A fresh ADR fits better than an amendment with
  nothing underneath it.
- **Restart rsi's own ADR sequence at `adr-0001` under `plugins/rsi/docs/adr/`.** Rejected: an
  `adr-0001` already exists under `plugins/sdlc/docs/adr/`; two different files both named
  `adr-0001` would make any bare `adr-0001` citation ambiguous repo-wide. Keeping one flat
  sequence, physically filed under whichever plugin the decision governs, avoids the collision.
