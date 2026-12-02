#!/usr/bin/env python3
"""Export a complete skill copy with standalone defaults JSON and article JSONL."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
import shutil

from metadata_store import read, read_articles

SKILL = Path(__file__).resolve().parents[2]


def export_skill(output):
    output = Path(output).resolve()
    if output == SKILL or SKILL in output.parents:
        raise ValueError('Export must be outside the source skill directory')
    if output.exists():
        raise ValueError('Export output must be a new directory')
    # Resolve and validate every compact record before creating the export.
    defaults = {p.relative_to(SKILL): read(p) for p in sorted((SKILL / 'references/defaults').glob('*.json'))}
    articles = {p.relative_to(SKILL): read_articles(p) for p in sorted((SKILL / 'references/documentation').glob('*.jsonl'))}
    output.mkdir()
    for name in ('SKILL.md', 'agents', 'assets', 'references', 'scripts'):
        source, target = SKILL / name, output / name
        if source.is_dir():
            shutil.copytree(source, target, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        elif source.is_file():
            shutil.copy2(source, target)
    for relative, value in defaults.items():
        (output / relative).write_text(json.dumps(value, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    for relative, pages in articles.items():
        (output / relative).write_text('\n'.join(json.dumps(page, ensure_ascii=False, separators=(',', ':')) for page in pages) + '\n', encoding='utf-8')
    return {'status': 'exported', 'output': str(output), 'standaloneDefaults': len(defaults),
            'standaloneDocumentationFiles': len(articles)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='New destination directory outside the source skill')
    args = parser.parse_args()
    try:
        print(json.dumps(export_skill(args.output), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
