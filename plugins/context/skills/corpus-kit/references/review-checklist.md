# Review checklist

Area 8 of the corpus-kit skill. Walk an existing corpus kit item by item. Mark each item pass, flag or n/a, cite a file and line for every mark (a pass needs evidence as much as a flag), and write the result as a dated review record. Where an item names a check, run it; where it names a search, show the hits.

## 1. Intake

- K1.1 Stated intake. One place (the kit file, its maintenance notes or README) names the subject, maintainers, consumers and private material. Flag when any of the four is only implied.
- K1.2 Private material. The kit names which layers or files never leave the maintainer face, and building or publishing a consumer face is a step someone asks for. Flag a stamp or publish step that runs by default.

## 2. Corpus model

- K2.1 One model, cited. Layers and load order are defined in one skill; other skills cite it. Search the kit for the layer list; flag a second full copy.
- K2.2 Sources retained. A sources layer keeps inputs verbatim, never deletes them, and treats them as data. Flag a procedure that consumes or deletes a source.
- K2.3 One naming convention. A corpus is wholly folder or wholly flat, and a migrate script refuses a mixed one. Run its selftest.
- K2.4 Stages gate writing. Maturity stages have entry and exit criteria, and build procedures check the stage before writing a late-stage artifact.
- K2.5 Per-document provenance. Documents carry `contributors` and `sources`; a provenance check fails a broken trace. Run it on a sample corpus with one broken reference and expect a failure.

## 3. The kit's jobs

- K3.1 Every job has a part. Build, evaluate, export, access and checks each name the skill, agent or script that carries them. Flag a job carried by prose alone.
- K3.2 Dependency closure. Every skill, agent, command or plugin a procedure step names is shipped by the kit, or the same step names a fallback that runs with the kit alone. Search every `SKILL.md`, agent and reference for `plugin:name` references and for agent names; for each hit outside the kit, read the step. Flag a step that stops, or silently skips, when the other plugin is absent. Maintenance notes that admit a step "needs" another plugin are a flag, not a pass. A fallback must keep the step's guarantee wherever the host can: a fresh-context general sub-agent in place of a named checker from another plugin, not a self-review (K3.5).
- K3.3 Entry closure. Every trigger phrase and example request in a description, and every form in an argument hint, reaches a parse or procedure step that accepts it. List each trigger, find the step that accepts it, and run a route test for each (`context-system`). Flag a trigger the parse step would reject, such as a phrase that names one member when the parser accepts only group names.
- K3.4 Checks bite. Every script has a selftest with a negative control, and something (CI, a gate, a documented step) runs it.
- K3.5 Independent evaluation. Makers never grade their own output; evaluation runs in a fresh context or another seat. Self-review is allowed only in a mode with no sub-agents, such as a chat project, and is disclosed there. Flag a self-review fallback in a mode where the host can dispatch a fresh context.

## 4. Result home

- K4.1 Homes named. The kit says which homes it supports (in-repo workspace, agentic repo, chat project) and what each gets.
- K4.2 Two faces apart. For an agentic repo, the maintainer face (entry, contracts, skills, checks) and the consumer face (what others install) are built separately; the consumer face is read-only and versioned by tags.
- K4.3 Self-contained. An agentic repo the kit creates runs with no kit installed: search its generated files for paths into the kit and for the kit's skill names.

## 5. Stamping

- K5.1 Form asked. The stamp skill asks for the form and never defaults; each form's output holds only that form's parts.
- K5.2 Provenance record. Every form writes a record naming the kit, its version, the skill, form and flags, and a date. Stamp each form into a temporary folder and look for the record; then delete it and confirm verify fails. Flag a form with no record, or a verify that passes without one.
- K5.3 Verify before ratify. The stamp procedure runs verify before handover, and verify's selftest mutates outputs and expects failures.
- K5.4 Readiness named. The stamp names the corpus's maturity stage.
- K5.5 Supersede, not edit. A shipped stamp changes only by re-stamp with a new version.

## 6. Hosts

- K6.1 Host table. The kit states, per host it claims, which parts and forms run and what each loses.
- K6.2 Registration resolves per host. For each manifest, open the MCP (and hook) file it names and list every variable in it. Each variable must be one that host expands; Codex passes `${CLAUDE_PLUGIN_ROOT}` and `${user_config.*}` through literally (observed with Codex CLI 0.166.0). Flag a file shared by two manifests that uses either. Then start the server on each claimed host and list its tools; a host with no live evidence is unverified, not a pass.
- K6.3 Run modes stated. Each skill states its run modes, including chat project, and says what a step loses or that the mode does not exist.
- K6.4 Manifests agree. Both manifests share name and version and point at paths that exist (`dev-tools:author-cross-harness-plugins` when installed).

## 7. Upgrades

- K7.1 Explicit command. A newer kit reaches an existing corpus only through an upgrade or migrate command, dry run by default.
- K7.2 No content rewrite. The upgrade changes structure only; content changes are proposals. Run records and the decision log are untouched.
- K7.3 Layout version. The corpus records its layout version or the kit version that last upgraded it, so an upgrade knows its starting point.

## The record

```text
review: KIT-NAME at VERSION-OR-SHA, DATE
K3.2 flag  skills/make-x/SKILL.md:98  dispatches other-plugin:checker; no fallback in the step
K5.2 pass  scripts/stamp.py:210       writes the record for all forms; verify fails without it
...
```

Every flag becomes a fix or a ticket. A defect found later that no item would have flagged means this checklist gains the item that would have.
