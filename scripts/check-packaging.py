#!/usr/bin/env python3
"""Check both host catalogs and packaged entry points without installing anything."""
import argparse
import json
from pathlib import Path
import re
import sys

SKILL_LIMIT = 18000
# claude.ai cuts a skill description at 1024 characters and strips angle-bracket tags from it (T-0891).
DESCRIPTION_LIMIT = 1024
# A plugin whose entry skill is not named after it (the context plugin kept its skill name, T-0793).
ENTRY_SKILL = {'context': 'context-system', 'dev-tools': None, 'design': None, 'brand-design': None, 'rsi': None}


def check(root):
    errors = []
    def require(ok, message):
        if not ok:
            errors.append(message)
    catalogs = []
    for host, rel in [('codex', '.agents/plugins/marketplace.json'),
                      ('claude', '.claude-plugin/marketplace.json')]:
        catalog = json.loads((root / rel).read_text())
        entries = catalog['plugins']
        names = [entry['name'] for entry in entries]
        require(len(names) == len(set(names)), f'{host}: duplicate plugin names')
        catalogs.append(set(names))
        for entry in entries:
            name = entry['name']
            source = entry['source']['path'] if host == 'codex' else entry['source']
            require(source == f'./plugins/{name}', f'{host}: wrong source for {name}')
            require((root / source).is_dir(), f'{host}: missing source for {name}')
    require(catalogs[0] == catalogs[1] == {'sdlc', 'context', 'dev-tools', 'design', 'brand-design', 'rsi'},
            'catalogs must contain every peer plugin')
    for name in sorted(catalogs[0]):
        plugin = root / 'plugins' / name
        codex = json.loads((plugin / '.codex-plugin/plugin.json').read_text())
        claude = json.loads((plugin / '.claude-plugin/plugin.json').read_text())
        for key in ('name', 'version', 'description', 'author'):
            require(codex.get(key) == claude.get(key), f'{name}: {key} differs by host')
        require(codex['name'] == name, f'{name}: identity mismatch')
        require(codex['skills'] == './skills/', f'{name}: nonstandard skill location')
        for skill in (plugin / 'skills').glob('*/SKILL.md'):
            text = skill.read_text()
            require(text.startswith('---\n'), f'{skill}: missing frontmatter')
            # The host re-injects a skill body after compaction, capped at 20,000 characters (T-0659).
            require(len(text) < SKILL_LIMIT, f'{skill}: {len(text)} characters, limit {SKILL_LIMIT:,}; move detail into references/')
            errors.extend(check_description(skill, text))
        entry = ENTRY_SKILL.get(name, name)  # None: a skill collection with no skill named after the plugin
        require(entry is None or (plugin / 'skills' / entry / 'SKILL.md').is_file(), f'{name}: missing entry point')
    sdlc = root / 'plugins/sdlc'
    require(not (sdlc / 'hooks/hooks.json').exists(), 'Claude hooks leak into Codex discovery')
    manifest = json.loads((sdlc / '.claude-plugin/plugin.json').read_text())
    hooks = sdlc / manifest['hooks']
    require(hooks.is_file(), 'Claude hook configuration missing')
    hook_data = json.loads(hooks.read_text())
    pre = hook_data['hooks']['PreToolUse']
    require(len(pre) == 4, 'Claude hook routes lost')
    require(any(r.get('matcher') == 'Edit|Write|NotebookEdit' and 'warn-handoff-edit.sh' in json.dumps(r) for r in pre),
            'Claude handoff-freeze hook route lost')
    errors += check_plugin_hooks(root / 'plugins/rsi')
    for skill in (sdlc / 'skills').glob('*/SKILL.md'):
        if skill.parent.name != 'sdlc':
            require('${CLAUDE_PLUGIN_ROOT}/skills/sdlc/SKILL.md' in skill.read_text(), f'{skill}: missing Codex route')
    for path in [p for n in ('context', 'dev-tools', 'brand-design', 'rsi') for p in (root / 'plugins' / n / 'skills').rglob('*.md')]:
        # Contract templates use illustrative paths inside fenced examples and inline code.
        text = re.sub(r'`[^`\n]*`', '', re.sub(r'```.*?```', '', path.read_text(), flags=re.S))
        for target in re.findall(r'\]\(([^)]+)\)', text):
            if '://' not in target and not target.startswith('#'):
                require((path.parent / target.split('#')[0]).exists(), f'{path}: broken link {target}')
    errors += check_design(root / 'plugins/design')
    errors += check_workflows(root)
    return errors


