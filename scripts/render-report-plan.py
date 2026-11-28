#!/usr/bin/env python3
"""Render configuration options or a wireframe as separate planning stages."""
import argparse
import importlib.util
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('feature_cards', ROOT / 'scripts/render-feature-cards.py')
cards = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cards)


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def validate(plan, stage='wireframe'):
    if not isinstance(plan, dict):
        raise ValueError('Plan must be an object')
    if stage not in ('options', 'wireframe'):
        raise ValueError('Stage must be options or wireframe')
    if stage == 'options':
        groups = plan.get('configuration_groups')
        if not isinstance(groups, list) or not groups:
            raise ValueError('Options stage needs configuration groups; omit this stage when no choice is needed')
        for group in groups:
            if not isinstance(group, dict) or not isinstance(group.get('visual'), str):
                raise ValueError('Configuration group needs a visual')
            context = group.get('context')
            if not isinstance(context, dict) or not context.get('features'):
                raise ValueError('Select explicit relevant features for each options group')
            cards.select_features(group['visual'], context)
        return plan
    for key in ('width', 'height'):
        if not number(plan.get(key)) or plan[key] <= 0:
            raise ValueError('Canvas dimensions must be positive finite numbers')
    if not isinstance(plan.get('pages'), list) or not plan['pages']:
        raise ValueError('Plan needs pages')
    for page in plan['pages']:
        if not isinstance(page, dict) or not isinstance(page.get('name'), str) or not page['name'].strip():
            raise ValueError('Every page needs a name')
        if not isinstance(page.get('panels'), list) or not page['panels']:
            raise ValueError('Every page needs populated panels')
        prior = []
        for panel in page['panels']:
            if not isinstance(panel, dict):
                raise ValueError('Panel must be an object')
            for key in ('title', 'product', 'unit'):
                if not isinstance(panel.get(key), str) or not panel[key].strip():
                    raise ValueError('Every panel needs title, product and unit')
            if panel['title'].strip().isdigit() or str(panel.get('short_title', '')).strip().isdigit():
                raise ValueError('Panel titles must communicate meaning, not only numbers')
            if panel.get('kind') not in ('bar', 'donut', 'time', 'map', 'scatter', 'kpi', 'table'):
                raise ValueError('Unknown chart sketch kind')
            if not all(number(panel.get(k)) for k in ('x', 'y', 'w', 'h')):
                raise ValueError('Panel geometry must be finite')
            x, y, w, h = (panel[k] for k in ('x', 'y', 'w', 'h'))
            if min(x, y) < 0 or min(w, h) <= 0 or x+w > plan['width'] or y+h > plan['height']:
                raise ValueError('Panel outside canvas')
            for a, b, c, d in prior:
                if x < a+c and x+w > a and y < b+d and y+h > b:
                    raise ValueError('Overlapping panels')
            prior.append((x, y, w, h))
            if panel['kind'] == 'map':
                if panel.get('illustrative') is not True:
                    raise ValueError('Bundled map sketch must be explicitly illustrative')
                if panel.get('configuration') not in ('nodes', 'reach', 'composition'):
                    raise ValueError('Map sketch needs nodes, reach or composition configuration')
            else:
                rows = panel.get('data')
                if not isinstance(rows, list) or not rows:
                    raise ValueError('Chart panels need labeled data, not empty placeholders')
                for row in rows:
                    if not isinstance(row, dict) or not isinstance(row.get('label'), str) or not row['label'].strip():
                        raise ValueError('Data rows need readable labels')
                    if not number(row.get('value')) or row['value'] < 0:
                        raise ValueError('Sketch values must be finite and nonnegative')
                    if panel['kind'] == 'scatter' and not number(row.get('x')):
                        raise ValueError('Scatter rows need finite x values')
                if panel['kind'] == 'donut' and sum(r['value'] for r in rows) <= 0:
                    raise ValueError('Donut needs a positive whole')
    return plan


def render(plan, stage='wireframe'):
    validate(plan, stage)
    if stage == 'options':
        return '\n'.join(cards.render(group['visual'], group['context']).replace(
            'zc-feature-gallery', f'zc-feature-gallery-{i}')
            for i, group in enumerate(plan['configuration_groups']))
    data = dict(plan)
    # Legacy combined inputs remain readable, but options never leak into a wireframe.
    data.pop('configuration_groups', None)
    data.pop('cards_skipped_by_user', None)
    if any(p['kind'] == 'map' for page in plan['pages'] for p in page['panels']):
        data['map'] = json.loads((cards.ASSETS / 'baltic-map.json').read_text(encoding='utf-8'))
    payload = json.dumps(data, ensure_ascii=True).replace('&', '\\u0026').replace('<', '\\u003c').replace('>', '\\u003e')
    result = (ROOT / 'assets/wireframes/report-plan.html').read_text(encoding='utf-8').replace('__REPORT_PLAN_DATA__', payload)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=['options', 'wireframe'], default='wireframe')
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding='utf-8-sig'))
        result = render(plan, args.stage)
        if args.output.exists():
            raise ValueError('Output exists; use a fresh task-owned path')
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result, encoding='utf-8')
        print(json.dumps({'output': str(args.output.resolve()), 'stage': args.stage,
                          'pages': len(plan.get('pages', [])) if args.stage == 'wireframe' else 0,
                          'evidence': 'Illustrative proposal only'}))
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
