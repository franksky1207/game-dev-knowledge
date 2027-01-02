#!/usr/bin/env python3
"""Read-only Markdown link inventory and local target/anchor checks for this knowledge base.
Run from anywhere: python tools/check-doc-links.py [--root PATH].
No network requests, package installs, or changes to repo files.
"""
from __future__ import annotations

import argparse
from collections import Counter, deque, defaultdict
from pathlib import Path
import re
import sys
import subprocess
from urllib.parse import unquote, urlsplit

# Markdown used in the knowledge base: inline links/images and reference definitions.
INLINE = re.compile(r'!?\[[^\]\n]*\]\((<[^>\n]+>|(?:[^()\n]|\([^()\n]*\))+)\)')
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
    emitted: set[str] = set()
    for value in HEADING.findall(text):
        title = re.sub(r'<[^>]+>', '', value).strip().lower()
        title = re.sub(r'[^\w\s-]', '', title).replace(' ', '-')
        n = seen[title]
        candidate = title if n == 0 else f'{title}-{n}'
        while candidate in emitted:
            n += 1
            candidate = f'{title}-{n}'
        seen[title] = n + 1
        emitted.add(candidate)
        result.add(candidate)
    return result


def comparison(root: Path, ref: str, contents: dict[Path, str]) -> None:
    """Diagnose change of headings/paths without treating every authorized move as loss."""
    def git(*args):
        return subprocess.check_output(["git","-C",str(root),*args], text=True)
    revision=git("rev-parse","--verify","--end-of-options",ref+"^{commit}").strip()
    paths=[p for p in git("ls-tree","-r","--name-only","-z",revision,"--","knowledge").split("\0") if p.endswith(".md") and not p.endswith("/README.md")]
    old={p:markdown_lines(git("show",revision+":"+p)) for p in paths}
    now={p.relative_to(root).as_posix():text for p,text in contents.items() if p.is_relative_to(root/"knowledge") and p.name!="README.md"}
    def hs(doc):return Counter(re.sub(r"\s+"," ",h.strip()).casefold() for h in HEADING.findall(doc))
    old_head=Counter();new_head=Counter()
    for text in old.values():old_head.update(hs(text))
    for text in now.values():new_head.update(hs(text))
    gone=sorted(set(old)-set(now));added=sorted(set(now)-set(old))
    missing=old_head-new_head
    changed=sum(old[k]!=now[k] for k in old.keys() & now.keys())
    print(f"Comparison {revision}: {len(old)}→{len(now)} topic paths; {len(gone)} removed or moved, {len(added)} added, {changed} existing text changes.")
    for path in gone: print("  Review old topic path:",path)
    for h,count in missing.items():print(f"  Review missing or renamed heading ({count}): {h}")
    print("Comparison is diagnostic only: moved or renamed text may be legitimate; same headings do not prove content/authority preservation. No files changed.")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--coverage', action='store_true', help='Also check Markdown reachability from README.md; review exceptions instead of deleting files automatically.')
    parser.add_argument("--against", help="Optional fixed Git commit for topic path/heading change diagnostics; not a content-loss verdict.")
    args = parser.parse_args()
    root = args.root.resolve()
    documents = sorted(p for p in root.rglob('*.md') if '.git' not in p.relative_to(root).parts)
    contents = {p: markdown_lines(p.read_text(encoding='utf-8')) for p in documents}
    known = {p: anchors(text) for p, text in contents.items()}
    local = anchored = external = 0
    external_urls = set()
    errors: list[str] = []
    adjacency: dict[Path, set[Path]] = defaultdict(set)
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
            if destination in known:
                adjacency[path].add(destination)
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
    if args.coverage:
        entry = root / 'README.md'
        distance = {entry: 0} if entry in known else {}
        queue = deque(distance)
        while queue:
            current = queue.popleft()
            for destination in sorted(adjacency[current]):
                if destination not in distance:
                    distance[destination] = distance[current] + 1
                    queue.append(destination)
        topics = [p for p in documents if p.is_relative_to(root / 'knowledge') and p.name != 'README.md']
        exp_indexes = [p for p in documents if p.is_relative_to(root / 'experiments') and p.name == 'README.md' and p != root / 'experiments/README.md']
        for p in documents:
            if p not in distance:
                errors.append(f'{p.relative_to(root)}: not reachable from root README (review navigation)')
        max_depth = max(distance.values(), default=0)
        print(f'Navigation: {len(distance)}/{len(documents)} Markdown reachable; '
              f'{sum(p in distance for p in topics)}/{len(topics)} topic files; '
              f'{sum(p in distance for p in exp_indexes)}/{len(exp_indexes)} experiment indexes; maximum depth {max_depth}')
    if args.against:
        try: comparison(root,args.against,contents)
        except (subprocess.CalledProcessError,OSError) as exc:
            errors.append(f'comparison failed: {exc}')
    print(f'Markdown files: {len(documents)}; local links: {local}; with fragments: {anchored}; '
          f'external links: {external}; unique external destinations: {len(external_urls)}; errors: {len(errors)}')
    for error in errors:
        print(error)
    return int(bool(errors))


if __name__ == '__main__':
    sys.exit(main())
