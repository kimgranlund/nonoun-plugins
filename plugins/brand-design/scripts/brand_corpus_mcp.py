#!/usr/bin/env python3
"""brand-corpus-mcp.py — a minimal MCP (Model Context Protocol) stdio server for brand-corpus retrieval.

The live-data complement to the `brand-corpus` skill (which teaches corpus structure). It demonstrates
the MCP-as-curated-perimeter pattern: a small set of TASK-LEVEL, read-only tools scoped to one
directory (canonical env BRAND_CORPUS_DIR, alias BRAND_CORPUS_ROOT) — not a 1:1 filesystem wrapper. Point it at a brand's corpus via the
plugin's `corpus_dir` userConfig; unset, the tools return a clear "configure corpus_dir" message
rather than failing.

Protocol: JSON-RPC 2.0 over newline-delimited stdin/stdout (initialize / tools/list / tools/call / ping).
Stdlib only (Python 3.8+). Read-only: no tool writes, deletes, or executes anything. Tool-level
failures are returned with isError:true so the model can tell a failure from real corpus content.

Private layers never leave the maintainer face, through this server either: critic name maps (any
`.name-map*` file) and the client-notes, private and notes layers (`client-notes`, `private`, `notes`, with or
without `NN-`, or flat `NN-client-notes--doc.md`) are never listed, searched, or read; a read of one answers "not found".
`_is_private` below is the one home of that rule; brand_stamp.py imports it from this file, which
travels as a single file into every stamped artifact.
"""
import json
import os
import re
import sys

NAME, VERSION = "brand-corpus", "0.1.0"
# Canonical corpus-root env var is BRAND_CORPUS_DIR; BRAND_CORPUS_ROOT is accepted as a back-compat
# alias (some hand-wired servers — e.g. an earlier Node build — used the ROOT name). See
# skills/brand-corpus/references/mcp-wiring.md.
CORPUS = (os.environ.get("BRAND_CORPUS_DIR") or os.environ.get("BRAND_CORPUS_ROOT") or "").strip()

# The private layers (maintainer decision 2026-12-03): matched on NAMES only, never by opening a file.
FLAT_DOC = re.compile(r"^(\d\d-[a-z][a-z0-9-]*)--(.+)\.md$")
PRIVATE_LAYER = re.compile(r"^(?:\d\d-)?(?:client-notes|private|notes)$")


def _is_private(name):
    """True for a path segment that never leaves the maintainer face: a critic name map (`.name-map*`) or the
    client-notes, private or notes layer (`client-notes`, `private`, `notes`, each with or without `NN-`, or a flat
    `NN-client-notes--doc.md`). Case is
    ignored, so a case-insensitive filesystem cannot serve `.NAME-MAP.md` past the rule."""
    name = name.lower()
    if name.startswith(".name-map"):
        return True
    m = FLAT_DOC.match(name)
    if m and (PRIVATE_LAYER.match(m.group(1)) or m.group(2).startswith(".name-map")):
        return True
    return bool(PRIVATE_LAYER.match(name[:-3] if name.endswith(".md") else name))


TOOLS = [
    {"name": "list_brand_documents",
     "description": "List the brand corpus documents (markdown files), each with its provenance from frontmatter — the contributors who shaped it (— by …) and the 00-sources files it was synthesized from (← …). Use to see what exists, who added it, and what it was built from before fetching.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "search_brand",
     "description": "Search the brand corpus for a term and return matching file:line snippets. Use to locate where a concept is defined.",
     "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "fetch_brand_section",
     "description": "Return the full text of one corpus document. `path` is relative to the corpus root.",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "outline_brand_document",
     "description": "Return the markdown heading outline of one corpus document. `path` is relative to the corpus root.",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "get_brand_tokens",
     "description": "Return the brand's design tokens (tokens.json / design-tokens.json / tokens.css) if present in the corpus.",
     "inputSchema": {"type": "object", "properties": {}}},
]


def _no_corpus():
    return "brand-corpus is not configured. Set the plugin's `corpus_dir` userConfig to a brand corpus directory."


def _safe(path):
    """Resolve `path` under CORPUS, rejecting traversal/symlink escape. Returns abs path or None."""
    base = os.path.realpath(CORPUS)
    full = os.path.realpath(os.path.join(base, path))
    if full == base or full.startswith(base + os.sep):
        return full
    return None


def _readable(path):
    """`_safe`, plus the private-layer gate: None when any segment of the resolved path under the corpus
    root is private (catches `x/../.name-map.md` and in-corpus symlink aliases). Every read tool uses it."""
    full = _safe(path)
    if full is None:
        return None
    rel = os.path.relpath(full, os.path.realpath(CORPUS))
    if rel != "." and any(_is_private(seg) for seg in rel.split(os.sep)):
        return None
    return full


