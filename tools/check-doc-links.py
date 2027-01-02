#!/usr/bin/env python3
"""Read-only Markdown link inventory and local target/anchor checks for this knowledge base.
Run from anywhere: python tools/check-doc-links.py [--root PATH].
No network requests, package installs, or changes to repo files.
"""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

# Markdown used in the knowledge base: inline links/images and reference definitions.
INLINE = re.compile(r'!?\[[^\]\n]*\]\((<[^>\n]+>|[^)\n]+)\)')
REFERENCE = re.compile(r'^\s{0,3}\[[^\]\n]+\]:\s*(<[^>\n]+>|\S+)', re.M)
HEADING = re.compile(r'^#{1,6}\s+(.+?)\s*#*$', re.M)
EXPLICIT = re.compile(r'<a\s+(?:[^>]*?\s+)?(?:name|id)\s*=\s*["\']([^"\']+)["\']', re.I)
FENCE = re.compile(r'^\s{0,3}(`{3,}|~{3,})')


def markdown_lines(text: str) -> str:
    """Blank fenced blocks but retain line numbering for diagnostic output."""
    lines, marker = [], None
    for line in text.splitlines():
        fence = FENCE.match(line)
        if fence:
            char, length = fence.group(1)[0], len(fence.group(1))
            if marker is None:
                marker = (char, length)
            elif marker[0] == char and length >= marker[1]:
                marker = None
            lines.append('')
        else:
            lines.append(line if marker is None else '')
    return '\n'.join(lines)


def anchors(text: str) -> set[str]:
    result = set(EXPLICIT.findall(text))
    seen: Counter[str] = Counter()
    for value in HEADING.findall(text):
        title = re.sub(r'<[^>]+>', '', value).strip().lower()
        title = re.sub(r'[^\w\s-]', '', title).replace(' ', '-')
        n = seen[title]
        seen[title] += 1
        result.add(title if n == 0 else f'{title}-{n}')
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().root.resolve()
    documents = sorted(p for p in root.rglob('*.md') if '.git' not in p.relative_to(root).parts)
    contents = {p: markdown_lines(p.read_text(encoding='utf-8')) for p in documents}
    known = {p: anchors(text) for p, text in contents.items()}
    local = anchored = external = 0
    external_urls = set()
    errors: list[str] = []
    for path, text in contents.items():
        links = sorted([*INLINE.finditer(text), *REFERENCE.finditer(text)], key=lambda x: x.start())
        for match in links:
            raw = match.group(1).strip()
            if raw.startswith('<') and raw.endswith('>'):
                raw = raw[1:-1]
            else:
                raw = re.split(r'\s+["\']', raw, 1)[0]
            line = text.count('\n', 0, match.start()) + 1
            where = f'{path.relative_to(root)}:{line}'
            try:
                parts = urlsplit(raw)
            except ValueError:
                errors.append(f'{where}: malformed URL {raw}')
                continue
            if parts.scheme or parts.netloc:
                external += 1
                external_urls.add(raw)
                if parts.scheme in {'http', 'https'} and not parts.hostname:
                    errors.append(f'{where}: missing external hostname {raw}')
                continue
            local += 1
            destination = (path.parent / unquote(parts.path)).resolve() if parts.path else path
            fragment = unquote(parts.fragment)
            if not destination.is_relative_to(root):
                errors.append(f'{where}: target outside repository {raw}')
                continue
            if not destination.exists():
                errors.append(f'{where}: missing {raw}')
                continue
            if destination.is_dir():
                destination = destination / 'README.md'
                if not destination.exists():
                    if fragment:
                        errors.append(f'{where}: directory anchor without README {raw}')
                    continue
            if fragment:
                anchored += 1
                if destination.suffix.lower() == '.md':
                    if destination not in known:
                        errors.append(f'{where}: unknown Markdown target {raw}')
                        continue
                    if re.fullmatch(r'L\d+(?:-L\d+)?', fragment):
                        nums = [int(v) for v in re.findall(r'\d+', fragment)]
                        raw_count = len(destination.read_text(encoding='utf-8').splitlines())
                        if min(nums) > 0 and max(nums) <= raw_count:
                            continue
                    if fragment not in known[destination]:
                        errors.append(f'{where}: missing Markdown anchor {raw}')
    print(f'Markdown files: {len(documents)}; local links: {local}; with fragments: {anchored}; '
          f'external links: {external}; unique external destinations: {len(external_urls)}; errors: {len(errors)}')
    for error in errors:
        print(error)
    return int(bool(errors))


if __name__ == '__main__':
    sys.exit(main())
