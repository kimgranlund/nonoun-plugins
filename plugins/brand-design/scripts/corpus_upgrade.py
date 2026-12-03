#!/usr/bin/env python3
"""corpus-upgrade: bring a brand corpus on an older LAYOUT up to the layout this kit writes.

Job: layout upgrade. It reads the corpus manifest in the 00-meta layer (00-meta/corpus.json, flat
00-meta--corpus.json; written by `brand_lint.py corpus-init`), finds the corpus's layout_version, and applies
each upgrade step from there to the current layout, then records the new layout_version in the manifest. A
corpus with no manifest is layout 0, the oldest known layout: layout 1's layer set and naming with no 00-meta
manifest. The 0 to 1 step moves no files; it writes the manifest. Steps for later layouts carry their own moves.
It keeps the corpus's naming convention; to convert flat <-> folder at the same layout, use corpus_migrate.py.

A real run (--apply) copies every planned file to its new path, verifies each copy byte for byte, removes the
originals only when every copy verified, and writes the manifest last. A failed verify removes the copies and
leaves the corpus and its manifest as they were. A removal that fails stops the run with a message naming the path
and exit 1, the manifest stays on the old layout, and a re-run with --apply (once the cause is cleared) finishes:
a planned path that already holds a byte-identical copy of its source counts as copied. Private layers (critic name maps, the client-notes layer; the
`_is_private` rule in brand_corpus_mcp.py) are never listed, opened, copied, moved or removed: the upgrade
leaves them where they are. Hidden entries (a leading dot, such as .git) and symlinks are not walked.

Usage:
  corpus-upgrade <corpus-dir> [--dry-run]   # print the upgrade plan; writes nothing (the default)
  corpus-upgrade <corpus-dir> --apply       # perform it: copy, verify, remove, then write the manifest
  corpus-upgrade selftest
Exit 0 = upgraded, already current, or a clean dry run; 1 = refused (mixed or empty corpus without a manifest,
two or a malformed manifest, a layout newer than this kit, a planned path that exists) or a failed verify or removal;
2 = usage error.
Stdlib only; Python 3.8+.
"""
import datetime
import hashlib
import importlib.util
import io
import json
import os
import shutil
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, filename):
    """Load a sibling script by path (works under `python3 -I`, which drops the script dir)."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(_HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# One home per fact: the layout version and manifest rules live in brand_lint.py (T-0937), the private-layer
# rule in brand_corpus_mcp.py (T-0939), shape detection in corpus_migrate.py.
_LINT = _load("brand_lint", "brand_lint.py")
_MIGRATE = _load("corpus_migrate", "corpus_migrate.py")
_is_private = _load("brand_corpus_mcp", "brand_corpus_mcp.py")._is_private
LAYOUT_VERSION = _LINT.LAYOUT_VERSION
MANIFEST = _LINT.MANIFEST
OLDEST_LAYOUT = 0          # no manifest


def _step_0_to_1(files, convention):
    """Layout 0 to 1: the layer set and naming are unchanged; the step only adds the 00-meta manifest."""
    return []


# STEPS[v] upgrades layout v to v + 1: (summary, plan). plan(files, convention) gets the corpus's non-private
# relative paths as they stand after the earlier steps, and returns [(src, dst)] moves. Add a step here, and a
# selftest case for it, whenever brand_lint.LAYOUT_VERSION is raised.
STEPS = {
    0: ("add the 00-meta corpus manifest (no file moves)", _step_0_to_1),
}

# Test seams: the selftest swaps these to prove a failed copy aborts before any removal, and that a failed removal
# is caught (_REMOVE_ERRORS set to () is the negative control: the OSError then escapes as a traceback).
_copy = shutil.copy2
_remove = os.remove
_REMOVE_ERRORS = (OSError,)


def _today():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")


def _private_rel(rel):
    return any(_is_private(seg) for seg in rel.split(os.sep))


def _walk(corpus):
    """(non-private relative file paths, count of private entries left alone). Private and hidden dirs are
    pruned, never walked; a private file is counted by name, never opened."""
    files, private = set(), 0
    for root, dirs, fs in os.walk(corpus, followlinks=False):
        keep = []
        for d in sorted(dirs):
            if _is_private(d):
                private += 1
            elif not d.startswith("."):
                keep.append(d)
        dirs[:] = keep
        for f in fs:
            if _is_private(f):
                private += 1
            elif not f.startswith(".") and not os.path.islink(os.path.join(root, f)):
                files.add(os.path.relpath(os.path.join(root, f), corpus))
    return files, private


def _read_state(corpus):
    """(layout_version, convention, manifest dict or None, error or None)."""
    present = [c for c, rel in MANIFEST.items() if os.path.isfile(os.path.join(corpus, rel))]
    if present:
        findings = _LINT.lint_corpus(corpus)
        if findings:
            return None, None, None, "; ".join(f"{rel}: {msg}" for _code, rel, msg in findings)
        with open(os.path.join(corpus, MANIFEST[present[0]]), encoding="utf-8") as fh:
            m = json.load(fh)
        return m["layout_version"], m["convention"], m, None
    shape = _MIGRATE.detect(corpus)[0]
    if shape == "mixed":
        return None, None, None, ("no manifest and a MIXED corpus (flat and folder assets both present); "
                                  "reconcile to one convention with corpus_migrate.py first")
    if shape == "empty":
        return None, None, None, ("no manifest and no NN-layer assets, so the convention is unknown; for a new "
                                  "corpus run `brand_lint.py corpus-init <corpus> --convention flat|folder`")
    return OLDEST_LAYOUT, shape, None, None


def plan(corpus):
    """The upgrade plan: dict(version, target, convention, manifest, steps=[(v, summary, moves)], moves (net),
    private), or dict(error=...)."""
    version, convention, manifest, err = _read_state(corpus)
    if err:
        return {"error": err}
    if version > LAYOUT_VERSION:
        return {"error": f"the corpus is layout {version}, newer than this kit's layout {LAYOUT_VERSION}; "
                         "upgrade the brand-design plugin instead"}
    files, private = _walk(corpus)
    origin = {f: f for f in files}           # original path -> current path after the steps so far
    steps = []
    for v in range(version, LAYOUT_VERSION):
        if v not in STEPS:
            return {"error": f"no upgrade step from layout {v} to {v + 1} in this kit"}
        summary, step_plan = STEPS[v]
        current = set(origin.values())
        moves = step_plan(frozenset(current), convention)
        where = {cur: o for o, cur in origin.items()}
        for src, dst in moves:
            if src not in where:
                return {"error": f"step {v} to {v + 1} plans a move from {src}, which is not in the corpus"}
            if _private_rel(src) or _private_rel(dst):
                return {"error": f"step {v} to {v + 1} plans a move of a private path; refused"}
            origin[where[src]] = dst
        steps.append((v, summary, moves))
    net = sorted((o, cur) for o, cur in origin.items() if o != cur)
    dsts = [d for _s, d in net]
    src_of = {d: s for s, d in net}
    for d in dsts:
        # A destination that already holds a byte-identical copy of its source is a half-finished run to resume.
        resumable = (os.path.isfile(os.path.join(corpus, d)) and not os.path.islink(os.path.join(corpus, d))
                     and os.path.isfile(os.path.join(corpus, src_of[d]))
                     and _sha(os.path.join(corpus, src_of[d])) == _sha(os.path.join(corpus, d)))
        if dsts.count(d) > 1 or (os.path.lexists(os.path.join(corpus, d)) and not resumable):
            return {"error": f"the upgrade would write {d}, which already exists or is planned twice; refused"}
    return {"version": version, "target": LAYOUT_VERSION, "convention": convention, "manifest": manifest,
            "steps": steps, "moves": net, "private": private}


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _prune_empty(corpus, rel):
    """Remove directories left empty by a move, walking up from rel's parent; never the corpus root."""
    d = os.path.dirname(os.path.join(corpus, rel))
    root = os.path.abspath(corpus)
    while os.path.abspath(d) != root and os.path.isdir(d) and not os.listdir(d):
        os.rmdir(d)
        d = os.path.dirname(d)


