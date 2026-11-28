"""Fail when a document cites a repository file that does not exist.

Scans Markdown under docs/ (and README.md) for two kinds of citation:
  * repository paths such as `tools/foo.py`, `tests/test_foo.py`, `docs/bar.md`,
    resolved against the repository root;
  * relative Markdown links such as [study](foo-study.md), resolved against the
    document's own folder.
Ignored: paths the repository's .gitignore ignores (local/, evidence/* outputs and
other local-only files, which a clean checkout does not have), URLs, anchors, and
placeholder paths containing <, >, *, { or }. Exit status 1 lists every missing citation.
"""
import argparse
from fnmatch import fnmatch
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
PREFIXES = ('tools', 'tests', 'docs', 'evidence', 'examples', 'packages')
REPO_PATH = re.compile(r'(?<![\w./-])(?:\./)?((?:%s)/[\w./+-]*\w)' % '|'.join(PREFIXES))
LINK = re.compile(r'\]\(([^)\s]+)\)')
PLACEHOLDER = re.compile(r'[<>*{}]')
# Folders that are not repository content (see .gitignore).
SKIP_DOCS = ('docs/obsidian/',)
# Matches that are not citations of this repository: paths inside the external
# edco/mc-101-re repository, and prose such as "tools/tests" (tools and tests).
NOT_CITATIONS = {
    ('docs/core0-rom-provider-reference-study.md', 'tools/decrypt_c0a.py'),
    ('docs/core0-rom-provider-reference-study.md', 'docs/boot_rom_analysis.md'),
    ('docs/core0-rom-provider-reference-study.md', 'docs/core0_boot_and_memory_architecture.md'),
    ('docs/embedded-rom-key-material-scan.md', 'docs/boot_rom_analysis.md'),
    ('docs/host-version-and-upstream-crosscheck.md', 'tools/patch_reader_firmware.py'),
    ('docs/research-queue.md', 'tools/tests'),
    ('docs/work-log.md', 'tools/tests/research'),
    ('docs/work-log.md', 'evidence/code'),
}


def _ignore_rules(root):
    path = Path(root) / '.gitignore'
    rules = []
    for line in path.read_text().splitlines() if path.exists() else []:
        line = line.strip()
        if line and not line.startswith('#'):
            negate = line.startswith('!')
            rules.append((negate, line.lstrip('!').rstrip('/')))
    return rules


def _ignored(rules, relative):
    """Minimal .gitignore matching: the last matching rule wins."""
    parts = relative.split('/')
    candidates = ['/'.join(parts[:i]) for i in range(1, len(parts) + 1)]
    ignored = False
    for negate, pattern in rules:
        anchored = pattern.startswith('/')
        pattern = pattern.lstrip('/')
        for candidate in candidates:
            name = candidate if anchored or '/' in pattern else candidate.rsplit('/', 1)[-1]
            if fnmatch(name, pattern):
                ignored = not negate
                break
    return ignored


def _exists(base, target):
    path = base / target
    if path.exists():
        return True
    # A file name with spaces: the match stops at the first space.
    if path.parent.is_dir() and any(entry.name.startswith(path.name + ' ')
                                    for entry in path.parent.iterdir()):
        return True
    # module.attribute notation, e.g. tools/foo_study.function_name
    stem, dot, _ = target.rpartition('.')
    return bool(dot) and (base / (stem + '.py')).exists()


def citations(text):
    """Yield (kind, target) for every file citation in one Markdown text."""
    for match in REPO_PATH.finditer(text):
        target = match.group(1).rstrip('.')
        if not PLACEHOLDER.search(target):
            yield 'repo', target
    for match in LINK.finditer(text):
        target = match.group(1).split('#', 1)[0]
        if (not target or '://' in target or target.startswith(('mailto:', '/'))
                or PLACEHOLDER.search(target)):
            continue
        yield 'link', unquote(target)


def missing(root=ROOT, documents=None):
    """Return sorted (document, target) pairs whose target does not exist."""
    root = Path(root)
    if documents is None:
        documents = sorted((root / 'docs').rglob('*.md')) + [root / 'README.md']
    rules = _ignore_rules(root)
    result = set()
    for document in documents:
        relative = document.relative_to(root).as_posix()
        if not document.exists() or relative.startswith(SKIP_DOCS):
            continue
        for kind, target in citations(document.read_text(errors='replace')):
            base = root if kind == 'repo' else document.parent
            if (relative, target) in NOT_CITATIONS or _exists(base, target):
                continue
            resolved = (base / target).resolve()
            if resolved.is_relative_to(root.resolve()) and _ignored(
                    rules, resolved.relative_to(root.resolve()).as_posix()):
                continue
            result.add((relative, target))
    return sorted(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    problems = missing(args.root)
    for document, target in problems:
        print(f'{document}: missing {target}')
    print(f'{len(problems)} missing citation(s)')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