def _md_files():
    """List corpus prose files. Skips any entry whose realpath escapes the corpus (symlink/traversal) or
    that the private-layer gate refuses, so the enumeration surface never advertises a document the read
    guard would refuse (Simon's nit). Private dirs are pruned, never walked."""
    base = os.path.realpath(CORPUS)
    out = []
    for root, dirs, files in os.walk(base, followlinks=False):
        dirs[:] = [d for d in dirs if not _is_private(d)]
        for f in sorted(files):
            if not f.lower().endswith((".md", ".mdx", ".txt")):
                continue
            rel = os.path.relpath(os.path.join(root, f), base)
            if _readable(rel) is None:
                continue
            out.append(rel)
    return sorted(out)


def _provenance(full):
    """Pull `contributors` (the `who` of each) + `sources` from a doc's YAML frontmatter, without a yaml
    dependency. Returns (contributors:list[str], sources:list[str]); ([], []) when there is no frontmatter.
    Tolerant by design — provenance is advisory metadata, never a parse the server should fail on."""
    try:
        head = open(full, encoding="utf-8", errors="replace").read(8000)
    except OSError:
        return ([], [])
    if not head.startswith("---"):
        return ([], [])
    end = head.find("\n---", 3)
    if end == -1:
        return ([], [])
    fm = head[3:end]
    who = [w.strip() for w in re.findall(r'who:\s*["\']?([^"\',}\n]+)', fm) if w.strip()]
    src = []
    inline = re.search(r'sources:\s*\[([^\]]*)\]', fm)
    if inline:
        src = [s.strip().strip('"\'') for s in inline.group(1).split(",") if s.strip()]
    else:
        block = re.search(r'sources:\s*\n((?:[ \t]*-[ \t]*.+\n?)+)', fm)
        if block:
            src = [re.sub(r'^[ \t]*-[ \t]*', '', ln).strip().strip('"\'')
                   for ln in block.group(1).splitlines() if ln.strip()]
    return (who, [s for s in src if s])


def call(name, args):
    """Return (text, is_error). is_error=True marks a tool-level failure (bad input / not found / not
    configured), distinct from valid content the model should read."""
    if not CORPUS or not os.path.isdir(CORPUS):
        return (_no_corpus(), True)
    if name == "list_brand_documents":
        files = _md_files()
        if not files:
            return ("Brand corpus documents:\n  (none found)", False)
        lines = []
        for p in files:
            full = _readable(p)
            who, src = _provenance(full) if full else ([], [])
            extra = (f"  — by {', '.join(who)}" if who else "") + (f"  ← {', '.join(src)}" if src else "")
            lines.append(f"  {p}{extra}")
        return ("Brand corpus documents (— by contributors · ← sources):\n" + "\n".join(lines), False)
    if name == "search_brand":
        q = (args.get("query") or "").strip()
        if not q:
            return ("search_brand: provide a `query`.", True)
        rx = re.compile(re.escape(q), re.I)
        hits = []
        for rel in _md_files():
            full = _readable(rel)
            if not full:
                continue
            try:
                for i, line in enumerate(open(full, encoding="utf-8", errors="replace"), 1):
                    if rx.search(line):
                        hits.append(f"{rel}:{i}: {line.strip()[:120]}")
                        if len(hits) >= 40:
                            break
            except OSError:
                continue
            if len(hits) >= 40:
                break
        return (f"search '{q}' — {len(hits)} match(es):\n" + ("\n".join(hits) if hits else "  (no matches)"), False)
    if name in ("fetch_brand_section", "outline_brand_document"):
        full = _readable(args.get("path", ""))
        if not full or not os.path.isfile(full):
            return (f"{name}: '{args.get('path','')}' not found in the corpus.", True)
        try:
            text = open(full, encoding="utf-8", errors="replace").read()
        except OSError as e:
            return (f"{name}: cannot read — {e}", True)
        if name == "fetch_brand_section":
            return (text[:20000] + ("\n…[truncated at 20000 chars]" if len(text) > 20000 else ""), False)
        heads = [ln.rstrip() for ln in text.splitlines() if ln.lstrip().startswith("#")]
        return ("Outline:\n" + ("\n".join(heads) if heads else "  (no headings)"), False)
    if name == "get_brand_tokens":
        for cand in ("tokens.json", "design-tokens.json", "tokens.css", "01-foundation/tokens.json"):
            full = _readable(cand)
            if full and os.path.isfile(full):
                raw = open(full, encoding="utf-8", errors="replace").read()
                body = raw[:20000] + ("\n…[truncated at 20000 chars]" if len(raw) > 20000 else "")
                return (f"# {cand}\n" + body, False)
        return ("get_brand_tokens: no tokens file found (looked for tokens.json / design-tokens.json / tokens.css).", False)
    return (f"unknown tool: {name}", True)