def _new_manifest(p):
    m = dict(p["manifest"]) if p["manifest"] else {
        "layout_version": p["target"],
        "convention": p["convention"],
        "kit": {"plugin": "brand-design", "version": _LINT._kit_version()},
        "created": _today(),
    }
    m["layout_version"] = p["target"]
    m["upgraded"] = {"from_layout": p["version"], "kit_version": _LINT._kit_version(), "date": _today()}
    return m


def upgrade(corpus, apply=False, out=print):
    p = plan(corpus)
    if "error" in p:
        out(f"corpus-upgrade: refused: {p['error']}")
        return 1
    if p["private"]:
        out(f"corpus-upgrade: {p['private']} private entr{'y' if p['private'] == 1 else 'ies'} left in place, "
            "unread")
    if p["version"] == p["target"]:
        out(f"corpus-upgrade: the corpus is already layout {p['target']} ({p['convention']}); nothing to do.")
        return 0
    label = "layout 0 (no manifest)" if p["version"] == 0 else f"layout {p['version']}"
    out(f"corpus-upgrade: {label} -> layout {p['target']} ({p['convention']} convention)")
    for v, summary, moves in p["steps"]:
        out(f"  step {v} -> {v + 1}: {summary}; {len(moves)} file move(s)")
    verb = "move" if apply else "would move"
    for src, dst in p["moves"]:
        out(f"  {verb}  {src}  ->  {dst}")
    rel = MANIFEST[p["convention"]]
    out(f"  {'write' if apply else 'would write'}  {rel}  (layout_version {p['target']}), last")
    if not apply:
        out("corpus-upgrade: dry run, nothing written; re-run with --apply to upgrade.")
        return 0

    # 1. copy every file, 2. verify every copy, 3. only then remove the originals, 4. the manifest last.
    made = []
    try:
        for src, dst in p["moves"]:
            full = os.path.join(corpus, dst)
            os.makedirs(os.path.dirname(full) or corpus, exist_ok=True)
            made.append(dst)
            _copy(os.path.join(corpus, src), full)
        bad = [dst for src, dst in p["moves"] if _sha(os.path.join(corpus, src)) != _sha(os.path.join(corpus, dst))]
    except OSError as e:
        bad = [f"{e}"]
    if bad:
        for dst in made:
            if os.path.lexists(os.path.join(corpus, dst)):
                os.remove(os.path.join(corpus, dst))
            _prune_empty(corpus, dst)
        out(f"corpus-upgrade: FAILED: {len(bad)} cop(y/ies) did not verify ({', '.join(bad)}); the copies were "
            "removed and the corpus and its manifest are unchanged.")
        return 1
    removed = 0
    for src, _dst in p["moves"]:
        try:
            _remove(os.path.join(corpus, src))
            _prune_empty(corpus, src)
        except _REMOVE_ERRORS as e:
            left = len(p["moves"]) - removed
            out(f"corpus-upgrade: FAILED: could not remove {e.filename or os.path.join(corpus, src)}: "
                f"{e.strerror or e}; {removed} original(s) removed, {left} left, every copy is in place and the "
                f"manifest is still layout {p['version']}. Clear the cause and re-run with --apply to finish.")
            return 1
        removed += 1
    path = os.path.join(corpus, rel)
    os.makedirs(os.path.dirname(path) or corpus, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(_new_manifest(p), indent=2) + "\n")
    os.replace(tmp, path)
    findings = _LINT.lint_corpus(corpus)
    if findings:
        out(f"corpus-upgrade: FAILED: the written manifest does not lint: {findings}")
        return 1
    out(f"corpus-upgrade: upgraded to layout {p['target']}; {len(p['moves'])} file(s) moved, manifest {rel} "
        "written.")
    return 0