def check_plugin_hooks(plugin):
    """A plugin that ships Claude hooks (rsi, T-0898): the Claude manifest names a hooks file inside the plugin,
    every command runs a file through ${CLAUDE_PLUGIN_ROOT} that exists inside the plugin, the Codex manifest
    names no hooks, and no hooks file sits where Codex discovers one (T-0904: Codex 0.166.0 lists a plugin's
    hooks/hooks.json; root hooks.json is the documented Codex location)."""
    errors = []
    manifest = json.loads((plugin / '.claude-plugin/plugin.json').read_text())
    codex = json.loads((plugin / '.codex-plugin/plugin.json').read_text())
    if 'hooks' in codex:
        errors.append(f'{plugin.name}: Codex manifest names Claude hooks')
    for leak in ('hooks/hooks.json', 'hooks.json'):
        if (plugin / leak).exists():
            errors.append(f'{plugin.name}: Claude hooks leak into Codex discovery: {leak}')
    if 'hooks' not in manifest:
        return errors + [f'{plugin.name}: Claude manifest names no hooks file']
    hooks = (plugin / manifest['hooks']).resolve()
    if not hooks.is_relative_to(plugin.resolve()) or not hooks.is_file():
        return errors + [f'{plugin.name}: hook configuration missing or outside the plugin']
    commands = [h.get('command', '') for routes in json.loads(hooks.read_text())['hooks'].values()
                for route in routes for h in route.get('hooks', [])]
    if not commands:
        errors.append(f'{plugin.name}: hook routes lost')
    for command in commands:
        paths = re.findall(r'\$\{CLAUDE_PLUGIN_ROOT\}/([^"\s]+)', command)
        target = (plugin / paths[0]).resolve() if paths else None
        if not target or not target.is_relative_to(plugin.resolve()) or not target.is_file():
            errors.append(f'{plugin.name}: hook command leaves the plugin root or names a missing file: {command}')
    return errors


def frontmatter_description(text):
    """The description as a YAML parser reads it, standard library only: plain, quoted, folded (>) and literal (|)."""
    front = re.match(r'---\n(.*?)\n---', text, flags=re.S)
    lines = front.group(1).split('\n') if front else []
    for i, line in enumerate(lines):
        if not line.startswith('description:'):
            continue
        head = line[len('description:'):].strip()
        body, last = [], True  # last: the key ends the front matter, so a block keeps no final line break
        for more in lines[i + 1:]:
            if more.strip() and not more[0].isspace():
                last = False
                break
            body.append(more)
        while body and not body[-1].strip():
            body.pop()
        if head[:1] in '>|':
            indent = min((len(b) - len(b.lstrip()) for b in body if b.strip()), default=0)
            block = [b[indent:] for b in body]
            if head[0] == '|':
                value = '\n'.join(block)
            else:
                value = re.sub(r'(?<!\n)\n(?!\n)', ' ', '\n'.join(block)).replace('\n\n', '\n')
            return value if head.endswith('-') or last else value + '\n'
        joined = ' '.join([head] + [b.strip() for b in body if b.strip()])
        if joined.startswith('"'):
            return json.loads(joined)
        if joined.startswith("'"):
            return joined[1:-1].replace("''", "'")
        return joined
    return ''


def check_description(skill, text):
    """claude.ai cuts a description over the limit and strips angle-bracket tags (T-0891)."""
    description = frontmatter_description(text)
    errors = []
    if len(description) > DESCRIPTION_LIMIT:
        errors.append(f'{skill}: description {len(description)} characters, limit {DESCRIPTION_LIMIT}')
    tags = re.findall(r'<[^>]*>', description)
    if tags:
        errors.append(f'{skill}: description contains angle-bracket tags {tags}, which claude.ai strips')
    return errors


