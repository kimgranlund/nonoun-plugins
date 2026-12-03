#!/usr/bin/env python3
"""Onboard a repository to SDLC: entry files, docs layout, and check mode.

Usage: onboard.py setup [--dry-run] [--force] [--init [--local] [--mode M]]   refresh the managed blocks (--init: create them)
       onboard.py check                                  report the state of every managed file
       onboard.py migrate-context [--dry-run | --apply] [--rewrite-refs] [--path P]...   move docs/ entries to CONTEXT.md
       onboard.py selftest                               run the gates on temp fixtures

Design: docs/specs/repo-onboarding/design.md. Standard library only; runs on Python 3.9.
The .sdlc layout is read through a function-local import of the sibling tickets.py, and the root
block names the resolved roadmap, notes, and archive paths (.sdlc/roadmap.md, .sdlc/notes.md, .sdlc/archive/, or
.sdlc/tickets/roadmap.md, .sdlc/notes/notes.md, .sdlc/work/archive/ with `layout: topics`, or
docs/work/ROADMAP.md, docs/work/NOTES.md, docs/work/archive/ with `work_root: docs/work`), the ticket root, and
the lane root from the sibling wtroot.py (`<bare parent>/lanes/` in a bare clone).

setup refreshes the managed blocks a file already holds and changes nothing else; it lists on
stderr each file --init would create or append a block to. setup --init also creates missing
entry files and docs/layout.md and appends a block to an unmanaged entry file, and declares
`"agent": "sdlc:factory"` in .claude/settings.json (--local: .claude/settings.local.json; --mode hybrid or live
declares sdlc:hybrid or sdlc:live, an unknown mode is refused before any write) unless
either settings file already names an agent (then --mode did not apply, and stderr says so); other keys and malformed JSON are left untouched, and under
SDLC_BACKEND=codex it writes no settings and says so on stderr. In a new repo (tickets.new_repo) with no
.sdlc/config, setup --init creates it as `work_root: docs/tickets`, and the blocks name docs/tickets/ (T-0857);
an existing .sdlc/config is never changed.
setup --dry-run prints a unified diff of every change on stdout and nothing else, and writes
nothing. setup writes the same changes; --force also replaces a managed block edited by hand.
Folder contracts (T-0920, docs/specs/repo-onboarding/icm-layout.md): a repo whose docs/layout.md declares
`## Folder contracts` with `- CONTEXT.md` is declared and gets the v2 template set (the root block links
docs/CONTEXT.md, and each docs/ hub or working folder gets a CONTEXT.md with no CLAUDE.md stub beside it); an undeclared
repo gets the v1 set, the 1.0.21 files byte for byte. setup --init declares a new repo in the docs/layout.md it creates;
a repo already set up with the v1 set (docs/AGENTS.md, or a v1 root block) gets the undeclared layout instead.
check writes nothing, prints `<label> <path>` per file, and exits 1 unless every entry file is
current and docs/layout.md is present; its session-agent line (current, other, malformed, missing; current
names the mode on stderr as `agent: mode <mode> in <path>`) never changes the exit status. Reports (malformed, newer, edited, skipped symbolic
links, size targets) go to stderr. Outside a Git work tree, or on a docs/layout.md parse error,
both commands print the reason to stderr, exit 1, and write nothing. In an undeclared repo check also prints
`legacy layout: onboard.py migrate-context --dry-run shows the move` on stderr, exit status unchanged.
migrate-context (T-0921, icm-layout.md Upgrade path steps 3 to 6) moves each docs/ folder's AGENTS.md + CLAUDE.md
pair to a CONTEXT.md. Without --apply it prints the plan per folder (source pair, target, carried bytes and their
hash, case-folded collisions, every referrer of a removed path) and the minimum plugin version, and writes nothing.
--apply runs per folder, deepest first: copy (the text outside the old sdlc block verbatim, a block of another
writer such as sdlc-lite included, then a fresh v2 block; a folder setup renders no block for keeps its old one),
verify (the copy on disk carries the same bytes and links every old target, else it stops with both files kept and
exits 1), remove (CLAUDE.md only when it is just the @AGENTS.md stub, else only its import line, then AGENTS.md).
Last, on every --apply, --rewrite-refs rewrites referrers in Markdown outside managed blocks, docs/layout.md gets
`## Folder contracts` / `- CONTEXT.md`, and the managed blocks are refreshed (the root block becomes v2). A rerun
after an interrupted run resumes. Never touched: frozen paths unless --path names the folder, report evidence
folders, work record folders, dotted folders (closed tickets, .sdlc/).

Importable from the same scripts/ dir: LayoutError, Layout, parse_layout, frozen_match,
scan_lines, has_import, find_block, digest, decide, ROWS, plan, run_setup, run_check.
"""
import argparse
import collections
import contextlib
import difflib
import functools
import hashlib
import io
import json
import itertools
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile

HOMES = '## Homes'
FROZEN = '## Frozen paths'
SECTIONS = (HOMES, FROZEN)
KINDS = '## Kinds'
DECIDE = '## Decide'
LEGACY = '## Legacy'
LEVELS = '## Levels'
GRANDFATHERED = '## Grandfathered'
CAPS = '## Caps'
FOLDER_CONTRACTS = '## Folder contracts'
OPTIONAL_SECTIONS = (KINDS, DECIDE, LEGACY, LEVELS, GRANDFATHERED, CAPS, FOLDER_CONTRACTS)
DOC_KINDS = ('work', 'specs', 'planning', 'decisions', 'designs', 'goals', 'kpi', 'references', 'guides', 'reports', 'assets', 'archive', 'other')
KIND_COLUMNS = ('id', 'kind', 'holds', 'not', 'why', 'writer', 'form', 'life', 'entry', 'read', 'owner')
KIND_REQUIRED = ('id', 'kind', 'holds', 'not', 'why', 'form', 'read')

LIST_LINE = re.compile(r'^\s*[-*+]')
HEADING = re.compile(r'^\s{0,3}(#{1,6})(?:\s|$)')
TICKED = r'`([^`]+)`'
HOME_FORM = re.compile(r'^\s*[-*+]\s+`([^`]*/)`(?:\s+takes\s+(' + TICKED + r'(?:\s*,\s*' + TICKED + r')*))?\s*$')
FROZEN_FORM = re.compile(r'^\s*[-*+]\s+' + TICKED + r'\s*$')
DECIDE_FORM = re.compile(r'^\s*(\d+)\.\s+(.*\?)\s+yes\s*->\s*`([^`]+)`\s*$')
LEVEL_FORM = re.compile(r'^\s*[-*+]\s+`([A-Z]+-\d+[a-z]?)`\s+(error|warning)\s*$')
CAP_FORM = re.compile(r'^\s*[-*+]\s+`([A-Z]+-\d+[a-z]?)`\s+(\d+)\s*$')
OTHERWISE_FORM = re.compile(r'^\s*otherwise\s*->\s*`([^`]+)`\s*$')
TABLE_SPLIT = re.compile(r'(?<!\\)\|')
SEPARATOR_CELL = re.compile(r'^:?-{3,}:?$')
SETTINGS_PATH = '.claude/settings.json'
LOCAL_SETTINGS_PATH = '.claude/settings.local.json'
FACTORY = 'sdlc:factory'
MODES = {'factory': FACTORY, 'hybrid': 'sdlc:hybrid', 'live': 'sdlc:live'}
CODEX_AGENT_NOTE = 'agent: Codex has no session-agent setting; nothing written'
FENCE_OPEN = re.compile(r'^ {0,3}(`{3,}|~{3,})(.*)$')

Layout = collections.namedtuple('Layout', 'homes frozen kinds decide legacy levels grandfathered caps contracts',
                                defaults=({}, (), [], {}, [], {}, ()))
Layout.__doc__ = ('homes: dict of home path to a tuple of globs, in file order. frozen: list of patterns. '
                  'kinds: dict of row id to a dict of the eleven registry fields, in file order. '
                  'decide: tuple of (question, id) in order, ending with ("otherwise", id); empty without a '
                  '## Decide section. legacy: list of globs. levels: dict of rule id to the level its warnings '
                  'are raised to (## Levels). grandfathered: list of globs whose names keep their pre-numbering form '
                  '(## Grandfathered). caps: dict of rule id to the number it caps (## Caps, `D-14` 12). '
                  'contracts: the folder contract names ## Folder contracts lists (only CONTEXT.md is valid); a '
                  'layout listing CONTEXT.md is declared (T-0920).')


class LayoutError(Exception):
    """A layout file that the script must stop on. Carries the file path and a 1-based line."""

    def __init__(self, path, line, reason):
        self.path, self.line, self.reason = str(path), line, reason
        super().__init__('%s:%d: %s' % (self.path, line, reason))


class SetupError(Exception):
    """A repository state that setup and check stop on before writing anything."""


# ---------------------------------------------------------------- layout file

def _split_lines(text):
    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    return [ln[:-1] if ln.endswith('\r') else ln for ln in lines]


def _parse_layout(path, skip=frozenset(), docs=True):
    """The parser. `skip` names rules to leave out; only the selftest's defective variants pass it."""
    with open(path, encoding='utf-8') as f:
        text = f.read()
    return _parse_layout_text(text, path, skip, docs)


def _cells(line):
    inner = line.strip()
    if not (inner.startswith('|') and inner.endswith('|') and len(inner) > 1):
        return None
    return [c.strip().replace('\\|', '|') for c in TABLE_SPLIT.split(inner[1:-1])]


def _parse_layout_text(text, path, skip=frozenset(), docs=True):
    """docs=False reads a layout for another tree (.sdlc): kinds are free text and the required
    ## Homes and ## Frozen paths sections and the home cross-check do not apply."""
    import roots  # function-local, as the other roots uses here
    homes, frozen, legacy, levels, grandfathered, caps, contracts = {}, [], [], {}, [], {}, []
    kinds, decide = {}, []
    otherwise = None
    state = {'header': False, 'sep': False}
    seen = {}
    section = None
    n = 0
    for n, (line, fenced) in enumerate(scan_lines(text), 1):
        if fenced:
            continue
        m = HEADING.match(line)
        if m:
            head = line.strip()
            if head in SECTIONS or head in OPTIONAL_SECTIONS:
                if head in seen and 'duplicate-heading' not in skip:
                    raise LayoutError(path, n, '%r appears twice (first at line %d)' % (head, seen[head]))
                seen.setdefault(head, n)
                section = head
            elif len(m.group(1)) <= 2:
                section = None
            continue
        if section == KINDS:
            if not line.strip():
                continue
            cells = _cells(line)
            if cells is None or len(cells) != len(KIND_COLUMNS):
                if 'kinds-form' in skip:
                    continue
                raise LayoutError(path, n, 'line under %r is not a table row of %d cells' % (KINDS, len(KIND_COLUMNS)))
            if not state['header']:
                if tuple(c.lower() for c in cells) != KIND_COLUMNS and 'kinds-form' not in skip:
                    raise LayoutError(path, n, 'header under %r must name %s' % (KINDS, ', '.join(KIND_COLUMNS)))
                state['header'] = True
                continue
            if not state['sep']:
                state['sep'] = True
                if all(SEPARATOR_CELL.match(c) for c in cells):
                    continue
                if 'kinds-form' not in skip:
                    raise LayoutError(path, n, 'the row after the header under %r must be a separator row' % KINDS)
            row = dict(zip(KIND_COLUMNS, cells))
            for col in KIND_REQUIRED:
                if row[col] in ('', '-') and 'kinds-form' not in skip:
                    raise LayoutError(path, n, 'row under %r has no value for required column %r' % (KINDS, col))
            rid = row['id'].strip('`')
            row['id'] = rid
            row['kind'] = row['kind'].strip('`')
            if rid in kinds and 'kinds-duplicate' not in skip:
                raise LayoutError(path, n, 'row id %r is listed twice under %r' % (rid, KINDS))
            if docs and row['kind'] not in DOC_KINDS and 'kind-unknown' not in skip:
                raise LayoutError(path, n, 'kind %r is not one of %s' % (row['kind'], ', '.join(DOC_KINDS)))
            kinds[rid] = row
            state.setdefault('lines', {})[rid] = n
            continue
        if section == DECIDE:
            if not line.strip():
                continue
            if otherwise is not None and 'decide-form' not in skip:
                raise LayoutError(path, n, 'line after the otherwise line under %r' % DECIDE)
            m = OTHERWISE_FORM.match(line)
            if m:
                otherwise = m.group(1)
                continue
            m = DECIDE_FORM.match(line)
            if not m:
                if 'decide-form' in skip:
                    continue
                raise LayoutError(path, n, 'line under %r is not `N. <question>? yes -> `id`` or `otherwise -> `id``' % DECIDE)
            if int(m.group(1)) != len(decide) + 1 and 'decide-form' not in skip:
                raise LayoutError(path, n, 'decide line is numbered %s, expected %d' % (m.group(1), len(decide) + 1))
            decide.append((m.group(2), m.group(3)))
            continue
        if section is None or not LIST_LINE.match(line):
            continue
        if section == LEVELS:
            m = LEVEL_FORM.match(line)
            if not m:
                if 'levels-form' in skip:
                    continue
                raise LayoutError(path, n, 'list line under %r is not `<rule>` error|warning' % LEVELS)
            levels[m.group(1)] = m.group(2)
            continue
        if section == FOLDER_CONTRACTS:
            if roots.contract_line_name(line) != CONTRACT and 'contracts-form' not in skip:
                raise LayoutError(path, n, 'list line under %r is not - %s' % (FOLDER_CONTRACTS, CONTRACT))
            continue
        if section == CAPS:
            m = CAP_FORM.match(line)
            if not m:
                if 'caps-form' in skip:
                    continue
                raise LayoutError(path, n, 'list line under %r is not `<rule>` <number>' % CAPS)
            caps[m.group(1)] = int(m.group(2))
            continue
        if section == HOMES:
            m = HOME_FORM.match(line)
            if not m:
                if 'form' in skip:
                    continue
                raise LayoutError(path, n, 'list line under %r is not `<home>/` [takes `<glob>`, ...]' % HOMES)
            home = m.group(1)
            globs = tuple(re.findall(TICKED, m.group(2))) if m.group(2) else ()
            if home in homes and 'duplicate-home' not in skip:
                raise LayoutError(path, n, 'home %r is listed twice' % home)
            homes[home] = globs
        else:
            m = FROZEN_FORM.match(line)
            if not m:
                if 'form' in skip and section == FROZEN:
                    continue
                if 'legacy-form' in skip and section in (LEGACY, GRANDFATHERED):
                    continue
                raise LayoutError(path, n, 'list line under %r is not one `<glob>`: write one backticked glob per '
                                           'line, such as - `docs/adr/**`' % section)
            {FROZEN: frozen, LEGACY: legacy, GRANDFATHERED: grandfathered}[section].append(m.group(1))
    if docs:
        for head in SECTIONS:
            if head not in seen:
                raise LayoutError(path, max(n, 1), 'section heading %r is missing' % head)
        if 'kinds-home' not in skip:
            for rid, ln in state.get('lines', {}).items():
                if rid not in homes:
                    raise LayoutError(path, ln, 'row id %r under %r is not a home listed under %r' % (rid, KINDS, HOMES))
    if DECIDE in seen and otherwise is None and 'decide-form' not in skip:
        raise LayoutError(path, max(n, 1), '%r has no otherwise line' % DECIDE)
    # the declaration is read by roots (T-0932), the one reader of the section, on the text outside code fences
    if roots.contracts_declared_text('\n'.join(line for line, fenced in scan_lines(text) if not fenced)):
        contracts.append(CONTRACT)
    return Layout(homes, frozen, kinds, tuple(decide) + ((('otherwise', otherwise),) if otherwise else ()), legacy,
                  levels, grandfathered, caps, tuple(contracts))


def parse_layout(path, docs=True):
    """Parse a layout file into Layout. Raises LayoutError with file and line.

    docs=True is docs/layout.md; docs=False is another tree's layout (.sdlc/layout.md)."""
    return _parse_layout(path, docs=docs)


def _glob_regex(pattern):
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith('**/', i):
            out.append('(?:.*/)?')
            i += 3
        elif pattern.startswith('**', i):
            out.append('.*')
            i += 2
        elif pattern[i] == '*':
            out.append('[^/]*')
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return ''.join(out)


def _norm(relpath):
    p = str(relpath).replace(os.sep, '/')
    while p.startswith('./'):
        p = p[2:]
    return p


def frozen_match(pattern, relpath):
    """True when relpath (relative to the repository root) is under the frozen pattern.

    A pattern ending in '/' matches everything under that folder. '*' matches within one path
    segment and '**' matches across segments.
    """
    pattern, relpath = _norm(pattern), _norm(relpath)
    if pattern.endswith('/'):
        rx = '^' + _glob_regex(pattern.rstrip('/')) + '(?:/.*)?$'
    else:
        rx = '^' + _glob_regex(pattern) + '$'
    return re.match(rx, relpath) is not None


def _frozen(patterns, relpath):
    """True when a frozen pattern matches relpath or a folder that holds it."""
    parts = _norm(relpath).split('/')
    paths = ['/'.join(parts[:i]) for i in range(1, len(parts) + 1)]
    return any(frozen_match(p, q) for p in patterns for q in paths)


# ---------------------------------------------------------------- entry files

def scan_lines(text):
    """Yield (line, in_fence) for each line. Fence lines themselves count as inside the fence.

    A fence opens with three or more backticks or tildes after at most three spaces, and closes
    with the same character repeated at least as often and nothing else on the line. An unclosed
    fence runs to the end of the text.
    """
    fence = None
    for line in _split_lines(text):
        if fence is None:
            m = FENCE_OPEN.match(line)
            if m and not (m.group(1)[0] == '`' and '`' in m.group(2)):
                fence = m.group(1)
                yield line, True
                continue
            yield line, False
        else:
            s = line.strip()
            indent = len(line) - len(line.lstrip(' '))
            if indent <= 3 and s and set(s) == {fence[0]} and len(s) >= len(fence):
                fence = None
            yield line, True


IMPORTS = ('@AGENTS.md', '@./AGENTS.md')


def _has_import(text, fences=True):
    for line, fenced in scan_lines(text):
        if fenced and fences:
            continue
        if line.rstrip() in IMPORTS:
            return True
    return False


def has_import(text):
    """True when a line outside any code fence, trailing whitespace removed, imports AGENTS.md."""
    return _has_import(text)


LINK = re.compile(r'\[[^\]]*\]\(<?([^)\s>]+)>?(?:\s+"[^"]*")?\)')
IMPORT_LINE = re.compile(r'^@(\S+)\s*$')


# A folder contract in the full ICM form (docs/specs/repo-onboarding/icm-layout.md). Read beside the legacy
# AGENTS.md and CLAUDE.md pair in any repo; setup writes one only in a declared repo (T-0920).
CONTRACT = 'CONTEXT.md'


def declared(layout):
    """True when the layout's ## Folder contracts lists CONTEXT.md: setup then renders the v2 folder-contract set."""
    return CONTRACT in layout.contracts


