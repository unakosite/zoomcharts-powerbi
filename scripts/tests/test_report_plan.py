import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('report_plan', ROOT / 'scripts/render-report-plan.py')
renderer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)


class ReportPlanTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((ROOT / 'assets/wireframes/example-plan.json').read_text(encoding='utf-8'))

    def test_populated_proposal_composes_distinct_map_choices(self):
        result = renderer.render(self.plan)
        self.assertNotIn('__REPORT_PLAN_DATA__', result)
        self.assertNotIn('__FEATURE_CARD_DATA__', result)
        features = renderer.cards.select_features('map', self.plan['configuration_groups'][0]['context'])
        self.assertEqual([f['preview'] for f in features], ['map-size', 'map-reach', 'map-pie'])
        self.assertTrue(all(f['missing'] == ['coordinates'] for f in features))
        self.assertIn('natural-earth-vector', result)
        self.assertIn('Requires geocoding', result)

    def test_empty_panels_and_unlabeled_marks_are_rejected(self):
        for mutate in [lambda p: p.update(data=[]), lambda p: p['data'][0].update(label=''),
                       lambda p: p.update(unit=''), lambda p: p.update(title='1'),
                       lambda p: p.update(kind='rectangle')]:
            with self.subTest(mutate=mutate), self.assertRaises(ValueError):
                plan = copy.deepcopy(self.plan)
                mutate(plan['pages'][0]['panels'][0])
                renderer.validate(plan)

    def test_invalid_geometry_and_numbers_are_rejected(self):
        for changes in [{'w': 10000}, {'x': -1}, {'w': float('nan')}, {'x': 1184}]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                plan = copy.deepcopy(self.plan)
                plan['pages'][0]['panels'][0].update(changes)
                renderer.validate(plan)

    def test_cards_may_only_be_absent_with_explicit_skip(self):
        self.plan['configuration_groups'] = []
        with self.assertRaises(ValueError):
            renderer.validate(self.plan)
        self.plan['cards_skipped_by_user'] = True
        renderer.validate(self.plan)

    def test_map_example_cannot_claim_actual_source_locations(self):
        self.plan['pages'][1]['panels'][0]['illustrative'] = False
        with self.assertRaises(ValueError):
            renderer.validate(self.plan)

    def test_context_cannot_override_prerequisites_or_evidence(self):
        context = self.plan['configuration_groups'][0]['context']
        context['configurations']['map-reach']['needs'] = []
        with self.assertRaises(ValueError):
            renderer.render(self.plan)

    def test_several_product_groups_get_isolated_roots(self):
        self.plan['configuration_groups'].append({'visual':'combo','context':{'features':['threshold']}})
        result = renderer.render(self.plan)
        self.assertIn('id="zc-feature-gallery-0"', result)
        self.assertIn('id="zc-feature-gallery-1"', result)

    def test_plan_text_cannot_terminate_script(self):
        self.plan['pages'][0]['name'] = '</script><script>alert(1)</script>'
        result = renderer.render(self.plan)
        self.assertNotIn(self.plan['pages'][0]['name'], result)


if __name__ == '__main__':
    unittest.main()
