#!/usr/bin/env python3
"""corpus-migrate — convert a brand corpus between its two output conventions (the brand-corpus extension point).

`skills/brand-corpus/references/corpus-architecture.md` defines two shapes for the same eight-layer corpus and
calls migration between them MECHANICAL:

  flat (a Claude **project** — no folders):   01-foundation--the-position.md     (NN-layer--name.md)
  folder (a repo / Cowork):                    01-foundation/the-position.md      (NN-layer/name.md)

This is that mechanical migration, made a tool: it detects the current shape, refuses a MIXED corpus (both
conventions present is a corpus defect the architecture says to reconcile first), and renames every layer asset to
the target shape. **Dry-run by default** — it prints the moves and changes nothing until `--apply`. Layer prefixes
and the per-asset name are preserved exactly; only the separator (`--` ⟷ `/`) changes. The 00-meta corpus manifest
(`brand_lint.py corpus-init`) moves with the corpus: `00-meta--corpus.json` ⟷ `00-meta/corpus.json`, its
`convention` field set to the target shape and its other fields kept.

Usage:
  corpus-migrate <corpus-dir> --to folder [--apply]   # flat  → folder  (NN-layer--x.md → NN-layer/x.md)
  corpus-migrate <corpus-dir> --to flat   [--apply]   # folder → flat   (NN-layer/x.md → NN-layer--x.md)
  corpus-migrate <corpus-dir>                         # detect + report the corpus's current shape
  corpus-migrate selftest
  corpus-migrate --help
Exit 0 = clean (or a clean dry-run); 1 = a mixed-corpus defect / nothing to do with --apply; 2 = usage error.
Job: naming-convention conversion (flat <-> folder) at the same layout version. It moves the 00-meta manifest to
the target convention's path and updates its convention field; it does not change the layout version. A corpus
with no manifest stays without one. It refuses (exit 1, nothing moved) when the manifest cannot be read as a JSON
object or the target manifest path already exists. To bring a corpus on an older layout up to the current one, use
corpus_upgrade.py.
Stdlib only; Python 3.8+.
"""
import json
import os
import re
import sys

# The eight canonical layers (skills/brand-corpus/SKILL.md). Load-order numbering is part of the prefix.
LAYERS = ("00-sources", "01-foundation", "02-positioning", "03-identity", "04-expression",
          "05-voice", "06-product", "07-guidelines", "08-evaluation")
_LAYER_RE = "|".join(re.escape(layer) for layer in LAYERS)
FLAT_RE = re.compile(rf"^({_LAYER_RE})--(.+)\.md$")        # 01-foundation--the-position.md
# The 00-meta corpus manifest path per convention (the same paths as brand_lint.MANIFEST).
MANIFEST = {"folder": os.path.join("00-meta", "corpus.json"), "flat": "00-meta--corpus.json"}


def _flat_assets(d):
    """Top-level flat files: [(path, layer, name)]."""
    out = []
    for fn in sorted(os.listdir(d)):
        m = FLAT_RE.match(fn)
        if m and os.path.isfile(os.path.join(d, fn)):
            out.append((os.path.join(d, fn), m.group(1), m.group(2)))
    return out


def _folder_assets(d):
    """Layer-folder files: [(path, layer, name)] for NN-layer/<name>.md."""
    out = []
    for layer in LAYERS:
        ld = os.path.join(d, layer)
        if os.path.isdir(ld):
            for fn in sorted(os.listdir(ld)):
                if fn.endswith(".md") and os.path.isfile(os.path.join(ld, fn)):
                    out.append((os.path.join(ld, fn), layer, fn[:-3]))
    return out


def detect(d):
    """Return ('flat'|'folder'|'mixed'|'empty', flat_assets, folder_assets)."""
    flat, folder = _flat_assets(d), _folder_assets(d)
    if flat and folder:
        return "mixed", flat, folder
    if flat:
        return "flat", flat, folder
    if folder:
        return "folder", flat, folder
    return "empty", flat, folder


