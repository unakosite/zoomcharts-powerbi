import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('report_plan', ROOT / 'scripts/render-report-plan.py')
renderer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)


class ReportPlanTests(unittest.TestCase):
    def test_horizontal_overlap_and_rich_kpi_inputs(self):
        plan=json.loads((ROOT/'assets/wireframes/example-plan.json').read_text(encoding='utf-8'))
        panels=[p for page in plan['pages'] for p in page['panels']]
        bar=next(p for p in panels if p['kind']=='bar');bar.update(treatment='overlap',comparison={'actual_label':'Actual','label':'Target'})
        for row in bar['data']:row['reference_value']=row['value']*1.2
        kpi=next(p for p in panels if p is not bar);kpi.update(kind='kpi',data=[{'label':'Sales','value':95}],context='Source units',comparison_text='95% of target',progress=.95)
        before=copy.deepcopy(plan);renderer.render(plan);self.assertEqual(plan,before)
        kpi['progress']=1.2
        with self.assertRaisesRegex(ValueError,'progress'):renderer.validate(plan)
        kpi.pop('progress');kpi['sparkline']=[1,float('nan')]
        with self.assertRaisesRegex(ValueError,'sparkline'):renderer.validate(plan)

    def test_overlap_rejects_missing_or_invalid_reference_without_mutating_input(self):
        plan = json.loads((ROOT / 'assets/wireframes/example-plan.json').read_text(encoding='utf-8'))
        panel = next(p for page in plan['pages'] for p in page['panels'] if p['kind'] == 'time')
        panel.update(treatment='overlap', comparison={'actual_label': 'Requests', 'label': 'Baseline'})
        with self.assertRaisesRegex(ValueError, 'reference_value'):
            renderer.validate(plan)
        for row in panel['data']:
            row['reference_value'] = row['value'] * 1.5
        before = copy.deepcopy(plan)
        renderer.render(plan)
        self.assertEqual(plan, before)
        panel['data'][0]['reference_value'] = float('nan')
        with self.assertRaisesRegex(ValueError, 'reference_value'):
            renderer.validate(plan)

    def setUp(self):
        self.plan = json.loads((ROOT / 'assets/wireframes/example-plan.json').read_text(encoding='utf-8'))
        self.options = json.loads((ROOT / 'assets/wireframes/example-options.json').read_text(encoding='utf-8'))

    def test_options_need_no_layout_and_show_selected_map_choices(self):
        result = renderer.render(self.options, stage='options')
        self.assertNotIn('id="zc-report-plan"', result)
        self.assertNotIn('__FEATURE_CARD_DATA__', result)
        features = renderer.cards.select_features('map', self.options['configuration_groups'][0]['context'])
        self.assertEqual([f['preview'] for f in features], ['map-size', 'map-reach', 'map-pie', 'map-types', 'map-icons'])
        self.assertTrue(all(f['missing'] == ['coordinates'] for f in features[:-1]))
        self.assertEqual(features[-1]['missing'], ['coordinates', 'images'])
        self.assertIn('natural-earth-vector', result)
        self.assertIn('AI can obtain and validate missing coordinates', result)

    def test_organizational_cards_keep_roles_counts_and_valid_identity(self):
        plan=json.loads((ROOT/'assets/wireframes/example-organizational-plan.json').read_text())
        self.assertIs(renderer.validate(plan),plan)
        graph=next(p for p in plan['pages'][0]['panels'] if p['kind']=='graph')
        for change in [{'node_type':'unsupported'},{'nodes':[dict(graph['nodes'][0],child_count=True)]},
                       {'nodes':[dict(graph['nodes'][0],role=42)]}]:
            candidate=copy.deepcopy(plan)
            next(p for p in candidate['pages'][0]['panels'] if p['kind']=='graph').update(change)
            with self.subTest(change=change),self.assertRaises(ValueError):renderer.validate(candidate)
        donut=next(p for p in plan['pages'][0]['panels'] if p['kind']=='donut')
        donut['category_identification']='both'
        with self.assertRaisesRegex(ValueError,'category_identification'):renderer.validate(plan)
        donut['category_identification']='legend';donut['data'][0]['color']='javascript:invalid'
        with self.assertRaisesRegex(ValueError,'color'):renderer.validate(plan)

    def test_explicit_precision_and_invalid_formats(self):
        panel=self.plan['pages'][0]['panels'][0]
        panel['number_format']={'decimals':2,'prefix':'€','scale':1000,'suffix':'K'}
        self.assertIs(renderer.validate(self.plan), self.plan)
        for bad in ({'decimals':True},{'decimals':7},{'scale':0},{'scale':float('nan')},{'prefix':3},{'unknown':1}):
            panel['number_format']=bad
            with self.subTest(bad=bad),self.assertRaises(ValueError):renderer.validate(self.plan)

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

    def test_wireframe_needs_no_cards_or_skip_flag(self):
        result = renderer.render(self.plan)
        self.assertNotIn('__REPORT_PLAN_DATA__', result)
        self.assertIn('id="zc-report-plan"', result)
        self.assertNotIn('zc-feature-gallery', result)

    def test_controls_reserve_space_and_category_map_requires_matching_key(self):
        plan=copy.deepcopy(self.plan)
        plan['controls'][0]['y']=plan['pages'][0]['panels'][0]['y']
        with self.assertRaisesRegex(ValueError,'overlaps'):renderer.validate(plan)
        panel=self.plan['pages'][1]['panels'][0];panel['configuration']='category-colors'
        with self.assertRaisesRegex(ValueError,'legend'):renderer.validate(self.plan)
        panel['legend']=[{'label':'Basic','color':'#0072B2','shape':'square'}]
        renderer.validate(self.plan)
        panel['legend'][0]['image']='javascript:alert(1)'
        with self.assertRaisesRegex(ValueError,'HTTPS'):renderer.validate(self.plan)
        panel['legend'][0]={'label':'Service','image':'https://example.org/service.png'}
        renderer.validate(self.plan)

    def test_scatter_bounds_cannot_silently_drop_points(self):
        panel=next(p for page in self.plan['pages'] for p in page['panels'] if p['kind']=='scatter')
        panel['y_axis']={'title':'Rating','min':4,'max':5}
        with self.assertRaisesRegex(ValueError,'exclude'):renderer.validate(self.plan)

    def test_only_internal_navigation_is_rendered_and_reset_has_an_icon(self):
        result=renderer.render(self.plan)
        self.assertNotIn('<nav aria-label="Preview pages">',result)
        self.assertIn("'data-page-index':i",result)
        self.assertIn("'data-reset-icon':'true'",result)
        self.assertIn("if(plan.pages.length>1)",result)
        self.assertIn("'text-anchor','end'",result)

    def test_legacy_combined_input_never_appends_or_embeds_cards(self):
        self.plan.update(self.options)
        result = renderer.render(self.plan)
        self.assertNotIn('zc-feature-gallery', result)
        self.assertNotIn('configuration_groups', result)

    def test_options_require_deliberate_selection(self):
        for options in [{}, {'configuration_groups': []},
                        {'configuration_groups': [{'visual': 'map'}]},
                        {'configuration_groups': [{'visual': 'map', 'context': {}}]}]:
            with self.subTest(options=options), self.assertRaises(ValueError):
                renderer.render(options, stage='options')

    def test_map_example_cannot_claim_actual_source_locations(self):
        self.plan['pages'][1]['panels'][0]['illustrative'] = False
        with self.assertRaises(ValueError):
            renderer.validate(self.plan)

    def test_context_cannot_override_prerequisites_or_evidence(self):
        context = self.options['configuration_groups'][0]['context']
        context['configurations']['map-reach']['needs'] = []
        with self.assertRaises(ValueError):
            renderer.render(self.options, stage='options')

    def test_independent_groups_wait_for_separate_turns_even_in_same_stage(self):
        self.options['configuration_groups'].append({'visual':'combo','context':{'features':['threshold']}})
        before = copy.deepcopy(self.options)
        with self.assertRaisesRegex(ValueError, 'one configuration decision'):
            renderer.render(self.options, stage='options')
        self.assertEqual(self.options, before)
        # A later turn can render the next decision without repeating the first.
        next_turn = {'configuration_groups': [self.options['configuration_groups'][1]]}
        self.assertIn('"visual": "combo"', renderer.render(next_turn, stage='options'))

    def test_plan_text_cannot_terminate_script(self):
        self.plan['pages'][0]['name'] = '</script><script>alert(1)</script>'
        result = renderer.render(self.plan)
        self.assertNotIn(self.plan['pages'][0]['name'], result)

    def test_cli_stages_and_preservation_of_existing_outputs(self):
        with tempfile.TemporaryDirectory() as task:
            for stage, fixture in [('options', 'example-options.json'), ('wireframe', 'example-plan.json')]:
                dest = Path(task) / (stage + '.html')
                cmd = [sys.executable, '-B', str(ROOT / 'scripts/render-report-plan.py'),
                       '--stage', stage, '--plan', str(ROOT / 'assets/wireframes' / fixture),
                       '--output', str(dest)]
                first = subprocess.run(cmd, capture_output=True, text=True)
                self.assertEqual(first.returncode, 0, first.stderr)
                self.assertEqual(json.loads(first.stdout)['stage'], stage)
                before = dest.read_bytes()
                second = subprocess.run(cmd, capture_output=True, text=True)
                self.assertNotEqual(second.returncode, 0)
                self.assertEqual(dest.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
