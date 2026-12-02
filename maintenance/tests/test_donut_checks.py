"""Static regression tests; these fixtures do not establish runtime compatibility."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.dont_write_bytecode = True
SCRIPT = (Path(__file__).resolve().parents[2] / 'scripts') / 'validate-filter-visuals.py'
sys.path.insert(0, str(SCRIPT.parent))
spec = importlib.util.spec_from_file_location('zc_validator', SCRIPT)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)
# Test adapters preserve fixtures while exercising the current public validator.
mixed = validator
import donut_checks
from types import SimpleNamespace
CAP = mixed.load_snapshots([])['donut']
def validate_report(report, preset=None, acceptance=None, capability=None, allow_kpi_targets=False, allow_features=()):
    result = mixed.validate(report, {'donut': capability or CAP}, preset, acceptance, allow_kpi_targets, allow_features)
    return sum(result['checkedByVisual'].values()), result['findings']
def check_objects(objects, emit, location, capability=None):
    mixed.check_formatting({'objects': objects}, capability or CAP, emit, location)
validator = SimpleNamespace(**{key: getattr(donut_checks,key) for key in
    ('setting','canonical_property','selector_key','identity_key')},
    CAP=CAP, GUID=CAP['visualGuid'], validate_report=validate_report, check_objects=check_objects)
PRESET = json.loads((SCRIPT.parents[1] / 'assets/presets/donut-standard.json').read_text(encoding='utf-8'))


def projection(entity, prop, kind):
    return {'field': {kind: {'Expression': {'SourceRef': {'Entity': entity}}, 'Property': prop}},
            'queryRef': f'{entity}.{prop}', 'nativeQueryRef': prop}


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='zc-validation-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.visual_path = self.root / 'definition/pages/page/visuals/donut/visual.json'
        self.visual_path.parent.mkdir(parents=True)
        (self.visual_path.parents[2] / 'page.json').write_text(json.dumps({'width': 1280, 'height': 720}), encoding='utf-8')
        self.report = {'publicCustomVisuals': [validator.GUID]}
        self.visual = {'name': 'donut', 'position': {'x': 20, 'y': 20, 'width': 500, 'height': 350},
                       'visual': {'visualType': validator.GUID,
                                  'query': {'queryState': {
                                      'Category': {'projections': [projection('Accounts', 'Territory', 'Column'), projection('Accounts', 'Segment', 'Column')]},
                                      'Values': {'projections': [projection('Metrics', 'Net Revenue', 'Measure')]}}},
                                  'objects': copy.deepcopy(PRESET['objects'])}}
        # A report fixture must resolve its own typography. Public presets leave
        # numeric sizes to the report theme and intended viewing scale.
        labels = self.visual['visual']['objects']['labels'][0]['properties']
        for prop in ('fontSizeOutside', 'dataNameLabelFontSize', 'valueLabelFontSize', 'percentLabelFontSize'):
            labels[prop] = {'expr': {'Literal': {'Value': '9L'}}}
        self.record = {'visuals': {'page/donut': {
            'decisions': {k: 'Recorded test decision with rendered checks still separate.' for k in
                          ('categoryCoverage', 'others', 'paletteOverflow', 'labelFit', 'numberFormat', 'drillStability',
                           'typographyBalance', 'categoryLegend', 'indicatorLegend', 'kpiWeight', 'suppressedLabels',
                           'pageBalance', 'toolbar', 'categoryColors', 'featureFidelity', 'hierarchyImages',
                           'hierarchySetup', 'requirementMatch')},
            'hierarchySetup': {'expectedLevels': 2, 'evidence': 'Synthetic setup fixture only.',
                               'drillAvailability': {'status': 'Passed', 'observer': 'Synthetic test',
                                                     'evidence': 'Synthetic observation; not a live visual test.'}},
            'versions': {'capabilityReference': '1.12.101.0', 'savedLastVersionUsed': None,
                         'observedRuntime': '1.12.101.0', 'runtimeEvidence': 'Synthetic test fixture only.'}}}}

    def save(self):
        self.visual_path.write_text(json.dumps(self.visual), encoding='utf-8')
        (self.root / 'definition/report.json').write_text(json.dumps(self.report), encoding='utf-8')

    def validate(self, preset=None, record=None):
        self.save()
        return validator.validate_report(self.root, preset, record)[1]

    def cli(self, *args):
        self.save()
        completed = subprocess.run([sys.executable, str(SCRIPT), str(self.root), *map(str, args)], capture_output=True, text=True)
        return completed.returncode, json.loads(completed.stdout)

    def test_existing_structural_success(self):
        self.assertEqual(self.validate(), [])

    def test_inactive_matrix_child_warns_without_preset_and_does_not_mutate(self):
        categories = self.visual['visual']['query']['queryState']['Category']['projections']
        categories[0]['active'] = True
        categories[1]['active'] = False
        before = copy.deepcopy(self.visual)
        findings = self.validate()
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]['level'], 'warning')
        self.assertIn('Inactive Category child', findings[0]['message'])
        self.assertIn('Accounts.Segment', findings[0]['message'])
        self.assertEqual(self.visual, before)
        for item in categories:
            item.pop('active')
        self.assertEqual(self.validate(), [])

    def test_inactive_projection_warning_scope(self):
        categories = self.visual['visual']['query']['queryState']['Category']['projections']
        categories[0]['active'] = False
        self.assertEqual(self.validate(), [])
        categories[1]['active'] = True
        self.assertEqual(self.validate(), [])
        categories[1]['active'] = False
        self.visual['visual']['visualType'] = 'barChart'
        self.assertFalse(any('Inactive Category' in f['message'] for f in self.validate()))

    def test_org_inactive_child_warns(self):
        kind = validator.GUID + '_OrgStore'
        self.visual['visual']['visualType'] = kind
        self.report = {'resourcePackages': [{'name': kind, 'type': 'OrganizationalStoreCustomVisual', 'items': [{'type': 'CustomVisualMetadata'}]}]}
        self.visual['visual']['query']['queryState']['Category']['projections'][1]['active'] = False
        self.assertTrue(any('Inactive Category' in f['message'] for f in self.validate()))

    def test_required_roles_and_cardinality(self):
        for role, count in [('Category', 0), ('Category', 10), ('Values', 0), ('Values', 2)]:
            with self.subTest(role=role, count=count):
                state = self.visual['visual']['query']['queryState']
                old = copy.deepcopy(state[role])
                state[role]['projections'] = [copy.deepcopy(old['projections'][0]) for _ in range(count)]
                self.assertTrue(any(f['level'] == 'error' for f in self.validate()))
                state[role] = old

    def test_nested_reference_rejected(self):
        self.visual['visual']['query']['queryState']['Category']['projections'][0]['field']['queryRef'] = 'wrong'
        self.assertTrue(any(f['level'] == 'error' for f in self.validate()))

    def test_registration_and_page_containment(self):
        self.report = {}
        self.visual['position']['width'] = 2000
        messages = [f['message'] for f in self.validate()]
        self.assertTrue(any('registration' in x for x in messages))
        self.assertTrue(any('page bounds' in x for x in messages))

    def test_org_registration(self):
        kind = validator.GUID + '_OrgStore'
        self.visual['visual']['visualType'] = kind
        self.report = {'resourcePackages': [{'name': kind, 'type': 'OrganizationalStoreCustomVisual', 'items': [{'type': 'CustomVisualMetadata'}]}]}
        self.assertEqual(self.validate(), [])

    def test_missing_label_settings_require_effective_verification_without_preset(self):
        self.visual['visual']['objects'] = {}
        findings = self.validate()
        self.assertEqual(len(findings), 2)
        self.assertTrue(all(f['level'] == 'warning' and 'slice' in f['message'] for f in findings))

    def test_complete_record_and_standard_have_no_warnings(self):
        self.assertEqual(self.validate('standard', self.record), [])

    def test_missing_or_conflicting_appearance_warns(self):
        for change in ('missing', 'conflicting'):
            with self.subTest(change=change):
                labels = self.visual['visual']['objects']['labels'][0]['properties']
                if change == 'missing':
                    labels.pop('show')
                else:
                    labels['show'] = {'expr': {'Literal': {'Value': 'false'}}}
                findings = self.validate('standard', self.record)
                self.assertTrue(any(f['level'] == 'warning' and 'appearance' in f['message'] for f in findings))
                self.assertEqual(any(f['level'] == 'error' for f in findings), change == 'conflicting')

    def test_explicit_others_settings_warn_without_changing_them(self):
        for literal in ('true', 'false'):
            with self.subTest(literal=literal):
                self.visual['visual']['objects']['donut'][0]['properties']['others'] = {'expr': {'Literal': {'Value': literal}}}
                before = copy.deepcopy(self.visual)
                findings = self.validate('standard', self.record)
                self.assertEqual(any('coverage review' in f['message'] for f in findings), literal == 'false')
                self.assertEqual(self.visual, before)

    def test_adaptive_numeric_format_is_not_a_conflict(self):
        self.visual['visual']['objects']['labels'][0]['properties']['decimals'] = {'expr': {'Literal': {'Value': "'0'"}}}
        self.assertEqual(self.validate('standard', self.record), [])

    def test_empty_decisions_and_wrong_visual_key_warn(self):
        self.record['visuals']['page/donut']['decisions']['paletteOverflow'] = '  '
        self.assertTrue(any('paletteOverflow' in f['message'] for f in self.validate('standard', self.record)))
        wrong_key = {'visuals': {'another/donut': self.record['visuals']['page/donut']}}
        self.assertTrue(any('Missing explicit acceptance decisions' in f['message'] for f in self.validate('standard', wrong_key)))

    def test_routine_version_difference_does_not_warn(self):
        self.visual['visual']['objects']['license'] = [{'properties': {'lastVersionUsed': {'expr': {'Literal': {'Value': "'v1.12.95.0'"}}}}}]
        self.record['visuals']['page/donut']['versions']['savedLastVersionUsed'] = '1.12.95.0'
        self.assertEqual(self.validate('standard', self.record), [])
        self.assertEqual(self.validate(), [])

    def test_unknown_runtime_does_not_warn(self):
        self.record['visuals']['page/donut']['versions']['observedRuntime'] = None
        self.assertEqual(self.validate('standard', self.record), [])

    def test_no_version_record_required(self):
        self.record['visuals']['page/donut'].pop('versions')
        self.assertEqual(self.validate('standard', self.record), [])

    def test_valid_conflict_override_remains_visible(self):
        self.visual['visual']['objects']['donut'][0]['properties']['innerRadius'] = {'expr': {'Literal': {'Value': '60L'}}}
        self.record['visuals']['page/donut']['presetOverrides'] = {'donut.innerRadius': 'User requested a larger hole.'}
        findings = self.validate('standard', self.record)
        self.assertTrue(any('User requested a larger hole.' in f['message'] for f in findings))

    def test_warning_exit_code_is_zero_and_findings_are_retained(self):
        self.visual['visual']['objects']['donut'][0]['properties']['innerRadius'] = {'expr': {'Literal': {'Value': '60L'}}}
        code, result = self.cli('--preset', 'standard')
        self.assertEqual(code, 0)
        self.assertEqual(result['status'], 'succeededWithWarnings')
        self.assertGreater(result['warnings'], 0)

    def test_routine_standard_needs_no_acceptance_record(self):
        self.assertEqual(self.validate('standard'), [])
        code, result = self.cli('--preset', 'standard')
        self.assertEqual(code, 0)
        self.assertEqual(result['warnings'], 0)
        self.assertEqual(result['acceptanceEvidenceChecks'], 'not requested')
        self.assertIn('No result establishes rendered design or live behavior', result['limitations'])

    def test_configuration_defects_still_warn_without_a_record(self):
        self.visual['visual']['objects']['labels'][0]['properties']['show'] = {'expr': {'Literal': {'Value': 'false'}}}
        self.visual['visual']['objects']['toolbar'][0]['properties'].pop('backBtn')
        self.visual['visual']['query']['queryState']['Category']['projections'][1]['active'] = False
        messages = [f['message'] for f in self.validate('standard')]
        for defect in ('labels.show', 'backBtn', 'Inactive Category'):
            self.assertTrue(any(defect in m for m in messages), messages)
        self.assertFalse(any('acceptance decisions' in m or 'hierarchySetup' in m for m in messages))

    def test_acceptance_record_checks_evidence_and_experiment_flag_is_rejected(self):
        record = self.root / 'acceptance.json'
        record.write_text(json.dumps(self.record), encoding='utf-8')
        code, current = self.cli('--preset', 'standard', '--acceptance-record', record)
        self.assertEqual(code, 0)
        self.assertEqual(current['acceptanceEvidenceChecks'], 'requested')
        old = subprocess.run([sys.executable, '-B', str(SCRIPT), str(self.root / 'Report'),
                              '--preset', 'standard', '--experiment-record', str(record)],
                             capture_output=True, text=True)
        self.assertEqual(old.returncode, 2)
        self.assertIn('unrecognized arguments: --experiment-record', old.stderr)

    def test_explicit_empty_acceptance_record_still_warns(self):
        record = self.root / 'experiment.json'
        record.write_text(json.dumps({'visuals': {}}), encoding='utf-8')
        code, result = self.cli('--preset', 'standard', '--acceptance-record', record)
        self.assertEqual(code, 0)
        self.assertTrue(any('Missing explicit acceptance decisions' in f['message'] for f in result['findings']))
        self.assertTrue(any('Missing hierarchySetup' in f['message'] for f in result['findings']))

    def test_structural_error_exit_code_is_one_even_in_preset_mode(self):
        self.visual['visual']['query']['queryState'].pop('Values')
        code, result = self.cli('--preset', 'standard')
        self.assertEqual(code, 1)
        self.assertEqual(result['status'], 'failed')

    def test_malformed_record_exit_code_is_two(self):
        record = self.root / 'acceptance.json'
        record.write_text('{', encoding='utf-8')
        code, result = self.cli('--preset', 'standard', '--acceptance-record', record)
        self.assertEqual(code, 2)
        self.assertIn('error', result)

    def test_complete_record_cli_and_no_report_mutation(self):
        record = self.root / 'acceptance.json'
        record.write_text(json.dumps(self.record), encoding='utf-8')
        self.save()
        before = self.visual_path.read_bytes()
        code, result = self.cli('--preset', 'standard', '--acceptance-record', record)
        self.assertEqual(code, 0)
        self.assertEqual(result['warnings'], 0)
        self.assertEqual(before, self.visual_path.read_bytes())

    def test_synthetic_package_metadata_incompatibility_detection(self):
        # Synthetic package tests the reader, NOT the actual 1.12.95.0 visual.
        package = self.root / 'synthetic.pbiviz'
        objects = {group: {'properties': copy.deepcopy(properties)} for group, properties in validator.CAP['objects'].items()}
        del objects['labels']['properties']['enableValueLabel']
        with ZipFile(package, 'w') as archive:
            archive.writestr('package.json', json.dumps({'version': '0.0.0.0', 'visual': {'guid': validator.GUID}, 'resources': [{'file': 'resources/metadata.pbiviz.json'}]}))
            archive.writestr('resources/metadata.pbiviz.json', json.dumps({'capabilities': {'dataRoles': validator.CAP['dataRoles'], 'objects': objects, 'dataViewMappings': validator.CAP['dataViewMappings']}}))
        loaded = mixed.load_script('visual-metadata.py', 'test_inspector').inspect_package(package, 'donut')
        findings = []
        validator.check_objects(PRESET['objects'], lambda level, path, message: findings.append((level, path, message)), 'preset', loaded)
        self.assertTrue(any(level == 'error' and 'enableValueLabel' in message for level, path, message in findings))

    def test_bad_enum_is_an_error(self):
        self.visual['visual']['objects']['labels'][0]['properties']['connectorType'] = {'expr': {'Literal': {'Value': "'invented'"}}}
        self.assertTrue(any(f['level'] == 'error' for f in self.validate()))

    def test_full_schema_rejects_undeclared_optional_feature_property(self):
        self.visual['visual']['objects']['darkMode'] = [{'properties': {
            'invented': {'expr': {'Literal': {'Value': 'true'}}}}}]
        findings = self.validate()
        self.assertTrue(any(f['level'] == 'error' and 'darkMode.invented' in f['message'] for f in findings))

    def test_full_schema_checks_numeric_font_and_fill(self):
        labels = self.visual['visual']['objects']['labels'][0]['properties']
        labels['fontSizeOutside'] = {'expr': {'Literal': {'Value': 'false'}}}
        labels['valueLabelFontColor'] = {'solid': {'color': {'expr': {'Literal': {'Value': 'true'}}}}}
        findings = self.validate()
        for prop in ('fontSizeOutside', 'valueLabelFontColor'):
            self.assertTrue(any(f['level'] == 'error' and prop in f['message'] for f in findings))

    def test_unknown_group_and_computed_values_remain_incomplete(self):
        self.visual['visual']['objects']['unknownGroup'] = []
        self.visual['visual']['objects']['labels'][0]['properties']['fontSizeOutside'] = {
            'expr': {'Measure': {'Expression': {'SourceRef': {'Entity': 'Metrics'}}, 'Property': 'Size'}}}
        findings = self.validate()
        self.assertTrue(any(f['level'] == 'incomplete' and 'unknownGroup' in f['message'] for f in findings))
        self.assertTrue(any(f['level'] == 'incomplete' and 'nonliteral' in f['message'] for f in findings))

    def test_label_size_is_not_a_universal_visual_acceptance_floor(self):
        page_path = self.visual_path.parents[2] / 'page.json'
        properties = self.visual['visual']['objects']['labels'][0]['properties']
        for width, height, size, warns in [(1280, 720, 10, False), (1280, 720, 9, False), (1920, 1080, 12, False), (1920, 1080, 9, False), (1920, 1080, 0, True)]:
            with self.subTest(width=width, size=size):
                page_path.write_text(json.dumps({'width': width, 'height': height}), encoding='utf-8')
                for key in ('fontSizeOutside', 'dataNameLabelFontSize', 'valueLabelFontSize', 'percentLabelFontSize'):
                    properties[key] = {'expr': {'Literal': {'Value': str(size) + 'L'}}}
                findings = self.validate('standard', self.record)
                self.assertEqual(any('Readable label size' in f['message'] for f in findings), warns)

    def test_radius_adapts_without_a_fixed_design_range(self):
        for radius in (40, 70, 90, 100):
            with self.subTest(radius=radius):
                self.visual['visual']['objects']['donut'][0]['properties']['radius'] = {'expr': {'Literal': {'Value': str(radius) + 'L'}}}
                self.assertEqual(self.validate('standard', self.record), [])

    def test_documented_radius_adaptation_does_not_warn(self):
        self.visual['visual']['objects']['donut'][0]['properties']['radius'] = {'expr': {'Literal': {'Value': '70L'}}}
        self.record['visuals']['page/donut']['presetOverrides'] = {'donut.radius': 'Deliberate layout adaptation reviewed at intended whole-page size.'}
        self.assertEqual(self.validate('standard', self.record), [])

    def test_adaptive_radius_still_requires_its_declared_type(self):
        self.visual['visual']['objects']['donut'][0]['properties']['radius'] = {'expr': {'Literal': {'Value': "'large'"}}}
        self.assertTrue(any(f['level'] == 'error' and 'radius' in f['path'] for f in self.validate('standard', self.record)))

    def test_enabled_legend_needs_inline(self):
        properties = self.visual['visual']['objects']['legend'][0]['properties']
        properties['show'] = {'expr': {'Literal': {'Value': 'true'}}}
        properties['displayMode'] = {'expr': {'Literal': {'Value': "'grid'"}}}
        self.assertTrue(any('legend.displayMode' in f['message'] for f in self.validate('standard', self.record)))

    def test_multiple_donut_sorting_consistency(self):
        self.save()
        other_path = self.visual_path.parent.parent / 'other/visual.json'
        other_path.parent.mkdir()
        other = copy.deepcopy(self.visual)
        other['name'] = 'other'
        other['visual']['objects']['donut'][0]['properties']['dataSorting'] = {'expr': {'Literal': {'Value': "'ascending'"}}}
        other_path.write_text(json.dumps(other), encoding='utf-8')
        self.record['visuals']['page/other'] = copy.deepcopy(self.record['visuals']['page/donut'])
        self.assertTrue(any('inconsistent sorting' in f['message'] for f in self.validate('standard', self.record)))

    def test_missing_drill_stability_decision_warns(self):
        self.record['visuals']['page/donut']['decisions'].pop('drillStability')
        self.assertTrue(any('drillStability' in f['message'] for f in self.validate('standard', self.record)))

    def bind_kpi_targets(self):
        state = self.visual['visual']['query']['queryState']
        for role, measure in [('kpiValue', 'Sales'), ('kpiContent', 'Blank Safe Label'), ('referenceValue', 'Target')]:
            state[role] = {'projections': [projection('Metrics', measure, 'Measure')]}
        self.visual['visual']['objects']['kpiCard'] = [{'properties': {'kpiValueFontStyleBold': {'expr': {'Literal': {'Value': 'true'}}}}}]
        self.save()

    def test_requested_kpi_targets_allowed_but_default_remains_opt_in(self):
        self.bind_kpi_targets()
        self.assertEqual(validator.validate_report(self.root, 'standard', self.record, allow_kpi_targets=True)[1], [])
        self.assertTrue(any('beyond initial scope' in f['message'] for f in validator.validate_report(self.root)[1]))

    def test_kpi_target_opt_in_keeps_other_roles_out_of_scope(self):
        self.bind_kpi_targets()
        self.visual['visual']['query']['queryState']['sliceImage'] = {'projections': [projection('Metrics', 'Picture', 'Measure')]}
        self.save()
        self.assertTrue(any('sliceImage' in f['message'] and 'beyond initial scope' in f['message'] for f in validator.validate_report(self.root, allow_kpi_targets=True)[1]))

    def test_kpi_numeric_bold_is_separate_from_label_bold(self):
        self.bind_kpi_targets()
        self.visual['visual']['objects']['kpiCard'][0]['properties'] = {'kpiCardLabelFontStyleBold': {'expr': {'Literal': {'Value': 'true'}}}}
        self.save()
        findings = validator.validate_report(self.root, 'standard', self.record, allow_kpi_targets=True)[1]
        self.assertTrue(any('kpiValueFontStyleBold' in f['message'] for f in findings))

    def test_target_role_cardinality(self):
        self.bind_kpi_targets()
        self.visual['visual']['query']['queryState']['referenceValue']['projections'] *= 2
        self.save()
        self.assertTrue(any(f['level'] == 'error' and 'referenceValue' in f['message'] for f in validator.validate_report(self.root, allow_kpi_targets=True)[1]))

    def test_distinct_legend_properties_are_validated_independently(self):
        self.visual['visual']['objects']['indicatorLegend'] = [{'properties': {'displayMode': {'expr': {'Literal': {'Value': "'inline'"}}}}}]
        self.assertTrue(any(f['level'] == 'error' and 'indicatorLegend.displayMode' in f['path'] for f in self.validate()))

    def test_new_typography_acceptance_decisions_are_required(self):
        for key in ('typographyBalance', 'categoryLegend', 'indicatorLegend', 'kpiWeight', 'suppressedLabels'):
            with self.subTest(key=key):
                previous = self.record['visuals']['page/donut']['decisions'].pop(key)
                self.assertTrue(any(key in f['message'] for f in self.validate('standard', self.record)))
                self.record['visuals']['page/donut']['decisions'][key] = previous

    def test_kpi_target_cli_opt_in(self):
        self.bind_kpi_targets()
        record = self.root / 'acceptance.json'
        record.write_text(json.dumps(self.record), encoding='utf-8')
        code, result = self.cli('--preset', 'standard', '--acceptance-record', record, '--allow-kpi-targets')
        self.assertEqual(code, 0)
        self.assertEqual(result['warnings'], 0)

    def test_observed_percent_line_2L_is_accepted_without_conformity_warning(self):
        self.visual['visual']['objects']['labels'][0]['properties']['percentLabelLine'] = {'expr': {'Literal': {'Value': '2L'}}}
        self.assertEqual(self.validate('standard', self.record), [])
        before = self.visual_path.read_bytes()
        record = self.root / 'acceptance.json'
        record.write_text(json.dumps(self.record), encoding='utf-8')
        code, result = self.cli('--preset', 'standard', '--acceptance-record', record)
        self.assertEqual(code, 0)
        self.assertEqual(result['warnings'], 0)
        self.assertEqual(self.visual_path.read_bytes(), before)

    def test_other_numeric_enum_encodings_stay_rejected(self):
        properties = self.visual['visual']['objects']['labels'][0]['properties']
        original = copy.deepcopy(properties)
        for prop, value in [('percentLabelLine', '2D'), ('percentLabelLine', '2'),
                            ('percentLabelLine', '2.0L'), ('percentLabelLine', '1L'),
                            ('percentLabelLine', '3L'), ('valueLabelLine', '2L'),
                            ('dataNameLabelLine', '2L'), ('decimals', '2L')]:
            with self.subTest(prop=prop, value=value):
                properties.clear()
                properties.update(copy.deepcopy(original))
                properties[prop] = {'expr': {'Literal': {'Value': value}}}
                findings = self.validate()
                self.assertTrue(any(f['level'] == 'error' and prop in f['path'] for f in findings))

    def test_observed_encoding_does_not_override_allowed_enum_values(self):
        capabilities = copy.deepcopy(validator.CAP)
        capabilities['objects']['labels']['percentLabelLine']['type']['enumeration'] = [{'value': '3'}]
        findings = []
        objects = {'labels': [{'properties': {'percentLabelLine': {'expr': {'Literal': {'Value': '2L'}}}}}]}
        validator.check_objects(objects, lambda level, path, message: findings.append(level), 'fixture', capabilities)
        self.assertIn('error', findings)

    def test_canonical_string_lines_remain_valid_and_are_not_mutated(self):
        for line in ("'2'", "'3'"):
            with self.subTest(line=line):
                objects = {'labels': [{'properties': {'percentLabelLine': {'expr': {'Literal': {'Value': line}}}}}]}
                original = copy.deepcopy(objects)
                findings = []
                validator.check_objects(objects, lambda level, path, message: findings.append(level), 'fixture')
                self.assertEqual(findings, [])
                self.assertEqual(objects, original)

    def test_saved_2L_still_differs_from_an_intentional_line_3_override(self):
        expression = {'expr': {'Literal': {'Value': '2L'}}}
        actual = validator.canonical_property('labels', 'percentLabelLine', expression)
        self.assertNotEqual(actual, {'expr': {'Literal': {'Value': "'3'"}}})

    def test_requested_features_do_not_silence_incomplete_configuration(self):
        self.save()
        findings = validator.validate_report(self.root, allow_features=('tooltip', 'dark-mode'))[1]
        self.assertTrue(any('popup.customizePopup' in f['message'] for f in findings))
        self.assertTrue(any('darkMode.show' in f['message'] for f in findings))
        code, result = self.cli('--allow-features', 'tooltip', 'dark-mode')
        self.assertEqual(code, 0)
        self.assertGreater(result['warnings'], 0)

    def test_content_binding_does_not_complete_tooltip_styling(self):
        self.visual['visual']['query']['queryState']['tooltipContent'] = {'projections': [projection('Metrics', 'Profit', 'Measure')]}
        self.save()
        findings = validator.validate_report(self.root, allow_features=('tooltip',))[1]
        self.assertFalse(any('beyond initial scope' in f['message'] for f in findings))
        self.assertTrue(any('popup.customizePopup' in f['message'] for f in findings))

    def test_complete_feature_switches_use_full_schema(self):
        self.visual['visual']['query']['queryState']['tooltipContent'] = {'projections': [projection('Metrics', 'Profit', 'Measure')]}
        self.visual['visual']['objects']['popup'] = [{'properties': {p: {'expr': {'Literal': {'Value': 'true'}}} for p in ('show', 'customizePopup')}}]
        self.visual['visual']['objects']['darkMode'] = [{'properties': {'show': {'expr': {'Literal': {'Value': 'true'}}}}}]
        code, result = self.cli('--allow-features', 'tooltip', 'dark-mode')
        self.assertEqual(code, 0)
        self.assertEqual(result['errors'], 0)
        self.assertEqual(result['warnings'], 0)
        self.assertEqual(result['incompleteChecks'], 0)

    def test_toolbar_container_does_not_cover_individual_buttons(self):
        props = self.visual['visual']['objects']['toolbar'][0]['properties']
        for button in ('backBtn', 'zoomOutBtn', 'resetBtn'):
            original = props.pop(button)
            findings = self.validate('standard', self.record)
            self.assertTrue(any(button in f['message'] for f in findings))
            props[button] = {'expr': {'Literal': {'Value': 'true' if button == 'backBtn' else 'false'}}}
            self.assertTrue(any('toolbar.' + button in f['message'] for f in self.validate('standard', self.record)))
            props[button] = original

    def test_toolbar_outside_default_and_explicit_override(self):
        props = self.visual['visual']['objects']['toolbar'][0]['properties']
        self.assertIs(validator.setting(self.visual['visual']['objects'], 'toolbar', 'backBtn'), False)
        self.assertEqual(validator.setting(self.visual['visual']['objects'], 'toolbar', 'location'), 'outside')
        props['location'] = {'expr': {'Literal': {'Value': "'inside'"}}}
        self.record['visuals']['page/donut']['presetOverrides'] = {'toolbar.location': 'Intentional existing layout.'}
        self.assertTrue(any('Intentional existing layout' in f['message'] for f in self.validate('standard', self.record)))

    def test_bound_hierarchy_is_not_runtime_acceptance(self):
        setup = self.record['visuals']['page/donut']['hierarchySetup']
        for status in ('Failed', 'Not tested', 'Blocked'):
            setup['drillAvailability']['status'] = status
            self.assertTrue(any('Drill availability' in f['message'] for f in self.validate('standard', self.record)))
        setup['expectedLevels'] = 3
        self.assertTrue(any('Hierarchy setup mismatch' in f['message'] for f in self.validate('standard', self.record)))
        setup['drillAvailability']['status'] = 'Passed'
        setup['drillAvailability']['evidence'] = ''
        self.assertTrue(any('Drill availability' in f['message'] for f in self.validate('standard', self.record)))

    def color_entry(self, fields, values, color):
        terms = []
        for field, value in zip(fields, values):
            literal = 'null' if value is None else "'" + value.replace("'", "''") + "'"
            terms.append({'scopeId': {'Comparison': {'ComparisonKind': 0,
                'Left': projection(field['entity'], field['property'], 'Column')['field'],
                'Right': {'Literal': {'Value': literal}}}}})
        return {'selector': {'data': terms}, 'properties': {'fill': {'solid': {'color': {'expr': {'Literal': {'Value': "'" + color + "'"}}}}}}}

    def bind_color_inventory(self):
        levels = [
            {'fields': [{'entity': 'Accounts', 'property': 'Territory'}],
             'members': [{'values': ['North'], 'color': '#123456'}, {'values': ['South'], 'color': '#654321'}]},
            {'fields': [{'entity': 'Accounts', 'property': 'Territory'}, {'entity': 'Accounts', 'property': 'Segment'}],
             'members': [{'values': ['North', 'Shared'], 'color': '#112233'},
                         {'values': ['North', 'Other'], 'color': '#445566'},
                         {'values': ['South', 'Shared'], 'color': '#778899'}]}]
        coverage = {'source': 'Independent synthetic model member inventory.', 'levels': levels,
                    'targets': [{'visual': 'page/native', 'levels': [1, 2], 'group': 'dataPoint'}]}
        self.record['visuals']['page/donut']['colorCoverage'] = coverage
        entries = []
        for index, level in enumerate(levels, 1):
            mapped = [self.color_entry(level['fields'], m['values'], m['color']) for m in level['members']]
            self.visual['visual']['objects'][f'colors{index}'] = mapped
            entries.extend(copy.deepcopy(mapped))
        self.native = {'name': 'native', 'visual': {'visualType': 'barChart', 'objects': {'dataPoint': entries}}}
        native_path = self.visual_path.parent.parent / 'native/visual.json'
        native_path.parent.mkdir(exist_ok=True)
        self.native_path = native_path
        self.save_native()
        return coverage

    def save_native(self):
        self.native_path.write_text(json.dumps(self.native), encoding='utf-8')

    def test_complete_parent_qualified_color_coverage(self):
        self.bind_color_inventory()
        self.assertEqual(self.validate('standard', self.record), [])
        before = self.native_path.read_bytes()
        self.validate('standard', self.record)
        self.assertEqual(before, self.native_path.read_bytes())

    def test_focused_inventory_retains_coverage_checks_without_acceptance_record(self):
        coverage = self.bind_color_inventory()
        inventory = {'visuals': {'page/donut': coverage}}
        self.save()
        result = mixed.validate(self.root, {'donut': CAP}, 'standard', color_inventory=inventory)
        self.assertEqual(result['findings'], [])
        self.assertEqual(result['acceptanceEvidenceChecks'], 'not requested')
        self.assertEqual(result['separateColorInventoriesChecked'], 1)
        self.native['visual']['objects']['dataPoint'].pop()
        self.save_native()
        result = mixed.validate(self.root, {'donut': CAP}, color_inventory=inventory)
        self.assertTrue(any('native level 2' in f['message'] for f in result['findings']))
        self.assertFalse(any('acceptance decisions' in f['message'] for f in result['findings']))

    def test_focused_inventory_cli_and_unmatched_target(self):
        coverage = self.bind_color_inventory()
        inventory = self.root / 'colors.json'
        inventory.write_text(json.dumps({'visuals': {'page/donut': coverage}}), encoding='utf-8')
        code, result = self.cli('--color-inventory', inventory)
        self.assertEqual((code, result['warnings'], result['errors']), (0, 0, 0))
        inventory.write_text(json.dumps({'visuals': {'wrong/id': coverage}}), encoding='utf-8')
        code, result = self.cli('--color-inventory', inventory)
        self.assertEqual(code, 0)
        self.assertTrue(any('does not match a saved Donut' in f['message'] for f in result['findings']))

    def test_malformed_focused_inventories_do_not_pass_silently(self):
        inventory = self.root / 'colors.json'
        for value in ({}, {'visuals': {}}, {'visuals': {'page/donut': None}}):
            inventory.write_text(json.dumps(value), encoding='utf-8')
            code, result = self.cli('--color-inventory', inventory)
            self.assertEqual(code, 2)
            self.assertIn('error', result)
        inventory.write_text(json.dumps({'visuals': {'page/donut': {}}}), encoding='utf-8')
        code, result = self.cli('--color-inventory', inventory)
        self.assertEqual(code, 0)
        self.assertTrue(any('inventory incomplete or malformed' in f['message'] for f in result['findings']))

    def test_conflicting_inventory_sources_are_errors(self):
        coverage = copy.deepcopy(self.bind_color_inventory())
        coverage['levels'][0]['members'][0]['color'] = '#ABCDEF'
        self.save()
        result = mixed.validate(self.root, {'donut': CAP}, 'standard', self.record,
                                color_inventory={'visuals': {'page/donut': coverage}})
        self.assertTrue(any(f['level'] == 'error' and 'disagree' in f['message'] for f in result['findings']))

    def test_saved_color_conflicts_remain_visible_without_inventory_or_record(self):
        self.bind_color_inventory()
        entry = copy.deepcopy(self.visual['visual']['objects']['colors1'][0])
        entry['properties']['fill']['solid']['color']['expr']['Literal']['Value'] = "'#ABCDEF'"
        self.visual['visual']['objects']['colors1'].append(entry)
        messages = [f['message'] for f in self.validate('standard')]
        self.assertTrue(any('Conflicting colors1' in m for m in messages))
        self.assertTrue(any('completeness is not established' in m for m in messages))
        self.assertFalse(any('Missing explicit acceptance' in m for m in messages))

    def test_inventory_routes_preserve_the_same_defect_diagnostics(self):
        self.bind_color_inventory()
        baseline = copy.deepcopy((self.visual, self.record, self.native))
        cases = ('missing-donut-child', 'missing-native-child', 'wrong-color', 'duplicate-member',
                 'repeated-sibling-color', 'wrong-binding', 'unsupported-selector', 'missing-target')
        for case in cases:
            with self.subTest(case=case):
                self.visual, self.record, self.native = copy.deepcopy(baseline)
                coverage = self.record['visuals']['page/donut']['colorCoverage']
                if case == 'missing-donut-child': self.visual['visual']['objects']['colors2'].pop()
                elif case == 'missing-native-child': self.native['visual']['objects']['dataPoint'].pop()
                elif case == 'wrong-color': self.native['visual']['objects']['dataPoint'][0]['properties']['fill']['solid']['color']['expr']['Literal']['Value'] = "'#ABCDEF'"
                elif case == 'duplicate-member': coverage['levels'][0]['members'] *= 2
                elif case == 'repeated-sibling-color': coverage['levels'][1]['members'][1]['color'] = coverage['levels'][1]['members'][0]['color']
                elif case == 'wrong-binding': coverage['levels'][1]['fields'][-1]['property'] = 'Wrong'
                elif case == 'unsupported-selector': self.visual['visual']['objects']['colors1'][0]['selector'] = {'metadata': 'Unverified'}
                elif case == 'missing-target': coverage['targets'][0]['visual'] = 'page/missing'
                self.save_native()
                experiment = self.validate('standard', self.record)
                focused = mixed.validate(self.root, {'donut': CAP}, 'standard',
                                          color_inventory={'visuals': {'page/donut': coverage}})['findings']
                self.assertTrue(experiment)
                self.assertEqual(focused, experiment)

    def test_missing_native_child_mapping_and_conflicting_color(self):
        self.bind_color_inventory()
        entries = self.native['visual']['objects']['dataPoint']
        entries.pop()
        entries[0]['properties']['fill']['solid']['color']['expr']['Literal']['Value'] = "'#ABCDEF'"
        self.save_native()
        findings = self.validate('standard', self.record)
        self.assertTrue(any('native level 1' in f['message'] for f in findings))
        self.assertTrue(any('native level 2' in f['message'] for f in findings))
        self.assertFalse(any(f['level'] == 'error' for f in findings))

    def test_missing_donut_level_and_model_inventory(self):
        self.bind_color_inventory()
        del self.visual['visual']['objects']['colors2']
        self.assertTrue(any('donut colors2' in f['message'] for f in self.validate('standard', self.record)))
        del self.record['visuals']['page/donut']['colorCoverage']
        self.assertTrue(any('lack model-derived' in f['message'] for f in self.validate('standard', self.record)))

    def test_sibling_distinction_and_inventory_binding_correspondence(self):
        coverage = self.bind_color_inventory()
        members = coverage['levels'][1]['members']
        members[1]['color'] = members[0]['color']
        self.assertTrue(any('siblings repeat' in f['message'] for f in self.validate('standard', self.record)))
        coverage['levels'][1]['fields'][-1]['property'] = 'Wrong'
        self.assertTrue(any('does not match' in f['message'] for f in self.validate('standard', self.record)))

    def test_duplicate_members_empty_inventory_and_missing_target(self):
        coverage = self.bind_color_inventory()
        coverage['targets'][0]['visual'] = 'page/missing'
        self.assertTrue(any('target missing' in f['message'] for f in self.validate('standard', self.record)))
        coverage['levels'][0]['members'] *= 2
        self.assertTrue(any('duplicate member' in f['message'] for f in self.validate('standard', self.record)))
        coverage['levels'] = []
        self.assertTrue(any('every Category' in f['message'] for f in self.validate('standard', self.record)))

    def test_unsupported_selector_remains_unchecked(self):
        self.bind_color_inventory()
        self.visual['visual']['objects']['colors1'][0]['selector'] = {'metadata': 'Unverified'}
        self.assertTrue(any('Unchecked colors1' in f['message'] for f in self.validate('standard', self.record)))

    def test_selector_and_null_and_escaped_names(self):
        fields = [{'entity': 'Products', 'property': 'Category'}, {'entity': 'Products', 'property': 'Name'}]
        values = ["Owner's goods", None]
        entry = self.color_entry(fields, values, '#123456')
        separate = validator.selector_key(entry['selector'])
        terms = entry['selector']['data']
        entry['selector']['data'] = [{'scopeId': {'And': {'Left': terms[1]['scopeId'], 'Right': terms[0]['scopeId']}}}]
        self.assertEqual(validator.selector_key(entry['selector']), separate)
        self.assertEqual(separate, validator.identity_key(fields, values))

    def test_exception_does_not_erase_known_hierarchy_failure(self):
        setup = self.record['visuals']['page/donut']['hierarchySetup']
        setup['exception'] = 'Intentional layout exception.'
        setup['drillAvailability']['status'] = 'Failed'
        self.assertTrue(any('Drill availability' in f['message'] for f in self.validate('standard', self.record)))

    def test_label_background_feature_scope_and_preference(self):
        props = self.visual['visual']['objects']['labels'][0]['properties']
        for key, value in [('dataNameLabelCustomizeBackground', 'true'),
                           ('dataNameLabelBackgroundColorMode', "'fixed'"),
                           ('dataNameLabelBackgroundOpacity', '100L')]:
            props[key] = {'expr': {'Literal': {'Value': value}}}
        code, result = self.cli('--allow-features', 'label-backgrounds')
        self.assertEqual(code, 0)
        self.assertEqual(result['warnings'], 2)
        props['dataNameLabelBackgroundColorMode']['expr']['Literal']['Value'] = "'dynamic'"
        props['dataNameLabelBackgroundOpacity']['expr']['Literal']['Value'] = '40L'
        code, result = self.cli('--allow-features', 'label-backgrounds')
        self.assertEqual(result['warnings'], 0)

    def test_inside_label_groups_warn_without_claiming_runtime_support(self):
        objects = self.visual['visual']['objects']
        labels = objects['labels'][0]['properties']
        inside = {}
        objects['insideLabels'] = [{'properties': inside}]
        for prefix in ('dataNameLabel', 'valueLabel', 'percentLabel'):
            labels[prefix + 'Placement'] = {'expr': {'Literal': {'Value': "'inside'"}}}
            inside['enable' + prefix[0].upper() + prefix[1:]] = {'expr': {'Literal': {'Value': 'true'}}}
        self.save()
        findings = validator.validate_report(self.root, allow_features=('inside-labels',))[1]
        self.assertEqual(sum('enabled in both' in f['message'] for f in findings), 3)
        self.assertFalse(any(f['level'] == 'error' for f in findings))
        for key in inside:
            labels[key] = {'expr': {'Literal': {'Value': 'false'}}}
        self.save()
        findings = validator.validate_report(self.root, allow_features=('inside-labels',))[1]
        self.assertFalse(any('enabled in both' in f['message'] for f in findings))
        # Absence of conflicts is only a static result, not a working recipe.
        inside.clear()
        self.save()
        findings = validator.validate_report(self.root, allow_features=('inside-labels',))[1]
        self.assertEqual(sum('no explicit inside-group enable' in f['message'] for f in findings), 3)

    def test_feature_scope_is_explicit_and_cardinality_still_checked(self):
        self.visual['visual']['query']['queryState']['sliceImage'] = {'projections': [projection('Metrics', 'Picture', 'Measure')] * 2}
        self.save()
        findings = validator.validate_report(self.root, allow_features=('images',))[1]
        self.assertTrue(any(f['level'] == 'error' and 'sliceImage' in f['message'] for f in findings))
        self.assertFalse(any('beyond initial scope' in f['message'] for f in findings))


if __name__ == '__main__':
    unittest.main()
