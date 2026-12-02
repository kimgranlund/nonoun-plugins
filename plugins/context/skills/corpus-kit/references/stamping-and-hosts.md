# Stamping and hosts

Detail for areas 5 and 6 of the corpus-kit skill: the forms, bundled versus linked, the provenance record, verify, the access server and how each host registers it.

## Forms

The stamp skill always asks which form; the forms target different hosts, so a guess wastes the stamp. Each form emits into its own folder and stays pure.

| | plugin | skill | server | project |
|---|---|---|---|---|
| For | Claude Code, Codex | a chat project or any skill host | any host that runs a local server | the corpus repository itself |
| Is | an installable plugin: corpus, access server, a thin consult skill | a skill folder with the corpus in `references/` | the access server, the corpus and a wiring README | in place: a consult skill, an ask command, a liaison agent, server wiring |
| Local code | yes | no | yes | yes |
| Corpus | bundled snapshot, or linked | bundled, always | bundled snapshot, or linked | the live corpus, or a snapshot on request |
| Output | `OUT/plugin/NAME/` | `OUT/skill/NAME/` | `OUT/server/NAME/` | the repository's own host folders |

- Bundled: copied at stamp time; self-contained and distributable. Linked: the server points at a live corpus directory set by user config or an environment variable; what the corpus's own team wants.
- The project form inverts the default and links, because the corpus already lives in the repository being stamped. It is the maintainer face of an agentic repo; the other three are consumer faces.
- A skill form carries no code, because a chat host cannot run a local process. A plugin's skills still reach a chat host through a marketplace, but its server and scripts do not run there.

## The provenance record

One file at the output root of every form, for example `PROVENANCE.json`:

```json
{
  "authored_by": {"plugin": "KIT-NAME", "version": "1.4.0"},
  "stamped_with": {"skill": "stamp", "form": "plugin", "flags": ["--linked"]},
  "stamped_at": "2026-06-19",
  "corpus_stage": 3
}
```

It is static data. The output never calls the kit, and a newer kit reaches it only through a re-stamp. The version is read from the kit's own manifest at stamp time, never typed by hand.

## Verify

`stamp.py verify ROOT --form FORM` runs before any handover and fails on:

- a missing or malformed provenance record, or one whose version differs from the kit's manifest;
- a missing manifest, server, consult skill or corpus for the form;
- code or server files inside a skill form;
- a bundled server that differs from the kit's canonical copy;
- a registration file another host reads with a variable that host does not expand.

The stamp script's selftest stamps every form into a temporary folder, runs verify, then mutates each output (removes the record, changes its version, adds a script to a skill form) and expects verify to fail each time.

## Versioning

A bundled corpus is a snapshot; shipping it is a release. When the corpus changes, re-stamp from the source and bump the version. The editable corpus lives in its own version-controlled home, never inside an installed plugin, whose cache is read-only.

## Retrieval by size

- Small: the skill form, files read directly.
- Medium: a generated per-layer index plus files on demand, or a grep-based server.
- Large: an indexed server, so context holds only the retrieved slice.

## The access server

A wire contract, not a language: JSON-RPC over stdio exposing a few read-only, task-level tools over one corpus directory, such as list documents (with layer, contributors and sources), search, fetch a document, outline a document and fetch structured data. Every path resolves under the corpus root; nothing writes, deletes or runs. The corpus root comes from one environment variable. Default to a standard-library script with no build step; choose a packaged server for standalone installs, or the language of an app it plugs into.

The server serves evidence, not judgment. A consumer in another session who wants the corpus's view asks a live session or dispatches the liaison agent the project form writes; tool output is what that judgment cites.

## Registration per host

Claude Code reads `.mcp.json` and expands `${CLAUDE_PLUGIN_ROOT}` and `${user_config.KEY}`:

```json
{"mcpServers": {"corpus": {
  "command": "python3",
  "args": ["${CLAUDE_PLUGIN_ROOT}/<scripts>/<your_mcp_server>.py"],
  "env": {"CORPUS_DIR": "${user_config.corpus_dir}"}}}}
```

Codex reads the file its own manifest names in `mcpServers` and passes those two variables through literally, so a shared `.mcp.json` registers but fails to start there (observed with Codex CLI 0.166.0). Give Codex its own file, run from the plugin root, with settings from the environment:

```json
{"mcpServers": {"corpus": {
  "command": "python3",
  "args": ["scripts/corpus_mcp.py"],
  "cwd": ".",
  "env_vars": ["CORPUS_DIR"]}}}
```

The server must start with its environment variable unset and report no corpus rather than fail. Claim a host only with live evidence from that host: the server listed, its tools listed, one call answered.

A chat project runs no local server; host the same tools behind an HTTP transport and add them as a connector, or use the skill form.

## Run modes

Each skill in the kit states its modes: full (filesystem, scripts, sub-agents), filesystem without sub-agents, and single-context chat. A step that cannot run in a mode says so and names what replaces it, or the skill states it has no chat mode, as a stamp skill usually does: its output is files on disk.