def _send(obj):
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()


def _result(mid, result):
    _send({"jsonrpc": "2.0", "id": mid, "result": result})


def _error(mid, code, message):
    _send({"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}})


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except (json.JSONDecodeError, ValueError):
            continue
        method, mid = msg.get("method"), msg.get("id")
        if method == "initialize":
            _result(mid, {"protocolVersion": "2024-11-05",
                          "capabilities": {"tools": {}},
                          "serverInfo": {"name": NAME, "version": VERSION}})
        elif method in ("notifications/initialized", "initialized", "notifications/cancelled"):
            continue  # notifications: no response
        elif method == "ping":
            _result(mid, {})
        elif method == "tools/list":
            _result(mid, {"tools": TOOLS})
        elif method == "tools/call":
            params = msg.get("params", {}) or {}
            text, is_error = call(params.get("name", ""), params.get("arguments", {}) or {})
            _result(mid, {"content": [{"type": "text", "text": text}], "isError": is_error})
        elif mid is not None:
            _error(mid, -32601, f"method not found: {method}")
    return 0


def selftest():
    """Exercise the path guard (`_safe`/`_md_files`) against traversal, absolute-path, symlink, and
    prefix-sibling escape, plus a tools smoke and a provenance-frontmatter parse. This server is copied verbatim into every stamped
    artifact (brand-stamp `_copy_mcp`), so this test travels with the hand-rolled guard and catches
    divergence across copies. No external corpus needed. Exit 0 = pass, 1 = fail."""
    import tempfile
    import shutil
    global CORPUS
    fails = []
    def check(cond, label):
        if not cond:
            fails.append(label)
    tmp = tempfile.mkdtemp(prefix="brand-corpus-selftest-")
    try:
        corpus = os.path.join(tmp, "corpus")
        outside = os.path.join(tmp, "outside")
        evil = os.path.join(tmp, "corpus-evil")  # prefix-sibling: shares the "corpus" prefix, must NOT pass
        os.makedirs(os.path.join(corpus, "01-foundation"))
        os.makedirs(outside)
        os.makedirs(evil)
        open(os.path.join(corpus, "01-foundation", "strategy.md"), "w", encoding="utf-8").write("# Strategy\nhello world\n")
        open(os.path.join(corpus, "tokens.json"), "w", encoding="utf-8").write('{"color":"red"}\n')
        open(os.path.join(outside, "secret.md"), "w", encoding="utf-8").write("# SECRET\n")
        open(os.path.join(evil, "secret.md"), "w", encoding="utf-8").write("# SECRET\n")
        link = os.path.join(corpus, "escape")
        try:
            os.symlink(outside, link)
            symlinks_ok = True
        except (OSError, NotImplementedError):
            symlinks_ok = False  # e.g. Windows without privilege — skip just the symlink assertion

        CORPUS = corpus
        # _safe: legitimate paths resolve…
        check(_safe("01-foundation/strategy.md") is not None, "valid corpus path was rejected")
        check(_safe("") is not None, "corpus root was rejected")
        # …and every escape is refused
        check(_safe("../outside/secret.md") is None, "parent traversal accepted")
        check(_safe("../../etc/passwd") is None, "deep traversal accepted")
        check(_safe("/etc/passwd") is None, "absolute path accepted")
        check(_safe("../corpus-evil/secret.md") is None, "prefix-sibling accepted (trailing os.sep guard missing)")
        if symlinks_ok:
            check(_safe("escape/secret.md") is None, "symlink escape accepted")
        # _md_files: enumeration includes the real doc, never advertises an escaped one
        listed = _md_files()
        check("01-foundation/strategy.md" in listed, "valid doc not enumerated")
        check(not any("secret" in p for p in listed), "escaped doc was enumerated")
        # call(): the guard holds at the tool layer, and the read tools work
        _, err = call("fetch_brand_section", {"path": "../outside/secret.md"})
        check(err, "fetch_brand_section served a path outside the corpus")
        txt, err = call("list_brand_documents", {})
        check(not err and "strategy.md" in txt, "list_brand_documents failed")
        txt, err = call("get_brand_tokens", {})
        check(not err and "color" in txt, "get_brand_tokens failed")
        txt, err = call("search_brand", {"query": "hello"})
        check(not err and "strategy.md" in txt, "search_brand failed")
        # provenance: frontmatter contributors + sources surface (Q1 source trace + Q2 attribution)
        os.makedirs(os.path.join(corpus, "00-sources"))
        open(os.path.join(corpus, "00-sources", "interview.md"), "w", encoding="utf-8").write("# Interview\n")
        open(os.path.join(corpus, "01-foundation", "position.md"), "w", encoding="utf-8").write(
            '---\ncontributors:\n  - {who: "Muse", role: aspiration, date: 2026-06-19}\n'
            'sources: [00-sources/interview.md]\n---\n# Position\n')
        who, src = _provenance(os.path.join(corpus, "01-foundation", "position.md"))
        check(who == ["Muse"], "provenance did not parse inline contributors")
        check(src == ["00-sources/interview.md"], "provenance did not parse inline sources")
        check(_provenance(os.path.join(corpus, "01-foundation", "strategy.md")) == ([], []),
              "provenance invented metadata on a plain (no-frontmatter) doc")
        open(os.path.join(corpus, "01-foundation", "block.md"), "w", encoding="utf-8").write(
            '---\nsources:\n  - 00-sources/a.md\n  - 00-sources/b.md\n---\n# B\n')
        check(_provenance(os.path.join(corpus, "01-foundation", "block.md"))[1] == ["00-sources/a.md", "00-sources/b.md"],
              "provenance did not parse block-form sources")
        txt, err = call("list_brand_documents", {})
        check(not err and "— by Muse" in txt and "← 00-sources/interview.md" in txt,
              "list_brand_documents did not surface provenance")

        # private layers (T-0939): fixture names only; list, search and read never return them
        priv = {".name-map.md": "PRIVTOKA", "01-foundation/.name-map.md": "PRIVTOKB",
                "03-client-notes/kickoff.md": "PRIVTOKC", "client-notes/call.md": "PRIVTOKD",
                "05-client-notes--intro.md": "PRIVTOKE",
                "private/a.md": "PRIVTOKF", "04-private/b.md": "PRIVTOKG", "notes/c.md": "PRIVTOKH",
                "04-notes/d.md": "PRIVTOKI", "06-private--e.md": "PRIVTOKJ", "07-notes--f.md": "PRIVTOKK"}
        for rel, tok in priv.items():
            os.makedirs(os.path.dirname(os.path.join(corpus, rel)), exist_ok=True)
            open(os.path.join(corpus, rel), "w", encoding="utf-8").write(f"# Private\n{tok} hello\n")
        def leaks():
            """What list, search and every read path return of the private fixtures."""
            out = []
            listed = call("list_brand_documents", {})[0]
            out += [rel for rel in priv if rel in listed]
            found = call("search_brand", {"query": "PRIVTOK"})[0]
            out += [tok for tok in priv.values() if tok in found]
            reads = list(priv) + ["01-foundation/../.name-map.md", ".NAME-MAP.md"]
            if symlinks_ok:
                alias = os.path.join(corpus, "01-foundation", "alias.md")
                if not os.path.lexists(alias):
                    os.symlink(os.path.join(corpus, "03-client-notes", "kickoff.md"), alias)
                reads.append("01-foundation/alias.md")
            for tool in ("fetch_brand_section", "outline_brand_document"):
                for rel in reads:
                    txt, err = call(tool, {"path": rel})
                    if not err:
                        out.append(f"{tool}:{rel}")
            return out
        got = leaks()
        check(got == [], f"private layer served: {got}")
        txt, err = call("fetch_brand_section", {"path": "01-foundation/strategy.md"})
        check(not err and "hello world" in txt, "private-layer gate refused a public doc")
        check(_readable("") is not None, "private-layer gate refused the corpus root")
        # negative control: the same probes with the filter disabled return the private layers
        global _is_private
        rule = _is_private
        _is_private = lambda _name: False
        try:
            got_off = leaks()
        finally:
            _is_private = rule
        check(all(r in got_off for r in priv) and all(t in got_off for t in priv.values())
              and "fetch_brand_section:03-client-notes/kickoff.md" in got_off,
              f"negative control: filter off did not serve the private layers: {got_off}")
        # T-0941: private and notes widen the rule; near-miss names stay public (negative control on the pattern)
        for nm in ("private", "04-private", "notes", "04-notes", "06-private--e.md", "07-notes--f.md", "PRIVATE", "04-Notes"):
            check(_is_private(nm), f"_is_private missed {nm}")
        for nm in ("privateer", "05-notes-review", "01-foundation", "01-foundation--notes.md", "denotes", "08-evaluation"):
            check(not _is_private(nm), f"_is_private caught the public name {nm}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if fails:
        sys.stderr.write("brand-corpus-mcp selftest: FAIL\n")
        for f in fails:
            sys.stderr.write(f"  - {f}\n")
        return 1
    print("brand-corpus-mcp selftest: OK")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        sys.exit(selftest())
    try:
        sys.exit(main())
    except (BrokenPipeError, KeyboardInterrupt):
        sys.exit(0)
