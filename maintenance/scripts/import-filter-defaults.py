#!/usr/bin/env python3
"""Extract only the fourteen approved products, reading cached workbook XML only."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from visual_catalog import registry

NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}


def workbook_rows(source):
    with ZipFile(source) as archive:
        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            strings = [''.join(t.text or '' for t in node.findall('.//s:t', NS))
                       for node in ET.fromstring(archive.read('xl/sharedStrings.xml')).findall('s:si', NS)]
        rels = {n.attrib['Id']: n.attrib['Target'] for n in ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))}
        sheets = ET.fromstring(archive.read('xl/workbook.xml')).find('s:sheets', NS)
        for sheet in sheets:
            target = rels[sheet.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']]
            target = target.lstrip('/') if target.startswith('/') else 'xl/' + target
            with archive.open(target) as stream:
                for _, row in ET.iterparse(stream, events=('end',)):
                    if row.tag != '{' + NS['s'] + '}row':
                        continue
                    values = {}
                    for cell in row.findall('s:c', NS):
                        col = ''.join(c for c in cell.attrib['r'] if c.isalpha())
                        node = cell.find('s:v', NS)
                        value = node.text if node is not None else ''
                        if cell.attrib.get('t') == 's':
                            value = strings[int(value)]
                        elif cell.attrib.get('t') == 'inlineStr':
                            value = ''.join(t.text or '' for t in cell.findall('.//s:t', NS))
                        values[col] = value
                    yield sheet.attrib['name'], int(row.attrib['r']), values
                    row.clear()


def decode(raw):
    if raw == '(absent)':
        return {'state': 'absent', 'raw': raw}
    try:
        return {'state': 'value', 'value': json.loads(raw)}
    except (TypeError, ValueError):
        return {'state': 'unparsed', 'raw': raw}


def extract_all(source):
    products = registry()['visuals']
    by_name = {p['workbookVisual']: p for p in products}
    rows = {p['id']: [] for p in products}
    inventory = {}
    guide = []
    for sheet, number, cells in workbook_rows(source):
        if sheet == 'Guide':
            guide.append({'row': number, 'topic': cells.get('A'), 'value': cells.get('B')})
        elif sheet == 'Visuals' and cells.get('A') in by_name:
            product = by_name[cells['A']]
            if product['id'] in inventory:
                raise ValueError('Duplicate visual overview: ' + product['id'])
            if cells.get('B') != product['sourceDirectory']:
                raise ValueError('Source directory changed: ' + product['id'])
            inventory[product['id']] = {'row': number, 'visual': cells['A'], 'directory': cells.get('B'),
                'latestNotesVersion': cells.get('C'), 'latestNotesDate': cells.get('D'),
                'settingsRows': int(cells['F']), 'otherSchemaRows': int(cells['G'])}
        elif sheet in ('Settings', 'Schema and legacy') and cells.get('A') in by_name:
            product = by_name[cells['A']]
            item = {'sheet': sheet, 'row': number, 'visual': cells['A']}
            for column, name in [('B', 'card'), ('C', 'group'), ('D', 'setting'),
                ('E', 'displayDefaultAfterNewSetup'), ('F', 'rawDefaultAfterNewSetup'),
                ('G', 'rawConstructorDefault'), ('H', 'classification'), ('I', 'propertyKey'),
                ('J', 'source'), ('K', 'notes')]:
                item[name] = cells.get(column, '')
            item['defaultAfterNewSetup'] = decode(item['rawDefaultAfterNewSetup'])
            item['constructorDefault'] = decode(item['rawConstructorDefault'])
            rows[product['id']].append(item)
    snapshot = next((r['value'].split('.')[0] for r in guide if r.get('topic') == 'Snapshot'), None)
    provenance = {'workbookPath': str(source.resolve()),
        'workbookSha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'snapshotDate': snapshot,
        'evidence': 'Source-derived working-tree inventory including uncommitted changes; not released-package or runtime verification.',
        'extractionScope': 'Fourteen Filter products in the bundled catalog. Pin authoring is available on explicit request using its own package metadata; Pin defaults and Stacked Bar are not extracted here. Defaults are not complete capabilities.'}
    results = {}
    for product in products:
        slug = product['id']
        if slug not in inventory:
            raise ValueError('Missing approved visual: ' + slug)
        entries = rows[slug]
        keys = [r['propertyKey'] for r in entries]
        if not all(keys) or len(keys) != len(set(keys)):
            raise ValueError('Missing or duplicate property keys: ' + slug)
        counts = {s: sum(r['sheet'] == s for r in entries) for s in ('Settings', 'Schema and legacy')}
        if counts['Settings'] != inventory[slug]['settingsRows'] or counts['Schema and legacy'] != inventory[slug]['otherSchemaRows']:
            raise ValueError('Row count differs from workbook overview: ' + slug)
        results[slug] = {'schemaVersion': 1, 'visual': product['workbookVisual'], 'visualId': slug,
            'provenance': dict(provenance), 'guide': guide, 'visualInventory': [inventory[slug]],
            'counts': counts, 'properties': entries}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook', type=Path)
    parser.add_argument('output_directory', type=Path, help='Normally <skill>/references/defaults')
    parser.add_argument('--visual', choices=[p['id'] for p in registry()['visuals']],
                        help='Write only this product catalog; default writes all fourteen')
    args = parser.parse_args()
    results = extract_all(args.workbook)
    if args.visual:
        results = {args.visual: results[args.visual]}
    args.output_directory.mkdir(parents=True, exist_ok=True)
    for slug, data in results.items():
        (args.output_directory / (slug + '.json')).write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print(json.dumps({slug: data['counts'] for slug, data in results.items()}, indent=2))


if __name__ == '__main__':
    main()
