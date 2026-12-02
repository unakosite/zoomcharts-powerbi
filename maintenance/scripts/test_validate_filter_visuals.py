#!/usr/bin/env python3
"""Regression checks for declared PBIR literal formatting; no Desktop needed."""
import importlib.util
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
import unittest

spec = importlib.util.spec_from_file_location('mixed_validator', Path(__file__).resolve().parents[2] / 'scripts/validate-filter-visuals.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

def expr(raw):
    return {'expr': {'Literal': {'Value': raw}}}

class LiteralFormattingTests(unittest.TestCase):
    def levels(self, typ, value):
        findings = []
        validator.check_formatting({'objects': {'test': [{'properties': {'p': value}}]}},
            {'objects': {'test': {'p': {'type': typ}}}},
            lambda level, where, msg: findings.append(level), 'fixture')
        return findings

    def test_solid_fill_text(self):
        self.assertEqual([], self.levels({'fill': {'solid': {'color': True}}}, {'solid': {'color': expr("'#20354B'")}}))

    def test_solid_fill_wrong_scalar(self):
        self.assertEqual(['error'], self.levels({'fill': {'solid': {'color': True}}}, {'solid': {'color': expr('12D')}}))

    def test_fill_requires_container(self):
        self.assertEqual(['error'], self.levels({'fill': {'solid': {'color': True}}}, expr("'#20354B'")))

    def test_malformed_fill(self):
        self.assertEqual(['error'], self.levels({'fill': {'solid': {'color': True}}}, {'solid': {'color': 'red'}}))

    def test_dynamic_color_stays_incomplete(self):
        dynamic = {'solid': {'color': {'expr': {'Measure': {'Property': 'Color'}}}}}
        self.assertEqual(['incomplete'], self.levels({'fill': {'solid': {'color': True}}}, dynamic))

    def test_font_size(self):
        self.assertEqual([], self.levels({'formatting': {'fontSize': True}}, expr('14.5D')))

    def test_font_size_rejects_bool_and_text(self):
        for raw in ['true', "'14'"]:
            with self.subTest(raw=raw):
                self.assertEqual(['error'], self.levels({'formatting': {'fontSize': True}}, expr(raw)))

    def test_font_family_and_format_string(self):
        for key in ['fontFamily', 'formatString']:
            with self.subTest(key=key):
                self.assertEqual([], self.levels({'formatting': {key: True}}, expr("'Segoe UI'")))
                self.assertEqual(['error'], self.levels({'formatting': {key: True}}, expr('12D')))

    def test_dynamic_font_stays_incomplete(self):
        self.assertEqual(['incomplete'], self.levels({'formatting': {'fontSize': True}}, {'expr': {'Measure': {'Property': 'Size'}}}))

    def test_unknown_complex_type_stays_incomplete(self):
        self.assertEqual(['incomplete'], self.levels({'formatting': {'unknown': True}}, expr('14D')))

    def test_boolean_not_integer(self):
        self.assertEqual(['error'], self.levels({'integer': True}, expr('true')))

    def test_enum_is_type_strict(self):
        self.assertEqual(['error'], self.levels({'enumeration': [{'value': 1}]}, expr('true')))

    def test_numeric_looking_enum_requires_string_literal(self):
        typ = {'enumeration': [{'value': '2'}]}
        self.assertEqual([], self.levels(typ, expr("'2'")))
        self.assertEqual(['error'], self.levels(typ, expr('2D')))

    def test_malformed_expression(self):
        self.assertEqual(['error'], self.levels({'numeric': True}, 12))

    def test_case_distinct_keys_survive_json(self):
        import json
        props = {'4_M': expr('true'), '4_m': expr('false')}
        self.assertEqual(props, json.loads(json.dumps(props)))

class ThemeColorTests(unittest.TestCase):
    def expression(self, index=0, percent=0):
        return {'expr': {'ThemeDataColor': {'ColorId': index, 'Percent': percent}}}

    def check(self, expression, theme=None):
        import copy
        visual = {'objects': {'colors1': [{'properties': {'fill': {'solid': {'color': expression}}}}]}}
        original = copy.deepcopy(visual)
        findings, resolutions = [], []
        validator.check_formatting(visual,
            {'objects': {'colors1': {'fill': {'type': {'fill': {'solid': {'color': True}}}}}}},
            lambda *args: findings.append(args), 'fixture', theme, resolutions)
        self.assertEqual(original, visual)
        return findings, resolutions

    def test_rgb_tint_shade_and_index(self):
        theme = {'dataColors': ['#112233', '#4080C0']}
        for index, percent, expected in [(0, 0, '#112233'), (0, .5, '#889199'),
                                          (1, -.5, '#204060'), (1, 1, '#FFFFFF'), (1, -1, '#000000')]:
            with self.subTest(index=index, percent=percent):
                findings, resolutions = self.check(self.expression(index, percent), theme)
                self.assertEqual([], findings)
                self.assertEqual(expected, resolutions[0]['resolvedColor'])
                self.assertEqual(self.expression(index, percent)['expr'], resolutions[0]['expression'])

    def test_no_palette_is_incomplete(self):
        findings, resolutions = self.check(self.expression())
        self.assertEqual(['incomplete'], [x[0] for x in findings])
        self.assertEqual([], resolutions)

    def test_invalid_or_uncovered_values_stay_incomplete(self):
        for expression, theme in [
                (self.expression(True), {'dataColors': ['#123456']}),
                (self.expression(-1), {'dataColors': ['#123456']}),
                (self.expression(2), {'dataColors': ['#123456']}),
                (self.expression(percent=1.1), {'dataColors': ['#123456']}),
                (self.expression(percent=float('nan')), {'dataColors': ['#123456']}),
                (self.expression(percent=True), {'dataColors': ['#123456']}),
                (self.expression(), {'dataColors': ['red']}),
                (self.expression(), {'dataColors': []}),
                ({'expr': {'ThemeDataColor': {'ColorId': 0}}}, {'dataColors': ['#123456']}),
                ({'expr': {'ThemeDataColor': {'ColorId': 0, 'Percent': 0, 'Other': 1}}}, {'dataColors': ['#123456']})]:
            findings, resolutions = self.check(expression, theme)
            self.assertEqual(['incomplete'], [x[0] for x in findings])
            self.assertEqual([], resolutions)

    def test_theme_does_not_accept_arbitrary_computed_colors(self):
        findings, resolutions = self.check({'expr': {'Measure': {'Property': 'Color'}}}, {'dataColors': ['#123456']})
        self.assertEqual(['incomplete'], [x[0] for x in findings])
        self.assertEqual([], resolutions)

    def test_cli_effective_theme_and_missing_palette(self):
        import json
        import subprocess
        import sys
        import tempfile
        with tempfile.TemporaryDirectory(prefix='zc-theme-check-') as folder:
            root = Path(folder)
            report = root / 'sample.Report'
            visual_path = report / 'definition/pages/page/visuals/chart/visual.json'
            visual_path.parent.mkdir(parents=True)
            template = validator.read(validator.SKILL / 'assets/examples/line/binding-template.json')
            template['objects'] = {'series1': [{'properties': {'fillColor': {
                'solid': {'color': self.expression(0, .5)}}}}]}
            visual_path.write_text(json.dumps({'name': 'chart', 'position': {
                'x': 0, 'y': 0, 'width': 500, 'height': 300}, 'visual': template}), encoding='utf-8')
            original = visual_path.read_bytes()
            (report / 'definition/report.json').write_text(json.dumps({
                'publicCustomVisuals': [template['visualType']]}), encoding='utf-8')
            (report / 'definition/pages/page/page.json').write_text(json.dumps({
                'width': 1000, 'height': 700}), encoding='utf-8')
            theme_path = root / 'effective-theme.json'
            theme_path.write_text(json.dumps({'dataColors': ['#112233']}), encoding='utf-8')
            command = [sys.executable, '-B', str(Path(__file__).resolve().parents[2] / 'scripts/validate-filter-visuals.py'), str(report)]
            missing = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(2, missing.returncode, missing.stdout + missing.stderr)
            self.assertEqual(1, json.loads(missing.stdout)['incompleteChecks'])
            resolved = subprocess.run(command + ['--effective-theme', str(theme_path)], capture_output=True, text=True, check=False)
            self.assertEqual(0, resolved.returncode, resolved.stdout + resolved.stderr)
            result = json.loads(resolved.stdout)
            self.assertEqual('succeeded', result['status'])
            self.assertEqual('#889199', result['themeColorResolutions'][0]['resolvedColor'])
            self.assertEqual(original, visual_path.read_bytes())


class SavedRepresentationTests(unittest.TestCase):
    def check(self, group, prop, raw, options):
        findings = []
        validator.check_formatting({'objects': {group: [{'properties': {prop: expr(raw)}}]}},
            {'objects': {group: {prop: {'type': {'enumeration': [{'value': x} for x in options]}}}}},
            lambda *args: findings.append(args), 'fixture')
        return findings

    def test_desktop_decimal_equivalence_keeps_provenance(self):
        for group, prop in [('seriesValueLabels1', 'decimals'), ('seriesValueLabelsDefault', 'decimals2')]:
            findings = self.check(group, prop, '1D', ['null', '0', '1', '2'])
            self.assertEqual(['warning'], [x[0] for x in findings])
            self.assertIn('1D', findings[0][2])
            self.assertIn("'1'", findings[0][2])

    def test_decimal_strings_still_valid(self):
        self.assertEqual([], self.check('seriesValueLabels1', 'decimals', "'1'", ['0', '1']))

    def test_equivalence_does_not_weaken_other_enums(self):
        for group, prop, raw, options in [
            ('series1', 'other', '1D', ['1']),
            ('seriesValueLabels1', 'decimals', 'true', ['1']),
            ('seriesValueLabels1', 'decimals', '1.5D', ['0', '1', '2']),
            ('seriesValueLabels1', 'decimals', '3D', ['0', '1', '2']),
            ('seriesValueLabels1', 'decimals', "'01'", ['0', '1'])]:
            self.assertEqual(['error'], [x[0] for x in self.check(group, prop, raw, options)])

    def test_conflicting_display_names_fail_only_within_visual(self):
        cap = {'dataRoles': [{'name': 'a'}, {'name': 'b'}], 'dataViewMappings': [{'conditions': [{}]}]}
        def visual(a, b):
            return {'query': {'queryState': {role: {'projections': [{'field': {'Measure': {}},
                'queryRef': 'T.M', 'displayName': name}]} for role, name in [('a', a), ('b', b)]}}}
        for a, b, expected in [('Benefit', 'Benefit', []), ('Benefit', 'benefit', ['error'])]:
            findings = []
            validator.check_bindings(visual(a, b), cap, lambda *args: findings.append(args), 'fixture')
            self.assertEqual(expected, [x[0] for x in findings])

if __name__ == '__main__':
    unittest.main()