def check_design(plugin):
    """Design skills share files by relative path (T-0791): no entry point, so each skill is named for its folder,
    and a link that leaves its skill lands on a file in this plugin; another plugin's skill is named, not linked.
    A link whose next folder is not kebab-case (`Projects/ui-kit/...`) points at a user checkout and is not gated."""
    errors = []
    skills = plugin / 'skills'
    kebab = re.compile(r'[a-z0-9][a-z0-9-]*')
    names = {path.name for path in skills.iterdir() if path.is_dir()}
    for skill in sorted(skills.glob('*/SKILL.md')):
        name = re.search(r'^name:\s*(\S+)', skill.read_text(), flags=re.M)
        if not name or name.group(1) != skill.parent.name:
            errors.append(f'{skill}: frontmatter name must be {skill.parent.name}')
    for path in sorted(skills.rglob('*.md')):
        home = (skills / path.relative_to(skills).parts[0]).resolve()
        text = re.sub(r'```.*?```', '', path.read_text(), flags=re.S)
        for target in re.findall(r'\]\(([^)\s]+)\)', text):
            if '://' in target or target.startswith(('#', 'mailto:')):
                continue
            resolved = (path.parent / target.split('#')[0]).resolve()
            if resolved.is_relative_to(home):
                # A link that names a sibling skill but climbs too little still lands in its own folder.
                if not names.intersection(resolved.relative_to(home).parts) or resolved.exists():
                    continue
                errors.append(f'{path}: broken cross-skill link {target}')
                continue
            if not resolved.is_relative_to(plugin.parent.resolve()):
                continue
            parts = resolved.relative_to(plugin.parent.resolve()).parts
            if not kebab.fullmatch(parts[0]) or (parts[0] == plugin.name and len(parts) > 2 and not kebab.fullmatch(parts[2])):
                continue
            if parts[0] != plugin.name:
                errors.append(f'{path}: link {target} leaves the plugin; name the skill instead')
            elif not resolved.exists():
                errors.append(f'{path}: broken cross-skill link {target}')
    return errors


def check_workflows(root):
    """Hosted CI costs money (T-0554): one release workflow, triggered only by v* tags and manual dispatch."""
    errors = []
    workflows = sorted((root / '.github/workflows').glob('*.y*ml'))
    if [w.name for w in workflows] != ['release-check.yml']:
        return [f'.github/workflows must hold only release-check.yml, found {[w.name for w in workflows]}']
    text = workflows[0].read_text()
    block = re.search(r'^on:\n((?:[ \t]+.*\n|\n)*)', text, flags=re.M)
    if not block:
        return ['release-check.yml: no on: block']
    triggers = re.findall(r'^  (\w[\w-]*):', block.group(1), flags=re.M)
    if sorted(triggers) != ['push', 'workflow_dispatch']:
        errors.append(f'release-check.yml: triggers must be push and workflow_dispatch, found {triggers}')
    push = re.search(r'^  push:\n((?:    .*\n)*)', block.group(1), flags=re.M)
    keys = re.findall(r'^    (\w[\w-]*):', push.group(1), flags=re.M) if push else []
    if keys != ['tags'] or not re.search(r"^      - ['\"]?v\*['\"]?$", push.group(1), flags=re.M):
        errors.append(f'release-check.yml: push must filter on v* tags only, found keys {keys}')
    if 'timeout-minutes:' not in text:
        errors.append('release-check.yml: missing timeout-minutes')
    return errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        errors = check(args.root)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors = [str(exc)]
    for error in errors:
        print('FAIL:', error, file=sys.stderr)
    if errors:
        sys.exit(1)
    print('PASS: catalog parity, identity, skill routes, sizes and descriptions, Claude hooks outside Codex discovery (sdlc, rsi), context, brand-design, rsi and design links and CI triggers')
