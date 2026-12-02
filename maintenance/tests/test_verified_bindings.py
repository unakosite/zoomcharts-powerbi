"""Package-derived contracts exercised with synthetic PBIR; no runtime claims."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
SCRIPTS = (Path(__file__).resolve().parents[2] / 'scripts')
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location('verified_validator', SCRIPTS / 'validate-filter-visuals.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)
ROOT = SCRIPTS.parent


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


class VerifiedBindingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='zc-verified-bindings-')
        self.addCleanup(self.temp.cleanup)
        self.report = Path(self.temp.name)
        self.pages = self.report / 'definition/pages/main'
        self.pages.mkdir(parents=True)
        (self.pages / 'page.json').write_text(json.dumps({'width': 1400, 'height': 800}))
        self.snapshots = validator.load_snapshots([])

    def save(self, slug, visual):
        directory = self.pages / 'visuals' / slug
        directory.mkdir(parents=True, exist_ok=True)
        (directory / 'visual.json').write_text(json.dumps({'name': slug,
            'position': {'x': 10, 'y': 10, 'width': 600, 'height': 400}, 'visual': visual}))
        (self.report / 'definition/report.json').write_text(json.dumps({
            'publicCustomVisuals': [cap['visualGuid'] for cap in self.snapshots.values()]}))

    def template(self, slug):
        return read(ROOT / 'assets/examples' / slug / 'binding-template.json')

    def test_all_fourteen_load_without_overrides(self):
        self.assertEqual(len(self.snapshots), 14)
        self.assertEqual(len({c['visualGuid'] for c in self.snapshots.values()}), 14)
        for slug, cap in self.snapshots.items():
            with self.subTest(visual=slug):
                self.assertEqual(cap['visualId'], slug)
                self.assertEqual(cap['variant'], 'Filter')
                self.assertEqual(len(cap['packageSHA256']), 64)
                self.assertTrue(cap['bindingRequirements']['allOfAnyRoleGroups'])
                self.assertNotIn('pin', cap['visualGuid'].lower())

    def test_each_real_contract_accepts_minimal_template(self):
        for slug in self.snapshots:
            with self.subTest(visual=slug):
                self.save(slug, self.template(slug))
        result = validator.validate(self.report, self.snapshots)
        self.assertEqual(result['errors'], 0, result['findings'])
        self.assertEqual(result['incompleteChecks'], 0, result['findings'])
        self.assertEqual(len(result['checkedByVisual']), 14)

    def test_mixed_combo_template_accepts_standard_preset_and_real_metadata(self):
        from preset_styling import resolve_preset, merge_objects, setting
        visual = read(ROOT / 'assets/examples/combo/mixed-columns-line.json')
        overrides = copy.deepcopy(visual['objects'])
        preset = read(ROOT / 'assets/presets/combo-standard.json')
        visual['objects'] = resolve_preset(preset, visual, label_series='Values1')['objects']
        merge_objects(visual['objects'], overrides)
        self.save('combo', visual)
        result = validator.validate(self.report, self.snapshots)
        self.assertEqual(result['errors'], 0, result['findings'])
        self.assertEqual(result['incompleteChecks'], 0, result['findings'])
        self.assertEqual(result['warnings'], 0, result['findings'])
        objects = visual['objects']
        self.assertEqual(setting(objects, 'series3', 'valueAxis'), 'secondary')
        self.assertIs(setting(objects, 'valueAxis2', 'show'), True)
        self.assertEqual(setting(objects, 'valueAxis2', 'valueType'), 'percentage')
        for group, names in [('series3', ('stack', 'cluster')),
                             ('seriesDefault', ('stack3', 'cluster3'))]:
            for name in names:
                self.assertIsNone(setting(objects, group, name))

    def test_presets_merge_with_each_products_minimal_binding_contract(self):
        for slug in self.snapshots:
            visual = self.template(slug)
            visual['objects'] = read(ROOT / 'assets/presets' / f'{slug}-standard.json')['objects']
            self.save(slug, visual)
        result = validator.validate(self.report, self.snapshots)
        self.assertEqual(result['errors'], 0, result['findings'])
        self.assertEqual(result['incompleteChecks'], 0, result['findings'])
        self.assertEqual(len(result['checkedByVisual']), 14)

    def test_every_initial_required_group_is_enforced(self):
        for slug, cap in self.snapshots.items():
            for alternatives in cap['bindingRequirements']['allOfAnyRoleGroups']:
                with self.subTest(visual=slug, group=alternatives):
                    visual = self.template(slug)
                    for role in alternatives:
                        visual['query']['queryState'].pop(role, None)
                    findings = []
                    emit = lambda *f: findings.append(f)
                    display, counts = validator.check_bindings(visual, cap, emit, slug)
                    validator.check_required(slug, display, counts, emit, slug, cap)
                    self.assertTrue(any(f[0] == 'error' for f in findings), findings)

    def test_actual_maximums_reject_one_more_projection(self):
        for slug, cap in self.snapshots.items():
            names = {r['name'] for r in cap['dataRoles']}
            limits = cap['dataViewMappings'][0]['conditions'][0]
            for role, condition in limits.items():
                if role not in names or 'max' not in condition:
                    continue
                with self.subTest(visual=slug, role=role):
                    visual = self.template(slug)
                    projection = copy.deepcopy(next(iter(visual['query']['queryState'].values()))['projections'][0])
                    visual['query']['queryState'][role] = {'projections': [projection] * (condition['max'] + 1)}
                    findings = []
                    validator.check_bindings(visual, cap, lambda *f: findings.append(f), slug)
                    self.assertTrue(any('cardinalities' in f[2] for f in findings), findings)

    def test_shape_map_exact_contract(self):
        cap = self.snapshots['shape-map']
        roles = {r['name']: r for r in cap['dataRoles']}
        self.assertEqual(roles['latitude']['kind'], 'Grouping')
        self.assertEqual(roles['longitude']['kind'], 'Grouping')
        mapping = cap['dataViewMappings'][0]['matrix']
        self.assertEqual(mapping['rows']['for']['in'], 'longitude')
        self.assertIn({'for': {'in': 'latitude'}}, mapping['values']['select'])
        self.assertEqual(cap['bindingRequirements']['allOfAnyRoleGroups'], [['latitude'], ['longitude']])
        self.assertTrue({'tooltipFields', 'shapeTooltipFields'}.issubset(roles))
        self.assertNotIn('Location', roles)
        self.assertNotIn('Region', roles)

    def test_shape_latitude_is_not_numeric_measure_role(self):
        visual = self.template('shape-map')
        visual['query']['queryState']['latitude']['projections'][0]['field'] = {
            'Measure': {'Expression': {'SourceRef': {'Entity': 'Synthetic'}}, 'Property': 'Latitude'}}
        findings=[]
        validator.check_bindings(visual, self.snapshots['shape-map'], lambda *f: findings.append(f), 'shape-map')
        self.assertTrue(any('Grouping' in f[2] for f in findings))

    def test_map_and_shape_map_remain_distinct_guids(self):
        self.assertNotEqual(self.snapshots['map']['visualGuid'], self.snapshots['shape-map']['visualGuid'])
        self.assertEqual([(r['name'], r['kind']) for r in self.snapshots['map']['dataRoles']],
                         [(r['name'], r['kind']) for r in self.snapshots['shape-map']['dataRoles']])
        map_roles = {r['name']: r for r in self.snapshots['map']['dataRoles']}
        shape_roles = {r['name']: r for r in self.snapshots['shape-map']['dataRoles']}
        self.assertEqual(map_roles['image']['description'], 'Image (URL)')
        self.assertEqual(shape_roles['image']['description'], 'Image (Base64)')

    def test_categorical_vs_matrix_contracts(self):
        for slug, cap in self.snapshots.items():
            with self.subTest(visual=slug):
                kind = 'categorical' if slug in ('network', 'timeseries') else 'matrix'
                self.assertIn(kind, cap['dataViewMappings'][0])

    def test_scatter_does_not_gain_bubble_size(self):
        self.assertNotIn('nodeSize', {r['name'] for r in self.snapshots['scatter']['dataRoles']})
        self.assertIn('nodeSize', {r['name'] for r in self.snapshots['bubble']['dataRoles']})

    def test_pie_does_not_gain_donut_kpi_roles(self):
        self.assertNotIn('kpiValue', {r['name'] for r in self.snapshots['pie']['dataRoles']})
        self.assertIn('kpiValue', {r['name'] for r in self.snapshots['donut']['dataRoles']})

    def test_waterfall_undeclared_legacy_roles_cannot_be_authored(self):
        visual = self.template('waterfall')
        visual['query']['queryState']['Values4'] = copy.deepcopy(visual['query']['queryState']['Values1'])
        findings=[]
        validator.check_bindings(visual, self.snapshots['waterfall'], lambda *f: findings.append(f), 'waterfall')
        self.assertTrue(any('Unknown role' in f[2] for f in findings))

    def test_timeseries_cannot_use_timeline_datevalue(self):
        visual = self.template('timeseries')
        visual['query']['queryState']['DateValue'] = copy.deepcopy(visual['query']['queryState']['Values1'])
        findings=[]
        validator.check_bindings(visual, self.snapshots['timeseries'], lambda *f: findings.append(f), 'timeseries')
        self.assertTrue(any('Unknown role' in f[2] for f in findings))


if __name__ == '__main__':
    unittest.main()
