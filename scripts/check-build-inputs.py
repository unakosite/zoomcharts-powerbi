#!/usr/bin/env python3
"""Check compact model metadata and bookmark input mistakes before host loading.

Optional model JSON: {"tables":[{"name":"Requests","columns":[{"name":"ID"}],
"measures":[{"name":"Count"}]}]}. This checks names, not TMDL/DAX correctness.
"""
import argparse
import json
from pathlib import Path


def check(model=None, report=None):
    findings = []
    if model is not None:
        if not isinstance(model, dict) or not isinstance(model.get('tables'), list):
            raise ValueError('Model metadata needs a tables list')
        for table in model['tables']:
            if not isinstance(table, dict) or not isinstance(table.get('name'), str):
                raise ValueError('Every table needs a name')
            names = {}
            for kind in ('columns', 'measures'):
                entries = table.get(kind, [])
                if not isinstance(entries, list):
                    raise ValueError(f'{kind} must be a list')
                for entry in entries:
                    if not isinstance(entry, dict) or not isinstance(entry.get('name'), str) or not entry['name'].strip():
                        raise ValueError('Columns/measures need nonempty names')
                    key = entry['name'].casefold()
                    if key in names:
                        findings.append({'code': 'MODEL_NAME_COLLISION', 'table': table['name'],
                                         'name': entry['name'], 'kinds': [names[key], kind]})
                    names[key] = kind
    if report is not None:
        folder = Path(report) / 'definition'
        if not (folder / 'pages').is_dir():
            raise ValueError('Report needs definition/pages; no report checks performed')
        def walk(value, path, source):
            if isinstance(value, dict):
                if isinstance(value.get('singleVisual'), dict) and 'filters' in value['singleVisual']:
                    findings.append({'code': 'BOOKMARK_FILTER_LEVEL', 'file': str(source),
                                     'path': path + '.singleVisual.filters'})
                for key, child in value.items():
                    walk(child, path + '.' + key, source)
            elif isinstance(value, list):
                for index, child in enumerate(value):
                    walk(child, f'{path}[{index}]', source)
        for source in (folder / 'bookmarks').glob('*.bookmark.json'):
            walk(json.loads(source.read_text(encoding='utf-8-sig')), '$', source)
        for source in (folder / 'pages').glob('*/visuals/*/visual.json'):
            visual = json.loads(source.read_text(encoding='utf-8-sig')).get('visual', {})
            if visual.get('visualType') != 'tableEx':
                continue
            state = visual.get('query', {}).get('queryState', {})
            inactive = [p.get('queryRef', '<unnamed>')
                        for p in state.get('Values', {}).get('projections', [])
                        if p.get('active') is False]
            if inactive:
                findings.append({'code': 'TABLE_INACTIVE_PROJECTIONS', 'level': 'warning',
                                 'file': str(source), 'fields': inactive,
                                 'message': 'Check intended table fields after matrix conversion; inactive projections may suppress detail. No automatic mutation.'})
    if model is None and report is None:
        raise ValueError('Provide model metadata and/or a report')
    return {'errors': sum(f.get('level', 'error') == 'error' for f in findings),
            'warnings': sum(f.get('level') == 'warning' for f in findings), 'findings': findings,
            'limits': 'Input checks only; Microsoft model, PBIR and theme validation remain required.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-metadata', type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    try:
        model = json.loads(args.model_metadata.read_text(encoding='utf-8-sig')) if args.model_metadata else None
        result = check(model, args.report)
        print(json.dumps(result, indent=2))
        return bool(result['errors'])
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    raise SystemExit(main())