def _entry_paths(root, contracts=True):
    r = subprocess.run(['git', '-C', root, 'ls-files', '-z'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    paths = [p.decode('utf-8', 'surrogateescape') for p in r.stdout.split(b'\0')]
    names = ('AGENTS.md', 'CLAUDE.md') + ((CONTRACT,) if contracts else ())
    return sorted(p for p in paths if p.rsplit('/', 1)[-1] in names and os.path.isfile(os.path.join(root, p)))


def _targets(text, links=True):
    for line, fenced in scan_lines(text):
        if fenced:
            continue
        m = IMPORT_LINE.match(line)
        if m:
            yield m.group(1)
        if links:
            for m in LINK.finditer(re.sub(r'`[^`]*`', '', line)):
                yield m.group(1)


def resolve_entries(root, check_import=True, check_links=True, contracts=True):
    """Problem lines for tracked entry files: an AGENTS.md without a CLAUDE.md importing it, and a link or
    @import that names no file. A CONTEXT.md needs no sibling, and an AGENTS.md beside one needs no CLAUDE.md
    (setup plans no pair there). The keyword switches exist only for the selftest's defective variants."""
    problems = []
    tracked = _entry_paths(root, contracts)
    for path in tracked:
        folder = path.rsplit('/', 1)[0] if '/' in path else ''
        name = path.rsplit('/', 1)[-1]
        beside = contracts and os.path.isfile(os.path.join(root, *(folder.split('/') if folder else []), CONTRACT))
        if name == 'AGENTS.md' and check_import and not beside:
            sibling = (folder + '/' if folder else '') + 'CLAUDE.md'
            full = os.path.join(root, *sibling.split('/'))
            if not os.path.isfile(full) or not has_import(_read(full)):
                problems.append('no-import %s' % sibling)
        if not check_links:
            continue
        for target in _targets(_read(os.path.join(root, *path.split('/')))):
            if re.match(r'^([a-zA-Z][a-zA-Z0-9+.-]*:|#|/|~)', target):
                continue
            rel = target.split('#', 1)[0].split('?', 1)[0]
            if rel and not os.path.exists(os.path.normpath(os.path.join(root, folder, rel))):
                problems.append('broken-link %s: %s' % (path, target))
    return problems


# ---------------------------------------------------------------- templates

# Template sets (T-0920). v1 is the 1.0.21 set, frozen: an undeclared repo renders it byte for byte, the root CLAUDE.md
# stub is v1 in every repo, and tickets.py stamps its router blocks with it. v2 is the folder-contract set a declared
# repo renders: the root block linking docs/CONTEXT.md and the CONTEXT.md shapes. A later change bumps only its set.
TEMPLATE_VERSION = 1
CONTRACT_VERSION = 2

TEMPLATE_START = '<!-- sdlc:managed:start v<N> sha256:<H> -->'
START_MARKER = '<!-- sdlc:managed:start v%d sha256:%s -->'
END_MARKER = '<!-- sdlc:managed:end -->'
START_PREFIX = '<!-- sdlc:managed:start'
END_PREFIX = '<!-- sdlc:managed:end'
START_RE = re.compile(r'<!-- sdlc:managed:start v([0-9]+) sha256:([0-9a-f]{12}) -->\Z')

# The template texts are copied byte for byte from the design's Templates section.
ROOT_DOCS_LINE = 'Read [the docs entry](docs/AGENTS.md) before adding or moving a document.'
ROOT_CONTRACT_LINE = 'Read [the docs contract](docs/CONTEXT.md) before adding or moving a document.'
ROOT_AGENTS_TEMPLATE = """\
# <repository folder name>

## What this repository is

## Shared rules

## Checks

<!-- sdlc:managed:start v<N> sha256:<H> -->
## Documents

Read [the docs entry](docs/AGENTS.md) before adding or moving a document.

Managed by SDLC onboard, template <N>.

## Work records

`.sdlc/` holds SDLC tickets and their task plans (plan docs under review go to `docs/planning/`); run records live in the git-ignored `.sdlc/runtime/tasks/<folder>/`, and a closed ticket keeps only its `handoff.md` with its `## Outcome`.

- Pick the lane first with `steps.py lane <task dir>` (in the plugin's `scripts/` folder): `solo` is the default for ticket levels L1 and L2, `/sdlc:fix` runs only when asked or when the lane script prints `fix`, and the full chain (`/sdlc:chain`) needs a stated reason (an L4 or L5 step, a merge step, or cross-cutting scope). Roles launch with `run.sh`. Do not spawn another plugin's builder, planner, or reviewer agent in their place.
- Worktrees: lanes live in `../<repo>.worktrees/` (`wtroot.py root`, in the plugin's `scripts/` folder). Lane open, the solo and verifier runs in a lane, land and close write `.git` or the lane tree outside the checkout, so under Codex run them with full access, not the `workspace-write` sandbox.
- Several hosts in one repo (Claude Code, Codex, Pi): one factory writes main; a worker writes only its locked lane, commits nothing, and runs `lanes.py ready` when done (the Lanes section of the plugin's `AGENTS.md`).
- Handoff files follow the `sdlc:handoff-format` skill.
- Tickets are created, closed, and archived through the `sdlc:ticket` skill.
- `.sdlc/roadmap.md` is generated. Do not edit it by hand.
- `.sdlc/messages/` is a local mailbox. Never commit it; a `.gitignore` line for it is advised.
- Do not move or rewrite a finished run record. Write no loose file at the top of `.sdlc/` or the project root: notes go to `.sdlc/notes.md`, an answer to another agent goes by `messages.py send`. The `.sdlc/AGENTS.md` Folder layout lists what may sit at the top; `tickets.py check` warns on anything else and `tickets.py tidy` moves it into `.sdlc/archive/`.
<!-- sdlc:managed:end -->
"""

CLAUDE_TEMPLATE = """\
<!-- sdlc:managed:start v<N> sha256:<H> -->
@AGENTS.md
<!-- sdlc:managed:end -->
"""

DOCS_AGENTS_TEMPLATE = """\
<!-- sdlc:managed:start v<N> sha256:<H> -->
# Documents

Pick one home from the table, then read one file. Placement effect unproven; see the docs-schema design.

| Home | Holds | Never holds |
|---|---|---|
| `work/` | Ticket and task folders, the generated `ROADMAP.md` and `NOTES.md` | Designs and plans under review -> `planning/` |
| `specs/` | What the system is and must do; edited in place | Proposals, dated evidence, steps |
| `planning/` | Proposals, roadmaps, plans under review (`status:`) | What exists today |
| `decisions/` | One numbered decision per file, immutable once accepted | Narrative design |
| `designs/` | Ratified grill designs, one file per round, write-once; `supersedes:` names the design a re-grill replaces | Edits to a ratified design, single decisions -> `decisions/` |
| `goals/` | One intended outcome per file (`G-NNN`): owner, status, the KPIs that show it is met | Change plans, tickets, result values |
| `kpi/` | One measure per file (`K-NNN`): command, unit, target, the goals it serves | Values over time, thresholds nobody can run |
| `references/` | Lookup tables, listings, glossaries | Procedures, opinions |
| `guides/` | How-to and operating procedures | Lookup tables, design |
| `reports/` | Dated evidence: runs, reviews, audits, releases | Instructions, living specs |
| `assets/` | Non-Markdown files cited by a document | Markdown |
| `archive/` | Superseded or retired documents | Live documents |
| `other/` | Unsorted inbox with `owner:` and `review-by:` | Anything with a clear home |

## Which home

The first line that matches wins.

1. A ticket or task record, or the generated roadmap or notes file: `work/`.
2. Picture, diagram source or data file: `assets/`.
3. Evidence of something that happened on a date: `reports/`.
4. One choice with its reasons: `decisions/`.
5. A proposal, roadmap or plan under review: `planning/`.
6. An outcome to steer toward, with an owner and a status: `goals/`.
7. A measure with a command that runs it, a unit and a target: `kpi/`.
8. Steps a person follows: `guides/`.
9. A table, listing or glossary you look things up in: `references/`.
10. A ratified design from a grill round, kept write-once: `designs/`.
11. What the system is or must do: `specs/`.
12. Retired or superseded: `archive/`.
13. None of the above, or unsure: `other/`.

## Adding a document

1. Pick the home above; [the layout](layout.md) lists any extra homes.
2. Name it lowercase kebab-case; reports lead with `YYYY-MM-DD-`. A home whose `## Kinds` form in [the layout](layout.md) is numbered (such as `NNNN-slug.md`) takes the next number from `docs_check.py next docs/<home>`, or by hand: read the highest existing number and held ref, then run `git update-ref refs/sdlc/doc-ids/<home>/<NNNN> "$(printf 'docs/<home>/<NNNN>\\n' | git hash-object -w --stdin)" ""`, which is create-only.
3. When its folder has an `AGENTS.md`, add a link to it there, outside the generated managed block, since a hand edit inside the block fails its stamp. When the folder has none, the onboard setup lists it in the Contents of `docs/AGENTS.md`.
4. Put dated evidence in its own file under `reports/`. Do not add it to an entry file.
5. Find the document's type in `specs/doc-standards/README.md`, when this repository has it, and follow the card its row names.

## Contents

<a link to README.md when it exists>
<one link per topic: to its entry, or to its single document>
<one line per home that exists: a link to its README.md, or the folder name>
<one link per loose document>
<!-- sdlc:managed:end -->
"""

LAYOUT_V1 = """\
# Layout

Any other folder directly under `docs/` is a topic. It holds the designs, specifications, and decisions for one concept.

## Homes

- `work/`
- `specs/`
- `planning/`
- `decisions/`
- `designs/`
- `goals/`
- `kpi/`
- `references/`
- `guides/`
- `reports/`
- `assets/`
- `archive/`
- `other/`

## Kinds

| id | kind | holds | not | why | writer | form | life | entry | read | owner |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `work/` | work | ticket and task folders, the generated `ROADMAP.md` and `NOTES.md` | designs and plans under review -> `planning/` | work records next to the docs they change | `tickets.py` | `NNNN-slug/handoff.md`, `ROADMAP.md`, `NOTES.md` | close dot-renames in place | - | running or closing a ticket | `tickets.py` |
| `specs/` | specs | what the system is and must do | plans -> `planning/` | one place to trust | people | kebab-case | supersede to `archive/` | - | defining the system | `docs_check.py` |
| `planning/` | planning | proposals and plans under review | built facts -> `specs/` | decisions need a place | people | `status:` front matter | accept, then `archive/` | - | deciding or scheduling | `docs_check.py` |
| `decisions/` | decisions | one numbered decision per file | narrative -> `specs/` | reasons outlive people | people | `NNNN-slug.md`, `status:` | supersede | - | asking why | `docs_check.py` |
| `designs/` | designs | ratified grill designs, one file per round | edits in place -> a new file with `supersedes:` | a design stays as ratified | grill | kebab-case, `supersedes:` | write-once; a re-grill adds a new file | - | asking what a design settled | `docs_check.py` |
| `goals/` | goals | one intended outcome per file | change plans -> `planning/` | steering needs a record | people | `NNN-slug.md`, `status:` | achieve or drop, then `archive/` | - | steering the work | `docs_check.py` |
| `kpi/` | kpi | one measure per file | values over time -> `reports/` | a number needs a command | people | `NNN-slug.md`, `measure:` | edit in place | - | measuring an outcome | `docs_check.py` |
| `references/` | references | lookup tables and listings | steps -> `guides/` | fast lookup | people | kebab-case | edit in place | - | looking something up | `docs_check.py` |
| `guides/` | guides | procedures a person follows | tables -> `references/` | do, not explain | people | kebab-case | edit in place | - | doing a task | `docs_check.py` |
| `reports/` | reports | dated evidence | steps -> `guides/` | evidence stays fixed | people | `YYYY-MM-DD-slug.md` | immutable | - | checking what was verified | `docs_check.py` |
| `assets/` | assets | non-Markdown files cited by a document | Markdown -> its home | keep prose clean | people | kebab-case | with its citer | - | opening a cited file | `docs_check.py` |
| `archive/` | archive | superseded or retired documents | live documents -> their home | history without noise | people | `status:`, `superseded-by:` | keep | - | researching history | `docs_check.py` |
| `other/` | other | unsorted documents | anything with a home -> that home | a visible backlog | anyone | `owner:`, `review-by:` | review-by date | - | sorting the inbox | `docs_check.py` |

## Decide

1. Is it a ticket or task record, or the generated roadmap or notes file? yes -> `work/`
2. Is it a picture, diagram source or data file? yes -> `assets/`
3. Is it evidence of something that happened on a date? yes -> `reports/`
4. Is it one choice with its reasons and alternatives? yes -> `decisions/`
5. Is it a proposal, roadmap or plan under review? yes -> `planning/`
6. Is it an outcome to steer toward, with an owner and a status? yes -> `goals/`
7. Is it a measure with a command that runs it, a unit and a target? yes -> `kpi/`
8. Is it steps a person follows? yes -> `guides/`
9. Is it a table, listing or glossary you look things up in? yes -> `references/`
10. Is it a ratified design from a grill round, kept write-once? yes -> `designs/`
11. Does it describe what the system is or must do? yes -> `specs/`
12. Is it retired or superseded? yes -> `archive/`
otherwise -> `other/`

## Frozen paths

- `docs/reports/`

## Legacy
"""

# The layout setup --init writes in a new repo: the 1.0.21 layout (LAYOUT_V1, frozen) declaring folder contracts.
LAYOUT_TEMPLATE = LAYOUT_V1 + """\

## Folder contracts

- CONTEXT.md
"""

TOPIC_AGENTS_TEMPLATE = """\
# <topic folder name>

Describe what this topic covers.

<!-- sdlc:managed:start v<N> sha256:<H> -->
## Contents

<a link to README.md when it exists, then one link per document>
<!-- sdlc:managed:end -->
"""

# The v2 folder-contract set (T-0920; shapes from docs/specs/repo-onboarding/icm-layout.md, CONTEXT.md shapes).
# The root block differs from v1 only in its docs line; docs/CONTEXT.md is the docs/AGENTS.md block with step 3
# naming the folder's CONTEXT.md. Starter text above each block is written once, on create.
ROOT_CONTEXT_TEMPLATE = (ROOT_AGENTS_TEMPLATE.replace(ROOT_DOCS_LINE, ROOT_CONTRACT_LINE)  # T-0930: the router moved
                         .replace('The `.sdlc/AGENTS.md` Folder layout', 'The `.sdlc/CONTEXT.md` Folder layout'))
DOCS_STEP3 = ('3. When its folder has an `AGENTS.md`, add a link to it there, outside the generated managed block, since a '
              'hand edit inside the block fails its stamp. When the folder has none, the onboard setup lists it in the '
              'Contents of `docs/AGENTS.md`.')
CONTRACT_STEP3 = ('3. When its folder has a `CONTEXT.md`, add a link to it there, outside the generated managed block, since '
                  'a hand edit inside the block fails its stamp. When the folder has none, the onboard setup lists it in '
                  'the Contents of `docs/CONTEXT.md`.')
DOCS_CONTEXT_TEMPLATE = DOCS_AGENTS_TEMPLATE.replace(DOCS_STEP3, CONTRACT_STEP3)

HUB_STARTER = 'Say what this folder holds and what it never holds.'
HUB_CONTEXT_TEMPLATE = """\
# <folder name>

Say what this folder holds and what it never holds.

<!-- sdlc:managed:start v<N> sha256:<H> -->
## Contents

<a link to README.md when it exists, then one link per document>
<!-- sdlc:managed:end -->
"""

WORKING_CONTEXT_TEMPLATE = """\
# <folder name>

One job: say in one sentence the subject these documents specify.

## Reads

- Name the contracts a change here follows, as paths.

## Writes

- Name the documents that belong here and their naming, and where other documents go.

## Check

- `python3 <plugin-root>/scripts/docs_check.py`

<!-- sdlc:managed:start v<N> sha256:<H> -->
## Contents

<a link to README.md when it exists, then one link per document>
<!-- sdlc:managed:end -->
"""

PH_README = '<a link to README.md when it exists>'
PH_TOPICS = '<one link per topic: to its entry, or to its single document>'
PH_HOMES = '<one line per home that exists: a link to its README.md, or the folder name>'
PH_LOOSE = '<one link per loose document>'
PH_TOPIC_DOCS = '<a link to README.md when it exists, then one link per document>'

LAYOUT_PATH = 'docs/layout.md'
NOT_DOCUMENTS = ('AGENTS.md', 'CLAUDE.md', 'README.md', CONTRACT)
MARKDOWN = ('.md', '.markdown')
ENTRY_THRESHOLD = 2
ROOT_SIZE_TARGET = 60
NESTED_SIZE_TARGET = 30
TOP_ENTRIES = ('docs/AGENTS.md', 'docs/' + CONTRACT)  # held to ROOT_SIZE_TARGET, as the root entry is

Template = collections.namedtuple('Template', 'before block after version', defaults=(TEMPLATE_VERSION,))
Template.__doc__ = ('One entry file: starter text before the block, the block text, starter text after it, and the '
                    'template set version its marker carries.')

Model = collections.namedtuple('Model',
                               'name topics homes loose readme nested roadmap notes archive tickets lanes work_home '
                               'contracts declared kept',
                               defaults=((), '.sdlc/roadmap.md', '.sdlc/notes.md', '.sdlc/archive/', '.sdlc/',
                                         '../<repo>.worktrees/', 'work/', frozenset(), False, frozenset()))
Model.__doc__ = ('name: repository folder name. topics: list of Topic with one or more documents. '
                 'homes: list of Home that exist. loose: documents directly in docs/. '
                 'readme: docs/README.md exists. nested: list of Topic for a home, or a topic folder '
                 'under a home, that holds two or more documents (name is the path under docs/). '
                 'roadmap, notes: the resolved roadmap and notes paths relative to the root, posix form. '
                 'archive: the resolved tidy archive folder, the same form with a trailing slash. '
                 'tickets: the ticket root, the same form, or None with no .sdlc/ folder (the block then '
                 'keeps no .sdlc/ line). lanes: the lane root as the block names it. work_home: the docs home '
                 'the docs/AGENTS.md table names for tickets: work/, or the layout\'s kind work home when the '
                 'layout lists no work/ home (T-0857: tickets/ in a newly onboarded repo). '
                 'contracts: folders under docs/ (topic, home, or nested names) that hold a CONTEXT.md; a link to '
                 'such a folder\'s entry names its CONTEXT.md. declared: docs/layout.md declares folder contracts, so '
                 'the v2 set renders (T-0920). '
                 'kept: nested names whose entry a frozen path keeps setup from writing; a link names what exists.')
NO_SDLC_LINE = 'SDLC tickets are not set up here: the repository has no `.sdlc/` folder.'
Topic = collections.namedtuple('Topic', 'name docs readme')
Home = collections.namedtuple('Home', 'path readme entry', defaults=(False,))
NESTED_LINK_CAP = 20


def _split_keep(text):
    """Split on LF only, keeping each line's ending. Aligned line for line with scan_lines."""
    return re.findall(r'[^\n]*\n|[^\n]+\Z', text)


def _split_template(text):
    lines = _split_keep(text)
    i = lines.index(TEMPLATE_START + '\n')
    j = lines.index(END_MARKER + '\n')
    return Template(''.join(lines[:i]), ''.join(lines[i + 1:j]), ''.join(lines[j + 1:]))


def _substitute(text, table):
    """Replace each whole placeholder line named in table with zero or more lines."""
    out = []
    for line in _split_keep(text):
        key = line[:-1] if line.endswith('\n') else line
        if key in table:
            out.extend(item + '\n' for item in table[key])
        else:
            out.append(line)
    return ''.join(out)


def _entry(model, folder):
    """The entry file a link to folder (a name under docs/) names: CONTEXT.md when one exists there, or in a declared
    repo when setup writes it (the folder is not kept); else AGENTS.md."""
    name = folder.rstrip('/')
    contract = name in model.contracts or (model.declared and name not in model.kept)
    return folder + '/' + (CONTRACT if contract else 'AGENTS.md')


def _link(text, target):
    text = text.replace('\\', '\\\\').replace('[', '\\[').replace(']', '\\]')
    if any(c in target for c in ' ()<>'):
        target = '<%s>' % target.replace('<', '%3C').replace('>', '%3E')
    return '- [%s](%s)' % (text, target)


def digest(text):
    """First 12 hex characters of the SHA-256 of text, line endings normalized to LF."""
    data = text.replace('\r\n', '\n').encode('utf-8', 'surrogateescape')
    return hashlib.sha256(data).hexdigest()[:12]


def wrap_block(block, version=TEMPLATE_VERSION):
    """The managed region: start marker (version and hash of block), block, end marker."""
    return START_MARKER % (version, digest(block)) + '\n' + block + END_MARKER + '\n'


def _work_home(tickets):
    """T-0857: the docs home name holding the tickets when the ticket root is docs/<name>/ for a name other than
    work (work_root: docs/tickets gives tickets), else None; a docs/layout.md that setup creates names it in
    place of the work/ home, and docs/AGENTS.md follows the layout (Model.work_home)."""
    m = re.fullmatch(r'docs/([a-z0-9][a-z0-9-]*)/', tickets or '')
    return m.group(1) if m and m.group(1) != 'work' else None


def _rename_work_home(text, tickets):
    """The layout text with every `work/` home named `<name>/` when _work_home(tickets) gives one, else unchanged."""
    name = _work_home(tickets)
    return text.replace('`work/`', '`%s/`' % name) if name else text


def render_templates(model):
    """Every entry file for the model, in write order: relpath -> Template.

    An undeclared repo gets the v1 set, the 1.0.21 files: an AGENTS.md beside a CLAUDE.md stub in docs/ and in each
    folder with an entry. A declared repo (model.declared) gets the v2 folder-contract set: docs/CONTEXT.md, and a hub
    CONTEXT.md (it links a child contract) or a working one per folder, with no stub beside any. The root block is v2,
    linking docs/CONTEXT.md, in a declared repo only; the root CLAUDE.md stub is v1 in both."""
    v2 = model.declared
    rv = CONTRACT_VERSION if v2 else TEMPLATE_VERSION
    n = str(rv)
    out = collections.OrderedDict()
    t = _split_template(ROOT_CONTEXT_TEMPLATE if v2 else ROOT_AGENTS_TEMPLATE)
    out['AGENTS.md'] = Template(t.before.replace('<repository folder name>', model.name),
                                t.block.replace('<N>', n).replace('.sdlc/roadmap.md', model.roadmap)
                                .replace('.sdlc/notes.md', model.notes).replace('.sdlc/archive/', model.archive)
                                .replace('`.sdlc/` holds', '`%s` holds' % (model.tickets or '.sdlc/'))
                                .replace('`../<repo>.worktrees/`', '`%s`' % model.lanes),
                                t.after, rv)
    if model.tickets is None:
        out['AGENTS.md'] = out['AGENTS.md']._replace(block=''.join(
            NO_SDLC_LINE + '\n' if line.startswith('`') else line
            for line in _split_keep(out['AGENTS.md'].block) if line.startswith('`') or '.sdlc' not in line))
    stub = _split_template(CLAUDE_TEMPLATE)
    out['CLAUDE.md'] = stub
    topic_lines, home_lines, loose_lines = [], [], []
    for topic in model.topics:
        if len(topic.docs) >= ENTRY_THRESHOLD:
            topic_lines.append(_link(topic.name + '/', _entry(model, topic.name)))
        else:
            topic_lines.append(_link(topic.name + '/' + topic.docs[0], topic.name + '/' + topic.docs[0]))
    for home in model.homes:
        # A declared repo links a home's own CONTEXT.md even beside a README.md: a contract loads on neither host,
        # so its parent link is its only route. An undeclared repo keeps the 1.0.21 README link.
        if home.readme and not (v2 and home.entry):
            home_lines.append(_link(home.path, home.path + 'README.md'))
        elif home.entry:
            home_lines.append(_link(home.path, _entry(model, home.path.rstrip('/'))))
        else:
            home_lines.append('- `%s`' % home.path)
    for doc in model.loose:
        loose_lines.append(_link(doc, doc))
    name, version = (CONTRACT, CONTRACT_VERSION) if v2 else ('AGENTS.md', TEMPLATE_VERSION)
    docs = DOCS_CONTEXT_TEMPLATE if v2 else DOCS_AGENTS_TEMPLATE
    t = _split_template(docs.replace('`work/`', '`%s`' % model.work_home))
    out['docs/' + name] = Template(t.before, _substitute(
        t.block, {PH_README: [_link('README.md', 'README.md')] if model.readme else [],
                  PH_TOPICS: topic_lines, PH_HOMES: home_lines, PH_LOOSE: loose_lines}), t.after, version)
    if not v2:
        out['docs/CLAUDE.md'] = stub
    entry_tmpl = _split_template(WORKING_CONTEXT_TEMPLATE if v2 else TOPIC_AGENTS_TEMPLATE)
    hub_tmpl = _split_template(HUB_CONTEXT_TEMPLATE) if v2 else entry_tmpl

    def folder_entry(base, title, links, hub=False):
        t = hub_tmpl if hub else entry_tmpl
        out[base + name] = Template(t.before.replace('<topic folder name>', title).replace('<folder name>', title),
                                    _substitute(t.block, {PH_TOPIC_DOCS: links}), t.after, version)
        if not v2:
            out[base + 'CLAUDE.md'] = stub

    for topic in model.topics:
        if len(topic.docs) < ENTRY_THRESHOLD:
            continue
        links = [_link('README.md', 'README.md')] if topic.readme else []
        links.extend(_link(doc, doc) for doc in topic.docs)
        folder_entry('docs/%s/' % topic.name, topic.name, links)
    entries = {t.name for t in model.nested}
    for topic in model.nested:
        links = [_link('README.md', 'README.md')] if topic.readme else []
        direct = [d for d in topic.docs if '/' not in d]
        subs = sorted({d.split('/', 1)[0] for d in topic.docs if '/' in d})
        children = [_link(sub + '/', _entry(model, topic.name + '/' + sub)[len(topic.name) + 1:])
                    for sub in subs if topic.name + '/' + sub in entries]
        links.extend(children)
        loose_subs = [d for d in topic.docs if '/' in d and topic.name + '/' + d.split('/', 1)[0] not in entries]
        shown = (direct + loose_subs)[:NESTED_LINK_CAP]
        links.extend(_link(doc, doc) for doc in shown)
        more = len(direct) + len(loose_subs) - len(shown)
        if more > 0:
            links.append('- and %d more documents in this folder' % more)
        folder_entry('docs/%s/' % topic.name, topic.name.rsplit('/', 1)[-1], links, hub=bool(children))
    return out


# ---------------------------------------------------------------- repository model

def repo_root(cwd=None):
    """`git rev-parse --show-toplevel` from cwd, or None outside a Git work tree."""
    try:
        r = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=cwd,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError:
        return None
    top = r.stdout.decode('utf-8', 'surrogateescape').rstrip('\n')
    return top if r.returncode == 0 and top else None


def list_documents(root):
    """Tracked Markdown files that exist, other than entry files, README.md, and docs/layout.md."""
    try:
        r = subprocess.run(['git', '-C', root, 'ls-files', '-z'],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError as e:
        raise SetupError('git ls-files failed: %s' % e)
    if r.returncode:
        raise SetupError('git ls-files failed: %s' % r.stderr.decode('utf-8', 'replace').strip())
    docs = []
    for raw in r.stdout.split(b'\0'):
        path = raw.decode('utf-8', 'surrogateescape')
        if not path or not path.lower().endswith(MARKDOWN):
            continue
        if path.rsplit('/', 1)[-1] in NOT_DOCUMENTS or path == LAYOUT_PATH:
            continue
        if os.path.isfile(os.path.join(root, path)):
            docs.append(path)
    return sorted(docs)


def build_model(root, layout, documents, sdlc_config=None):
    """Topics, existing homes, and loose documents, per the design's Definitions. sdlc_config is the text
    .sdlc/config is about to get (T-0814); the .sdlc paths then come from it, not from disk."""
    homes = list(layout.homes)
    loose, topics = [], collections.OrderedDict()
    for path in documents:
        if not path.startswith('docs/'):
            continue
        rel = path[len('docs/'):]
        if '/' not in rel:
            loose.append(rel)
            continue
        name = rel.split('/', 1)[0]
        if name + '/' in layout.homes or any(rel.startswith(h) for h in homes):
            continue
        if _frozen(layout.frozen, 'docs/' + name):
            continue
        topics.setdefault(name, []).append(rel[len(name) + 1:])
    topic_list = [Topic(name, sorted(topics[name]),
                        os.path.isfile(os.path.join(root, 'docs', name, 'README.md')))
                  for name in sorted(topics)]
    nested = _nested_topics(root, layout, documents)
    # plan never writes a frozen home's entry, so Contents links one only when it already exists.
    contracts = frozenset(name for name in [t.name for t in topic_list] + [t.name for t in nested]
                          if os.path.isfile(os.path.join(root, 'docs', *name.split('/'), CONTRACT)))
    own = CONTRACT if declared(layout) else 'AGENTS.md'
    kept = frozenset(t.name for t in nested if _frozen(layout.frozen, 'docs/%s/%s' % (t.name, own)))
    entries = {t.name + '/' for t in nested if t.name not in kept
               or t.name in contracts or os.path.isfile(os.path.join(root, 'docs', t.name, 'AGENTS.md'))}
    home_list = [Home(h, os.path.isfile(os.path.join(root, 'docs', h, 'README.md')), h in entries)
                 for h in homes if os.path.isdir(os.path.join(root, 'docs', h))]
    name = os.path.basename(os.path.normpath(root))
    work_home = 'work/' if 'work/' in layout.homes else next(
        (h for h in layout.homes if (layout.kinds.get(h) or {}).get('kind') == 'work'), 'work/')
    return Model(name, topic_list, home_list, sorted(loose),
                 os.path.isfile(os.path.join(root, 'docs', 'README.md')), nested, *_sdlc_paths(root, sdlc_config),
                 _lane_root(root), work_home, contracts, declared(layout), kept)


def _sdlc_paths(root, config_text=None):
    """(roadmap, notes, archive, tickets) from .sdlc/config, or from config_text when given (the config setup is
    about to write), relative to root in posix form; archive is <work>/archive/, and archive and tickets end in a
    slash; tickets is None with no .sdlc/ folder and no config_text. A bad config is a SetupError."""
    import pathlib
    import roots
    import tickets  # function-local: tickets.py imports this module at its top level
    try:
        if config_text is None:
            paths = tickets.layout_paths(pathlib.Path(root, '.sdlc'))
        else:
            paths = roots.resolve(pathlib.Path(root, '.sdlc'), config_text)
    except tickets.Fail as e:
        raise SetupError(str(e))
    rel = lambda p: pathlib.Path(os.path.relpath(str(p), root)).as_posix()
    tickets_root = (rel(paths.tickets) + '/' if config_text is not None or os.path.isdir(os.path.join(root, '.sdlc'))
                    else None)
    return rel(paths.roadmap), rel(paths.notes), rel(paths.work / 'archive') + '/', tickets_root


def _lane_root(root):
    """The lane root as the block names it, from wtroot.root(): `../<repo>.worktrees/` for the default sibling
    root, `<bare parent>/<path>/` in a bare clone, else the path relative to the main checkout."""
    import pathlib
    import wtroot
    rel = lambda p, base: pathlib.Path(os.path.relpath(str(p), base)).as_posix() + '/'
    lanes = wtroot.root(root)
    bare = wtroot.bare_parent(root)
    if bare:
        return '<bare parent>/' + rel(lanes, bare)
    top = wtroot.main_top(root)
    if lanes is None or top is None or lanes == wtroot.default_root(top):
        return '../<repo>.worktrees/'
    return rel(lanes, top)


def _nested_topics(root, layout, documents):
    """Homes, and topic folders directly under a home, that hold ENTRY_THRESHOLD or more documents.

    Subfolders get an entry only under a home whose kind allows topics (specs, planning, references,
    guides, decisions); a report's evidence folder never does. The work home gets none: tickets.py writes its entry."""
    topic_kinds = ('specs', 'planning', 'references', 'guides', 'decisions')
    found = collections.OrderedDict()
    for home in layout.homes:
        key = home.rstrip('/')
        kind = layout.kinds[home]['kind'] if home in layout.kinds else (key if key in DOC_KINDS else None)
        if kind == 'work':
            continue
        prefix = 'docs/' + home
        inside = [d[len(prefix):] for d in documents if d.startswith(prefix)]
        if len(inside) >= ENTRY_THRESHOLD:
            found[key] = list(inside)
        if kind in topic_kinds:
            subs = {}
            for rel in inside:
                if '/' in rel:
                    subs.setdefault(rel.split('/', 1)[0], []).append(rel.split('/', 1)[1])
            for sub, docs in subs.items():
                if len(docs) >= ENTRY_THRESHOLD:
                    found[key + '/' + sub] = docs
    return [Topic(name, sorted(docs), os.path.isfile(os.path.join(root, 'docs', name, 'README.md')))
            for name, docs in found.items()]


# ---------------------------------------------------------------- managed blocks

Block = collections.namedtuple('Block', 'start end version digest text')
Block.__doc__ = 'start, end: 0-based marker line indexes. text: the bytes between them, LF-normalized.'
Found = collections.namedtuple('Found', 'status block reason')
Found.__doc__ = "status: 'none', 'malformed' (reason set), or 'block' (block set)."


def _find_block(text, fences=True, unclosed=True):
    """The parser. The keyword switches exist only for the selftest's defective variants."""
    marks = []
    for i, (raw, (_, fenced)) in enumerate(zip(_split_keep(text), scan_lines(text))):
        if fenced and fences:
            continue
        line = raw.rstrip()
        if line.startswith(START_PREFIX):
            marks.append(('start', i, line))
        elif line.startswith(END_PREFIX):
            marks.append(('end', i, line))
    if not marks:
        return Found('none', None, None)
    open_at, pairs = None, []
    for kind, i, line in marks:
        if kind == 'start':
            if open_at is not None:
                return Found('malformed', None, 'start marker at line %d has no end marker after it'
                             % (open_at[0] + 1))
            open_at = (i, line)
        else:
            if open_at is None:
                return Found('malformed', None, 'end marker at line %d has no start marker before it' % (i + 1))
            pairs.append((open_at, (i, line)))
            open_at = None
    if open_at is not None:
        if not unclosed and not pairs:
            return Found('none', None, None)
        return Found('malformed', None, 'start marker at line %d has no end marker after it' % (open_at[0] + 1))
    if len(pairs) > 1:
        return Found('malformed', None, 'the file has %d managed blocks' % len(pairs))
    (i, start), (j, end) = pairs[0]
    m = START_RE.match(start)
    if not m:
        return Found('malformed', None, 'start marker at line %d has no version and hash' % (i + 1))
    if end != END_MARKER:
        return Found('malformed', None, 'end marker at line %d is not exactly %s' % (j + 1, END_MARKER))
    body = ''.join(_split_keep(text)[i + 1:j]).replace('\r\n', '\n')
    return Found('block', Block(i, j, int(m.group(1)), m.group(2), body), None)


def find_block(text):
    """The file's managed block. Markers count only as whole lines outside any code fence."""
    return _find_block(text)


# ---------------------------------------------------------------- upsert table

State = collections.namedtuple('State', 'exists found import_only has_import template_block template_version',
                               defaults=(TEMPLATE_VERSION,))


def _row_missing(s):
    return not s.exists


def _row_malformed(s):
    return s.found.status == 'malformed'


def _row_newer(s):
    return s.found.status == 'block' and s.found.block.version > s.template_version


def _row_edited(s):
    return s.found.status == 'block' and digest(s.found.block.text) != s.found.block.digest


def _row_current(s):
    return s.found.status == 'block' and s.found.block.text == s.template_block


def _row_other_block(s):
    return s.found.status == 'block'


def _row_import_only(s):
    return s.found.status == 'none' and s.import_only and s.has_import


def _row_no_block(s):
    return True


# The upsert table, rows 1 to 8, in order. decide() takes the first row that matches.
ROWS = (
    (1, _row_missing),
    (2, _row_malformed),
    (3, _row_newer),
    (4, _row_edited),
    (5, _row_current),
    (6, _row_other_block),
    (7, _row_import_only),
    (8, _row_no_block),
)
ACTIONS = {1: 'create', 2: 'report', 3: 'report', 4: 'report', 5: 'none', 6: 'replace', 7: 'none', 8: 'append'}
LABELS = {1: 'missing', 2: 'malformed', 3: 'newer', 4: 'edited', 5: 'current', 6: 'stale', 7: 'current',
          8: 'unmanaged'}


def decide(state, rows=ROWS):
    """The upsert decision: the number of the first row whose state matches."""
    for row, matches in rows:
        if matches(state):
            return row
    raise AssertionError('no upsert row matched')


def is_refresh(c):
    """A change to a managed block the file already holds; setup without --init writes only these."""
    return c.old is not None and c.action == 'replace'


# The parts of the implementation that the selftest swaps for defective variants.
Change = collections.namedtuple('Change', 'path row action label old new notes')
Change.__doc__ = 'One file. row is None outside the upsert table. old/new are None when not read or not written.'


def _declare_agent(text, agent=FACTORY):
    """The settings text with agent as its first key; every other byte stays."""
    if text is None or not text.strip() or json.loads(text) == {}:
        return '{\n  "agent": "%s"\n}\n' % agent
    i = text.index('{') + 1
    return text[:i] + '\n  "agent": "%s",' % agent + text[i:]


def settings_change(root, local=False, mode=None, declare=_declare_agent):
    """The session-agent declaration as a Change (row None). label: current or other (the effective file,
    settings.local.json before settings.json, names one of the MODES agents or another agent), malformed, or
    missing. A missing declaration is planned for settings.json, or settings.local.json with local, naming
    the agent of mode (default factory). A kept agent's note says when an explicit mode did not apply."""
    found = []
    for path in (LOCAL_SETTINGS_PATH, SETTINGS_PATH):
        full = os.path.join(root, *path.split('/'))
        text = _read(full) if os.path.isfile(full) else None
        data = None
        if text is not None:
            try:
                data = json.loads(text)
            except ValueError as e:
                data = e
            if not isinstance(data, (dict, ValueError)):
                data = ValueError('not a JSON object')
        found.append((path, text, data))
    for path, text, data in found:
        if isinstance(data, dict) and 'agent' in data:
            kept = 'agent: kept %s in %s' % (data['agent'], path)
            if mode is not None and data['agent'] != MODES[mode]:
                kept += '; --mode %s did not apply' % mode
            current = data['agent'] in MODES.values()
            return Change(path, None, 'none', 'current' if current else 'other', text, None, [kept])
    path, text, data = found[0] if local else found[1]
    if isinstance(data, ValueError):
        return Change(path, None, 'skip', 'malformed', text, None,
                      ['malformed %s: %s; left unchanged' % (path, data)])
    return Change(path, None, 'create' if text is None else 'replace', 'missing', text,
                  declare(text, MODES[mode or 'factory']), [])


SDLC_CONFIG_PATH = '.sdlc/config'
ONBOARD_CONFIG_LINE = 'work_root: docs/tickets'  # T-0857: the config a newly onboarded repo gets


def ticket_root_change(root):
    """T-0857 (was T-0814): .sdlc/config as a Change (row None). With no config file in a new repo
    (tickets.new_repo: no ticket folder, no refs/sdlc/ids/ ref) it is planned as ONBOARD_CONFIG_LINE, label
    missing, so tickets live in docs/tickets/; an existing config is left alone, label present."""
    import pathlib
    import tickets  # function-local: tickets.py imports this module at its top level
    full = os.path.join(root, *SDLC_CONFIG_PATH.split('/'))
    if os.path.isfile(full):
        return Change(SDLC_CONFIG_PATH, None, 'none', 'present', _read(full), None, [])
    if not tickets.new_repo(pathlib.Path(root, '.sdlc')):
        return Change(SDLC_CONFIG_PATH, None, 'none', 'present', None, None, [])
    return Change(SDLC_CONFIG_PATH, None, 'create', 'missing', None, ONBOARD_CONFIG_LINE + '\n', [])


def legacy_tree(root):
    """True when the repo was set up with the v1 set: docs/AGENTS.md exists, or the root AGENTS.md holds a v1
    managed block. plan() then reads a missing docs/layout.md as LAYOUT_V1, undeclared, so a refresh never moves a
    1.0.21 repo to folder contracts; only a new repo gets the declaring LAYOUT_TEMPLATE."""
    if os.path.isfile(os.path.join(root, 'docs', 'AGENTS.md')):
        return True
    full = os.path.join(root, 'AGENTS.md')
    if not os.path.isfile(full) or os.path.islink(full):
        return False
    found = find_block(_read(full))
    return found.status == 'block' and found.block.version == TEMPLATE_VERSION


LEGACY_HINT = 'legacy layout: onboard.py migrate-context --dry-run shows the move'


def legacy_hint(root):
    """[LEGACY_HINT] for check in an undeclared repo (T-0921, design Upgrade path step 2): docs/layout.md declares no
    folder contracts, or there is no layout and the repo was set up with the v1 set (legacy_tree). A declared repo, a
    new one, and a layout that does not parse (check reports that itself) get none."""
    full = os.path.join(root, 'docs', 'layout.md')
    if os.path.isfile(full):
        try:
            return [] if declared(parse_layout(full)) else [LEGACY_HINT]
        except (LayoutError, UnicodeDecodeError):
            return []
    return [LEGACY_HINT] if legacy_tree(root) else []


Impl = collections.namedtuple('Impl', 'render wrap rows find_block labels preflight refresh settings ticket_root '
                              'contracts legacy hint', defaults=(True, legacy_tree, legacy_hint))
REAL = Impl(render_templates, wrap_block, ROWS, find_block, LABELS, True, is_refresh, settings_change,
            ticket_root_change)


def _read(full):
    with open(full, 'rb') as f:
        return f.read().decode('utf-8', 'surrogateescape')


def _write(root, path, text):
    full = os.path.join(root, *path.split('/'))
    folder = os.path.dirname(full)
    if not os.path.isdir(folder):
        os.makedirs(folder)
    with open(full, 'wb') as f:
        f.write(text.encode('utf-8', 'surrogateescape'))


def _newline(text):
    m = re.search(r'\r?\n', text)
    return m.group(0) if m else '\n'


def _replace_region(text, block, region):
    """Swap the marker lines and everything between them; bytes outside stay identical."""
    lines = _split_keep(text)
    nl = _newline(text)
    region = region.replace('\n', nl)
    if not lines[block.end].endswith('\n'):
        region = region[:-len(nl)]
    return ''.join(lines[:block.start]) + region + ''.join(lines[block.end + 1:])


def _append_region(text, region):
    """Row 8: existing bytes untouched; a newline ends an unterminated last line first."""
    nl = _newline(text)
    sep = nl if text and not text.endswith('\n') else ''
    return text + sep + region.replace('\n', nl)


def _preflight(root, relpath):
    parts = relpath.split('/')
    for i in range(1, len(parts)):
        folder = os.path.join(root, *parts[:i])
        if os.path.lexists(folder) and not os.path.isdir(folder):
            raise SetupError('%s exists and is not a folder, so %s cannot be written'
                             % ('/'.join(parts[:i]), relpath))
    full = os.path.join(root, *parts)
    if os.path.lexists(full) and not os.path.islink(full) and not os.path.isfile(full):
        raise SetupError('%s exists and is not a regular file' % relpath)


def _size_note(c, text, tops=TOP_ENTRIES):
    """Size target report for an entry file, or None. Only entry files have a row. The root entry and the docs/ entry
    (docs/AGENTS.md or docs/CONTEXT.md, tops) get ROOT_SIZE_TARGET, every other one NESTED_SIZE_TARGET."""
    if c.row is None or text is None:
        return None
    path = c.path
    lines = text.count('\n') + (1 if text and not text.endswith('\n') else 0)
    target = ROOT_SIZE_TARGET if '/' not in path or path in tops else NESTED_SIZE_TARGET
    if lines > target:
        return 'size %s: %d lines, over the %d-line target; not trimmed' % (path, lines, target)
    return None


def _entry_change(root, path, tmpl, impl, force):
    full = os.path.join(root, *path.split('/'))
    if os.path.islink(full):
        return Change(path, None, 'skip', 'unmanaged', None, None,
                      ['skipped %s: symbolic link; left unchanged' % path])
    text = _read(full) if os.path.lexists(full) else None
    found = impl.find_block(text) if text is not None else Found('none', None, None)
    whole = tmpl.before + tmpl.block + tmpl.after
    state = State(text is not None, found, whole.strip() in IMPORTS,
                  text is not None and has_import(text), tmpl.block, tmpl.version)
    row = decide(state, impl.rows)
    action, notes, new = ACTIONS[row], [], text
    if row == 1:
        new = tmpl.before + impl.wrap(tmpl.block, tmpl.version) + tmpl.after
    elif row == 2:
        notes.append('malformed %s: %s; left unchanged' % (path, found.reason))
    elif row == 3:
        notes.append('newer %s: block is template v%d, this plugin writes v%d; left unchanged'
                     % (path, found.block.version, tmpl.version))
    elif row == 4 and force:
        action, new = 'replace', _replace_region(text, found.block, impl.wrap(tmpl.block, tmpl.version))
        notes.append('edited %s: replaced a block edited by hand (--force)' % path)
    elif row == 4:
        notes.append('edited %s: the managed block was edited by hand; left unchanged '
                     '(--force replaces it)' % path)
    elif row == 6:
        new = _replace_region(text, found.block, impl.wrap(tmpl.block, tmpl.version))
    elif row == 8:
        new = _append_region(text, impl.wrap(tmpl.block, tmpl.version))
    return Change(path, row, action, impl.labels[row], text, new, notes)


def _contract_for(root, path):
    """<folder>/CONTEXT.md when path is an AGENTS.md or CLAUDE.md under docs/ whose folder holds a CONTEXT.md."""
    folder, _, name = path.rpartition('/')
    if not (folder == 'docs' or folder.startswith('docs/')) or name not in ('AGENTS.md', 'CLAUDE.md'):
        return None
    return folder + '/' + CONTRACT if os.path.isfile(os.path.join(root, *folder.split('/'), CONTRACT)) else None


def plan(root, impl=None, force=False, sdlc_config=None):
    """Every managed file's Change, computed before anything is written. sdlc_config: see build_model.

    Raises LayoutError on a bad docs/layout.md and SetupError on a path that cannot be written.
    """
    impl = impl or REAL
    layout_full = os.path.join(root, 'docs', 'layout.md')
    default = LAYOUT_V1 if impl.legacy(root) else LAYOUT_TEMPLATE  # a new repo is declared; a v1 repo stays undeclared
    layout_text = _rename_work_home(default, _sdlc_paths(root, sdlc_config)[3])
    if os.path.isfile(layout_full):
        try:
            layout = parse_layout(layout_full)
        except UnicodeDecodeError as e:
            raise LayoutError(layout_full, e.object[:e.start].count(b'\n') + 1, 'not valid UTF-8')
    else:
        layout = _parse_layout_text(layout_text, LAYOUT_PATH)
    model = build_model(root, layout, list_documents(root), sdlc_config)
    targets = [(p, t) for p, t in impl.render(model).items() if not _frozen(layout.frozen, p)]
    present = []
    if impl.contracts:  # dual-read: a docs/ folder holding a CONTEXT.md plans no pair and is present
        for p, _ in targets:
            c = _contract_for(root, p)
            if c and c not in present:
                present.append(c)
        targets = [(p, t) for p, t in targets if not _contract_for(root, p)]
    with_layout = not _frozen(layout.frozen, LAYOUT_PATH)
    if impl.preflight:
        for path in [p for p, _ in targets] + ([LAYOUT_PATH] if with_layout else []):
            _preflight(root, path)
    changes = [_entry_change(root, p, t, impl, force) for p, t in targets]
    changes.extend(Change(p, None, 'none', 'present', None, None, []) for p in present)
    if with_layout:
        if os.path.lexists(layout_full):
            changes.append(Change(LAYOUT_PATH, None, 'none', 'present', None, None, []))
        else:
            changes.append(Change(LAYOUT_PATH, None, 'create', 'missing', None, layout_text, []))
    return changes


def _changed(c):
    return c.new is not None and c.new != c.old


def _diff(path, old, new):
    a = _split_keep(old) if old is not None else []
    lines = difflib.unified_diff(a, _split_keep(new), '/dev/null' if old is None else 'a/' + path, 'b/' + path)
    return ''.join(ln if ln.endswith('\n') else ln + '\n\\ No newline at end of file\n' for ln in lines)


def _plan_or_report(root, impl, force, err, sdlc_config=None):
    try:
        return plan(root, impl, force, sdlc_config)
    except LayoutError as e:
        err.write('%s:%d: %s\n' % (LAYOUT_PATH, e.line, e.reason))
    except (SetupError, OSError) as e:
        err.write('onboard.py: %s\n' % e)
    return None


def run_setup(root, impl=None, dry_run=False, force=False, init=False, local=False, mode=None, out=None, err=None):
    """setup: print the diff (dry run) or write it. Returns the exit status.

    Without init only existing managed blocks are refreshed; every file init would create or
    append to is listed on stderr as `--init would <create|append a block to> <path>`, and a missing
    session-agent declaration as `--init would set agent in <path>`. With init the factory is declared
    in .claude/settings.json (local: .claude/settings.local.json) unless a settings file names an agent.
    In a new repo with no .sdlc/config init creates it as `work_root: docs/tickets` (T-0857) and the blocks name
    docs/tickets/; without init stderr lists it as `--init would set work_root: docs/tickets in .sdlc/config`.
    An existing .sdlc/config is never changed.
    mode (a MODES key, default factory) picks the declared agent; an unknown mode is refused before any write.
    """
    impl, out, err = impl or REAL, out or sys.stdout, err or sys.stderr
    if mode is not None and mode not in MODES:
        err.write('onboard.py: unknown mode %s; choose one of %s\n' % (mode, ', '.join(sorted(MODES))))
        return 2
    try:
        config = impl.ticket_root(root)
    except OSError as e:
        err.write('onboard.py: %s\n' % e)
        return 1
    changes = _plan_or_report(root, impl, force, err, config.new if init and _changed(config) else None)
    if changes is None:
        return 1
    for c in changes:
        size = _size_note(c, c.new)
        for note in c.notes + ([size] if size else []):
            err.write(note + '\n')
    todo = [c for c in changes if _changed(c)]
    if not init:
        for c in todo:
            if not impl.refresh(c):
                err.write('--init would %s %s\n' % ('create' if c.old is None else 'append a block to', c.path))
        todo = [c for c in todo if impl.refresh(c)]
    if _changed(config):
        if init:
            todo.append(config)
        else:
            err.write('--init would set %s in %s\n' % (ONBOARD_CONFIG_LINE, config.path))
    if os.environ.get('SDLC_BACKEND', 'claude') == 'codex':
        err.write(CODEX_AGENT_NOTE + '\n')
    else:
        agent = impl.settings(root, local, mode)
        if init:
            for note in agent.notes:
                err.write(note + '\n')
            if _changed(agent):
                todo.append(agent)
        elif _changed(agent):
            err.write('--init would set agent in %s\n' % agent.path)
    if dry_run:
        for c in todo:
            out.write(_diff(c.path, c.old, c.new))
        return 0
    try:
        for c in todo:
            _write(root, c.path, c.new)
            out.write('%s %s\n' % ('created' if c.old is None else 'updated', c.path))
    except OSError as e:
        err.write('onboard.py: %s\n' % e)
        return 1
    return 0


SKILL_NAME_RE = re.compile(r'\.agents/skills/[^/\s`)\]]+/SKILL\.md')


def route_warnings(root):
    """One advisory line when a folder contract under root (an AGENTS.md or CONTEXT.md, steps.agents_files) names a
    .agents/skills/<name>/SKILL.md path yet steps.repo_skill_routes(root) resolves no route (T-0677); else none.
    The line names the file, relative to root."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import steps  # same scripts/ dir
    finally:
        sys.path.pop(0)
    named = None
    for f in steps.agents_files(root):
        try:
            m = SKILL_NAME_RE.search(f.read_text(encoding='utf-8'))
        except (OSError, UnicodeDecodeError):
            continue
        if m:
            named, where = m.group(0), os.path.relpath(str(f), root).replace(os.sep, '/')
            break
    if named is None or steps.repo_skill_routes(root):
        return []
    return ['warning: %s names %s but no skill route resolves; see steps.py routes' % (where, named)]


def run_check(root, impl=None, out=None, err=None, resolver=None, warner=None):
    """check: one `<label> <path>` line per file; 1 unless all are current or present. The session-agent
    line (current, other, malformed, or missing), route warnings (route_warnings, on stderr) and the legacy layout
    hint (impl.hint, one stderr line in an undeclared repo) never change the exit status."""
    impl, out, err = impl or REAL, out or sys.stdout, err or sys.stderr
    for w in (warner or route_warnings)(root):
        err.write(w + '\n')
    changes = _plan_or_report(root, impl, False, err)
    if changes is None:
        return 1
    for line in impl.hint(root):
        err.write(line + '\n')
    for c in changes:
        size = _size_note(c, c.old)
        for note in c.notes + ([size] if size else []):
            err.write(note + '\n')
        out.write('%s %s\n' % (c.label, c.path))
    agent = impl.settings(root)
    out.write('%s %s\n' % (agent.label, agent.path))
    if agent.label == 'current':
        named = json.loads(agent.old)['agent']
        for mode in (m for m, a in MODES.items() if a == named):
            err.write('agent: mode %s in %s\n' % (mode, agent.path))
    problems = (resolver or resolve_entries)(root)
    for p in problems:
        out.write(p + '\n')
    return 0 if all(c.label in ('current', 'present') for c in changes) and not problems else 1


# ---------------------------------------------------------------- migrate-context

# T-0921, docs/specs/repo-onboarding/icm-layout.md, Upgrade path steps 3 to 6: per docs/ folder, copy the AGENTS.md text
# outside its block into a CONTEXT.md with a fresh v2 block, verify the copy on disk, remove the old pair; then declare
# `## Folder contracts` / `- CONTEXT.md` in docs/layout.md and refresh the managed blocks. Folders run deepest first,
# so a hub's fresh block links child contracts that exist. Every step is safe to rerun: a CONTEXT.md left beside its
# AGENTS.md is verified, not rewritten, and the declaration and the refresh run on every --apply.
# The last sdlc plugin version (plugin.json) that cannot read what the writer half leaves. 1.3.0 (release 1.0.23)
# reads CONTEXT.md folders but not a declared `.sdlc` router or mailbox (its messages.py list rejects a declared
# mailbox), so the minimum names 1.3.0, not 1.2.0 (T-0933).
DUAL_READ_AFTER = '1.3.0'
MIN_VERSION_LINE = ('minimum: every host working this repository runs an sdlc plugin newer than %s (plugin.json '
                    'version), whose readers accept CONTEXT.md; an older host fails docs_check.py after the move'
                    % DUAL_READ_AFTER)
MANAGED_LINE = re.compile(r'^<!-- [A-Za-z0-9-]+:managed:(start|end)\b.*-->$')  # any writer's marker, sdlc-lite too
RECORD_NAME = re.compile(r'^(?:\.|\d)|^archive$')  # a ticket or task folder, a closed one, or the archive
MIGRATE_TMP = '.CONTEXT.md.migrate-tmp'
KEPT_TEXT = 'kept %s: it holds other text; removed only its @AGENTS.md import\n'

Scope = collections.namedtuple('Scope', 'frozen reports works named')
Scope.__doc__ = ('frozen: the layout\'s frozen patterns. reports: docs/<home> of each reports-kind home. works: the '
                 'work roots under docs/ (the layout\'s work home and the ticket root). named: folders --path names.')
Move = collections.namedtuple('Move', 'folder old region source exists claude stub')
Move.__doc__ = ('One folder to migrate. old: its AGENTS.md text. region: the managed region the CONTEXT.md gets (None: '
                'no block). source: where region comes from. exists: a CONTEXT.md is already there (verify only). '
                'claude: CLAUDE.md text (\'\' for a link) or None. stub: removal plan for it (stub, text, none, link: a '
                'symbolic link to the folder\'s AGENTS.md, removed with it).')
REMOVED_STUBS = ('stub', 'link')


class MigrateStop(Exception):
    """Raised only by a selftest hook, to stop a run between two steps as a kill would."""


def _below(path, folder):
    return path.startswith(folder + '/')


def _home_kind(layout, home):
    key = home.rstrip('/')
    return layout.kinds[home]['kind'] if home in layout.kinds else (key if key in DOC_KINDS else None)


def _scope(root, layout, named):
    works = {'docs/' + h.rstrip('/') for h in layout.homes if _home_kind(layout, h) == 'work'}
    tickets = (_sdlc_paths(root)[3] or '').rstrip('/')
    if _below(tickets, 'docs'):
        works.add(tickets)
    reports = tuple('docs/' + h.rstrip('/') for h in layout.homes if _home_kind(layout, h) == 'reports')
    return Scope(tuple(layout.frozen), reports, tuple(sorted(works)), frozenset(named))


def _record_folder(root, folder, scope):
    """True when folder sits below a work root inside a ticket or task folder (a numbered, dotted or archive segment,
    or an ancestor holding a handoff.md): a run record, never rewritten."""
    for work in scope.works:
        if not _below(folder, work):
            continue
        rel = folder[len(work) + 1:].split('/')
        if any(RECORD_NAME.match(s) for s in rel):
            return True
        if any(os.path.isfile(os.path.join(root, *work.split('/'), *rel[:i], 'handoff.md')) for i in range(1, len(rel) + 1)):
            return True
    return False


def _skip_folder(root, folder, scope, write_once=True):
    """Why folder (docs or below) is not migrated (design Upgrade path step 5), or None."""
    if write_once:
        if any(s.startswith('.') for s in folder.split('/')):
            return 'closed or hidden folder'
        if any(_below(folder, h) for h in scope.reports):
            return 'report evidence folder'
        if _record_folder(root, folder, scope):
            return 'work record folder'
    if folder not in scope.named and _frozen(scope.frozen, folder + '/AGENTS.md'):
        return 'frozen path; name it with --path'
    return None


def _skip_file(root, path, scope):
    """True when --rewrite-refs leaves path alone: the write-once set (a dotted folder such as .sdlc/ or a closed
    ticket, a reports home and its evidence, a work record) and frozen paths, except a folder contract --path names."""
    folder, _, name = path.rpartition('/')
    named = folder in scope.named and name == CONTRACT
    if any(s.startswith('.') for s in path.split('/')[:-1]):
        return True
    if not named and any(folder == h or _below(folder, h) for h in scope.reports):
        return True
    if _record_folder(root, folder, scope):
        return True
    return _frozen(scope.frozen, path) and not named


def _contract_names(root, folder):
    """Names in folder that case-fold to context.md, from the listing (a case-insensitive disk answers isfile for
    any case)."""
    try:
        names = os.listdir(os.path.join(root, *folder.split('/')))
    except OSError:
        return []
    return sorted(n for n in names if n.casefold() == CONTRACT.casefold())


def _outside(text, foreign=True):
    """The text outside the sdlc managed block, before and after joined. A block another writer marks (sdlc-lite)
    is hand-written text here. foreign=False is the selftest's defect that drops such blocks too."""
    if not foreign:
        text = re.sub(r'(?ms)^<!-- [A-Za-z0-9-]+:managed:start\b.*?^<!-- [A-Za-z0-9-]+:managed:end -->\n?', '', text)
    found = find_block(text)
    if found.status != 'block':
        return text
    lines = _split_keep(text)
    return ''.join(lines[:found.block.start]) + ''.join(lines[found.block.end + 1:])


def _carry_key(text):
    """The carried bytes as verify hashes them: line endings as digest() reads them, one final newline."""
    return text if not text or text.endswith('\n') else text + '\n'


def _old_region(text):
    found = find_block(text)
    if found.status != 'block':
        return None
    return ''.join(_split_keep(text)[found.block.start:found.block.end + 1]).replace('\r\n', '\n')


def _stub_kind(text):
    """stub: the file is only an @AGENTS.md import, bare or inside one writer's managed markers. text: it imports
    AGENTS.md and holds other text. none: no import."""
    imports = other = 0
    for line, fenced in scan_lines(text):
        if not line.strip():
            continue
        if not fenced and line.rstrip() in IMPORTS:
            imports += 1
        elif not (not fenced and MANAGED_LINE.match(line.strip())):
            other += 1
    return 'none' if not imports else ('stub' if not other else 'text')


def _strip_import(text):
    """text without its @AGENTS.md import lines; markers that wrapped only the import go with it."""
    lines = _split_keep(text)
    drop = set()
    for i, (line, fenced) in enumerate(scan_lines(text)):
        if fenced or line.rstrip() not in IMPORTS:
            continue
        drop.add(i)
        if 0 < i < len(lines) - 1:
            m1, m2 = MANAGED_LINE.match(lines[i - 1].strip()), MANAGED_LINE.match(lines[i + 1].strip())
            if m1 and m2 and m1.group(1) == 'start' and m2.group(1) == 'end':
                drop.update((i - 1, i + 1))
    return ''.join(ln for i, ln in enumerate(lines) if i not in drop)


def _link_set(text, folder):
    out = set()
    for target in _targets(text):
        if re.match(r'^([a-zA-Z][a-zA-Z0-9+.-]*:|#|/|~)', target):
            continue
        rel = target.split('#', 1)[0].split('?', 1)[0]
        if rel:
            out.add(posixpath.normpath(posixpath.join(folder, rel)))
    return out


def _verify(old, new, folder, foreign=True, check_hash=True, check_links=True):
    """Problems with a copy (design Upgrade path step 4, Verify): the carried bytes hash unequal to the source's text
    outside its block, or a link target of the old file the new one does not link. A target counts as linked through
    the CONTEXT.md of another folder that holds it (a child entry, a home README), since that contract lists it."""
    problems = []
    found = find_block(new)
    if found.status == 'malformed':
        problems.append('the copy has a malformed block: %s' % found.reason)
    if check_hash and digest(_carry_key(_outside(old, foreign))) != digest(_carry_key(_outside(new, foreign))):
        problems.append('the carried text does not hash equal to the text outside the old block')
    if check_links:
        have = _link_set(new, folder)
        for p in sorted(_link_set(old, folder)):
            holder = posixpath.dirname(p)
            if p not in have and not (holder != folder and posixpath.join(holder, CONTRACT) in have):
                problems.append('the copy does not link %s' % p)
    return problems


def _write_atomic(root, path, text):
    full = os.path.join(root, *path.split('/'))
    tmp = os.path.join(os.path.dirname(full), MIGRATE_TMP)
    with open(tmp, 'wb') as f:
        f.write(text.encode('utf-8', 'surrogateescape'))
    os.replace(tmp, full)


def _contract_folders(root):
    """Every folder under docs/ (dotted folders pruned) whose listing holds CONTEXT.md, tracked or not."""
    found = []
    for folder, dirs, names in os.walk(os.path.join(root, 'docs')):
        dirs[:] = sorted(d for d in dirs if not d.startswith('.'))
        if CONTRACT in names:
            found.append(os.path.relpath(folder, root).replace(os.sep, '/'))
    return found


def _ref_maps(root, scope, moves=(), write_once=True):
    """rename_refs maps from the repo state: each migrated folder's AGENTS.md, and its CLAUDE.md once gone, to its
    CONTEXT.md. moves adds the folders a dry run plans, as they will be. A rerun finds the folders an earlier run moved."""
    maps, seen = [], set()
    planned = {m.folder: m for m in moves}
    for folder in sorted(set(_contract_folders(root)) | set(planned)):
        if folder in seen or _skip_folder(root, folder, scope, write_once):
            continue
        seen.add(folder)
        base = os.path.join(root, *folder.split('/'))
        m = planned.get(folder)
        if m is None and os.path.lexists(os.path.join(base, 'AGENTS.md')):
            continue
        maps.append((folder + '/AGENTS.md', folder + '/' + CONTRACT))
        claude_gone = (m.stub in REMOVED_STUBS) if m and m.claude is not None else not os.path.lexists(os.path.join(base, 'CLAUDE.md'))
        if claude_gone:
            maps.append((folder + '/CLAUDE.md', folder + '/' + CONTRACT))
    return maps


def _rewrite_regions(text, rel, maps):
    """(new text, references rewritten outside the sdlc block, references inside it). setup refreshes a block, so
    its bytes stay."""
    import rename_refs
    found = find_block(text)
    if found.status == 'malformed':
        return text, 0, 0
    if found.status == 'block':
        lines = _split_keep(text)
        parts = [''.join(lines[:found.block.start]), ''.join(lines[found.block.start:found.block.end + 1]),
                 ''.join(lines[found.block.end + 1:])]
    else:
        parts = [text, '', '']
    counts = []
    for k in range(3):
        t, n = rename_refs.rewrite_tokens(parts[k], [m for m in maps if m[0] in parts[k]])  # a token holds its path
        if rel.endswith('.md'):
            t, n2 = rename_refs.rewrite_links(t, rel, maps, None)
            n += n2
        counts.append(n)
        if k != 1:
            parts[k] = t
    return ''.join(parts), counts[0] + counts[2], counts[1]


def _referrers(root, scope, maps, removed, rewrite):
    """[(path, count, what)] for every file citing a removed path (design Upgrade path step 3, rename_refs
    machinery). what: rewrite (Markdown outside a managed block, with --rewrite-refs), listed (the same without it),
    write-once, not Markdown, or managed block (setup refreshes it)."""
    import rename_refs
    files = set(p for p in rename_refs.tracked(root) if p.endswith(rename_refs.TEXT_SUFFIXES))
    files.update(f + '/' + CONTRACT for f in _contract_folders(root))
    out = []
    for rel in sorted(files - set(removed)):
        full = os.path.join(root, *rel.split('/'))
        if not os.path.isfile(full) or os.path.islink(full):
            continue
        text = rename_refs.read(root, rel)
        if text is None:
            continue
        _, outside, inside = _rewrite_regions(text, rel, maps)
        if not outside + inside:
            continue
        if _skip_file(root, rel, scope):
            what = 'write-once'
        elif not rel.endswith('.md'):
            what = 'not Markdown'
        elif not outside:
            what = 'managed block'
        else:
            what = 'rewrite' if rewrite else 'listed'
        out.append((rel, outside + inside, what))
    return out


def _links_to(full, target):
    """True when full is a symbolic link that resolves to target."""
    return os.path.islink(full) and os.path.realpath(full) == os.path.realpath(target)


def _edited_root(root, maps):
    """A refusal when the root AGENTS.md holds a managed block edited by hand (upsert row 4) that links a file the
    migration removes or removed: the refresh leaves such a block, so its links would dangle (T-0931). None otherwise."""
    full = os.path.join(root, 'AGENTS.md')
    if not os.path.isfile(full) or os.path.islink(full):
        return None
    found = find_block(_read(full))
    if found.status != 'block' or digest(found.block.text) == found.block.digest:
        return None
    gone = sorted(_link_set(found.block.text, '') & {src for src, _ in maps})
    if not gone:
        return None
    return ('AGENTS.md: the managed block was edited by hand and links %s, which the move removes; restore the block '
            'or run onboard.py setup --force, then rerun' % ', '.join(gone))


def _migrate_plan(root, layout, scope, write_once=True, follow_links=True):
    """(moves, skipped, refusals) before anything is written."""
    v2 = layout._replace(contracts=(CONTRACT,))
    folders = sorted({p.rpartition('/')[0] for p in _entry_paths(root, False)
                      if p.endswith('/AGENTS.md') and (p == 'docs/AGENTS.md' or _below(p, 'docs'))},
                     key=lambda f: (-f.count('/'), f))
    moves, skipped, refusals = [], [], []
    todo = []
    for folder in folders:
        why = _skip_folder(root, folder, scope, write_once)
        if why:
            skipped.append((folder, why))
        else:
            todo.append(folder)
    model = build_model(root, v2, list_documents(root))
    model = model._replace(contracts=model.contracts | {f[len('docs/'):] for f in todo if f != 'docs'})
    render = render_templates(model)
    for folder in todo:
        agents = folder + '/AGENTS.md'
        names = _contract_names(root, folder)
        clash = [n for n in names if n != CONTRACT]
        if clash:
            refusals.append('%s: %s/%s case-folds to %s; rename it by hand' % (folder, folder, clash[0], CONTRACT))
            continue
        full = os.path.join(root, *agents.split('/'))
        if os.path.islink(full):
            refusals.append('%s: %s is a symbolic link; move it by hand' % (folder, agents))
            continue
        old = _read(full)
        found = find_block(old)
        if found.status == 'malformed':
            refusals.append('%s: %s has a malformed block (%s); fix its markers by hand' % (folder, agents, found.reason))
            continue
        tmpl = render.get(folder + '/' + CONTRACT)
        if tmpl is not None and not _frozen(layout.frozen, folder + '/' + CONTRACT):
            region, source = wrap_block(tmpl.block, tmpl.version), 'v2 block'
        else:
            region = _old_region(old)
            source = 'old block kept for its writer' if region else 'no block'
        claude_full = os.path.join(root, *folder.split('/'), 'CLAUDE.md')
        if follow_links and _links_to(claude_full, full):
            moves.append(Move(folder, old, region, source, CONTRACT in names, '', 'link'))
            continue
        claude = _read(claude_full) if os.path.isfile(claude_full) and not os.path.islink(claude_full) else None
        moves.append(Move(folder, old, region, source, CONTRACT in names, claude,
                          _stub_kind(claude) if claude is not None else None))
    return moves, skipped, refusals


def _declare(root):
    """Write `## Folder contracts` / `- CONTEXT.md` into docs/layout.md (under an existing heading, else appended).
    True when it wrote. Both readers (declared(parse_layout) and roots.contracts_declared) must agree after."""
    import roots
    full = os.path.join(root, 'docs', 'layout.md')
    text = _read(full)
    if declared(_parse_layout_text(text, full)):
        return False
    nl = _newline(text)
    lines = _split_keep(text)
    for i, (line, fenced) in enumerate(scan_lines(text)):
        if not fenced and line.strip() == FOLDER_CONTRACTS:
            head = lines[i] if lines[i].endswith('\n') else lines[i] + nl
            new = ''.join(lines[:i]) + head + '- ' + CONTRACT + nl + ''.join(lines[i + 1:])
            break
    else:
        new = _append_region(text, '\n' + FOLDER_CONTRACTS + '\n\n- ' + CONTRACT + '\n')
    _write_atomic(root, LAYOUT_PATH, new)
    if not (declared(parse_layout(full)) and roots.contracts_declared(root)):
        raise SetupError('%s: the folder contracts declaration does not read back; fix it by hand' % LAYOUT_PATH)
    return True


def _migrate(root, apply=False, rewrite_refs=False, paths=(), out=None, err=None, hook=None, tamper=None,
             dry_writes=False, check_hash=True, check_links=True, stop_on_mismatch=True, declare_first=False,
             foreign=True, stub_only=True, tail_always=True, refresh=True, write_once=True, edited_root=True,
             follow_links=True, report_kept=True):
    """migrate-context. The keyword switches after tamper exist only for the selftest's defective variants; hook
    (step, folder) runs after each step, and tamper(folder, text) alters a copy before it is written."""
    out, err = out or sys.stdout, err or sys.stderr
    hook = hook or (lambda step, folder: None)
    named = set()
    for p in paths:
        q = _norm(p).rstrip('/')
        if q.rsplit('/', 1)[-1] in ('AGENTS.md', 'CLAUDE.md', CONTRACT):
            q = q.rpartition('/')[0]
        if not (q == 'docs' or _below(q, 'docs')):
            err.write('onboard.py migrate-context: --path %s is not under docs/\n' % p)
            return 2
        named.add(q)
    layout_full = os.path.join(root, 'docs', 'layout.md')
    if not os.path.isfile(layout_full):
        err.write('onboard.py migrate-context: %s is missing; run onboard.py setup --init first\n' % LAYOUT_PATH)
        return 1
    try:
        layout = parse_layout(layout_full)
        scope = _scope(root, layout, named)
        moves, skipped, refusals = _migrate_plan(root, layout, scope, write_once, follow_links)
        removed = [m.folder + '/AGENTS.md' for m in moves] + [m.folder + '/CLAUDE.md' for m in moves
                                                              if m.stub in REMOVED_STUBS
                                                              or (m.stub == 'text' and not stub_only)]
        maps = _ref_maps(root, scope, moves, write_once)
        refs = _referrers(root, scope, maps, removed, rewrite_refs)
        edited = _edited_root(root, maps) if edited_root else None
        if edited:
            refusals.append(edited)
    except LayoutError as e:
        err.write('%s:%d: %s\n' % (LAYOUT_PATH, e.line, e.reason))
        return 1
    except (SetupError, OSError, UnicodeDecodeError) as e:
        err.write('onboard.py migrate-context: %s\n' % e)
        return 1
    write = apply or dry_writes
    out.write('migrate-context: %s\n%s\n' % ('apply' if write else 'dry run; nothing written', MIN_VERSION_LINE))
    for m in moves:
        claude = '' if m.claude is None else ' + %s/CLAUDE.md (%s)' % (m.folder, {
            'stub': 'stub: removed', 'text': 'other text: kept, import removed', 'none': 'no import: kept',
            'link': 'symbolic link to AGENTS.md: removed'}[m.stub])
        carried = _outside(m.old, foreign)
        out.write('move %s: %s/AGENTS.md%s -> %s/%s%s\n' % (m.folder, m.folder, claude, m.folder, CONTRACT,
                                                           ' (exists: verified, not rewritten)' if m.exists else ''))
        out.write('  carry %d bytes sha256:%s; %s\n' % (len(carried.encode('utf-8', 'surrogateescape')),
                                                       digest(_carry_key(carried)), m.source))
    for folder, why in skipped:
        out.write('skip %s: %s\n' % (folder, why))
    for rel, n, what in refs:
        out.write('referrer %s (%d): %s\n' % (rel, n, what))
    if refusals:
        for r in refusals:
            err.write('refuse %s\n' % r)
        err.write('onboard.py migrate-context: nothing written\n')
        return 1
    if not write:
        return 0
    status = 0
    try:
        if declare_first:
            _declare(root)
        for m in moves:
            target = m.folder + '/' + CONTRACT
            if not m.exists:
                carried = _outside(m.old, foreign)
                text = _append_region(carried, m.region) if m.region else carried
                if tamper:
                    text = tamper(m.folder, text)
                _write_atomic(root, target, text)
                out.write('copied %s\n' % target)
            hook('copied', m.folder)
            problems = _verify(m.old, _read(os.path.join(root, *target.split('/'))), m.folder, foreign,
                               check_hash, check_links)
            if problems:
                for p in problems:
                    err.write('verify %s: %s\n' % (target, p))
                if stop_on_mismatch:
                    err.write('onboard.py migrate-context: stopped; %s/AGENTS.md and %s are both kept\n'
                              % (m.folder, target))
                    return 1
                status = 1
            if m.claude is not None:
                claude = m.folder + '/CLAUDE.md'
                if m.stub in REMOVED_STUBS or (m.stub == 'text' and not stub_only):
                    os.remove(os.path.join(root, *claude.split('/')))
                    out.write('removed %s\n' % claude)
                elif m.stub == 'text':
                    _write_atomic(root, claude, _strip_import(m.claude))
                    if report_kept:
                        err.write(KEPT_TEXT % claude)
                else:
                    err.write('kept %s: it imports no AGENTS.md\n' % claude)
            os.remove(os.path.join(root, *m.folder.split('/'), 'AGENTS.md'))
            out.write('removed %s/AGENTS.md\n' % m.folder)
            hook('removed', m.folder)
        if not moves and not tail_always:
            return status
        if rewrite_refs:
            maps = _ref_maps(root, scope, (), write_once)
            for rel, _, what in _referrers(root, scope, maps, (), True):
                if what == 'rewrite':
                    text = _read(os.path.join(root, *rel.split('/')))
                    _write(root, rel, _rewrite_regions(text, rel, maps)[0])
                    out.write('rewrote %s\n' % rel)
        hook('rewritten', None)
        if not declare_first and _declare(root):
            out.write('declared %s: %s / - %s\n' % (LAYOUT_PATH, FOLDER_CONTRACTS, CONTRACT))
        hook('declared', None)
        if refresh:
            for c in plan(root):
                for note in c.notes:
                    err.write(note + '\n')
                if is_refresh(c) and _changed(c):
                    _write(root, c.path, c.new)
                    out.write('updated %s\n' % c.path)
    except LayoutError as e:
        err.write('%s:%d: %s\n' % (LAYOUT_PATH, e.line, e.reason))
        return 1
    except (SetupError, OSError) as e:
        err.write('onboard.py migrate-context: %s\n' % e)
        return 1
    return status


def run_migrate(root, apply=False, rewrite_refs=False, paths=(), out=None, err=None):
    """migrate-context: print the plan per folder (dry run) or, with apply, copy, verify and remove per folder, then
    declare folder contracts and refresh the managed blocks. Returns the exit status."""
    return _migrate(root, apply, rewrite_refs, paths, out, err)


# ---------------------------------------------------------------- selftest

class GateFailure(AssertionError):
    pass


def expect(cond, msg):
    if not cond:
        raise GateFailure(msg)


def gate_layout_parsing(parse):
    valid = (
        '# Layout\n\nExplanatory text is ignored.\n\n'
        '## Homes\n\n- `maintenance/`\n* `reference/` takes `*.ref.md`, `api/**`\n  + `reports/`\n\n'
        '## Frozen paths\n\n- `docs/reports/`\n'
        '## Notes\n\n- a list line outside both sections is ignored\n'
    )
    empty = '## Homes\n\n## Frozen paths\n'
    cases = [
        ('no backticks', '## Homes\n- `maintenance/`\n- reference/\n## Frozen paths\n', 3),
        ('duplicate heading', '## Homes\n- `a/`\n## Frozen paths\n## Homes\n', 4),
        ('home twice', '## Homes\n- `a/`\n- `b/`\n- `a/` takes `*.md`\n## Frozen paths\n', 4),
        ('frozen without backticks', '## Homes\n## Frozen paths\n- docs/reports/\n', 3),
        ('missing heading', '## Homes\n- `a/`\n', 2),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        def write(name, text):
            p = os.path.join(tmp, name)
            with open(p, 'w', encoding='utf-8') as f:
                f.write(text)
            return p

        got = parse(write('valid.md', valid))
        expect(got.homes == {'maintenance/': (), 'reference/': ('*.ref.md', 'api/**'), 'reports/': ()},
               'valid homes parsed as %r' % (got.homes,))
        expect(list(got.homes) == ['maintenance/', 'reference/', 'reports/'], 'homes out of file order')
        expect(got.frozen == ['docs/reports/'], 'valid frozen parsed as %r' % (got.frozen,))
        got = parse(write('empty.md', empty))
        expect(got.homes == {} and got.frozen == [], 'empty sections parsed as %r' % (got,))
        for i, (label, text, line) in enumerate(cases):
            path = write('bad%d.md' % i, text)
            try:
                parse(path)
            except LayoutError as e:
                expect(e.line == line, '%s: error at line %s, expected %d' % (label, e.line, line))
                expect(e.path == path, '%s: error names %r, expected %r' % (label, e.path, path))
                if label == 'frozen without backticks':  # T-0577: the refusal names the expected form
                    expect('one backticked glob per line' in e.reason, '%s: reason %r' % (label, e.reason))
                continue
            raise GateFailure('%s: parsed without an error' % label)


KIND_HEADER = '| ' + ' | '.join(KIND_COLUMNS) + ' |\n| ' + ' | '.join(['---'] * len(KIND_COLUMNS)) + ' |\n'


def _kind_row(rid, kind='specs', **over):
    cells = {'id': '`%s`' % rid, 'kind': kind, 'holds': 'the system', 'not': 'plans -> `planning/`', 'why': 'one place',
             'writer': '-', 'form': 'kebab', 'life': '-', 'entry': '-', 'read': 'when using it', 'owner': '-'}
    cells.update(over)
    return '| ' + ' | '.join(cells[c] for c in KIND_COLUMNS) + ' |\n'


def gate_layout_sections(parse):
    base = '## Homes\n- `specs/`\n- `reports/`\n## Frozen paths\n'
    kinds = '## Kinds\n' + KIND_HEADER + _kind_row('specs/') + _kind_row('reports/', 'reports')
    decide = ('## Decide\n1. Is it evidence of something that happened? yes -> `reports/`\n'
              '2. Is it a description of the system? yes -> `specs/`\notherwise -> `specs/`\n')
    legacy = '## Legacy\n- `reports/old/**`\n- `imported/**`\n'
    levels = '## Levels\n- `D-12` error\n## Grandfathered\n- `specs/old.md`\n## Caps\n- `D-14` 20\n'
    contracts = '## Folder contracts\n- CONTEXT.md\n- `CONTEXT.md`\n'
    old_style = '## Homes\n- `maintenance/`\n## Frozen paths\n- `x/`\n## Kinds is mentioned in prose only\n'
    cases = [
        ('unknown kind', base + '## Kinds\n' + KIND_HEADER + _kind_row('specs/', 'diary'), 8),
        ('row for a home that is not listed', base + '## Kinds\n' + KIND_HEADER + _kind_row('guides/', 'guides'), 8),
        ('prose line under Kinds', base + '## Kinds\nsome prose\n', 6),
        ('header missing a column', base + '## Kinds\n| id | kind |\n| --- | --- |\n', 6),
        ('duplicate row id', base + '## Kinds\n' + KIND_HEADER + _kind_row('specs/') + _kind_row('specs/'), 9),
        ('missing required value', base + '## Kinds\n' + KIND_HEADER + _kind_row('specs/', holds='-'), 8),
        ('Kinds heading twice', base + kinds + '## Kinds\n', 10),
        ('Decide line outside the form', base + '## Decide\n1. Is it a plan? maybe\n', 6),
        ('Decide numbering skips', base + '## Decide\n2. Is it a plan? yes -> `specs/`\n', 6),
        ('Decide with no otherwise', base + '## Decide\n1. Is it a plan? yes -> `specs/`\n', 6),
        ('Decide line after otherwise', base + '## Decide\notherwise -> `specs/`\n1. Is it a plan? yes -> `specs/`\n', 7),
        ('Legacy line without backticks', base + '## Legacy\n- reports/old/**\n', 6),
        ('Levels line with an unknown level', base + '## Levels\n- `D-12` fatal\n', 6),
        ('Grandfathered line without backticks', base + '## Grandfathered\n- specs/old.md\n', 6),
        ('Caps line without a number', base + '## Caps\n- `D-14` many\n', 6),
        ('Folder contracts line naming another file', base + '## Folder contracts\n- AGENTS.md\n', 6),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        def write(name, text):
            p = os.path.join(tmp, name)
            with open(p, 'w', encoding='utf-8') as f:
                f.write(text)
            return p

        got = parse(write('ok.md', base + kinds + '\n' + decide + '\n' + legacy + levels + contracts))
        expect(got.contracts == (CONTRACT,) and declared(got), 'folder contracts parsed as %r' % (got.contracts,))
        expect(list(got.kinds) == ['specs/', 'reports/'], 'kinds parsed as %r' % (list(got.kinds),))
        expect(got.kinds['reports/']['kind'] == 'reports' and got.kinds['specs/']['read'] == 'when using it',
               'kind row fields parsed wrong: %r' % (got.kinds,))
        expect(got.decide == (('Is it evidence of something that happened?', 'reports/'),
                              ('Is it a description of the system?', 'specs/'), ('otherwise', 'specs/')),
               'decide parsed as %r' % (got.decide,))
        expect(got.legacy == ['reports/old/**', 'imported/**'], 'legacy parsed as %r' % (got.legacy,))
        expect(got.levels == {'D-12': 'error'} and got.grandfathered == ['specs/old.md'],
               'levels or grandfathered parsed as %r' % (got,))
        expect(got.caps == {'D-14': 20}, 'caps parsed as %r' % (got,))
        expect(got.homes == {'specs/': (), 'reports/': ()} and got.frozen == [], 'homes or frozen changed: %r' % (got,))
        got = parse(write('old.md', old_style))
        expect(got.kinds == {} and got.decide == () and got.legacy == [] and got.frozen == ['x/']
               and got.contracts == () and not declared(got),
               'an older-style file parsed as %r' % (got,))
        for i, (label, text, line) in enumerate(cases):
            path = write('bad%d.md' % i, text)
            try:
                parse(path)
            except LayoutError as e:
                expect(e.line == line, '%s: error at line %s, expected %d' % (label, e.line, line))
                expect(e.path == path, '%s: error names %r, expected %r' % (label, e.path, path))
                continue
            raise GateFailure('%s: parsed without an error' % label)


def gate_layout_other_tree(parse):
    """A .sdlc layout: free-text kinds, no Homes or Frozen sections required."""
    text = '## Kinds\n' + KIND_HEADER + _kind_row('notes.md', 'notebook')
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, 'layout.md')
        with open(p, 'w', encoding='utf-8') as f:
            f.write(text)
        got = parse(p)
        expect(list(got.kinds) == ['notes.md'] and got.kinds['notes.md']['kind'] == 'notebook',
               'other-tree kinds parsed as %r' % (got.kinds,))
        with open(p, 'w', encoding='utf-8') as f:
            f.write('## Kinds\n| id | kind |\n')
        try:
            parse(p)
        except LayoutError:
            return
        raise GateFailure('other-tree layout with a short header parsed without an error')


def gate_import_detection(detect):
    yes = [
        '@AGENTS.md\n',
        '# Title\n\n@./AGENTS.md   \n',
        '```\n@AGENTS.md\n```\n@AGENTS.md\n',
        '~~~~\n```\n~~~~\n@./AGENTS.md\r\n',
    ]
    no = [
        '',
        '```\n@AGENTS.md\n```\n',
        '~~~ md\n@./AGENTS.md\n~~~\n',
        '````\n```\n@AGENTS.md\n````\n',
        '```\n@AGENTS.md\n',
        '  @AGENTS.md\n',
        '@AGENTS.md.bak\n',
        'See @AGENTS.md\n',
    ]
    for text in yes:
        expect(detect(text) is True, 'missed the import in %r' % text)
    for text in no:
        expect(detect(text) is False, 'counted an import in %r' % text)


def gate_digest(digest_of):
    # Expected values: printf 'line one\nline two\n' | shasum -a 256 (first 12 hex characters).
    lf = 'line one\nline two\n'
    crlf = 'line one\r\nline two\r\n'
    want = 'e9024f1a07d2'
    got = digest_of(lf)
    expect(got == want, 'LF text hashed to %r, expected %r' % (got, want))
    got = digest_of(crlf)
    expect(got == want, 'CRLF text hashed to %r, expected %r' % (got, want))


def _digest_raw(text):
    """Defect variant: hashes without normalizing line endings."""
    return hashlib.sha256(text.encode('utf-8', 'surrogateescape')).hexdigest()[:12]


def _digest_prefix(length):
    """Defect variant: returns a prefix of a different length."""
    return lambda text: hashlib.sha256(text.replace('\r\n', '\n').encode('utf-8')).hexdigest()[:length]


# Fixtures for the setup and check gates: throwaway Git work trees named `demo`.

ROOT_STARTER = '# demo\n\n## What this repository is\n\n## Shared rules\n\n## Checks\n\n'
ROLE_LINE = "Do not spawn another plugin's builder, planner, or reviewer agent in their place."
STUB = '@AGENTS.md\n'
BASE_FILES = ['AGENTS.md', 'CLAUDE.md', 'docs/AGENTS.md', 'docs/CLAUDE.md', 'docs/layout.md']  # the v1 set
CONTRACT_BASE_FILES = ['AGENTS.md', 'CLAUDE.md', 'docs/CONTEXT.md', 'docs/layout.md']  # the v2 set, a declared repo
V1_LAYOUT = {'docs/layout.md': LAYOUT_V1}  # seeds an undeclared repo
RICH_DOCS = {
    'docs/alpha/design.md': '# Design\n',
    'docs/alpha/notes/one.md': '# One\n',
    'docs/alpha/README.md': '# Alpha\n',
    'docs/README.md': '# Docs\n',
    'docs/beta/only.md': '# Only\n',
    'docs/loose.md': '# Loose\n',
    'docs/guides/README.md': '# Operating\n',
    'docs/reports/2026-09-29.md': '# Report\n',
}
RICH_CONTENTS = ('- [README.md](README.md)\n- [alpha/](alpha/AGENTS.md)\n- [beta/only.md](beta/only.md)\n'
                 '- [guides/](guides/README.md)\n- `reports/`\n- [loose.md](loose.md)\n')
RICH_CONTRACT_CONTENTS = RICH_CONTENTS.replace('alpha/AGENTS.md', 'alpha/' + CONTRACT)


def _git(root, *args):
    subprocess.run(('git', '-C', root) + args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _put(root, path, content):
    full = os.path.join(root, *path.split('/'))
    if not os.path.isdir(os.path.dirname(full)):
        os.makedirs(os.path.dirname(full))
    with open(full, 'wb') as f:
        f.write(content if isinstance(content, bytes) else content.encode('utf-8'))


@contextlib.contextmanager
def _fixture(files=None, track=()):
    """A fresh `git init` work tree holding files; paths in track are added to the index."""
    tmp = tempfile.mkdtemp(prefix='onboard-selftest-')
    root = os.path.join(tmp, 'demo')
    try:
        os.mkdir(root)
        _git(root, 'init', '-q')
        for path, content in (files or {}).items():
            _put(root, path, content)
        if track:
            _git(root, 'add', '-f', '--', *track)
        yield root
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _snapshot(root):
    snap = {}
    for folder, dirs, names in os.walk(root):
        rel = os.path.relpath(folder, root).replace(os.sep, '/')
        if rel == '.':
            dirs[:] = [d for d in dirs if d != '.git']
        snap[rel + '/'] = None
        for name in names:
            with open(os.path.join(folder, name), 'rb') as f:
                snap[(name if rel == '.' else rel + '/' + name)] = f.read()
    return snap


def _files(root):
    return sorted(k for k, v in _snapshot(root).items() if v is not None)


def _text(root, path):
    return _read(os.path.join(root, *path.split('/')))


def _call(fn, root, impl, **kw):
    out, err = io.StringIO(), io.StringIO()
    rc = fn(root, impl, out=out, err=err, **kw)
    return rc, out.getvalue(), err.getvalue()


def _region(version, text, digest_of=None):
    """A managed region written by hand: markers around text, hashed from digest_of (default text)."""
    return START_MARKER % (version, digest(text if digest_of is None else digest_of)) + '\n' + text + END_MARKER + '\n'


def _parts(text, what):
    """(bytes before the start marker line, Block, bytes after the end marker line), by the real parser."""
    found = _find_block(text)
    expect(found.status == 'block', '%s: expected one well-formed block, found %s %s'
           % (what, found.status, found.reason or ''))
    lines = _split_keep(text)
    return ''.join(lines[:found.block.start]), found.block, ''.join(lines[found.block.end + 1:])


def _expect_hash(block, what, version=TEMPLATE_VERSION):
    expect(block.version == version, '%s: block is v%d, expected v%d' % (what, block.version, version))
    expect(block.digest == digest(block.text), '%s: marker hash %s does not match the block text' % (what, block.digest))


def gate_create(impl):
    """setup --init in a new repo declares folder contracts in the docs/layout.md it creates and writes the v2 set: the
    root pair (a v2 block linking docs/CONTEXT.md, the v1 stub) and docs/CONTEXT.md, with no stub under docs/."""
    docs = 'docs/' + CONTRACT
    with _fixture() as root:
        rc, out, err = _call(run_setup, root, impl, init=True)
        expect(rc == 0, 'empty fixture: setup exited %d: %s' % (rc, err.strip()))
        expect(_files(root) == sorted(CONTRACT_BASE_FILES + [SETTINGS_PATH, SDLC_CONFIG_PATH]),
               'empty fixture: files are %r' % _files(root))
        before, block, after = _parts(_text(root, 'AGENTS.md'), 'AGENTS.md')
        expect(before == ROOT_STARTER, 'AGENTS.md: starter text is %r' % before)
        expect(after == '', 'AGENTS.md: text after the block: %r' % after)
        _expect_hash(block, 'AGENTS.md', CONTRACT_VERSION)
        for line in (ROOT_CONTRACT_LINE, 'Managed by SDLC onboard, template %d.' % CONTRACT_VERSION, ROLE_LINE):
            expect(line in block.text, 'AGENTS.md: block lacks %r' % line)
        expect(_text(root, 'CLAUDE.md') == _region(TEMPLATE_VERSION, STUB), 'CLAUDE.md is %r' % _text(root, 'CLAUDE.md'))
        before, block, after = _parts(_text(root, docs), docs)
        expect(before == '' and after == '', '%s: starter text %r %r' % (docs, before, after))
        _expect_hash(block, docs, CONTRACT_VERSION)
        expect(block.text.startswith('# Documents\n\nPick one home from the table, then read one file.'),
               '%s: block starts %r' % (docs, block.text[:60]))
        expect(CONTRACT_STEP3 in block.text and DOCS_STEP3 not in block.text, '%s: step 3 does not name CONTEXT.md' % docs)
        # T-0857: a new repo keeps its tickets in docs/tickets/, so the templates name the work home tickets/
        homes = ['tickets' if h == 'work' else h for h in DOC_KINDS]
        for home in homes:
            expect('| `%s/` |' % home in block.text, '%s: the table lacks the home %s/' % (docs, home))
        expect('| `tickets/` | Ticket and task folders, the generated `ROADMAP.md` and `NOTES.md` | '
               'Designs and plans under review -> `planning/` |' in block.text, '%s: the tickets/ row is wrong' % docs)
        expect('otherwise' not in block.text and '13. None of the above, or unsure: `other/`.' in block.text,
               '%s: the decision list is missing or malformed' % docs)
        expect(re.search(r'^1\. .*: `tickets/`\.$', block.text, re.M), '%s: tickets/ is not first in Which home' % docs)
        expect(block.text.endswith('## Contents\n\n'), '%s: contents in an empty fixture: %r' % (docs, block.text[-80:]))
        expect(_text(root, LAYOUT_PATH) == _rename_work_home(LAYOUT_TEMPLATE, 'docs/tickets/'),
               'docs/layout.md is not the default layout with the tickets/ home')
        layout = parse_layout(os.path.join(root, 'docs', 'layout.md'))
        expect(list(layout.homes) == [h + '/' for h in homes] and layout.frozen == ['docs/reports/'],
               'default layout parsed as %r' % (layout,))
        expect(declared(layout), 'the layout setup --init created does not declare folder contracts: %r' % (layout,))
        expect(list(layout.kinds) == [h + '/' for h in homes] and layout.decide[-1] == ('otherwise', 'other/'),
               'default layout kinds or decide parsed as %r' % (layout,))
        work = layout.kinds.get('tickets/', {})
        expect((work.get('kind'), work.get('form'), work.get('life'), work.get('owner'))
               == ('work', '`NNNN-slug/handoff.md`, `ROADMAP.md`, `NOTES.md`', 'close dot-renames in place', '`tickets.py`'),
               'default layout tickets/ Kinds row is %r' % (work,))
        expect(layout.decide[0][1] == 'tickets/', 'default layout Decide does not start with tickets/: %r' % (layout.decide,))
    untracked = dict(RICH_DOCS, **{'docs/alpha/draft.md': '# Not tracked\n'})
    with _fixture(untracked, track=sorted(RICH_DOCS)) as root:
        rc, out, err = _call(run_setup, root, impl, init=True)
        expect(rc == 0, 'topic fixture: setup exited %d: %s' % (rc, err.strip()))
        want = sorted(CONTRACT_BASE_FILES + list(untracked) + ['docs/alpha/' + CONTRACT, SETTINGS_PATH, SDLC_CONFIG_PATH])
        expect(_files(root) == want, 'topic fixture: files are %r' % _files(root))
        expect('docs/reference/' not in _snapshot(root), 'topic fixture: created an empty folder docs/reference/')
        before, block, after = _parts(_text(root, 'docs/alpha/' + CONTRACT), 'docs/alpha/' + CONTRACT)
        expect(before == _split_template(WORKING_CONTEXT_TEMPLATE).before.replace('<folder name>', 'alpha'),
               'topic contract starter is %r' % before)
        expect(before.startswith('# alpha\n\nOne job: ') and '\n## Reads\n' in before and '\n## Writes\n' in before
               and '\n## Check\n' in before, 'topic contract is not the working shape: %r' % before)
        expect(block.text == '## Contents\n\n- [README.md](README.md)\n- [design.md](design.md)\n'
               '- [notes/one.md](notes/one.md)\n' and after == '', 'topic contract block is %r' % block.text)
        _, block, _ = _parts(_text(root, docs), docs)
        expect(block.text.endswith('## Contents\n\n' + RICH_CONTRACT_CONTENTS), '%s contents: %r'
               % (docs, block.text[block.text.find('## Contents'):]))
    with _fixture({'docs': 'a regular file named docs\n', 'README.md': '# demo\n'}) as root:
        snap = _snapshot(root)
        rc, out, err = _call(run_setup, root, impl, init=True)
        expect(rc != 0, 'docs is a regular file: setup exited 0')
        expect(_snapshot(root) == snap, 'docs is a regular file: the fixture changed')
        expect('docs' in err, 'docs is a regular file: stderr does not name docs: %r' % err)


NESTED_DOCS = {
    'docs/guides/release.md': '# Release\n',
    'docs/guides/setup/one.md': '# One\n',
    'docs/guides/setup/two.md': '# Two\n',
    'docs/specs/api.md': '# API\n',
    'docs/reports/2026-10-05-a.md': '# A\n',
    'docs/reports/2026-10-05-b.md': '# B\n',
}


def _render_without_nested(model):
    return render_templates(model._replace(nested=()))


def _render_linking_frozen_entries(model):
    nested = {t.name + '/' for t in model.nested}
    return render_templates(model._replace(homes=[h._replace(entry=h.path in nested) for h in model.homes]))


def _render_nested_for_every_home(model):
    extra = [Topic(h.path.rstrip('/'), ['x.md'], False) for h in model.homes]
    return render_templates(model._replace(nested=list(model.nested) + extra))


def gate_nested_entries(impl):
    """A home, and a topic folder under a home, with two or more documents gets an entry: the v1 pair in an undeclared
    repo, a CONTEXT.md alone in a declared one. A frozen home gets none and is not linked."""
    for label, seed, name, stubs in (('undeclared', V1_LAYOUT, 'AGENTS.md', True), ('declared', {}, CONTRACT, False)):
        _gate_nested(impl, label, seed, name, stubs)


def _gate_nested(impl, label, seed, name, stubs):
    files = dict(NESTED_DOCS, **seed)
    with _fixture(files, track=sorted(NESTED_DOCS)) as root:
        rc, out, err = _call(run_setup, root, impl, init=True)
        expect(rc == 0, '%s nested fixture: setup exited %d: %s' % (label, rc, err.strip()))
        files = _files(root)
        for want in ('docs/guides/' + name, 'docs/guides/setup/' + name):
            expect(want in files, '%s nested fixture: %s was not created' % (label, want))
        for stub in ('docs/guides/CLAUDE.md', 'docs/guides/setup/CLAUDE.md'):
            expect((stub in files) == stubs, '%s nested fixture: %s %s' % (label, stub, 'missing' if stubs else 'written'))
        for gone in ('docs/specs/' + name, 'docs/reports/' + name):
            expect(gone not in files, '%s nested fixture: %s was created (one document, or a frozen home)' % (label, gone))
        _, block, _ = _parts(_text(root, 'docs/guides/' + name), 'docs/guides/' + name)
        expect('- [setup/](setup/%s)' % name in block.text and '- [release.md](release.md)' in block.text,
               '%s nested fixture: the home entry block is %r' % (label, block.text))
        _, block, _ = _parts(_text(root, 'docs/' + name), 'docs/' + name)
        expect('- [guides/](guides/%s)' % name in block.text, '%s nested fixture: docs/%s does not link the home entry'
               % (label, name))
        expect('reports/' + name not in block.text and '- `reports/`' in block.text,
               '%s nested fixture: docs/%s links the entry of the frozen reports/ home' % (label, name))
        rc, out, err = _call(run_check, root, impl)
        expect(rc == 0, '%s nested fixture: check after setup exited %d: %s %s' % (label, rc, out.strip(), err.strip()))


def _render_ignoring_contracts(model):
    """Defect variant: links every folder's AGENTS.md even where a CONTEXT.md is the entry."""
    return render_templates(model._replace(contracts=frozenset()))


def gate_context_contract(impl):
    """T-0918 dual-read in an undeclared repo: a docs/ folder holding a CONTEXT.md plans no AGENTS.md or CLAUDE.md,
    check labels it present, its parent links it, and nothing is written to it. Negative control: the same folder
    with neither file is missing."""
    contract = '# setup\n\nHand-written contract.\n\n- [one.md](one.md)\n'
    files = dict(NESTED_DOCS, **{'docs/guides/setup/CONTEXT.md': contract, 'docs/reports/CONTEXT.md': '# reports\n'},
                 **V1_LAYOUT)
    with _fixture(files, track=sorted(files)) as root:
        expect('docs/guides/setup/CONTEXT.md' not in list_documents(root), 'CONTEXT.md counted as a document')
        rc, out, err = _call(run_setup, root, impl, init=True)
        expect(rc == 0, 'contract fixture: setup exited %d: %s' % (rc, err.strip()))
        created = _files(root)
        for gone in ('docs/guides/setup/AGENTS.md', 'docs/guides/setup/CLAUDE.md'):
            expect(gone not in created, 'contract fixture: setup created %s beside a CONTEXT.md' % gone)
        expect(_text(root, 'docs/guides/setup/CONTEXT.md') == contract, 'contract fixture: setup wrote to CONTEXT.md')
        _, block, _ = _parts(_text(root, 'docs/guides/AGENTS.md'), 'docs/guides/AGENTS.md')
        expect('- [setup/](setup/CONTEXT.md)' in block.text, 'contract fixture: the home block is %r' % block.text)
        _, block, _ = _parts(_text(root, 'docs/AGENTS.md'), 'docs/AGENTS.md')
        expect('- [reports/](reports/CONTEXT.md)' in block.text,
               'contract fixture: docs/AGENTS.md does not link the frozen home\'s CONTEXT.md: %r' % block.text)
        rc, out, err = _call(run_check, root, impl)
        expect(rc == 0, 'contract fixture: check exited %d:\n%s%s' % (rc, out, err))
        expect('present docs/guides/setup/CONTEXT.md' in out.splitlines(), 'contract fixture: check printed %r' % out)
        expect('docs/guides/setup/AGENTS.md' not in out, 'contract fixture: check planned the pair: %r' % out)
        os.remove(os.path.join(root, 'docs', 'guides', 'setup', 'CONTEXT.md'))
        rc, out, err = _call(run_check, root, impl)
        lines = out.splitlines()
        expect(rc != 0 and all('missing docs/guides/setup/' + n in lines for n in ('AGENTS.md', 'CLAUDE.md')),
               'negative control: a folder with neither file checked %d:\n%s' % (rc, out))


# T-0920: the first 16 hex characters of the SHA-256 of each file v1.0.21's onboard.py `setup --init` wrote, run on
# 2026-12-02 from git tag v1.0.21 on these fixtures (docs/layout.md seeded with the bytes 1.0.21 itself created, so it
# is listed too). The v1 set is frozen: an undeclared repo renders these bytes, stamps included.
LEGACY_STUB = '2b2ec5c9cbfccc3f'
LEGACY_BYTES = {
    'empty': {'AGENTS.md': '1ca9328c5322cc0d', 'CLAUDE.md': LEGACY_STUB, 'docs/AGENTS.md': '3ec966305f513c6d',
              'docs/CLAUDE.md': LEGACY_STUB, 'docs/layout.md': 'eb49ec1269ea2471', '.sdlc/config': 'db1a0972c35c1596'},
    'rich': {'AGENTS.md': '6653830ddbbfe2ac', 'CLAUDE.md': LEGACY_STUB, 'docs/AGENTS.md': 'd467d2bc0ea88725',
             'docs/CLAUDE.md': LEGACY_STUB, 'docs/layout.md': 'b8cb682b604543fd', 'docs/alpha/AGENTS.md': '6cb9fba5e4083999',
             'docs/alpha/CLAUDE.md': LEGACY_STUB, 'docs/guides/AGENTS.md': '4423fb2300ccc460',
             'docs/guides/CLAUDE.md': LEGACY_STUB, 'docs/guides/setup/AGENTS.md': 'a24efc41b236d988',
             'docs/guides/setup/CLAUDE.md': LEGACY_STUB, '.sdlc/config': 'e3b0c44298fc1c14'},
}
LEGACY_DOCS = dict(RICH_DOCS, **NESTED_DOCS)


def _managed_bytes(root):
    """sha256 prefix per entry file, docs/layout.md and .sdlc/config in the fixture."""
    return dict((p, hashlib.sha256(v).hexdigest()[:16]) for p, v in _snapshot(root).items()
                if v is not None and (p.rsplit('/', 1)[-1] in ('AGENTS.md', 'CLAUDE.md', CONTRACT)
                                      or p in (LAYOUT_PATH, SDLC_CONFIG_PATH)))


def gate_legacy_bytes(impl):
    """An undeclared repo renders the 1.0.21 files byte for byte, stamps included (LEGACY_BYTES), and a v1 repo whose
    docs/layout.md is gone gets LAYOUT_V1 back, not the declaring layout, so its files stay the same bytes."""
    empty = {LAYOUT_PATH: _rename_work_home(LAYOUT_V1, 'docs/tickets/')}
    rich = dict(LEGACY_DOCS, **{LAYOUT_PATH: LAYOUT_V1, SDLC_CONFIG_PATH: ''})
    for label, files, track in (('empty', empty, ()), ('rich', rich, sorted(LEGACY_DOCS))):
        with _fixture(files, track) as root:
            rc, out, err = _call(run_setup, root, impl, init=True)
            expect(rc == 0, '%s v1 fixture: setup exited %d: %s' % (label, rc, err.strip()))
            got, want = _managed_bytes(root), LEGACY_BYTES[label]
            bad = sorted(p for p in set(got) | set(want) if got.get(p) != want.get(p))
            expect(not bad, '%s v1 fixture: not the 1.0.21 bytes: %s' % (label, ', '.join(bad)))
            if label != 'rich':
                continue
            os.remove(os.path.join(root, 'docs', 'layout.md'))
            rc, out, err = _call(run_check, root, impl)
            expect('current AGENTS.md' in out.splitlines() and 'missing ' + LAYOUT_PATH in out.splitlines(),
                   'v1 fixture with no layout: check printed %r' % out)
            rc, out, err = _call(run_setup, root, impl, init=True)
            got = _managed_bytes(root)
            bad = sorted(p for p in set(got) | set(want) if got.get(p) != want.get(p))
            expect(rc == 0 and not bad, 'v1 fixture with no layout: setup --init changed %s' % ', '.join(bad))


def gate_legacy_docs_contract(impl):
    """The v2 root block keys on the repo being declared and nothing else: a 1.0.21 tree (laid down by the real
    setup) that gains a hand-written docs/CONTEXT.md beside its kept docs/AGENTS.md keeps the 1.0.21 bytes, root
    block included, check reports it current, and setup and setup --init change nothing."""
    files = dict(LEGACY_DOCS, **{LAYOUT_PATH: LAYOUT_V1, SDLC_CONFIG_PATH: ''})
    top = '# Documents\n\nHand-written docs contract.\n'
    want = LEGACY_BYTES['rich']
    with _fixture(files, sorted(LEGACY_DOCS)) as root:
        rc, out, err = _call(run_setup, root, REAL, init=True)
        expect(rc == 0 and _managed_bytes(root) == want, 'undeclared fixture: setup --init did not write the 1.0.21 files')
        _put(root, 'docs/CONTEXT.md', top)
        _git(root, 'add', '-f', '--', 'docs/CONTEXT.md')
        rc, out, err = _call(run_check, root, impl)
        lines = out.splitlines()
        expect(rc == 0 and 'current AGENTS.md' in lines and 'present docs/CONTEXT.md' in lines,
               'undeclared fixture with docs/CONTEXT.md: check exited %d:\n%s%s' % (rc, out, err))
        for init in (False, True):
            rc, out, err = _call(run_setup, root, impl, init=init)
            got = dict((p, h) for p, h in _managed_bytes(root).items() if p != 'docs/' + CONTRACT)
            bad = sorted(p for p in set(got) | set(want) if got.get(p) != want.get(p))
            expect(rc == 0 and not bad and _text(root, 'docs/' + CONTRACT) == top,
                   'undeclared fixture with docs/CONTEXT.md: setup%s exited %d and changed %s'
                   % (' --init' if init else '', rc, ', '.join(bad) or 'docs/CONTEXT.md'))


def _render_v2_root_undeclared(model):
    """Defect variant: an undeclared repo's root block links docs/CONTEXT.md, stamped v2 (the rule T-0920 withdrew:
    a root block keyed on docs/CONTEXT.md existing). The rest of the set stays v1."""
    out = render_templates(model)
    out['AGENTS.md'] = render_templates(model._replace(declared=True))['AGENTS.md']
    return out


def _render_stub_beside_contracts(model):
    """Defect variant: a CLAUDE.md stub beside each CONTEXT.md."""
    out = render_templates(model)
    stub = _split_template(CLAUDE_TEMPLATE)
    for path in [p for p in out if p.endswith('/' + CONTRACT)]:
        out[path[:-len(CONTRACT)] + 'CLAUDE.md'] = stub
    return out


def _render_working_everywhere(model):
    """Defect variant: a hub folder gets the working shape."""
    out = render_templates(model)
    working = _split_template(WORKING_CONTEXT_TEMPLATE).before
    for path, t in list(out.items()):
        if HUB_STARTER in t.before:
            out[path] = t._replace(before=working.replace('<folder name>', path.rsplit('/', 2)[-2]))
    return out


def _render_agents_links(model):
    """Defect variant: a declared repo links every folder entry as AGENTS.md."""
    names = frozenset(t.name for t in list(model.nested) + list(model.topics))
    return render_templates(model._replace(kept=model.kept | names))


def _render_home_readme_links(model):
    """Defect variant: a declared repo's docs/CONTEXT.md links a home's README.md in place of its CONTEXT.md."""
    out = render_templates(model)
    if not model.declared:
        return out
    t = out['docs/' + CONTRACT]
    text = t.block
    for home in model.homes:
        if home.readme and home.entry:
            text = text.replace(_link(home.path, _entry(model, home.path.rstrip('/'))),
                                _link(home.path, home.path + 'README.md'))
    out['docs/' + CONTRACT] = t._replace(block=text)
    return out


def gate_folder_contracts(impl):
    """A declared repo renders both CONTEXT.md shapes and no stub: docs/CONTEXT.md (the docs block, v2), a hub
    CONTEXT.md for a folder that links a child contract, a working one (Reads, Writes, Check) for the rest, each
    with its block last and no @ import; the root block (v2) links docs/CONTEXT.md and the root stub stays v1. A
    frozen home's existing v1 pair is kept and linked as it is, and a home with a README.md is linked by its own
    CONTEXT.md, not the README. check is clean and docs_check raises nothing on a
    CONTEXT.md."""
    kept = {'docs/reports/AGENTS.md': '# reports\n\n- [2026-09-29.md](2026-09-29.md)\n', 'docs/reports/CLAUDE.md': STUB}
    files = dict(LEGACY_DOCS, **kept)
    with _fixture(files, track=sorted(files)) as root:
        rc, out, err = _call(run_setup, root, impl, init=True)
        expect(rc == 0, 'declared fixture: setup exited %d: %s' % (rc, err.strip()))
        entries = sorted(p for p in _files(root) if p.rsplit('/', 1)[-1] in ('AGENTS.md', 'CLAUDE.md', CONTRACT))
        contracts = ['docs/' + CONTRACT, 'docs/alpha/' + CONTRACT, 'docs/guides/' + CONTRACT,
                     'docs/guides/setup/' + CONTRACT]
        want = sorted(['AGENTS.md', 'CLAUDE.md'] + contracts + list(kept))
        expect(entries == want, 'declared fixture: entry files are %r' % entries)
        expect(all(_text(root, p) == t for p, t in kept.items()), 'declared fixture: the frozen pair changed')
        expect(_text(root, 'CLAUDE.md') == _region(TEMPLATE_VERSION, STUB), 'declared fixture: the root stub is not v1')
        _, block, _ = _parts(_text(root, 'AGENTS.md'), 'AGENTS.md')
        _expect_hash(block, 'declared fixture: AGENTS.md', CONTRACT_VERSION)
        expect(ROOT_CONTRACT_LINE in block.text, 'declared fixture: the root block does not link docs/CONTEXT.md')
        expect('The `.sdlc/CONTEXT.md` Folder layout' in block.text and '.sdlc/AGENTS.md' not in block.text,
               'declared fixture: the root block does not name the .sdlc/CONTEXT.md Folder layout (T-0930)')
        for path in contracts:
            text = _text(root, path)
            before, block, after = _parts(text, path)
            _expect_hash(block, 'declared fixture: ' + path, CONTRACT_VERSION)
            expect(after == '', 'declared fixture: %s has text after its block: %r' % (path, after))
            expect(not has_import(text) and not any(ln.startswith('@') for ln in text.splitlines()),
                   'declared fixture: %s holds an @ import' % path)
        working = _split_template(WORKING_CONTEXT_TEMPLATE).before
        for path, title in (('docs/alpha/' + CONTRACT, 'alpha'), ('docs/guides/setup/' + CONTRACT, 'setup')):
            before, _, _ = _parts(_text(root, path), path)
            expect(before == working.replace('<folder name>', title), 'declared fixture: %s is not the working '
                   'shape: %r' % (path, before))
        before, block, _ = _parts(_text(root, 'docs/guides/' + CONTRACT), 'docs/guides/' + CONTRACT)
        expect(before == '# guides\n\n%s\n\n' % HUB_STARTER, 'declared fixture: docs/guides is not the hub shape: %r'
               % before)
        expect('- [setup/](setup/%s)' % CONTRACT in block.text, 'declared fixture: the hub block is %r' % block.text)
        _, block, _ = _parts(_text(root, 'docs/' + CONTRACT), 'docs/' + CONTRACT)
        expect(CONTRACT_STEP3 in block.text and '- [alpha/](alpha/%s)' % CONTRACT in block.text
               and '- [guides/](guides/%s)' % CONTRACT in block.text and '- [reports/](reports/AGENTS.md)' in block.text
               and 'guides/README.md' not in block.text,
               'declared fixture: docs/CONTEXT.md block is %r' % block.text[block.text.find('3. '):])
        rc, out, err = _call(run_check, root, impl)
        expect(rc == 0, 'declared fixture: check exited %d:\n%s%s' % (rc, out, err))
        expect(resolve_entries(root) == [], 'declared fixture: entry problems %r' % resolve_entries(root))
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs_check.py')
        p = subprocess.run([sys.executable, script, '--root', root], capture_output=True, text=True)
        bad = [ln for ln in p.stdout.splitlines() if CONTRACT in ln or ' D-7 ' in ln or ' D-13 ' in ln]
        expect(not bad, 'declared fixture: docs_check flags the folder contracts: %r' % bad)


def gate_size_targets(size):
    """docs/CONTEXT.md keeps the 60-line target of docs/AGENTS.md; a nested CONTEXT.md gets 30."""
    text = 'x\n' * 45
    for path, reported in (('AGENTS.md', False), ('docs/AGENTS.md', False), ('docs/' + CONTRACT, False),
                           ('docs/alpha/AGENTS.md', True), ('docs/alpha/' + CONTRACT, True)):
        note = size(Change(path, 1, 'create', 'missing', None, text, []), text)
        expect((note is not None) == reported, '%s at 45 lines: size note %r' % (path, note))
    note = size(Change('docs/' + CONTRACT, 1, 'create', 'missing', None, None, []), 'x\n' * 61)
    expect(note is not None and 'the 60-line target' in note, 'docs/CONTEXT.md at 61 lines: size note %r' % note)


def gate_preserve(impl):
    older = _region(TEMPLATE_VERSION, 'an older stub\n')
    user = {
        'AGENTS.md': ('# Mine\n\nkeep me\n', '# Mine\n\nkeep me\n', ''),
        'CLAUDE.md': ('# mine, no final newline', '# mine, no final newline\n', ''),
        'docs/AGENTS.md': ('# Docs\r\n\r\nWindows line endings\r\n', '# Docs\r\n\r\nWindows line endings\r\n', ''),
        'docs/CLAUDE.md': ('above\n\n' + older + '\nbelow\n', 'above\n\n', '\nbelow\n'),
        'docs/alpha/AGENTS.md': ('# Alpha by hand\n\n```\n<!-- sdlc:managed:end -->\n```\n',
                                 '# Alpha by hand\n\n```\n<!-- sdlc:managed:end -->\n```\n', ''),
    }
    files = dict((p, v[0]) for p, v in user.items())
    files.update({'docs/alpha/a.md': '# A\n', 'docs/alpha/b.md': '# B\n'})
    with _fixture(files, track=['docs/alpha/a.md', 'docs/alpha/b.md']) as root:
        rc, out, err = _call(run_setup, root, impl, init=True)
        expect(rc == 0, 'setup exited %d: %s' % (rc, err.strip()))
        for path, (orig, want_before, want_after) in user.items():
            text = _text(root, path)
            expect(text != orig, '%s: did not gain a block' % path)
            before, block, after = _parts(text, path)
            expect(before == want_before, '%s: bytes before the block are %r, expected %r' % (path, before, want_before))
            expect(after == want_after, '%s: bytes after the block are %r, expected %r' % (path, after, want_after))
        region = _text(root, 'docs/AGENTS.md')[len(user['docs/AGENTS.md'][1]):]
        expect('\n' not in region.replace('\r\n', ''), 'docs/AGENTS.md: block added with LF in a CRLF file')


def gate_idempotence(impl):
    rich = dict(RICH_DOCS)
    rich.update({'AGENTS.md': '# Mine\n\nkeep me\n', 'docs/AGENTS.md': '# Docs\r\n\r\nmine\r\n',
                 'docs/beta/CLAUDE.md': 'not managed, and beta has no entry\n'})
    nested = dict(RICH_DOCS, **NESTED_DOCS)  # a declared repo: both CONTEXT.md shapes, the root block v2
    for label, files, track in (('empty', {}, ()), ('rich', rich, sorted(RICH_DOCS)),
                                ('declared rich', nested, sorted(nested))):
        with _fixture(files, track=track) as root:
            rc, out, err = _call(run_setup, root, impl, init=True)
            expect(rc == 0, '%s fixture: first setup exited %d: %s' % (label, rc, err.strip()))
            snap = _snapshot(root)
            rc, out, err = _call(run_setup, root, impl, dry_run=True, init=True)
            expect(rc == 0 and out == '', '%s fixture: second dry run printed a diff:\n%s' % (label, out))
            rc, out, err = _call(run_setup, root, impl, init=True)
            expect(rc == 0 and out == '', '%s fixture: second setup reported %r' % (label, out))
            expect(_snapshot(root) == snap, '%s fixture: second setup changed the tree' % label)
            rows = dict((c.path, c.row) for c in plan(root, impl) if c.row is not None)
            expect(all(r in (5, 7) for r in rows.values()), '%s fixture: second run rows %r' % (label, rows))


def _row_newer_than_v1(s):
    """Defect variant of row 3: compares a block with the v1 set, so a v2 block written by this plugin is newer."""
    return s.found.status == 'block' and s.found.block.version > TEMPLATE_VERSION


def _refresh_everything(c):
    """Defect variant: treats every change as a refresh, so setup writes without --init."""
    return True


def gate_refresh_only(impl):
    """setup without --init changes no file in an unmanaged repo and lists what --init adds;
    --init behaves as before; a repo already set up keeps refreshing without --init."""
    files = dict(RICH_DOCS, **{'AGENTS.md': '# Mine\n\nkeep me\n'})
    with _fixture(files, track=sorted(RICH_DOCS)) as root:
        snap = _snapshot(root)
        for dry in (True, False):
            rc, out, err = _call(run_setup, root, impl, dry_run=dry)
            expect(rc == 0, 'no --init (dry run %s): setup exited %d: %s' % (dry, rc, err.strip()))
            expect(out == '', 'no --init (dry run %s): setup printed %r' % (dry, out))
            expect(_snapshot(root) == snap, 'no --init (dry run %s): the fixture changed' % dry)
            for line in ('--init would append a block to AGENTS.md', '--init would create CLAUDE.md',
                         '--init would create docs/CONTEXT.md', '--init would create docs/alpha/CONTEXT.md',
                         '--init would create docs/layout.md', '--init would set agent in %s' % SETTINGS_PATH,
                         '--init would set %s in %s' % (ONBOARD_CONFIG_LINE, SDLC_CONFIG_PATH)):
                expect(line in err.splitlines(), 'no --init (dry run %s): stderr lacks %r: %r' % (dry, line, err))
        rc, out, err = _call(run_setup, root, impl, init=True)
        expect(rc == 0, '--init: setup exited %d: %s' % (rc, err.strip()))
        want = sorted(CONTRACT_BASE_FILES + list(RICH_DOCS) + ['docs/alpha/' + CONTRACT, SETTINGS_PATH, SDLC_CONFIG_PATH])
        expect(_files(root) == want, '--init: files are %r' % _files(root))
        before, _, _ = _parts(_text(root, 'AGENTS.md'), 'AGENTS.md')
        expect(before == '# Mine\n\nkeep me\n', '--init: AGENTS.md bytes before the block are %r' % before)
        expect('--init would' not in err, '--init: stderr still lists --init changes: %r' % err)
        _put(root, 'CLAUDE.md', _region(TEMPLATE_VERSION, 'an older stub\n'))
        _put(root, 'docs/beta/one.md', '# One\n')
        _put(root, 'docs/beta/two.md', '# Two\n')
        _git(root, 'add', '--', 'docs/beta/one.md', 'docs/beta/two.md')
        rc, out, err = _call(run_setup, root, impl)
        expect(rc == 0, 'set-up repo: setup exited %d: %s' % (rc, err.strip()))
        expect(_text(root, 'CLAUDE.md') == _region(TEMPLATE_VERSION, STUB), 'set-up repo: stale CLAUDE.md not refreshed')
        expect('updated CLAUDE.md' in out.splitlines(), 'set-up repo: setup reported %r' % out)
        expect('docs/beta/' + CONTRACT not in _files(root), 'set-up repo: created docs/beta/CONTEXT.md without --init')
        expect('--init would create docs/beta/' + CONTRACT in err.splitlines(),
               'set-up repo: stderr does not list docs/beta/CONTEXT.md: %r' % err)


def gate_row_order(impl):
    cases = [
        (1, 'AGENTS.md', None, 'create'),
        (2, 'AGENTS.md', '# x\n' + START_MARKER % (TEMPLATE_VERSION, digest('a\n')) + '\na\n', 'report'),
        (3, 'AGENTS.md', _region(TEMPLATE_VERSION + 1, 'future, and edited\n', 'future\n'), 'report'),
        (4, 'AGENTS.md', _region(TEMPLATE_VERSION, 'edited by hand\n', 'as written\n'), 'report'),
        (5, 'AGENTS.md', 'current', 'none'),
        (6, 'AGENTS.md', 'top\n' + _region(TEMPLATE_VERSION, 'older text\n') + 'bottom\n', 'replace'),
        (7, 'CLAUDE.md', '# mine\n\n@AGENTS.md\n', 'none'),
        (8, 'AGENTS.md', '# mine\n', 'append'),
    ]
    reported = {2: 'malformed', 3: 'newer', 4: 'edited'}
    for row, path, content, action in cases:
        files = dict(V1_LAYOUT, **({} if content in (None, 'current') else {path: content}))
        with _fixture(files) as root:
            if content == 'current':
                _call(run_setup, root, impl, init=True)
            before = _snapshot(root)
            got = dict((c.path, c) for c in plan(root, impl))[path]
            expect((got.row, got.action) == (row, action), 'row %d fixture: decided row %s (%s)'
                   % (row, got.row, got.action))
            rc, out, err = _call(run_setup, root, impl, init=True)
            expect(rc == 0, 'row %d fixture: setup exited %d: %s' % (row, rc, err.strip()))
            old, new = before.get(path), _snapshot(root).get(path)
            if action in ('report', 'none'):
                expect(new == old, 'row %d fixture: %s changed' % (row, path))
            else:
                expect(new != old, 'row %d fixture: %s did not change' % (row, path))
                _, block, _ = _parts(_text(root, path), path)
                expect('Managed by SDLC onboard' in block.text, 'row %d fixture: block is not current' % row)
            if row in reported:
                expect('%s %s' % (reported[row], path) in err, 'row %d fixture: not reported: %r' % (row, err))
            if row == 4:
                rc, out, err = _call(run_setup, root, impl, force=True, init=True)
                _, block, _ = _parts(_text(root, path), path)
                expect(rc == 0 and 'Managed by SDLC onboard' in block.text, 'row 4: --force did not replace')


def gate_malformed_markers(impl):
    old = '# Mine\n\n' + _region(TEMPLATE_VERSION, 'an older block\n') + '\ntail\n'
    with _fixture({'AGENTS.md': old}) as root:
        rc, out, err = _call(run_setup, root, impl, init=True)
        before, block, after = _parts(_text(root, 'AGENTS.md'), 'AGENTS.md')
        expect(rc == 0 and before == '# Mine\n\n' and after == '\ntail\n', 'well-formed block: outside bytes changed')
        expect(ROLE_LINE in block.text, 'well-formed block: not replaced with the current template')
        _expect_hash(block, 'AGENTS.md')
    fenced = '# Mine\n\n```markdown\n' + START_MARKER % (TEMPLATE_VERSION, digest('x\n')) + '\nx\n```\n'
    with _fixture({'AGENTS.md': fenced}) as root:
        rc, out, err = _call(run_setup, root, impl, init=True)
        text = _text(root, 'AGENTS.md')
        expect(rc == 0 and text.startswith(fenced) and text != fenced,
               'a start marker inside a code fence was not ordinary text: %r' % err)
    start = START_MARKER % (TEMPLATE_VERSION, digest('a\n')) + '\n'
    bad = [
        ('start marker with no end marker', '# Mine\n\n' + start + 'a\n'),
        ('end marker with no start marker', '# Mine\n\na\n' + END_MARKER + '\n'),
        ('two blocks', _region(TEMPLATE_VERSION, 'a\n') + _region(TEMPLATE_VERSION, 'b\n')),
        ('start marker with no hash', '<!-- sdlc:managed:start v1 -->\na\n' + END_MARKER + '\n'),
    ]
    for label, content in bad:
        with _fixture({'AGENTS.md': content}) as root:
            rc, out, err = _call(run_setup, root, impl, init=True)
            expect(_text(root, 'AGENTS.md') == content, '%s: the file changed' % label)
            expect('malformed AGENTS.md' in err, '%s: not reported: %r' % (label, err))
            rc, out, err = _call(run_check, root, impl)
            expect(rc != 0 and 'malformed AGENTS.md\n' in out, '%s: check printed %r' % (label, out))


def gate_entry_resolver(resolve):
    good = {'AGENTS.md': '# A\n[sub](sub/AGENTS.md)\n[web](https://x.y/z) [anchor](#top)\n```\n[fenced](nope.md)\n```\n',
            'CLAUDE.md': '@AGENTS.md\n', 'sub/AGENTS.md': '# S\n[up](../AGENTS.md#a)\n',
            'sub/CLAUDE.md': '@AGENTS.md\n', 'ctx/CONTEXT.md': '# C\n[up](../AGENTS.md)\n', 'mixed/CONTEXT.md': '# M\n', 'mixed/AGENTS.md': '# M\n'}
    tracked = tuple(good)
    with _fixture(good, tracked) as root:
        expect(resolve(root) == [], 'positive fixture reported %r' % resolve(root))
    bad = [('no CLAUDE.md', {'sub/CLAUDE.md': None}, 'no-import sub/CLAUDE.md'),
           ('CLAUDE.md without the import', {'sub/CLAUDE.md': '# mine\n'}, 'no-import sub/CLAUDE.md'),
           ('broken link', {'AGENTS.md': '[gone](missing.md)\n'}, 'broken-link AGENTS.md: missing.md'),
           ('broken import', {'CLAUDE.md': '@AGENTS.md\n@nope.md\n'}, 'broken-link CLAUDE.md: nope.md'),
           ('broken CONTEXT.md link', {'ctx/CONTEXT.md': '[gone](gone.md)\n'}, 'broken-link ctx/CONTEXT.md: gone.md')]
    for label, change, want in bad:
        files = dict(good)
        for k, v in change.items():
            if v is None:
                del files[k]
            else:
                files[k] = v
        with _fixture(files, tuple(files)) as root:
            expect(want in resolve(root), '%s: expected %r, got %r' % (label, want, resolve(root)))


def gate_check_mode(impl):
    """check labels each file, in an undeclared repo (the v1 set) and a declared one (the v2 set)."""
    for label, seed, base, docs, stub, version in (
            ('undeclared', V1_LAYOUT, BASE_FILES, 'docs/AGENTS.md', 'docs/CLAUDE.md', TEMPLATE_VERSION),
            ('declared', {}, CONTRACT_BASE_FILES, 'docs/' + CONTRACT, None, CONTRACT_VERSION)):
        _gate_check_mode(impl, label, seed, base, docs, stub, version)


def _gate_check_mode(impl, set_label, seed, base, docs, stub, version):
    with _fixture(seed) as root:
        _call(run_setup, root, impl, init=True)
        snap = _snapshot(root)
        rc, out, err = _call(run_check, root, impl)
        want = (['current %s' % p for p in base if p != LAYOUT_PATH] + ['present ' + LAYOUT_PATH]
                + ['current ' + SETTINGS_PATH])
        expect(rc == 0, '%s current fixture: check exited %d:\n%s%s' % (set_label, rc, out, err))
        expect(sorted(out.splitlines()) == sorted(want), '%s current fixture: check printed %r' % (set_label, out))
        expect(_snapshot(root) == snap, '%s current fixture: check wrote to the tree' % set_label)

    def stale(root):
        _put(root, 'docs/guide.md', '# Guide\n')
        _git(root, 'add', '-f', '--', 'docs/guide.md')

    def edited(root):
        text = _text(root, 'AGENTS.md')
        _put(root, 'AGENTS.md', text.replace('Handoff files follow', 'Handoff files always follow'))

    def newer(root):
        _put(root, 'AGENTS.md', _region(version + 1, 'from a later plugin\n'))

    def remove(path):
        return lambda root: os.remove(os.path.join(root, *path.split('/')))

    cases = [
        ('stale', docs, stale),
        ('edited', 'AGENTS.md', edited),
        ('missing', stub or docs, remove(stub or docs)),
        ('missing', LAYOUT_PATH, remove(LAYOUT_PATH)),
        ('unmanaged', 'CLAUDE.md', lambda root: _put(root, 'CLAUDE.md', '# mine\n')),
        ('newer', 'AGENTS.md', newer),
        ('malformed', 'AGENTS.md', lambda root: _put(root, 'AGENTS.md', END_MARKER + '\n')),
    ]
    for label, path, mutate in cases:
        with _fixture(seed) as root:
            _call(run_setup, root, impl, init=True)
            mutate(root)
            snap = _snapshot(root)
            rc, out, err = _call(run_check, root, impl)
            expect(rc != 0, '%s %s fixture: check exited 0:\n%s' % (set_label, label, out))
            expect('%s %s' % (label, path) in out.splitlines(), '%s %s fixture: check printed %r' % (set_label, label, out))
            expect(_snapshot(root) == snap, '%s %s fixture: check wrote to the tree' % (set_label, label))


def _declare_only(text, agent=FACTORY):
    """Defect variant: writes the declaration alone, dropping every other key."""
    return _declare_agent(None, agent)


def _settings_overwriting(root, local=False, mode=None):
    """Defect variant: declares the factory over an agent the repository set."""
    c = settings_change(root, local, mode)
    if c.label != 'other':
        return c
    return c._replace(action='replace', notes=[], new=c.old.replace(json.loads(c.old)['agent'], FACTORY))


def _settings_only_factory_current(root, local=False, mode=None):
    """Defect variant: counts only the factory as a current session agent."""
    c = settings_change(root, local, mode)
    if c.label == 'current' and json.loads(c.old)['agent'] != FACTORY:
        return c._replace(label='other')
    return c


def _settings_relabel(label, as_label):
    def variant(root, local=False, mode=None):
        c = settings_change(root, local, mode)
        return c._replace(label=as_label) if c.label == label else c
    return variant


@contextlib.contextmanager
def _backend(name):
    saved = os.environ.get('SDLC_BACKEND')
    os.environ['SDLC_BACKEND'] = name
    try:
        yield
    finally:
        if saved is None:
            os.environ.pop('SDLC_BACKEND', None)
        else:
            os.environ['SDLC_BACKEND'] = saved


def _gate_agent_mode(impl):
    """T-0816: setup --init --mode writes that mode's session agent (--local too); check names the mode; an
    unknown mode is refused before any write; an agent the repository set is kept and --mode said not to apply."""
    for mode, agent in sorted(MODES.items()):
        with _fixture() as root:
            rc, out, err = _call(run_setup, root, impl, init=True, mode=mode)
            expect(rc == 0, '--mode %s: setup exited %d: %s' % (mode, rc, err.strip()))
            expect(SETTINGS_PATH in _files(root) and json.loads(_text(root, SETTINGS_PATH)) == {'agent': agent},
                   '--mode %s: %s not written: %r' % (mode, SETTINGS_PATH, _files(root)))
            rc, out, err = _call(run_check, root, impl)
            expect('current %s' % SETTINGS_PATH in out.splitlines(), '--mode %s: check printed %r' % (mode, out))
            expect('agent: mode %s in %s' % (mode, SETTINGS_PATH) in err.splitlines(),
                   '--mode %s: check stderr is %r' % (mode, err))
    with _fixture() as root:
        rc, out, err = _call(run_setup, root, impl, init=True, local=True, mode='live')
        expect(LOCAL_SETTINGS_PATH in _files(root) and json.loads(_text(root, LOCAL_SETTINGS_PATH)) == {'agent': MODES['live']},
               '--mode live --local: %s not written: %r' % (LOCAL_SETTINGS_PATH, _files(root)))
    with _fixture() as root:
        snap = _snapshot(root)
        for dry in (True, False):
            rc, out, err = _call(run_setup, root, impl, init=True, dry_run=dry, mode='bogus')
            expect(rc != 0 and out == '', 'unknown mode (dry run %s): setup exited %d and printed %r' % (dry, rc, out))
            expect('onboard.py: unknown mode bogus' in err, 'unknown mode (dry run %s): stderr is %r' % (dry, err))
            expect(_snapshot(root) == snap, 'unknown mode (dry run %s): the fixture changed' % dry)
    for path in (SETTINGS_PATH, LOCAL_SETTINGS_PATH):
        mine = '{"agent": "mine", "model": "x"}\n'
        with _fixture({path: mine}) as root:
            rc, out, err = _call(run_setup, root, impl, init=True, mode='hybrid')
            expect(rc == 0 and _text(root, path) == mine, 'kept agent with --mode: %s changed to %r' % (path, _text(root, path)))
            expect('agent: kept mine in %s; --mode hybrid did not apply' % path in err.splitlines(),
                   'kept agent with --mode: stderr is %r' % err)


def gate_agent_setting(impl):
    _gate_agent_setting(impl)
    _gate_agent_mode(impl)
    with _backend('codex'), _fixture() as root:
        rc, out, err = _call(run_setup, root, impl, init=True)
        expect(rc == 0, 'codex: setup exited %d: %s' % (rc, err.strip()))
        expect(not [f for f in _files(root) if f.startswith('.claude/')], 'codex: wrote %r' % _files(root))
        expect([ln for ln in err.splitlines() if ln.startswith('agent:')] == [CODEX_AGENT_NOTE],
               'codex: stderr is %r' % err)


def _gate_agent_setting(impl):
    """setup --init declares the factory in .claude/settings.json (--local: settings.local.json), keeps every
    other key and an existing agent value, leaves malformed JSON alone; check labels the declaration."""
    with _fixture() as root:
        rc, out, err = _call(run_setup, root, impl, init=True)
        expect(rc == 0, 'empty fixture: setup exited %d: %s' % (rc, err.strip()))
        expect(SETTINGS_PATH in _files(root) and json.loads(_text(root, SETTINGS_PATH)) == {'agent': FACTORY},
               'empty fixture: %s not written: %r' % (SETTINGS_PATH, _files(root)))
        expect('created %s' % SETTINGS_PATH in out.splitlines(), 'empty fixture: setup printed %r' % out)
        rc, out, err = _call(run_check, root, impl)
        expect('current %s' % SETTINGS_PATH in out.splitlines(), 'current fixture: check printed %r' % out)
        os.remove(os.path.join(root, *SETTINGS_PATH.split('/')))
        rc, out, err = _call(run_check, root, impl)
        expect(rc == 0 and 'missing %s' % SETTINGS_PATH in out.splitlines(),
               'missing declaration: check exited %d and printed %r' % (rc, out))
    with _fixture() as root:
        rc, out, err = _call(run_setup, root, impl, init=True, local=True)
        expect(rc == 0, '--local: setup exited %d: %s' % (rc, err.strip()))
        expect(LOCAL_SETTINGS_PATH in _files(root) and json.loads(_text(root, LOCAL_SETTINGS_PATH)) == {'agent': FACTORY},
               '--local: %s not written: %r' % (LOCAL_SETTINGS_PATH, _files(root)))
        expect(SETTINGS_PATH not in _files(root), '--local: wrote %s' % SETTINGS_PATH)
        rc, out, err = _call(run_check, root, impl)
        expect('current %s' % LOCAL_SETTINGS_PATH in out.splitlines(), '--local: check printed %r' % out)
    shared = '{\n  "permissions": {"allow": ["Bash(ls:*)"]},\n  "env": {"A": "1"}\n}\n'
    with _fixture({SETTINGS_PATH: shared}) as root:
        rc, out, err = _call(run_setup, root, impl, dry_run=True)
        expect('--init would set agent in %s' % SETTINGS_PATH in err.splitlines(),
               'no --init: stderr lacks the agent line: %r' % err)
        rc, out, err = _call(run_check, root, impl)
        expect('missing %s' % SETTINGS_PATH in out.splitlines(), 'missing fixture: check printed %r' % out)
        rc, out, err = _call(run_setup, root, impl, dry_run=True, init=True)
        expect('+  "agent": "%s",' % FACTORY in out.splitlines(), '--dry-run --init: diff lacks the agent: %r' % out)
        expect(_text(root, SETTINGS_PATH) == shared, '--dry-run --init: wrote %s' % SETTINGS_PATH)
        rc, out, err = _call(run_setup, root, impl, init=True)
        want = dict(json.loads(shared), agent=FACTORY)
        expect(json.loads(_text(root, SETTINGS_PATH)) == want, 'other keys: %s is %r' % (SETTINGS_PATH, _text(root, SETTINGS_PATH)))
    for path in (SETTINGS_PATH, LOCAL_SETTINGS_PATH):
        mine = '{"agent": "mine", "model": "x"}\n'
        with _fixture({path: mine}) as root:
            rc, out, err = _call(run_setup, root, impl, init=True)
            expect(rc == 0, 'kept agent: setup exited %d: %s' % (rc, err.strip()))
            expect(_text(root, path) == mine, 'kept agent: %s changed to %r' % (path, _text(root, path)))
            expect('agent: kept mine in %s' % path in err.splitlines(), 'kept agent: stderr is %r' % err)
            expect(not [f for f in _files(root) if f.startswith('.claude/') and f != path],
                   'kept agent: wrote another settings file: %r' % _files(root))
            rc, out, err = _call(run_check, root, impl)
            expect('other %s' % path in out.splitlines(), 'other fixture: check printed %r' % out)
    with _fixture({SETTINGS_PATH: '{"agent": '}) as root:
        rc, out, err = _call(run_setup, root, impl, init=True)
        expect(_text(root, SETTINGS_PATH) == '{"agent": ', 'malformed: %s changed' % SETTINGS_PATH)
        expect(any(ln.startswith('malformed %s' % SETTINGS_PATH) for ln in err.splitlines()),
               'malformed: stderr is %r' % err)


def _route_warnings_naming_agents(root):
    """Defect variant: the warning names AGENTS.md whatever file named the skill."""
    return [re.sub(r'^warning: \S+ names', 'warning: AGENTS.md names', w) for w in route_warnings(root)]


def gate_route_warning(warner):
    """check warns on stderr when an AGENTS.md names a repo skill in prose that yields no route (the T-0672
    form), stays quiet for a routing bullet, and keeps the same exit status either way. T-0920: the warning names
    the file, so a CONTEXT.md that names the skill is named."""
    skill = '.agents/skills/recipe/SKILL.md'
    prose = ('# Repo\n\n- Models live in `src/a.json` (the `src/run.sh` rows mirror it), with the consumer '
             'explanation in `%s`. `src/check.py` checks them.\n' % skill)
    bullet = '# Repo\n\n- `src/styles/` uses `%s`\n' % skill
    want = 'warning: AGENTS.md names %s but no skill route resolves; see steps.py routes' % skill
    runs = []
    for agents in (prose, bullet):
        with _fixture({'AGENTS.md': agents, skill: 'x\n'}) as root:
            runs.append(_call(run_check, root, None, warner=warner))
    (rc1, _, err1), (rc2, _, err2) = runs
    expect(want in err1.splitlines(), 'prose fixture: check stderr %r has no route warning' % err1)
    expect('no skill route' not in err2, 'routing bullet fixture: check warned %r' % err2)
    expect(rc1 == rc2, 'the warning changed the exit status: %d vs %d' % (rc1, rc2))
    with _fixture({'AGENTS.md': '# Repo\n', 'docs/x/' + CONTRACT: prose, skill: 'x\n'}) as root:
        rc, _, err = _call(run_check, root, None, warner=warner)
    want = 'warning: docs/x/%s names %s but no skill route resolves; see steps.py routes' % (CONTRACT, skill)
    expect(want in err.splitlines(), 'CONTEXT.md fixture: check stderr %r does not name the CONTEXT.md' % err)


def _render_without_starter(model):
    return collections.OrderedDict((p, t._replace(before='', after='')) for p, t in render_templates(model).items())


def _render_with_run_counter():
    counter = itertools.count(1)

    def render(model):
        out = render_templates(model)
        t = out['AGENTS.md']
        out['AGENTS.md'] = t._replace(block=t.block + 'Run %d.\n' % next(counter))
        return out
    return render


def _wrap_writing_outside(block, version=TEMPLATE_VERSION):
    return '<!-- written by onboard -->\n' + wrap_block(block, version)


def _relabel(row, label):
    labels = dict(LABELS)
    labels[row] = label
    return labels


def _swap_rows(rows, a, b):
    rows = list(rows)
    ia = [r for r, _ in rows].index(a)
    ib = [r for r, _ in rows].index(b)
    rows[ia], rows[ib] = rows[ib], rows[ia]
    return tuple(rows)


# The lane line of the root block (T-0228): a block with the old route text is stale by TEXT (row 6), so setup replaces
# it with no version bump (TEMPLATE_VERSION is shared with tickets.py's router blocks, so a bump would make every
# router block stale); a hand-edited block stays edited and is not overwritten without --force.
OLD_ROUTE = '`/sdlc:chain`, `/sdlc:fix`, or `/sdlc:build`'
LANE_LINE = 'Pick the lane first with `steps.py lane <task dir>`'


def _render_old_route(model):
    out = render_templates(model)
    t = out['AGENTS.md']
    block = t.block.replace(LANE_LINE, 'Plan, build, and verify work runs through SDLC: ' + OLD_ROUTE
                            + ' (' + LANE_LINE + ')')
    out['AGENTS.md'] = t._replace(block=block)
    return out


def gate_lane_text(impl):
    old_block = ('## Work records\n\n- Plan, build, and verify work runs through SDLC: ' + OLD_ROUTE
                 + ', which launch roles with `run.sh`.\n')
    stale = '# Mine\n\n' + _region(TEMPLATE_VERSION, old_block) + '\ntail\n'
    with _fixture({'AGENTS.md': stale}) as root:
        rc, out, err = _call(run_check, root, impl)
        expect('stale AGENTS.md' in out + err, 'a block with the old route is not reported stale: %r' % (out + err))
        rc, out, err = _call(run_setup, root, impl, init=True)
        _, block, _ = _parts(_text(root, 'AGENTS.md'), 'AGENTS.md')
        expect(rc == 0 and block.version == TEMPLATE_VERSION, 'the old block is not replaced by the current version')
        expect(LANE_LINE in block.text and OLD_ROUTE not in block.text, 'the replaced block does not route by the lane')
        expect('solo' in block.text and ROLE_LINE in block.text, 'the replaced block lost the solo default or the role line')
    edited = '# Mine\n\n' + _region(TEMPLATE_VERSION, 'edited by hand\n', old_block) + '\ntail\n'
    with _fixture({'AGENTS.md': edited}) as root:
        rc, out, err = _call(run_setup, root, impl, init=True)
        expect('edited AGENTS.md' in out + err, 'a hand-edited block is not reported edited: %r' % (out + err))
        expect('edited by hand' in _text(root, 'AGENTS.md'), 'a hand-edited block was overwritten without --force')


def _render_layout(model, roadmap, notes, archive):
    return render_templates(model._replace(roadmap=roadmap, notes=notes, archive=archive))


def _render_topics_always(model):
    return _render_layout(model, '.sdlc/tickets/roadmap.md', '.sdlc/notes/notes.md', '.sdlc/work/archive/')


def _render_flat_always(model):
    return _render_layout(model, '.sdlc/roadmap.md', '.sdlc/notes.md', '.sdlc/archive/')


def gate_layout_variant(impl):
    flat = _split_template(ROOT_AGENTS_TEMPLATE).block.replace('<N>', str(TEMPLATE_VERSION))
    with _fixture(dict(V1_LAYOUT, **{'.sdlc/config': 'layout: flat\n'})) as root:  # an existing flat repo (T-0814)
        rc, out, err = _call(run_setup, root, impl, init=True)
        _, block, _ = _parts(_text(root, 'AGENTS.md'), 'AGENTS.md')
        expect(rc == 0 and block.text == flat, 'a flat repo does not get the unsubstituted root block')
        rc, out, err = _call(run_check, root, impl)
        expect('current AGENTS.md' in out.splitlines(), 'flat AGENTS.md is not current: %r' % (out + err))
    with _fixture(dict(V1_LAYOUT, **{'.sdlc/config': 'ticket_root: tickets\nlayout: topics\n'})) as root:
        rc, out, err = _call(run_setup, root, impl, init=True)
        _, block, _ = _parts(_text(root, 'AGENTS.md'), 'AGENTS.md')
        expect(rc == 0 and '.sdlc/tickets/roadmap.md' in block.text and '.sdlc/roadmap.md' not in block.text,
               'a topics repo block does not name .sdlc/tickets/roadmap.md only')
        expect('.sdlc/notes/notes.md' in block.text and '.sdlc/work/archive/' in block.text
               and '.sdlc/notes.md' not in block.text and '.sdlc/archive/' not in block.text,
               'a topics repo block does not name .sdlc/notes/notes.md and .sdlc/work/archive/ only')
        expect(block.version == TEMPLATE_VERSION, 'topics block is v%d' % block.version)
        rc, out, err = _call(run_check, root, impl)
        expect('current AGENTS.md' in out.splitlines(), 'topics AGENTS.md is not current: %r' % (out + err))
    with _fixture(dict(V1_LAYOUT, **{'.sdlc/config': 'work_root: docs/work\n'})) as root:  # T-0625: work root paths
        rc, out, err = _call(run_setup, root, impl, init=True)
        _, block, _ = _parts(_text(root, 'AGENTS.md'), 'AGENTS.md')
        expect(rc == 0 and '`docs/work/ROADMAP.md` is generated' in block.text
               and 'notes go to `docs/work/NOTES.md`' in block.text and 'into `docs/work/archive/`' in block.text
               and '`docs/work/` holds SDLC tickets' in block.text
               and '.sdlc/roadmap.md' not in block.text and '.sdlc/notes.md' not in block.text,
               'a work_root repo block does not name docs/work/ROADMAP.md, docs/work/NOTES.md and docs/work/archive/')
        rc, out, err = _call(run_check, root, impl)
        expect('current AGENTS.md' in out.splitlines(), 'work_root AGENTS.md is not current: %r' % (out + err))


# The lane-root and ticket-root lines of the root block (T-0607): rendered from wtroot.root() and
# tickets.layout_paths(), so a bare clone and a tickets/ ticket root get their real paths.
DEFAULT_LANES = Model._field_defaults['lanes']


def _render_default_paths(model):
    return render_templates(model._replace(lanes=DEFAULT_LANES, tickets='.sdlc/'))


def _render_sdlc_always(model):
    return render_templates(model._replace(tickets=model.tickets or '.sdlc/'))


def _root_block(root, impl):
    model = build_model(root, _parse_layout_text(LAYOUT_TEMPLATE, LAYOUT_PATH), list_documents(root))
    return impl.render(model)['AGENTS.md'].block


def gate_block_paths(impl):
    with _fixture({'.sdlc/config': ''}) as root:
        block = _root_block(root, impl)
        expect('`%s`' % DEFAULT_LANES in block and '`.sdlc/` holds SDLC tickets' in block,
               'a default repo block does not name ../<repo>.worktrees/ and .sdlc/')
        expect('holds SDLC tickets and their task plans (plan docs under review go to `docs/planning/`)' in block,
               'the block does not say where plans go')
        # a bare clone with lanes beside it (gen-ui-kit: <dir>/.bare, <dir>/lanes/<lane>)
        _git(root, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '--allow-empty', '-m', 'x')
        kit = os.path.join(os.path.dirname(root), 'kit')
        _git(root, 'clone', '-q', '--bare', root, os.path.join(kit, '.bare'))
        lane = os.path.join(kit, 'lanes', 'lane-a')
        _git(os.path.join(kit, '.bare'), 'worktree', 'add', '-q', '--detach', lane, 'HEAD')
        block = _root_block(lane, impl)
        expect('`<bare parent>/lanes/`' in block and DEFAULT_LANES not in block,
               'a bare-clone block does not name <bare parent>/lanes/ only: %r' % block)
    with _fixture({'.sdlc/config': 'ticket_root: tickets\n'}) as root:
        block = _root_block(root, impl)
        expect('`.sdlc/tickets/` holds SDLC tickets' in block,
               'a ticket_root: tickets block does not name .sdlc/tickets/: %r' % block)
    with _fixture() as root:
        block = _root_block(root, impl)
        expect('.sdlc' not in block.replace(NO_SDLC_LINE, '') and NO_SDLC_LINE in block,
               'a repo with no .sdlc/ folder gets .sdlc/ lines: %r' % block)
        expect('`%s`' % _lane_root(root) in block, 'a repo with no .sdlc/ folder lost the wtroot.root() lane line')


def _ticket_root_never(root):
    """Defect variant: .sdlc/config is always left alone."""
    return ticket_root_change(root)._replace(new=None, label='present')


def _ticket_root_always(root):
    """Defect variant: the line is appended whatever the repo already holds."""
    c = ticket_root_change(root)
    old = c.old or ''
    return c._replace(new=old + ('' if not old or old.endswith('\n') else '\n') + ONBOARD_CONFIG_LINE + '\n')


def _ticket_root_old_default(root):
    """Defect variant: a new repo gets the T-0814 line, so its tickets land in .sdlc/tickets/."""
    c = ticket_root_change(root)
    return c._replace(new='ticket_root: tickets\n') if _changed(c) else c


def _tickets_new(root):
    """Run the sibling tickets.py `--root .sdlc new chore x "x"` in root; (rc, stdout, stderr)."""
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tickets.py')
    p = subprocess.run([sys.executable, script, '--root', '.sdlc', 'new', 'chore', 'x', 'x'], cwd=root,
                       capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def gate_ticket_root(impl):
    """T-0857: setup --init creates .sdlc/config as `work_root: docs/tickets` in a new repo with no config
    (--dry-run shows it in the diff and writes nothing; without --init stderr lists it), the root block names
    docs/tickets/, and tickets.py new then files under docs/tickets/. An existing .sdlc/config (with or without
    a work_root line) and a repo with a ticket folder or a refs/sdlc/ids/ ref are never changed."""
    config = '.sdlc/config'
    line = ONBOARD_CONFIG_LINE
    with _fixture() as root:
        rc, out, err = _call(run_setup, root, impl, dry_run=True, init=True)
        expect(rc == 0 and '+++ b/%s' % config in out.splitlines() and '+' + line in out.splitlines(),
               'new repo: --dry-run --init diff lacks %s: %r' % (config, out))
        expect(not os.path.exists(os.path.join(root, '.sdlc')), 'new repo: --dry-run wrote .sdlc/')
        rc, out, err = _call(run_setup, root, impl, dry_run=True)
        expect('--init would set %s in %s' % (line, config) in err.splitlines(),
               'new repo: setup without --init does not list %s: %r' % (config, err))
        rc, out, err = _call(run_setup, root, impl, init=True)
        expect(rc == 0 and 'created %s' % config in out.splitlines() and _text(root, config) == line + '\n',
               'new repo: --init did not create %s as %r: %r %r' % (config, line, out, err))
        expect('`docs/tickets/` holds SDLC tickets' in _text(root, 'AGENTS.md'),
               'new repo: the root block does not name docs/tickets/')
        rc, out, err = _tickets_new(root)
        expect(rc == 0 and out.replace(os.sep, '/').endswith('docs/tickets/x/handoff.md')
               and os.path.isfile(os.path.join(root, 'docs', 'tickets', 'x', 'handoff.md'))
               and _text(root, config) == line + '\n',
               'new repo: tickets.py new after --init did not file under docs/tickets/: rc=%d %r %r' % (rc, out, err))
        expect('- `tickets/`' in _text(root, LAYOUT_PATH) and '`work/`' not in _text(root, LAYOUT_PATH)
               and '| `tickets/` | Ticket and task folders' in _text(root, 'docs/' + CONTRACT),
               'new repo: docs/layout.md and docs/CONTEXT.md do not name tickets/ as the work home')
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs_check.py')
        p = subprocess.run([sys.executable, script, '--root', root], capture_output=True, text=True)
        expect(p.returncode == 0 and ' 0 errors' in p.stdout + p.stderr,
               'new repo: docs_check reports errors after a ticket: %r' % (p.stdout + p.stderr))
    with _fixture({config: 'work_root: docs/records\n', LAYOUT_PATH: LAYOUT_TEMPLATE}) as root:
        rc, out, err = _call(run_setup, root, impl, init=True)
        docs = _text(root, 'docs/' + CONTRACT) if rc == 0 else ''
        expect(rc == 0 and '| `work/` | Ticket and task folders' in docs
               and '`records/`' not in docs and _text(root, LAYOUT_PATH) == LAYOUT_TEMPLATE,
               'work_root: docs/records with a kept layout: docs/CONTEXT.md does not follow the layout work/ home')
    for label, files in (('config without work_root', {config: 'claim_days: 9'}),
                         ('config with work_root', {config: 'work_root: docs/work\n'}),
                         ('empty config', {config: ''}),
                         ('flat ticket', {'.sdlc/alpha/handoff.md': '---\nid: T-0001\nstatus: ready\n---\n'}),
                         ('layout: flat', {config: 'layout: flat\n'}),
                         ('ticket_root', {config: 'ticket_root: tickets\n'}), ('id ref', {})):
        with _fixture(files) as root:
            if label == 'id ref':
                _git(root, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '--allow-empty', '-m', 'x')
                _git(root, 'update-ref', 'refs/sdlc/ids/T-0001', 'HEAD')
            before = _text(root, config) if os.path.isfile(os.path.join(root, '.sdlc', 'config')) else None
            rc, out, err = _call(run_setup, root, impl, init=True)
            after = _text(root, config) if os.path.isfile(os.path.join(root, '.sdlc', 'config')) else None
            expect(rc == 0 and after == before and config not in out, '%s: --init changed %s: %r -> %r'
                   % (label, config, before, after))


def gate_legacy_hint(impl):
    """check prints LEGACY_HINT once on stderr in an undeclared repo and none in a declared one, with exit 0 in both;
    the command the hint names runs (rc 0) and writes nothing (T-0921, design Upgrade path step 2)."""
    for label, seed, want in (('undeclared', V1_LAYOUT, 1), ('declared', {}, 0)):
        with _fixture(seed) as root:
            rc, out, err = _call(run_setup, root, impl, init=True)
            expect(rc == 0, '%s: setup exited %d: %s' % (label, rc, err.strip()))
            _git(root, 'add', '-A')
            rc, out, err = _call(run_check, root, impl)
            expect(rc == 0, '%s: check exited %d: %s %s' % (label, rc, out.strip(), err.strip()))
            got = err.splitlines().count(LEGACY_HINT)
            expect(got == want, '%s: check printed the legacy hint %d times, expected %d: %r' % (label, got, want, err))
            if want:
                cmd = LEGACY_HINT.split(': ', 1)[1].split(' shows ', 1)[0].split()
                expect(cmd[0] == 'onboard.py', 'the hint names %r, not onboard.py' % cmd[0])
                before = _snapshot(root)
                p = subprocess.run([sys.executable, os.path.abspath(__file__)] + cmd[1:], cwd=root,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
                expect(p.returncode == 0 and 'move docs:' in p.stdout,
                       'the hint command %s exited %d: %s %s' % (' '.join(cmd), p.returncode, p.stdout, p.stderr))
                expect(_snapshot(root) == before, 'the hint command wrote files')


# Fixture for migrate-context: a 1.0.21 repo (v1 set, undeclared) with a hand-written line, an sdlc-lite block, a
# CLAUDE.md holding other text, a frozen reports home, a report evidence folder and a work record folder, each with
# its own pair, and referrers of a folder entry inside and outside the write-once set.
MIGRATE_HAND = 'Hand-written: keep this line.\n'
FOREIGN_BLOCK = ('<!-- sdlc-lite:managed:start v1 sha256:463978a49a07 -->\n## Contents\n\n- [o1.md](o1.md)\n'
                 '<!-- sdlc-lite:managed:end -->\n')
FOREIGN_STUB = '<!-- sdlc-lite:managed:start v1 sha256:336cc4fbf19b -->\n@AGENTS.md\n<!-- sdlc-lite:managed:end -->\n'
GUIDE_NOTE = 'Guide notes for Claude.\n'
REPORT_TEXT = '# reports\n\nDated evidence; no per-file list.\n'
TOPIC_REF = 'See [the topic](specs/topic/AGENTS.md).\n'
MIGRATE_DOCS = dict(V1_LAYOUT, **{
    'docs/README.md': '# Docs\n',
    'docs/loose.md': TOPIC_REF,
    'docs/specs/a.md': '# A\n',
    'docs/specs/b.md': '# B\n',
    'docs/specs/topic/x.md': '# X\n',
    'docs/specs/topic/y.md': '# Y\n',
    'docs/specs/topic/AGENTS.md': '# topic\n\n' + MIGRATE_HAND,
    'docs/guides/README.md': '# Guides\n',
    'docs/guides/g1.md': '# G1\n',
    'docs/guides/g2.md': '# G2\n',
    'docs/guides/CLAUDE.md': GUIDE_NOTE + STUB,
    'docs/other/o1.md': '# O1\n',
    'docs/other/o2.md': '# O2\n',
    'docs/other/AGENTS.md': '# other\n\n' + MIGRATE_HAND + '\n' + FOREIGN_BLOCK,
    'docs/other/CLAUDE.md': FOREIGN_STUB,
    'docs/reports/2026-01-01-a.md': '# A\n',
    'docs/reports/2026-01-02-b.md': 'Cites docs/specs/topic/AGENTS.md.\n',
    'docs/reports/AGENTS.md': REPORT_TEXT,
    'docs/reports/CLAUDE.md': STUB,
    'docs/reports/2026-01-01-a/AGENTS.md': '# evidence\n',
    'docs/reports/2026-01-01-a/CLAUDE.md': STUB,
    'docs/reports/2026-01-01-a/e1.md': '# E1\n',
    'docs/work/0001-demo/handoff.md': '# Handoff\n',
    'docs/work/0001-demo/AGENTS.md': '# record\n',
    'docs/work/0001-demo/CLAUDE.md': STUB,
})
MIGRATED = ('docs', 'docs/specs', 'docs/specs/topic', 'docs/guides', 'docs/other')
KEPT_PAIRS = ('docs/reports/2026-01-01-a', 'docs/work/0001-demo')


@contextlib.contextmanager
def _copy_of(base):
    """A throwaway copy of the fixture work tree at base, its .git included."""
    tmp = tempfile.mkdtemp(prefix='onboard-migrate-')
    try:
        root = os.path.join(tmp, 'demo')
        shutil.copytree(base, root, symlinks=True)
        yield root
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _is_declared(root):
    return declared(parse_layout(os.path.join(root, 'docs', 'layout.md')))


def _expect_check_clean(root, what):
    _git(root, 'add', '-A')
    rc, out, err = _call(run_check, root, REAL)
    expect(rc == 0, '%s: check exited %d: %s %s' % (what, rc, out.strip(), err.strip()))
    expect(LEGACY_HINT not in err, '%s: check still prints the legacy hint' % what)
    expect(_is_declared(root), '%s: docs/layout.md is not declared' % what)
    found = find_block(_text(root, 'AGENTS.md'))
    expect(found.status == 'block' and found.block.version == CONTRACT_VERSION
           and ROOT_CONTRACT_LINE in found.block.text, '%s: the root block is not the v2 set' % what)


def _mcall(run, root, **kw):
    out, err = io.StringIO(), io.StringIO()
    rc = run(root, out=out, err=err, **kw)
    return rc, out.getvalue(), err.getvalue()


def _exists(root, path):
    return os.path.isfile(os.path.join(root, *path.split('/')))


def gate_migrate_context(run):
    """migrate-context per design Upgrade path steps 3 to 6 (T-0921): the dry run writes nothing; --apply copies,
    verifies and removes per folder, keeps a hand-written line, an sdlc-lite block and a CLAUDE.md's other text, never
    touches a report evidence folder or a work record, rewrites referrers outside the write-once set, then declares the
    layout and refreshes the root block to v2, check-clean; --path migrates a frozen home; a tampered copy stops with
    both files kept and the layout undeclared; a run stopped after docs/ is removed and before the declaration, or
    right after a copy, resumes to the declared, check-clean state; a case-folded collision refuses before any write."""
    with _fixture(MIGRATE_DOCS) as base:
        _git(base, 'add', '-A')
        rc, out, err = _call(run_setup, base, REAL, init=True)
        expect(rc == 0, 'migrate fixture: setup exited %d: %s' % (rc, err.strip()))
        _git(base, 'add', '-A')
        rc, out, err = _call(run_check, base, REAL)
        expect(rc == 0 and err.splitlines().count(LEGACY_HINT) == 1,
               'migrate fixture: check before the move exited %d or lacks the hint: %s %s' % (rc, out, err))
        # Step 3: the dry run prints the plan and writes nothing.
        with _copy_of(base) as root:
            before = _snapshot(root)
            rc, out, err = _mcall(run, root)
            expect(rc == 0, 'dry run exited %d: %s' % (rc, err.strip()))
            expect(_snapshot(root) == before, 'the dry run wrote files')
            for want in ('move docs/specs/topic: docs/specs/topic/AGENTS.md', '-> docs/specs/topic/CONTEXT.md',
                         MIN_VERSION_LINE, 'referrer docs/loose.md (1): listed',
                         'referrer docs/reports/2026-01-02-b.md (1): write-once', 'skip docs/work/0001-demo: work record',
                         'skip docs/reports/2026-01-01-a: report evidence', 'skip docs/reports: frozen path'):
                expect(want in out, 'the dry run does not print %r: %s' % (want, out))
            expect('minimum: every host working this repository runs an sdlc plugin newer than 1.3.0 ' in out,
                   'the dry run minimum line does not name 1.3.0: %s' % out)
        # Step 4: --apply with --rewrite-refs.
        with _copy_of(base) as root:
            kept = {p: _text(root, p) for p in ['docs/reports/AGENTS.md', 'docs/reports/CLAUDE.md',
                                                'docs/reports/2026-01-02-b.md']
                    + ['%s/%s' % (f, n) for f in KEPT_PAIRS for n in ('AGENTS.md', 'CLAUDE.md')]}
            rc, out, err = _mcall(run, root, apply=True, rewrite_refs=True)
            expect(rc == 0, 'apply exited %d: %s %s' % (rc, out.strip(), err.strip()))
            for f in MIGRATED:
                expect(_exists(root, f + '/' + CONTRACT) and not _exists(root, f + '/AGENTS.md'),
                       'apply: %s holds no CONTEXT.md, or still its AGENTS.md' % f)
            for f in ('docs', 'docs/specs', 'docs/specs/topic', 'docs/other'):
                expect(not _exists(root, f + '/CLAUDE.md'), 'apply: the stub %s/CLAUDE.md is kept' % f)
            expect(_exists(root, 'docs/guides/CLAUDE.md') and _text(root, 'docs/guides/CLAUDE.md') == GUIDE_NOTE,
                   'apply: docs/guides/CLAUDE.md lost its other text or kept its import')
            topic = _text(root, 'docs/specs/topic/' + CONTRACT)
            expect(topic.startswith('# topic\n\n' + MIGRATE_HAND), 'apply: the hand-written line did not survive: %r' % topic)
            other = _text(root, 'docs/other/' + CONTRACT)
            expect(other.startswith('# other\n\n' + MIGRATE_HAND + '\n' + FOREIGN_BLOCK),
                   'apply: the sdlc-lite block or its hand line did not survive: %r' % other)
            for f in ('docs', 'docs/specs/topic', 'docs/other'):
                _, block, _ = _parts(_text(root, f + '/' + CONTRACT), f)
                _expect_hash(block, f + '/' + CONTRACT, CONTRACT_VERSION)
            for p, text in kept.items():
                expect(_exists(root, p) and _text(root, p) == text, 'apply: touched %s' % p)
            expect(_text(root, 'docs/loose.md') == TOPIC_REF.replace('AGENTS.md', CONTRACT),
                   'apply --rewrite-refs: docs/loose.md is %r' % _text(root, 'docs/loose.md'))
            _expect_check_clean(root, 'apply')
            # Step 5: --path migrates the frozen home's contract and nothing below it; the refresh relinks docs/.
            rc, out, err = _mcall(run, root, apply=True, paths=('docs/reports/AGENTS.md',))
            expect(rc == 0, 'apply --path exited %d: %s %s' % (rc, out.strip(), err.strip()))
            expect(_exists(root, 'docs/reports/' + CONTRACT) and _text(root, 'docs/reports/' + CONTRACT) == REPORT_TEXT
                   and not _exists(root, 'docs/reports/AGENTS.md') and not _exists(root, 'docs/reports/CLAUDE.md'),
                   'apply --path: docs/reports did not move verbatim')
            for p in ('docs/reports/2026-01-01-a/AGENTS.md', 'docs/reports/2026-01-01-a/CLAUDE.md'):
                expect(_exists(root, p), 'apply --path: removed %s' % p)
            expect('(reports/%s)' % CONTRACT in _text(root, 'docs/' + CONTRACT), 'apply --path: docs/ not relinked')
            _expect_check_clean(root, 'apply --path')
        # Verify: a tampered copy stops with both files kept, the stub kept, and the layout undeclared.
        tampers = (('a changed carried byte', 'docs/specs/topic', lambda t: t.replace('keep this', 'keep that')),
                   ('a dropped child link', 'docs/specs', lambda t: t.replace('- [topic/](topic/CONTEXT.md)\n', '')))
        for label, folder, change in tampers:
            with _copy_of(base) as root:
                rc, out, err = _mcall(run, root, apply=True,
                                     tamper=lambda f, t, folder=folder, change=change: change(t) if f == folder else t)
                expect(rc == 1, 'tamper (%s): apply exited %d, not 1' % (label, rc))
                for p in (folder + '/AGENTS.md', folder + '/' + CONTRACT, folder + '/CLAUDE.md'):
                    expect(_exists(root, p), 'tamper (%s): %s is gone' % (label, p))
                expect(not _is_declared(root), 'tamper (%s): docs/layout.md was declared' % label)
        # Resume: stopped after docs/ is removed and before the declaration (T-0920's finding), or right after a copy.
        for step, folder in (('removed', 'docs'), ('copied', 'docs/specs/topic')):
            with _copy_of(base) as root:
                def stop(s, f, step=step, folder=folder):
                    if (s, f) == (step, folder):
                        raise MigrateStop(s)
                try:
                    _mcall(run, root, apply=True, hook=stop)
                    expect(False, 'stop after %s %s: the run did not reach the hook' % (step, folder))
                except MigrateStop:
                    pass
                expect(not _is_declared(root), 'stop after %s %s: declared too early' % (step, folder))
                if step == 'removed':
                    _git(root, 'add', '-A')
                    rc, out, err = _call(run_check, root, REAL)
                    expect(rc == 1 and 'broken-link AGENTS.md: docs/AGENTS.md' in out,
                           'stopped run: check exited %d without the broken root link: %s' % (rc, out))
                rc, out, err = _mcall(run, root, apply=True)
                expect(rc == 0, 'rerun after %s %s exited %d: %s %s' % (step, folder, rc, out.strip(), err.strip()))
                for f in MIGRATED:
                    expect(not _exists(root, f + '/AGENTS.md'), 'rerun after %s %s: %s/AGENTS.md left' % (step, folder, f))
                _expect_check_clean(root, 'rerun after %s %s' % (step, folder))
        # Step 3: a case-folded collision refuses before any write.
        with _copy_of(base) as root:
            _put(root, 'docs/guides/context.md', '# lower\n')
            before = _snapshot(root)
            rc, out, err = _mcall(run, root, apply=True)
            expect(rc == 1 and 'case-folds to CONTEXT.md' in err, 'collision: apply exited %d: %s' % (rc, err))
            expect(_snapshot(root) == before, 'collision: apply wrote files')


@contextlib.contextmanager
def _migrate_base():
    """The migrate fixture after setup --init: an undeclared 1.0.21 repo with a v1 root block."""
    with _fixture(MIGRATE_DOCS) as base:
        _git(base, 'add', '-A')
        rc, out, err = _call(run_setup, base, REAL, init=True)
        expect(rc == 0, 'migrate fixture: setup exited %d: %s' % (rc, err.strip()))
        _git(base, 'add', '-A')
        yield base


def gate_migrate_edited_root(run):
    """T-0931 case 1: a root AGENTS.md whose managed block was edited by hand and links docs/AGENTS.md makes the dry
    run and --apply refuse before anything is written (exit 1, the block named, both files kept, undeclared)."""
    with _migrate_base() as root:
        text = _text(root, 'AGENTS.md')
        found = find_block(text)
        expect(found.status == 'block' and 'docs/AGENTS.md' in found.block.text,
               'edited root fixture: the root block does not link docs/AGENTS.md')
        lines = _split_keep(text)
        lines.insert(found.block.end, 'A hand edit inside the block.\n')
        _put(root, 'AGENTS.md', ''.join(lines))
        before = _snapshot(root)
        for apply in (False, True):
            rc, out, err = _mcall(run, root, apply=apply)
            expect(rc == 1 and 'refuse AGENTS.md: the managed block was edited by hand' in err
                   and 'docs/AGENTS.md' in err,
                   'edited root (apply=%s): exited %d without the refusal: %s' % (apply, rc, err.strip()))
            expect(_snapshot(root) == before, 'edited root (apply=%s): wrote files' % apply)
        expect(_exists(root, 'docs/AGENTS.md') and not _is_declared(root), 'edited root: removed or declared')


def gate_migrate_claude_link(run):
    """T-0931 case 2: a CLAUDE.md that is a symbolic link to its folder's AGENTS.md is listed in the plan and removed
    with the pair, so --apply leaves no dangling link and the repo checks clean."""
    with _migrate_base() as base:
        os.remove(os.path.join(base, 'docs', 'specs', 'CLAUDE.md'))
        os.symlink('AGENTS.md', os.path.join(base, 'docs', 'specs', 'CLAUDE.md'))
        _git(base, 'add', '-A')
        with _copy_of(base) as root:
            rc, out, err = _mcall(run, root)
            expect(rc == 0 and 'docs/specs/CLAUDE.md (symbolic link to AGENTS.md: removed)' in out,
                   'claude link: the dry run exited %d or does not list the link: %s %s' % (rc, out, err))
            rc, out, err = _mcall(run, root, apply=True)
            expect(rc == 0, 'claude link: apply exited %d: %s %s' % (rc, out.strip(), err.strip()))
            link = os.path.join(root, 'docs', 'specs', 'CLAUDE.md')
            expect(not os.path.lexists(link) and 'removed docs/specs/CLAUDE.md' in out,
                   'claude link: docs/specs/CLAUDE.md is left (dangling: %s)' % os.path.islink(link))
            _expect_check_clean(root, 'claude link')


def gate_migrate_kept_report(run):
    """T-0931 case 3: --apply reports a CLAUDE.md it keeps for its other text on stderr (design Upgrade path step 4)."""
    with _migrate_base() as root:
        rc, out, err = _mcall(run, root, apply=True)
        expect(rc == 0, 'kept report: apply exited %d: %s %s' % (rc, out.strip(), err.strip()))
        expect(_text(root, 'docs/guides/CLAUDE.md') == GUIDE_NOTE, 'kept report: docs/guides/CLAUDE.md lost its text')
        want = (KEPT_TEXT % 'docs/guides/CLAUDE.md').rstrip('\n')
        expect(want in err.splitlines(), 'kept report: stderr lacks %r: %s' % (want, err))


GATES = [
    ('migrate-context', gate_migrate_context, _migrate, [
        ('writes without --apply', functools.partial(_migrate, dry_writes=True)),
        ('skips the hash check', functools.partial(_migrate, check_hash=False)),
        ('skips the link check', functools.partial(_migrate, check_links=False)),
        ('removes after a failed verify', functools.partial(_migrate, stop_on_mismatch=False)),
        ('declares before moving the folders', functools.partial(_migrate, declare_first=True)),
        ('drops an sdlc-lite block', functools.partial(_migrate, foreign=False)),
        ('deletes a CLAUDE.md that holds other text', functools.partial(_migrate, stub_only=False)),
        ('skips the declaration when nothing is left to move', functools.partial(_migrate, tail_always=False)),
        ('leaves the root block v1', functools.partial(_migrate, refresh=False)),
        ('migrates a work record and a report evidence folder', functools.partial(_migrate, write_once=False)),
    ]),
    ('migrate-edited-root', gate_migrate_edited_root, _migrate, [
        ('applies past an edited root block', functools.partial(_migrate, edited_root=False)),
    ]),
    ('migrate-claude-link', gate_migrate_claude_link, _migrate, [
        ('leaves a symlinked CLAUDE.md dangling', functools.partial(_migrate, follow_links=False)),
    ]),
    ('migrate-kept-report', gate_migrate_kept_report, _migrate, [
        ('keeps a CLAUDE.md without reporting it', functools.partial(_migrate, report_kept=False)),
    ]),
    ('legacy-hint', gate_legacy_hint, REAL, [
        ('prints no hint', REAL._replace(hint=lambda root: [])),
        ('prints the hint in a declared repo', REAL._replace(hint=lambda root: [LEGACY_HINT])),
    ]),
    ('ticket-root', gate_ticket_root, REAL, [
        ('never records the line', REAL._replace(ticket_root=_ticket_root_never)),
        ('records the line in an existing repo', REAL._replace(ticket_root=_ticket_root_always)),
        ('records the old ticket_root: tickets default', REAL._replace(ticket_root=_ticket_root_old_default)),
    ]),
    ('block-paths', gate_block_paths, REAL, [
        ('renders the default lane and ticket roots everywhere', REAL._replace(render=_render_default_paths)),
        ('renders the .sdlc/ lines with no .sdlc/ folder', REAL._replace(render=_render_sdlc_always)),
    ]),
    ('entry-resolver', gate_entry_resolver, resolve_entries, [
        ('skips the CLAUDE.md import rule', functools.partial(resolve_entries, check_import=False)),
        ('skips the link rule', functools.partial(resolve_entries, check_links=False)),
        ('ignores CONTEXT.md', functools.partial(resolve_entries, contracts=False)),
    ]),
    ('layout-parsing', gate_layout_parsing, parse_layout, [
        ('skips the list-line form rule', functools.partial(_parse_layout, skip=frozenset({'form'}))),
        ('skips the duplicate heading rule', functools.partial(_parse_layout, skip=frozenset({'duplicate-heading'}))),
        ('skips the duplicate home rule', functools.partial(_parse_layout, skip=frozenset({'duplicate-home'}))),
    ]),
    ('layout-sections', gate_layout_sections, parse_layout, [
        ('skips the unknown kind rule', functools.partial(_parse_layout, skip=frozenset({'kind-unknown'}))),
        ('skips the home cross-check', functools.partial(_parse_layout, skip=frozenset({'kinds-home'}))),
        ('skips the table form rules', functools.partial(_parse_layout, skip=frozenset({'kinds-form'}))),
        ('skips the duplicate row rule', functools.partial(_parse_layout, skip=frozenset({'kinds-duplicate'}))),
        ('skips the Decide form rules', functools.partial(_parse_layout, skip=frozenset({'decide-form'}))),
        ('skips the Legacy form rule', functools.partial(_parse_layout, skip=frozenset({'legacy-form'}))),
        ('skips the Levels form rule', functools.partial(_parse_layout, skip=frozenset({'levels-form'}))),
        ('skips the Caps form rule', functools.partial(_parse_layout, skip=frozenset({'caps-form'}))),
        ('skips the duplicate heading rule', functools.partial(_parse_layout, skip=frozenset({'duplicate-heading'}))),
        ('skips the Folder contracts form rule', functools.partial(_parse_layout, skip=frozenset({'contracts-form'}))),
    ]),
    ('layout-other-tree', gate_layout_other_tree, functools.partial(_parse_layout, docs=False), [
        ('skips the table form rules', functools.partial(_parse_layout, skip=frozenset({'kinds-form'}), docs=False)),
    ]),
    ('import-detection', gate_import_detection, has_import, [
        ('skips the code fence rule', functools.partial(_has_import, fences=False)),
    ]),
    ('digest', gate_digest, digest, [
        ('hashes without normalizing line endings', _digest_raw),
        ('returns a 16-character prefix', _digest_prefix(16)),
    ]),
    ('create', gate_create, REAL, [
        ('writes before checking every path', REAL._replace(preflight=False)),
        ('creates files without starter text', REAL._replace(render=_render_without_starter)),
    ]),
    ('nested-entries', gate_nested_entries, REAL, [
        ('creates no entry for a home or a topic under a home', REAL._replace(render=_render_without_nested)),
        ('creates an entry for a home with one document', REAL._replace(render=_render_nested_for_every_home)),
        ('links the entry of a frozen home', REAL._replace(render=_render_linking_frozen_entries)),
    ]),
    ('context-contract', gate_context_contract, REAL, [
        ('plans the pair beside a CONTEXT.md', REAL._replace(contracts=False)),
        ('links AGENTS.md where a CONTEXT.md is the entry', REAL._replace(render=_render_ignoring_contracts)),
    ]),
    ('legacy-bytes', gate_legacy_bytes, REAL, [
        ('renders the v2 set in an undeclared repo',
         REAL._replace(render=lambda model: render_templates(model._replace(declared=True)))),
        ('stamps the v1 set v2', REAL._replace(wrap=lambda block, version=TEMPLATE_VERSION: wrap_block(block, CONTRACT_VERSION))),
        ('reads a missing layout as declared in a v1 repo', REAL._replace(legacy=lambda root: False)),
    ]),
    ('legacy-docs-contract', gate_legacy_docs_contract, REAL, [
        ('restamps the root block v2 in an undeclared repo', REAL._replace(render=_render_v2_root_undeclared)),
    ]),
    ('folder-contracts', gate_folder_contracts, REAL, [
        ('renders the v1 set in a declared repo',
         REAL._replace(render=lambda model: render_templates(model._replace(declared=False)))),
        ('writes a stub beside each CONTEXT.md', REAL._replace(render=_render_stub_beside_contracts)),
        ('gives a hub folder the working shape', REAL._replace(render=_render_working_everywhere)),
        ('links folder entries as AGENTS.md', REAL._replace(render=_render_agents_links)),
        ('links a home\'s README.md in place of its CONTEXT.md', REAL._replace(render=_render_home_readme_links)),
        ('links a frozen home\'s CONTEXT.md that setup never writes',
         REAL._replace(render=lambda model: render_templates(model._replace(kept=frozenset())))),
    ]),
    ('size-targets', gate_size_targets, _size_note, [
        ('holds docs/CONTEXT.md to the nested target', functools.partial(_size_note, tops=('docs/AGENTS.md',))),
    ]),
    ('preserve', gate_preserve, REAL, [
        ('template variant writes outside the markers', REAL._replace(wrap=_wrap_writing_outside)),
    ]),
    ('idempotence', gate_idempotence, REAL, [
        ('template variant embeds a run counter', REAL._replace(render=_render_with_run_counter())),
        ('calls a v2 block newer', REAL._replace(rows=((1, _row_missing), (2, _row_malformed), (3, _row_newer_than_v1))
                                                 + ROWS[3:])),
    ]),
    ('refresh-only', gate_refresh_only, REAL, [
        ('writes every change without --init', REAL._replace(refresh=_refresh_everything)),
    ]),
    ('row-order', gate_row_order, REAL, [
        ('rows 4 and 6 swapped', REAL._replace(rows=_swap_rows(ROWS, 4, 6))),
    ]),
    ('malformed-markers', gate_malformed_markers, REAL, [
        ('treats a start marker with no end as no block',
         REAL._replace(find_block=functools.partial(_find_block, unclosed=False))),
        ('skips the code fence rule', REAL._replace(find_block=functools.partial(_find_block, fences=False))),
    ]),
    ('lane-text', gate_lane_text, REAL, [
        ('template still routes to the chain', REAL._replace(render=_render_old_route)),
        ('treats a stale block as current', REAL._replace(labels=_relabel(6, 'current'))),
    ]),
    ('layout-variant', gate_layout_variant, REAL, [
        ('renders the topics text for a flat repo', REAL._replace(render=_render_topics_always)),
        ('renders the flat text for a topics repo', REAL._replace(render=_render_flat_always)),
    ]),
    ('route-warning', gate_route_warning, route_warnings, [
        ('prints no route warning', lambda root: []),
        ('names AGENTS.md for any file', _route_warnings_naming_agents),
    ]),
    ('agent-setting', gate_agent_setting, REAL, [
        ('replaces the settings file', REAL._replace(settings=functools.partial(settings_change, declare=_declare_only))),
        ('overwrites an existing agent', REAL._replace(settings=_settings_overwriting)),
        ('ignores --local', REAL._replace(settings=lambda root, local=False, mode=None: settings_change(root, mode=mode))),
        ('ignores --mode', REAL._replace(settings=lambda root, local=False, mode=None: settings_change(root, local))),
        ('labels a hybrid agent other', REAL._replace(settings=_settings_only_factory_current)),
        ('labels another agent current', REAL._replace(settings=_settings_relabel('other', 'current'))),
    ]),
    ('check-mode', gate_check_mode, REAL, [
        ('labels an edited block current', REAL._replace(labels=_relabel(4, 'current'))),
        ('labels a stale block current', REAL._replace(labels=_relabel(6, 'current'))),
    ]),
]

# Variables that would point the fixtures' git commands at another repository.
GIT_LOCATION_ENV = ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_OBJECT_DIRECTORY',
                    'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_COMMON_DIR', 'GIT_NAMESPACE', 'GIT_PREFIX')


def selftest():
    saved = dict((k, os.environ.pop(k)) for k in GIT_LOCATION_ENV + ('SDLC_BACKEND',) if k in os.environ)
    try:
        return _selftest()
    finally:
        os.environ.update(saved)


def _selftest():
    failed = 0
    for name, gate, real, defects in GATES:
        problems = []
        try:
            gate(real)
        except GateFailure as e:
            problems.append('positive failed: %s' % e)
        except Exception as e:  # noqa: BLE001 - a crash is a failure, reported by type
            problems.append('positive crashed: %s: %s' % (type(e).__name__, e))
        for label, variant in defects:
            try:
                gate(variant)
            except GateFailure:
                continue
            except Exception as e:  # noqa: BLE001 - a crash is not a rejection
                problems.append('negative (%s) crashed: %s: %s' % (label, type(e).__name__, e))
                continue
            problems.append('negative (%s) was not rejected' % label)
        if problems:
            failed += 1
            print('gate %s: FAIL %s' % (name, '; '.join(problems)))
        else:
            print('gate %s: positive ok, negative ok' % name)
    return 1 if failed else 0


# ---------------------------------------------------------------- command line

def main(argv=None):
    ap = argparse.ArgumentParser(prog='onboard.py', description=__doc__.split('\n', 1)[0])
    sub = ap.add_subparsers(dest='cmd')
    sub.required = True
    sp = sub.add_parser('setup', help='create or update the managed files')
    sp.add_argument('--dry-run', action='store_true', help='print the diff of every change and write nothing')
    sp.add_argument('--force', action='store_true', help='replace a managed block edited by hand')
    sp.add_argument('--init', action='store_true',
                    help='also create missing entry files and docs/layout.md and append a block to an unmanaged file '
                         '(without it, setup refreshes existing managed blocks only)')
    sp.add_argument('--local', action='store_true',
                    help='with --init, declare the factory agent in .claude/settings.local.json (personal) '
                         'instead of .claude/settings.json (shared)')
    sp.add_argument('--mode', choices=sorted(MODES),
                    help='with --init, the session agent to declare: factory (sdlc:factory, the default), '
                         'hybrid (sdlc:hybrid) or live (sdlc:live)')
    sp.add_argument('--yes', action='store_true', help='write without asking (an interactive run asks once after the diff)')
    sub.add_parser('check', help='report the state of every managed file and write nothing')
    mp = sub.add_parser('migrate-context', help='move each docs/ folder entry pair to a CONTEXT.md (a dry run unless '
                                                '--apply)')
    mode = mp.add_mutually_exclusive_group()
    mode.add_argument('--dry-run', action='store_true', help='print the plan per folder and write nothing (the default)')
    mode.add_argument('--apply', action='store_true',
                      help='copy, verify and remove per folder, then declare folder contracts in docs/layout.md')
    mp.add_argument('--rewrite-refs', action='store_true',
                    help='rewrite referrers of the removed paths in Markdown, outside managed blocks and the '
                         'write-once set')
    mp.add_argument('--path', action='append', default=[], metavar='PATH',
                    help='also migrate this frozen folder contract, such as docs/reports/AGENTS.md (repeatable)')
    sub.add_parser('selftest', help='run the gates on temp fixtures')
    args = ap.parse_args(argv)
    if args.cmd == 'selftest':
        return selftest()
    for stream in (sys.stdout, sys.stderr):
        with contextlib.suppress(AttributeError, ValueError):
            stream.reconfigure(encoding='utf-8', errors='surrogateescape')
    root = repo_root()
    if root is None:
        print('onboard.py %s: not a Git work tree; run it inside the repository' % args.cmd, file=sys.stderr)
        return 1
    if args.cmd == 'setup':
        if not args.dry_run and not args.yes and sys.stdin.isatty():
            rc = run_setup(root, dry_run=True, force=args.force, init=args.init, local=args.local, mode=args.mode)
            if rc:
                return rc
            if input('Write these changes? [y/N] ').strip().lower() not in ('y', 'yes'):
                print('nothing written')
                return 0
        return run_setup(root, dry_run=args.dry_run, force=args.force, init=args.init, local=args.local, mode=args.mode)
    if args.cmd == 'migrate-context':
        return run_migrate(root, apply=args.apply, rewrite_refs=args.rewrite_refs, paths=args.path)
    return run_check(root)


if __name__ == '__main__':
    sys.exit(main())
