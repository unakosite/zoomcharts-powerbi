"""Synthetic structural regressions, not evidence of actual product runtime behavior."""
import copy
import contextlib
import io
import importlib.util
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

sys.dont_write_bytecode = True
SCRIPTS = (Path(__file__).resolve().parents[2] / 'scripts')
sys.path.insert(0, str(SCRIPTS))


def module(filename, name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / filename)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


catalog = module('visual_catalog.py', 'catalog')
validator = module('validate-filter-visuals.py', 'filter_validator')
inspector = module('visual-metadata.py', 'metadata_inspector')
importer = module('../maintenance/scripts/import-filter-defaults.py', 'filter_importer')


def fixture_cap(slug='line'):
    return {'schemaVersion': 1, 'visualId': slug, 'variant': 'Filter',
        'visualGuid': 'ZoomChartsSynthetic' + slug.replace('-', '') + 'GUID',
        'displayName': 'Drill Down ' + catalog.resolve(slug)['name'] + ' PRO (Filter)',
        'dataRoles': [{'name': 'catInternal', 'displayName': 'Category', 'kind': 'Grouping'},
                      {'name': 'seriesInternal', 'displayName': 'Series 1', 'kind': 'Measure'}],
        'dataViewMappings': [{'conditions': [{'catInternal': {'min': 1, 'max': 12}, 'seriesInternal': {'min': 1, 'max': 1}}]}],
        'objects': {'style': {'enabled': {'type': {'bool': True}}, 'mode': {'type': {'enumeration': [{'value': 'line'}]}}}}}


def projection():
    return {'field': {'Column': {'Expression': {'SourceRef': {'Entity': 'Synthetic'}}, 'Property': 'Category'}}, 'queryRef': 'Synthetic.Category'}


