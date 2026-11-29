#!/usr/bin/env python3
"""Validate screenshot-only CLI arguments without executing or creating paths."""
import argparse
import json
from pathlib import Path


def prepare(report, screenshot, *, all_pages=False, page=None):
    report, target = Path(report), Path(screenshot)
    if all_pages and page:
        raise ValueError('Choose all-pages or one page, not both')
    if not (report / 'definition/pages').is_dir():
        raise ValueError('Report needs definition/pages; use the exact .Report folder')
    if all_pages:
        if target.suffix.lower() == '.png' or (target.exists() and not target.is_dir()):
            raise ValueError('All-pages screenshot needs a directory, not a PNG filename')
    elif target.suffix.lower() != '.png' or target.is_dir():
        raise ValueError('Default/selected-page screenshot needs a PNG filename, not a directory')
    if page and not (report / 'definition/pages' / page / 'page.json').is_file():
        raise ValueError('Selected page is not present in this report')
    return ['powerbi-report-author', 'preview', str(report.resolve()), '--host', 'desktop',
            '--screenshot', str(target.resolve()), *(['--all-pages'] if all_pages else []),
            *(['--page', page] if page else [])]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', required=True, type=Path)
    parser.add_argument('--screenshot', required=True, type=Path)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument('--all-pages', action='store_true')
    scope.add_argument('--page')
    args = parser.parse_args()
    try:
        print(json.dumps({'argv': prepare(args.report, args.screenshot,
                                        all_pages=args.all_pages, page=args.page),
                          'executed': False, 'pathsCreated': False}))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