def selftest():
    import contextlib
    import tempfile
    global LAYOUT_VERSION, STEPS, _copy, _is_private, _remove, _REMOVE_ERRORS
    fails = []
    quiet = lambda *_: None

    def expect(c, m):
        if not c:
            fails.append(m)

    def snap(d):
        """Every path and its bytes, private fixtures included (they are this test's own fixtures)."""
        got = {}
        for root, _dirs, fs in os.walk(d):
            for f in fs:
                full = os.path.join(root, f)
                got[os.path.relpath(full, d)] = open(full, "rb").read()
        return got

    def build(d, convention, manifest=False):
        public = {"folder": ["00-sources/interview.md", "01-foundation/the-position.md", "05-voice/tone.md",
                             "08-evaluation/audit-q1.md"],
                  "flat": ["00-sources--interview.md", "01-foundation--the-position.md", "05-voice--tone.md",
                           "08-evaluation--audit-q1.md"]}[convention]
        private = {"folder": [".name-map.md", "08-evaluation/.name-map.md", "08-evaluation/client-notes/memo.md",
                              "03-client-notes/kickoff.md"],
                   "flat": [".name-map.md", "05-client-notes--call.md", "08-evaluation--.name-map.md"]}[convention]
        for rel in public + private + ["README.md"]:
            full = os.path.join(d, rel)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as fh:
                fh.write(f"content of {rel}\n")
        if manifest:
            with contextlib.redirect_stdout(io.StringIO()):
                _LINT.corpus_init(d, convention)
        return public, private

    def manifest_of(d, convention):
        try:
            with open(os.path.join(d, MANIFEST[convention]), encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, ValueError):
            return {}

    expect(all(v in STEPS for v in range(OLDEST_LAYOUT, LAYOUT_VERSION)),
           "a layout below the current one has no upgrade step")

    # Layout 0 (no manifest), each convention: dry run writes nothing; the real run adds only the manifest.
    for conv in ("folder", "flat"):
        with tempfile.TemporaryDirectory() as d:
            build(d, conv)
            before = snap(d)
            expect(upgrade(d, apply=False, out=quiet) == 0 and snap(d) == before, f"layout 0 {conv}: dry run wrote")
            expect(upgrade(d, apply=True, out=quiet) == 0, f"layout 0 {conv}: upgrade failed")
            after = snap(d)
            expect(set(after) - set(before) == {MANIFEST[conv]}, f"layout 0 {conv}: changed more than the manifest")
            expect(all(after.get(k) == v for k, v in before.items()), f"layout 0 {conv}: a file's bytes changed")
            expect(_LINT.lint_corpus(d) == [], f"layout 0 {conv}: the written manifest does not lint")
            m = manifest_of(d, conv)
            expect(m.get("layout_version") == LAYOUT_VERSION and m.get("convention") == conv
                   and m.get("upgraded", {}).get("from_layout") == 0, f"layout 0 {conv}: manifest fields wrong: {m}")
            expect(upgrade(d, apply=True, out=quiet) == 0 and snap(d) == after, f"layout 0 {conv}: re-run not a no-op")

    # Layout 1 (current), each convention: nothing to do, nothing written.
    for conv in ("folder", "flat"):
        with tempfile.TemporaryDirectory() as d:
            build(d, conv, manifest=True)
            before = snap(d)
            expect(upgrade(d, apply=True, out=quiet) == 0 and snap(d) == before, f"layout 1 {conv}: not a no-op")

    # Refusals: each leaves the corpus untouched and exits 1.
    def refused(d, why):
        before = snap(d)
        expect(upgrade(d, apply=True, out=quiet) == 1 and snap(d) == before, f"not refused: {why}")

    with tempfile.TemporaryDirectory() as d:
        build(d, "folder", manifest=True)
        m = manifest_of(d, "folder")
        with open(os.path.join(d, MANIFEST["folder"]), "w", encoding="utf-8") as fh:
            json.dump(dict(m, layout_version=LAYOUT_VERSION + 1), fh)
        refused(d, "a layout newer than the kit")
        with open(os.path.join(d, MANIFEST["folder"]), "w", encoding="utf-8") as fh:
            fh.write("{not json")
        refused(d, "a malformed manifest")
        with open(os.path.join(d, MANIFEST["folder"]), "w", encoding="utf-8") as fh:
            json.dump(m, fh)
        with open(os.path.join(d, MANIFEST["flat"]), "w", encoding="utf-8") as fh:
            json.dump(dict(m, convention="flat"), fh)
        refused(d, "two manifests")
    with tempfile.TemporaryDirectory() as d:
        build(d, "flat")
        os.makedirs(os.path.join(d, "02-positioning"))
        open(os.path.join(d, "02-positioning", "territory.md"), "w").write("x")
        refused(d, "a mixed corpus without a manifest")
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "README.md"), "w").write("x")
        refused(d, "an empty corpus without a manifest")

    # The copy/verify/remove engine, through a test-only layout 2 that renames 08-evaluation to 09-review.
    def rename_eval(files, convention):
        if convention == "folder":
            return [(f, "09-review" + f[len("08-evaluation"):]) for f in sorted(files)
                    if f.startswith("08-evaluation" + os.sep)]
        return [(f, "09-review--" + f[len("08-evaluation--"):]) for f in sorted(files)
                if f.startswith("08-evaluation--")]

    real = (LAYOUT_VERSION, STEPS, _copy, _is_private, _remove, _REMOVE_ERRORS)
    try:
        LAYOUT_VERSION, STEPS = real[0] + 1, dict(real[1])
        STEPS[real[0]] = ("rename 08-evaluation to 09-review (test only)", rename_eval)
        cases = (("folder", "08-evaluation/audit-q1.md", "09-review/audit-q1.md",
                  "08-evaluation/client-notes/memo.md", "09-review/client-notes/memo.md"),
                 ("flat", "08-evaluation--audit-q1.md", "09-review--audit-q1.md",
                  "08-evaluation--.name-map.md", "09-review--.name-map.md"))
        for conv, old, new, priv, priv_moved in cases:
            for with_manifest in (True, False):          # from layout 1, and chained from layout 0
                with tempfile.TemporaryDirectory() as d:
                    build(d, conv, manifest=with_manifest)
                    before = snap(d)
                    expect(upgrade(d, apply=False, out=quiet) == 0 and snap(d) == before,
                           f"engine {conv}: dry run wrote")
                    expect(upgrade(d, apply=True, out=quiet) == 0, f"engine {conv}: upgrade failed")
                    after = snap(d)
                    expect(after.get(new) == before[old] and old not in after,
                           f"engine {conv}: {old} was not moved byte for byte to {new}")
                    expect(after.get(priv) == before[priv] and priv_moved not in after,
                           f"engine {conv}: the private {priv} was touched")
                    expect(manifest_of(d, conv).get("layout_version") == LAYOUT_VERSION,
                           f"engine {conv}: the manifest was not raised to the new layout")
                    expect(_LINT.lint_corpus(d) == [], f"engine {conv}: the manifest does not lint")

                # Negative control: a copy that does not verify aborts before any removal; the manifest is unchanged.
                with tempfile.TemporaryDirectory() as d:
                    build(d, conv, manifest=with_manifest)
                    before = snap(d)

                    def bad_copy(src, dst):
                        real[2](src, dst)
                        with open(dst, "ab") as fh:
                            fh.write(b"corrupt")
                    _copy = bad_copy
                    try:
                        rc = upgrade(d, apply=True, out=quiet)
                    finally:
                        _copy = real[2]
                    expect(rc == 1 and snap(d) == before,
                           f"negative control {conv}: a failed verify still changed the corpus or its manifest")

        # A removal that fails: exit 1 naming the path, no traceback, manifest on the old layout, a rerun finishes.
        for conv, old, new, _priv, _priv_moved in cases:
            first = old.replace("audit-q1", "audit-q0")       # sorts first, so it is removed before the failure
            first_new = new.replace("audit-q1", "audit-q0")
            for with_manifest in (True, False):
                with tempfile.TemporaryDirectory() as d:
                    build(d, conv, manifest=with_manifest)
                    with open(os.path.join(d, first), "w", encoding="utf-8") as fh:
                        fh.write("content of the first file\n")
                    before = snap(d)
                    stuck = os.path.join(d, old)

                    def stuck_remove(path):
                        if path == stuck:
                            raise PermissionError(13, "Permission denied", path)
                        real[4](path)
                    msgs = []
                    _remove = stuck_remove
                    try:
                        rc = upgrade(d, apply=True, out=msgs.append)
                    finally:
                        _remove = real[4]
                    mid = snap(d)
                    expect(rc == 1 and any(stuck in m and "FAILED" in m for m in msgs),
                           f"removal failure {conv}: not exit 1 with a message naming {old}: {rc} {msgs}")
                    expect(first not in mid and mid.get(first_new) is not None and old in mid,
                           f"removal failure {conv}: the fixture did not stop part way (first removed, stuck kept)")
                    expect(mid.get(MANIFEST[conv]) == before.get(MANIFEST[conv]),
                           f"removal failure {conv}: the manifest changed")
                    expect(manifest_of(d, conv).get("layout_version") != LAYOUT_VERSION,
                           f"removal failure {conv}: the manifest was raised to the new layout")
                    rc2 = upgrade(d, apply=True, out=quiet)
                    after = snap(d)
                    expect(rc2 == 0 and manifest_of(d, conv).get("layout_version") == LAYOUT_VERSION
                           and old not in after and first not in after
                           and after.get(new) == before[old] and after.get(first_new) == before[first]
                           and _LINT.lint_corpus(d) == [],
                           f"removal failure {conv}: the rerun did not reach the new layout")

                # Negative control: without the handling the same failure is a traceback (an uncaught OSError).
                with tempfile.TemporaryDirectory() as d:
                    build(d, conv, manifest=with_manifest)
                    stuck = os.path.join(d, old)

                    def stuck_remove2(path):
                        if path == stuck:
                            raise PermissionError(13, "Permission denied", path)
                        real[4](path)
                    _remove, _REMOVE_ERRORS = stuck_remove2, ()
                    try:
                        escaped = False
                        try:
                            upgrade(d, apply=True, out=quiet)
                        except OSError:
                            escaped = True
                    finally:
                        _remove, _REMOVE_ERRORS = real[4], real[5]
                    expect(escaped, f"negative control {conv}: without the handling the failed removal did not "
                           "raise, so the removal-failure case proves nothing")

        # Negative control: with the private-layer rule off, the same run does move the private file, so the
        # rule is what keeps it in place.
        for conv, _old, _new, priv, priv_moved in cases:
            with tempfile.TemporaryDirectory() as d:
                build(d, conv, manifest=True)
                _is_private = lambda _name: False
                try:
                    upgrade(d, apply=True, out=quiet)
                finally:
                    _is_private = real[3]
                expect(os.path.isfile(os.path.join(d, priv_moved)) and not os.path.exists(os.path.join(d, priv)),
                       f"negative control {conv}: with the private rule off {priv} stayed, so the private check "
                       "proves nothing")
    finally:
        LAYOUT_VERSION, STEPS, _copy, _is_private, _remove, _REMOVE_ERRORS = real

    if fails:
        sys.stderr.write("corpus-upgrade selftest: FAIL\n")
        for m in fails:
            sys.stderr.write(f"  - {m}\n")
        return 1
    print(f"corpus-upgrade selftest: OK (layout 0 without a manifest and layout {LAYOUT_VERSION} upgrade in both "
          "conventions; dry run writes nothing; refusals for a newer, malformed, doubled, mixed or empty corpus; a "
          "test-only layout step moves files byte for byte and leaves private layers in place; negative controls: a "
          "failed verify changes nothing, a failed removal exits 1 naming the path, leaves the manifest on the old "
          "layout and a rerun finishes (without the handling it is a traceback), and the private rule switched off does move a private file)")
    return 0


def main(argv):
    if argv and argv[0] == "selftest":
        return selftest()
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip(), file=sys.stdout if argv else sys.stderr)
        return 0 if argv else 2
    d, flags = argv[0], set(argv[1:])
    if flags - {"--dry-run", "--apply"} or flags == {"--dry-run", "--apply"}:
        print("usage: corpus-upgrade <corpus-dir> [--dry-run | --apply]  (corpus-upgrade --help for the job)",
              file=sys.stderr)
        return 2
    if not os.path.isdir(d):
        print(f"corpus-upgrade: not a directory: {d}", file=sys.stderr)
        return 2
    return upgrade(d, apply="--apply" in flags)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