class FilterSupportTests(unittest.TestCase):
    def test_all_visual_guides_link_directly_to_shared_rules(self):
        required={catalog.SKILL/'references/shared'/name for name in ('authoring.md','preferred-defaults.md','presets.md','feature-review.md')}
        for product in catalog.registry()['visuals']:
            guide=catalog.SKILL/product['authoringReference']
            targets={(guide.parent/link.split('#')[0]).resolve() for link in re.findall(r'\]\(([^)]+)\)',guide.read_text(encoding='utf-8')) if not re.match(r'^[a-z]+:',link)}
            with self.subTest(visual=product['id']):
                self.assertTrue({p.resolve() for p in required}<=targets)
                self.assertTrue(all(p.is_file() for p in required))

    def test_registry_resources_resolve_after_layout_changes(self):
        for product in catalog.registry()['visuals']:
            for key in ('defaultsFile','capabilitiesFile','presetFile','authoringReference'):
                self.assertTrue((catalog.SKILL/product[key]).is_file(),(product['id'],key))

    def test_current_snapshot_loading_does_not_depend_on_compatibility_data(self):
        original=validator.read
        def current_only(path):
            self.assertNotIn('compatibility',Path(path).parts)
            return original(path)
        with patch.object(validator,'read',side_effect=current_only):
            self.assertEqual(len(validator.load_snapshots([])),14)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='zc-filter-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / 'definition/pages/page/visuals/item/visual.json'
        self.path.parent.mkdir(parents=True)
        (self.path.parents[2] / 'page.json').write_text(json.dumps({'width': 1000, 'height': 700}))
        self.cap = fixture_cap()
        self.data = {'name': 'item', 'position': {'x': 10, 'y': 10, 'width': 500, 'height': 300},
            'visual': {'visualType': self.cap['visualGuid'], 'query': {'queryState': {
                'catInternal': {'projections': [projection()]}, 'seriesInternal': {'projections': [projection()]}}},
                'objects': {'style': [{'properties': {'enabled': {'expr': {'Literal': {'Value': 'true'}}}}}]}}}
        self.report = {'publicCustomVisuals': [self.cap['visualGuid']]}

    def run_check(self, cap=None):
        self.path.write_text(json.dumps(self.data))
        (self.root / 'definition/report.json').write_text(json.dumps(self.report))
        return validator.validate(self.root, {'line': cap or self.cap})

    def test_scope_exactly_fourteen(self):
        self.assertEqual({v['id'] for v in catalog.registry()['visuals']}, {
            'donut','pie','combo','combo-bar','line','scatter','bubble','waterfall','graph','network','map','shape-map','timeseries','timeline'})

    def test_nonfilter_names_rejected_by_filter_catalog(self):
        for name in ('Donut Pin', 'Drill Down Combo PRO (Pin)', 'Stacked Bar', 'Gauge'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                catalog.resolve(name)

    def test_line_without_filter_suffix_resolves(self):
        self.assertEqual(catalog.resolve('Drill Down Line Chart PRO')['id'], 'line')

    def test_all_catalog_counts_and_scope(self):
        total = 0
        for product in catalog.registry()['visuals']:
            with self.subTest(product=product['id']):
                data = catalog.load_defaults(product['id'])
                rows = data['properties']
                self.assertEqual({r['visual'] for r in rows}, {product['workbookVisual']})
                self.assertEqual(len({r['propertyKey'] for r in rows}), len(rows))
                overview = data['visualInventory'][0]
                self.assertEqual(sum(r['sheet'] == 'Settings' for r in rows), overview['settingsRows'])
                self.assertEqual(sum(r['sheet'] == 'Schema and legacy' for r in rows), overview['otherSchemaRows'])
                self.assertEqual(len(data['visualInventory']), 1)
                self.assertTrue(data['provenance']['workbookSha256'])
                total += len(rows)
        self.assertEqual(total, 65961)

    def test_null_absent_and_types(self):
        self.assertEqual(importer.decode('null'), {'state': 'value', 'value': None})
        self.assertEqual(importer.decode('(absent)')['state'], 'absent')
        self.assertIs(importer.decode('false')['value'], False)
        self.assertEqual(importer.decode('""')['value'], '')
        self.assertEqual(importer.decode('0')['value'], 0)
        self.assertEqual(importer.decode('{"solid":{"color":"red"}}')['value'], {'solid': {'color': 'red'}})

    def test_importer_can_write_one_product_without_alias_catalogs(self):
        results = {slug: {'visualId': slug, 'counts': {}} for slug in ('donut', 'line')}
        output = self.root / 'catalogs'
        with patch.object(importer, 'extract_all', return_value=results), \
             patch.object(sys, 'argv', ['import-filter-defaults.py', 'input.xlsx', str(output), '--visual', 'donut']), \
             contextlib.redirect_stdout(io.StringIO()):
            importer.main()
        self.assertEqual([p.name for p in output.iterdir()], ['donut.json'])
        self.assertEqual(json.loads((output/'donut.json').read_text()), results['donut'])

    def test_lookup_is_scoped_and_reports_truncation(self):
        output = subprocess.run([sys.executable, '-B', str(SCRIPTS/'lookup-defaults.py'), '--visual','line','--limit','2'], capture_output=True, text=True)
        self.assertEqual(output.returncode, 0, output.stderr)
        data = json.loads(output.stdout)
        self.assertTrue(data['truncated'])
        self.assertEqual(len(data['matches']), 2)
        self.assertEqual({r['visual'] for r in data['matches']}, {'Drill Down Line Chart PRO'})

    def test_metadata_identifies_all_named_products(self):
        for product in catalog.registry()['visuals']:
            with self.subTest(product=product['id']):
                self.assertEqual(inspector.identify({'guid': 'SyntheticGUID', 'displayName': 'Drill Down '+product['name']+' PRO (Filter)'}), product['id'])

    def test_legacy_donut_guid_wins_over_pie_substring(self):
        product = catalog.resolve('donut')
        self.assertEqual(inspector.identify({'guid': product['verifiedGuid'], 'displayName': 'Historical name'}), 'donut')

    def test_package_inspection_requires_explicit_pin_variant(self):
        for pin in (False, True):
            package = self.root / ('pin.pbiviz' if pin else 'filter.pbiviz')
            visual = {'guid': self.cap['visualGuid'] + ('Pin' if pin else ''), 'displayName': 'Drill Down Line PRO ('+('Pin' if pin else 'Filter')+')'}
            with ZipFile(package, 'w') as archive:
                archive.writestr('package.json', json.dumps({'visual': visual, 'resources':[{'file':'resources/meta.pbiviz.json'}]}))
                archive.writestr('resources/meta.pbiviz.json', json.dumps({'capabilities': {
                    'dataRoles':self.cap['dataRoles'],'dataViewMappings':self.cap['dataViewMappings'],
                    'objects':{'style':{'properties':self.cap['objects']['style']}}}}))
                archive.writestr('resources/do-not-execute.js', 'throw new Error("must never execute")')
            if pin:
                with self.assertRaises(ValueError):
                    inspector.inspect_package(package, 'line')
                data = inspector.inspect_package(package, 'line', variant='Pin')
                self.assertEqual(data['variant'], 'Pin')
                self.assertEqual(data['visualGuid'], visual['guid'])
                self.assertEqual(data['objects'], self.cap['objects'])
                output = self.root / 'pin-metadata.json'
                result = subprocess.run([sys.executable, '-B', str(SCRIPTS / 'visual-metadata.py'),
                    str(package), '--visual', 'line', '--variant', 'Pin', '--output', str(output)],
                    capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(json.loads(output.read_text(encoding='utf-8'))['variant'], 'Pin')
                with self.assertRaises(ValueError):
                    inspector.inspect_package(package, 'combo', variant='Pin')
            else:
                data = inspector.inspect_package(package, 'line')
                self.assertEqual(data['visualGuid'], self.cap['visualGuid'])
                self.assertEqual(data['objects'], self.cap['objects'])
                with self.assertRaises(ValueError):
                    inspector.inspect_package(package, 'combo')
                with self.assertRaises(ValueError):
                    inspector.inspect_package(package, 'line', variant='Pin')

    def test_pin_identity_requires_explicit_variant(self):
        visual = {'guid': 'SyntheticLinePinGUID', 'displayName': 'Drill Down Line PRO (Pin)'}
        with self.assertRaises(ValueError):
            inspector.identify(visual)
        self.assertEqual(inspector.identify(visual, variant='Pin'), 'line')

    def test_known_filter_guid_cannot_be_relabelled_pin(self):
        visual = {'guid': catalog.resolve('line')['verifiedGuid'], 'displayName': 'Drill Down Line PRO (Pin)'}
        with self.assertRaises(ValueError):
            inspector.identify(visual, variant='Pin')

    def test_good_metadata_driven_report(self):
        self.assertEqual(self.run_check()['status'], 'succeeded')

    def test_registration_missing(self):
        self.report = {}
        self.assertGreater(self.run_check()['errors'], 0)

    def test_orgstore_registration(self):
        kind = self.cap['visualGuid'] + '_OrgStore'
        self.data['visual']['visualType'] = kind
        self.report = {'resourcePackages':[{'name':kind,'type':'OrganizationalStoreCustomVisual','items':[{'type':'CustomVisualMetadata'}]}]}
        self.assertEqual(self.run_check()['status'], 'succeeded')

    def test_cardinality_uses_actual_internal_roles(self):
        self.data['visual']['query']['queryState']['seriesInternal']['projections'].append(projection())
        self.assertGreater(self.run_check()['errors'], 0)

    def test_unknown_role(self):
        self.data['visual']['query']['queryState']['Values'] = {'projections':[projection()]}
        self.assertGreater(self.run_check()['errors'], 0)

    def test_required_empty_despite_permissive_mapping(self):
        self.cap['dataViewMappings'][0]['conditions'][0]['seriesInternal']['min'] = 0
        self.data['visual']['query']['queryState']['seriesInternal']['projections'] = []
        self.assertGreater(self.run_check()['errors'], 0)

    def test_malformed_projection(self):
        p = self.data['visual']['query']['queryState']['catInternal']['projections'][0]
        p['field']['queryRef'] = p.pop('queryRef')
        self.assertGreater(self.run_check()['errors'], 0)

    def test_bounds(self):
        self.data['position']['width'] = 2000
        self.assertGreater(self.run_check()['errors'], 0)

    def test_bad_literal_type(self):
        self.data['visual']['objects']['style'][0]['properties']['enabled']['expr']['Literal']['Value'] = "'true'"
        self.assertGreater(self.run_check()['errors'], 0)

    def test_bad_enum(self):
        self.data['visual']['objects']['style'][0]['properties']['mode'] = {'expr':{'Literal':{'Value':"'invented'"}}}
        self.assertGreater(self.run_check()['errors'], 0)

    def test_unknown_property_rejected(self):
        self.data['visual']['objects']['style'][0]['properties']['invented'] = {'expr':{'Literal':{'Value':'true'}}}
        self.assertGreater(self.run_check()['errors'], 0)

    def test_unknown_format_group_is_incomplete(self):
        self.data['visual']['objects']['missing'] = []
        result = self.run_check()
        self.assertEqual(result['status'], 'incomplete')
        self.assertEqual(result['errors'], 0)

    def test_unresolved_identity_cannot_pass(self):
        self.data['visual']['visualType'] = 'ZoomChartsUnresolvedFilterGUID'
        self.assertEqual(self.run_check()['status'], 'incomplete')

    def test_pin_is_outside_bundled_filter_validation_coverage(self):
        self.data['visual']['visualType'] = 'ZoomChartsLinePinChartPaidGUID'
        result = self.run_check()
        self.assertEqual(result['checkedByVisual'], {})
        self.assertEqual(len(result['excludedInstances']), 1)
        self.assertNotEqual(result['status'], 'succeeded')

    def test_filter_snapshot_override_rejects_pin_identity(self):
        snapshot = self.root / 'metadata.json'
        self.cap['visualGuid'] = 'ZoomChartsLinePinChartPaidGUID'
        snapshot.write_text(json.dumps(self.cap))
        with self.assertRaises(ValueError):
            validator.load_snapshots(['line='+str(snapshot)])

    def test_conflicting_product_assignment_rejected(self):
        snapshot = self.root / 'metadata.json'
        snapshot.write_text(json.dumps(self.cap))
        with self.assertRaises(ValueError):
            validator.load_snapshots(['combo='+str(snapshot)])

    def test_shape_contract_not_falsely_accepted(self):
        findings=[]
        validator.check_required('shape-map', {}, {}, lambda *f: findings.append(f), 'shape')
        self.assertEqual(findings[0][0], 'incomplete')


if __name__ == '__main__':
    unittest.main()
