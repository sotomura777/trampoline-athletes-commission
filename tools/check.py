"""Checks the repository against the rules of CLAUDE.md. Run before every push; GitHub runs it on every pull request.

New files must follow the rules. Older files that do not are listed in check_limits.json with the size they have today:
they may shrink, never grow. When a file is fixed, delete its line there.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIMITS = json.loads((ROOT / 'tools/check_limits.json').read_text(encoding='utf-8'))
CODE = {'.py', '.js', '.mjs', '.css', '.html', '.yml'}
TEXT = CODE | {'.json', '.jsonc', '.md', '.csv', '.txt', '.svg', '.xml'}
SECRETS = re.compile(
    r'gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|'
    r'sk-[A-Za-z0-9_-]{30,}|INBOX_KEY\s*[=:]\s*["\'][^"\']+')
INLINE_SCRIPT = re.compile(r'<script(?![^>]*\bsrc=)(?![^>]*type="application/(?:ld\+)?json")[^>]*>')
INLINE_HANDLER = re.compile(r'<[a-z][^>]*\son[a-z]+=["\']')
OUTSIDE_FILE = re.compile(
    r'<(?:script|img|iframe|source)\b[^>]*\bsrc=["\'](?:https?:)?//([^/"\']+)|'
    r'<link\b(?=[^>]*rel="(?:stylesheet|preload|icon)")[^>]*href=["\'](?:https?:)?//([^/"\']+)|'
    r'(?:url\(|@import )["\']?(?:https?:)?//([^/"\')]+)')
CONTRACT = 'docs/data-contract.md'


def tracked_files():
    """Files git knows or would add, so ignored files (the SQLite database) never count."""
    command = ['git', 'ls-files', '--cached', '--others', '--exclude-standard']
    names = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    return sorted({name for name in names if (ROOT / name).is_file()})


def check_code_size(name, text, limits):
    """Lines per file and characters per line of code written by hand."""
    lines = text.splitlines()
    long_lines = sum(len(line) > limits['line_length'] for line in lines)
    allowed = limits['older_code'].get(name, {'lines': limits['lines'], 'long_lines': 0})
    if len(lines) > allowed['lines']:
        yield f'{name}: {len(lines)} lines, the limit is {allowed["lines"]}. Split the file.'
    if long_lines > allowed['long_lines']:
        yield f'{name}: {long_lines} lines over {limits["line_length"]} characters, the limit is {allowed["long_lines"]}.'


def check_weight(name, size, limits):
    """Bytes of what a visitor downloads and of the data kept in git."""
    if name in limits['older_weight']:
        limit = limits['older_weight'][name]
    else:
        limit = next((kb for prefix, kb in limits['weight_kb'].items() if name.startswith(prefix)), None)
    if limit is not None and size > limit * 1000:
        yield f'{name}: {size // 1000} KB, the limit is {limit} KB.'


def check_page(name, text, allowed_hosts):
    """What the Content Security Policy forbids or the project does not want, in a page or style."""
    if name.endswith('.html'):
        if INLINE_SCRIPT.search(text):
            yield f'{name}: a <script> written inside the page. Move it to a file.'
        if INLINE_HANDLER.search(text):
            yield f'{name}: an on...= handler inside the page. Use addEventListener in a file.'
    for match in OUTSIDE_FILE.finditer(text):
        host = next(group for group in match.groups() if group)
        if host not in allowed_hosts:
            yield f'{name}: loads a file from {host}. Everything is served by the site itself.'


def check_contract(names, contract):
    """A folder with one file per athlete, competition or country has one entry: <wg_id>, <event_id> or <country> is the file name."""
    folders = {re.sub(r'/[A-Z]{3}\.json$', '/<country>.json', re.sub(r'/\d+\.json$', '/<wg_id>.json', name)) for name in names}
    for name in sorted(folders):
        accepted = {f'`{name}`', f"`{name.replace('<wg_id>', '<event_id>')}`"}
        if name.startswith('site/data/') and not any(entry in contract for entry in accepted):
            yield f'{name}: has no entry in {CONTRACT}.'


def problems_of(names, limits):
    site_files = [name for name in names if name.startswith('site/')]
    if len(site_files) > limits['site_files']:
        yield f'site/: {len(site_files)} files, the limit is {limits["site_files"]} (the free plan of Cloudflare stops at 20,000).'
    for name in names:
        path = ROOT / name
        yield from check_weight(name, path.stat().st_size, limits)
        if path.suffix not in TEXT:
            continue
        text = path.read_text(encoding='utf-8')
        if SECRETS.search(text):
            yield f'{name}: looks like it holds a key or password. Remove it and change that key.'
        if path.suffix in CODE and not name.startswith(tuple(limits['generated'])):
            yield from check_code_size(name, text, limits)
        if name.startswith('site/') and path.suffix in {'.html', '.css'}:
            yield from check_page(name, text, limits['allowed_hosts'])
    contract = ROOT / CONTRACT
    yield from check_contract(names, contract.read_text(encoding='utf-8') if contract.is_file() else '')


def main():
    problems = list(problems_of(tracked_files(), LIMITS))
    for problem in problems:
        print('✗', problem)
    print(f'{len(problems)} problem(s)' if problems else 'ok')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