def _planned_moves(d, to):
    shape, flat, folder = detect(d)
    if shape == "mixed":
        return None, "mixed", []
    if to == "folder":
        return [(p, os.path.join(d, layer, name + ".md")) for p, layer, name in flat], shape, flat
    return [(p, os.path.join(d, f"{layer}--{name}.md")) for p, layer, name in folder], shape, folder


def _plan_manifest(d, to):
    """(src, dst, manifest dict, error): the manifest move for a migration to `to`; src is None when there is none."""
    src_rel = MANIFEST["flat" if to == "folder" else "folder"]
    src, dst = os.path.join(d, src_rel), os.path.join(d, MANIFEST[to])
    if not os.path.isfile(src):
        return None, dst, None, None
    if os.path.exists(dst):
        return src, dst, None, f"both {src_rel} and {MANIFEST[to]} exist; a corpus keeps one manifest"
    try:
        with open(src, encoding="utf-8") as fh:
            m = json.load(fh)
    except (OSError, ValueError) as e:
        return src, dst, None, f"{src_rel} is not valid JSON: {e}"
    if not isinstance(m, dict):
        return src, dst, None, f"{src_rel} is not a JSON object"
    return src, dst, m, None


def _move_manifest(src, dst, manifest, to):
    """Write the manifest at its new path with convention set to `to`, then remove the old file."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    manifest["convention"] = to
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, indent=2) + "\n")
    os.remove(src)


def migrate(d, to, apply=False, out=print):
    if to not in ("flat", "folder"):
        out(f"corpus-migrate: --to must be 'flat' or 'folder', got {to!r}")
        return 2
    moves, shape, _src = _planned_moves(d, to)
    if shape == "mixed":
        out("corpus-migrate: MIXED corpus — both flat (NN-layer--x.md) and folder (NN-layer/x.md) conventions are "
            "present. That is a corpus defect; reconcile to one shape before migrating. (Run with no --to to list both.)")
        return 1
    if shape == to:
        out(f"corpus-migrate: the corpus is already in {to} shape — nothing to do.")
        return 0
    if not moves:
        out(f"corpus-migrate: no layer assets found to migrate to {to} (looked for the eight NN-layer assets).")
        return 0
    msrc, mdst, manifest, merr = _plan_manifest(d, to)
    if merr:
        out(f"corpus-migrate: refused, nothing moved: {merr}")
        return 1
    verb = "would move" if not apply else "moved"
    for src, dst in moves:
        out(f"  {verb}  {os.path.relpath(src, d)}  →  {os.path.relpath(dst, d)}")
        if apply:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            os.replace(src, dst)
    if msrc:
        out(f"  {verb}  {os.path.relpath(msrc, d)}  →  {os.path.relpath(mdst, d)}  (convention: {to})")
        if apply:
            _move_manifest(msrc, mdst, manifest, to)
    if apply and to == "flat":
        for layer in LAYERS + ("00-meta",):               # tidy now-empty layer dirs after folder→flat
            ld = os.path.join(d, layer)
            if os.path.isdir(ld) and not os.listdir(ld):
                os.rmdir(ld)
    out(f"corpus-migrate: {len(moves)} asset(s) {'migrated to' if apply else 'would migrate to'} {to} shape"
        + ("" if apply else " — re-run with --apply to perform the moves."))
    return 0


def report(d, out=print):
    shape, flat, folder = detect(d)
    msg = {"flat": f"FLAT (a Claude project) — {len(flat)} layer asset(s) named NN-layer--name.md.",
           "folder": f"FOLDER (a repo / Cowork) — {len(folder)} layer asset(s) under NN-layer/ directories.",
           "mixed": f"MIXED — {len(flat)} flat + {len(folder)} folder asset(s). A corpus defect: reconcile to one shape.",
           "empty": "EMPTY — no NN-layer assets in either convention."}[shape]
    out(f"corpus-migrate: corpus shape is {msg}")
    return 1 if shape == "mixed" else 0


def selftest():
    import importlib.util
    import tempfile
    fails = []
    spec = importlib.util.spec_from_file_location(
        "brand_lint", os.path.join(os.path.dirname(os.path.abspath(__file__)), "brand_lint.py"))
    lint = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lint)
    codes = lambda d: {f[0] for f in lint.lint_corpus(d)}
    quiet = lambda *_: None

    def expect(c, m):
        if not c:
            fails.append(m)

    with tempfile.TemporaryDirectory() as d:
        # build a flat corpus, migrate → folder, assert; migrate back → flat, assert
        for fn in ("00-sources--interview.md", "01-foundation--the-position.md", "05-voice--tone.md", "08-evaluation--audit-q1.md", "README.md"):
            open(os.path.join(d, fn), "w").write("x")
        expect(detect(d)[0] == "flat", "a flat corpus was not detected as flat")
        migrate(d, "folder", apply=True, out=lambda *_: None)
        expect(os.path.isfile(os.path.join(d, "00-sources", "interview.md")), "flat→folder did not move 00-sources (retained inputs)")
        expect(os.path.isfile(os.path.join(d, "01-foundation", "the-position.md")), "flat→folder did not move foundation")
        expect(os.path.isfile(os.path.join(d, "05-voice", "tone.md")), "flat→folder did not move voice")
        expect(os.path.isfile(os.path.join(d, "README.md")), "migration disturbed a non-layer file")
        expect(not os.path.isfile(os.path.join(d, "01-foundation--the-position.md")), "flat→folder left the flat file")
        expect(detect(d)[0] == "folder", "post-migration corpus was not detected as folder")
        migrate(d, "flat", apply=True, out=lambda *_: None)
        expect(os.path.isfile(os.path.join(d, "01-foundation--the-position.md")), "folder→flat did not restore foundation")
        expect(not os.path.isdir(os.path.join(d, "01-foundation")), "folder→flat left an empty layer dir")
        expect(detect(d)[0] == "flat", "round-trip did not return to flat")
        # dry-run changes nothing
        before = sorted(os.listdir(d))
        rc = migrate(d, "folder", apply=False, out=lambda *_: None)
        expect(rc == 0 and sorted(os.listdir(d)) == before, "a dry-run mutated the corpus")
        # a mixed corpus is refused
        os.makedirs(os.path.join(d, "02-positioning"))
        open(os.path.join(d, "02-positioning", "territory.md"), "w").write("x")  # now flat + folder both present
        expect(detect(d)[0] == "mixed", "a mixed corpus was not detected")
        expect(migrate(d, "folder", apply=True, out=lambda *_: None) == 1, "a mixed corpus was not refused")

    # the 00-meta manifest moves with the corpus, per direction, and lints clean at its new path
    import contextlib
    import io
    for src, dst, files in (("flat", "folder", ("01-foundation--the-position.md", "05-voice--tone.md")),
                            ("folder", "flat", ("01-foundation/the-position.md", "05-voice/tone.md"))):
        tag = f"{src}→{dst}"
        with tempfile.TemporaryDirectory() as d:
            for fn in files:
                os.makedirs(os.path.dirname(os.path.join(d, fn)), exist_ok=True)
                open(os.path.join(d, fn), "w").write("x")
            with contextlib.redirect_stdout(io.StringIO()):
                lint.corpus_init(d, src)
            before = json.load(open(os.path.join(d, MANIFEST[src])))
            expect(codes(d) == set(), f"{tag}: the fixture manifest does not lint before migrating")
            # dry-run: the manifest stays put
            migrate(d, dst, apply=False, out=quiet)
            expect(os.path.isfile(os.path.join(d, MANIFEST[src])), f"{tag}: a dry-run moved the manifest")
            migrate(d, dst, apply=True, out=quiet)
            expect(os.path.isfile(os.path.join(d, MANIFEST[dst])), f"{tag}: the manifest is not at the new path")
            expect(not os.path.exists(os.path.join(d, MANIFEST[src])), f"{tag}: the manifest was left at the old path")
            after = json.load(open(os.path.join(d, MANIFEST[dst])))
            expect(after.get("convention") == dst, f"{tag}: convention not updated: {after.get('convention')!r}")
            expect({k: v for k, v in after.items() if k != "convention"} ==
                   {k: v for k, v in before.items() if k != "convention"}, f"{tag}: other manifest fields changed")
            expect(codes(d) == set(), f"{tag}: brand_lint --corpus flags the migrated corpus: {lint.lint_corpus(d)}")
            if dst == "flat":
                expect(not os.path.isdir(os.path.join(d, "00-meta")), f"{tag}: left an empty 00-meta dir")
        # negative control: the same migration with no manifest move leaves the missing-manifest finding
        with tempfile.TemporaryDirectory() as d:
            for fn in files:
                os.makedirs(os.path.dirname(os.path.join(d, fn)), exist_ok=True)
                open(os.path.join(d, fn), "w").write("x")
            with contextlib.redirect_stdout(io.StringIO()):
                lint.corpus_init(d, src)
            real = globals()["_move_manifest"]
            globals()["_move_manifest"] = lambda *_a: None
            try:
                migrate(d, dst, apply=True, out=quiet)
            finally:
                globals()["_move_manifest"] = real
            os.remove(os.path.join(d, MANIFEST[src]))    # the stranded manifest the unfixed tool left behind
            expect(codes(d) == {"CORPUS-MANIFEST-MISSING"}, f"{tag}: negative control lost the missing-manifest finding")
    # a corpus with no manifest stays without one; an unreadable or doubled manifest is refused with nothing moved
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "01-foundation--the-position.md"), "w").write("x")
        migrate(d, "folder", apply=True, out=quiet)
        expect(not any(os.path.exists(os.path.join(d, m)) for m in MANIFEST.values()), "a manifest appeared from nowhere")
    for label, body, extra in (("malformed", "{not json", None), ("non-object", "[1]", None),
                               ("doubled", "{}", os.path.join("00-meta", "corpus.json"))):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "01-foundation--the-position.md"), "w").write("x")
            open(os.path.join(d, MANIFEST["flat"]), "w").write(body)
            if extra:
                os.makedirs(os.path.join(d, "00-meta"))
                open(os.path.join(d, extra), "w").write("{}")
            expect(migrate(d, "folder", apply=True, out=quiet) == 1, f"a {label} manifest was not refused")
            expect(os.path.isfile(os.path.join(d, "01-foundation--the-position.md")), f"a {label} manifest refusal still moved assets")
    if fails:
        sys.stderr.write("corpus-migrate selftest: FAIL\n")
        for m in fails:
            sys.stderr.write(f"  - {m}\n")
        return 1
    print("corpus-migrate selftest: OK (flat↔folder round-trips losslessly, preserves non-layer files, tidies empty "
          "layer dirs, dry-run is read-only, a mixed corpus is refused as a defect, the 00-meta manifest follows the "
          "corpus per direction with its convention updated and lints clean, a bad or doubled manifest is refused)")
    return 0


def main(argv):
    if argv and argv[0] == "selftest":
        return selftest()
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.split("Usage:")[1].split("Stdlib")[0].strip(), file=sys.stdout if argv else sys.stderr)
        return 0 if argv else 2
    d = argv[0]
    if not os.path.isdir(d):
        print(f"corpus-migrate: not a directory: {d}", file=sys.stderr)
        return 2
    if "--to" in argv:
        to = argv[argv.index("--to") + 1] if argv.index("--to") + 1 < len(argv) else ""
        return migrate(d, to, apply="--apply" in argv)
    return report(d)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
