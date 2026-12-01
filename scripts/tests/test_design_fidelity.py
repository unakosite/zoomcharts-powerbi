import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
spec=importlib.util.spec_from_file_location('design',ROOT/'scripts/review-design.py')
design=importlib.util.module_from_spec(spec);spec.loader.exec_module(design)


class DesignFidelityTests(unittest.TestCase):
    def test_legend_review_flags_collision_and_cross_chart_inconsistency(self):
        def chart(name,position,breadcrumb):
            return {'name':name,'visual':{'visualType':'ZoomChartsExample','objects':{
                'legend':[{'properties':{'show':{'expr':{'Literal':{'Value':'true'}}},'position':{'expr':{'Literal':{'Value':"'"+position+"'"}}}}}],
                'breadcrumb':[{'properties':{'show':{'expr':{'Literal':{'Value':str(breadcrumb).lower()}}}}}]}}}
        rows=[chart('mix','top',True),chart('sales','bottom',False)];before=copy.deepcopy(rows);found=[]
        design.legend_coordination(rows,lambda *x:found.append(x))
        self.assertEqual({x[1] for x in found},{'BREADCRUMB_LEGEND_POSITION','PAGE_LEGEND_INCONSISTENT'})
        rows[0]['visual']['objects']['legend'][0]['properties']['position']['expr']['Literal']['Value']="'bottom'"
        found=[];design.legend_coordination(rows,lambda *x:found.append(x));self.assertEqual(found,[])
        self.assertNotEqual(rows,before)

    def test_external_header_clearance_including_nonoverlapping_controls(self):
        page = {'name': 'sales', 'width': 1920, 'height': 1080}
        def visual(name, kind, x, y, w, h):
            return {'name': name, 'position': dict(x=x, y=y, width=w, height=h),
                    'visual': {'visualType': kind}}
        slicer = visual('period', 'slicer', 500, 60, 200, 80)
        kpi = visual('sales', 'cardVisual', 500, 148, 200, 150)
        product = visual('product', 'slicer', 800, 64, 200, 80)
        reset = visual('reset', 'actionButton', 800, 16, 200, 48)
        reset['visual']['objects'] = {'text': [{'properties': {'text': {'expr': {'Literal': {'Value': "'Reset Filters'"}}}}}]}
        rows = [slicer, kpi, product, reset]
        before = copy.deepcopy(rows)
        found = []
        def emit(*args): found.append(args)
        design.control_clearance(rows, page, 12, emit)
        self.assertEqual(len(found), 2)  # 8-unit KPI gap and touching Reset/slicer.
        self.assertTrue(all(f[1] == 'HEADER_CONTROL_CLEARANCE' for f in found))
        self.assertEqual(rows, before)
        reset['position']['y'] = 30
        found.clear(); design.control_clearance(rows, page, 12, emit)
        self.assertIn('HEADER_CONTROL_OVERLAP', [f[1] for f in found])
        reset['position']['y'] = 0
        kpi['position']['y'] = 164
        found.clear(); design.control_clearance(rows, page, 12, emit)
        self.assertEqual(found, [])
        # A caller's intended smaller gap is honored; touching is not overlap.
        kpi['position']['y'] = 148
        found.clear(); design.control_clearance(rows, page, 8, emit)
        self.assertEqual(found, [])

    def test_composite_kpi_surface_clearance_instead_of_only_value_bounds(self):
        page = {'name': 'sales', 'width': 1920, 'height': 1080}
        def v(name, kind, y, h, w=200):
            return {'name': name, 'position': dict(x=500, y=y, width=w, height=h), 'visual': {'visualType': kind}}
        rows = [v('period', 'slicer', 60, 80), v('value', 'cardVisual', 180, 40),
                v('card-surface', 'shape', 148, 150), v('page-background', 'shape', 0, 1080, 1920)]
        found = []
        design.control_clearance(rows, page, 12, lambda *args: found.append(args))
        self.assertEqual(len(found), 1)
        self.assertIn('card-surface', found[0][2])
        self.assertNotIn('page-background', found[0][2])

    def test_control_gap_rejects_invalid_values(self):
        for value in (-1, float('nan'), float('inf'), True, '12'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                design.review(control_gap=value)

    def test_sparse_overview_and_dominant_supporting_regions(self):
        plan={'width':1920,'height':1080,'pages':[{'name':'Overview','panels':[
            {'kind':'time','title':'Demand','x':32,'y':500,'w':1100,'h':500,'data':[{'value':1}]*6},
            {'kind':'bar','title':'Service','x':1150,'y':500,'w':700,'h':500,'data':[{'value':1}]*7},
            {'kind':'kpi','title':'Requests','x':32,'y':250,'w':1800,'h':200}]}]}
        codes={f['code'] for f in design.review(plan)['findings']}
        self.assertTrue({'SPARSE_OVERVIEW','OVERSIZED_SPARSE_PANEL','DOMINANT_KPI_BAND','LARGE_HEADER_BAND'} <= codes)
        page=plan['pages'][0]
        page['purpose']='detail'
        page['composition_reason']='Detailed comparison needs simultaneous controls'
        page['panels'][0]['space_reason']='Required detailed comparison'
        page['panels'][2].update(w=300,h=100,y=100)
        codes={f['code'] for f in design.review(plan)['findings']}
        self.assertFalse({'SPARSE_OVERVIEW','OVERSIZED_SPARSE_PANEL','DOMINANT_KPI_BAND','LARGE_HEADER_BAND'} & codes)

    def test_reset_on_slicer_row_without_icon_is_flagged(self):
        with tempfile.TemporaryDirectory() as task:
            folder=Path(task)/'definition/pages/a';(folder/'visuals/reset').mkdir(parents=True)
            (folder/'page.json').write_text(json.dumps({'name':'a','width':1920,'height':1080}),encoding='utf-8')
            v={'name':'reset','position':{'x':1500,'y':150,'width':200,'height':48},'visual':{'visualType':'actionButton','objects':{'text':[{'properties':{'text':{'expr':{'Literal':{'Value':"'Reset'"}}}}}]}}}
            p=folder/'visuals/reset/visual.json';p.write_text(json.dumps(v),encoding='utf-8')
            self.assertEqual({f['code'] for f in design.review(report=task)['findings']},{'RESET_NOT_IN_HEADER','RESET_ICON_UNVERIFIED','RESET_LABEL_REVIEW'})
            v['position'].update(x=1688,y=16)
            v['visual']['objects']['text'][0]['properties']['text']['expr']['Literal']['Value']="'Reset Filters'"
            v['visual']['objects']['icon']=[{'properties':{'show':{'expr':{'Literal':{'Value':'true'}}},'shapeType':{'expr':{'Literal':{'Value':"'reset'"}}}}}]
            p.write_text(json.dumps(v),encoding='utf-8')
            self.assertEqual(design.review(report=task)['findings'],[])

    def test_missing_report_is_not_a_pass(self):
        with tempfile.TemporaryDirectory() as task:
            with self.assertRaises(ValueError):design.review(report=task)

    def setUp(self):
        self.plan={'width':1920,'height':1080,'pages':[{'name':'Locations','panels':[
            {'id':'map','kind':'map','configuration':'reach','title':'Locations','w':1100}]}],
            'selected_configurations':[{'id':'choice','choice':'Nodes with source reach','panel_ids':['map'],'required_features':['reach']}]}

    def test_radius_omission_fails_even_when_panel_exists(self):
        self.assertEqual(design.review(self.plan)['errors'],0)
        self.plan['pages'][0]['panels'][0]['configuration']='nodes'
        self.assertEqual(design.review(self.plan)['errors'],1)

    def test_wide_bar_is_reviewable_default_not_hard_error(self):
        panel=self.plan['pages'][0]['panels'][0]
        panel.update(kind='bar',w=1000)
        self.assertEqual(design.review(self.plan)['warnings'],1)
        panel['width_reason']='Long category labels and simultaneous actual/reference comparison'
        self.assertEqual(design.review(self.plan)['warnings'],0)

    def test_declared_selection_is_checked_against_real_pbir(self):
        with tempfile.TemporaryDirectory() as task:
            folder=Path(task)/'definition/pages/a';(folder/'visuals/map').mkdir(parents=True)
            (folder/'page.json').write_text(json.dumps({'name':'a','width':1920,'height':1080}),encoding='utf-8')
            visual={'name':'map','position':{'x':0,'y':120,'width':1000,'height':800},'visual':{
                'visualType':'ZoomChartsDrillDownMap','query':{'queryState':{'nodeReachRadius':{'projections':[{}]}}},
                'objects':{'shapeLayer1':[{'properties':{'show':{'expr':{'Literal':{'Value':'true'}}}}}]}}}
            path=folder/'visuals/map/visual.json';path.write_text(json.dumps(visual),encoding='utf-8')
            self.plan['selected_configurations'][0]['runtime_checks']=[{'visual_id':'map','roles':['nodeReachRadius'],
                'settings':[{'object':'shapeLayer1','property':'show','literal':'true'}]}]
            self.assertEqual(design.review(self.plan,task)['errors'],0)
            visual['visual']['query']['queryState'].clear();path.write_text(json.dumps(visual),encoding='utf-8')
            self.assertEqual(design.review(self.plan,task)['errors'],1)

    def test_horizontal_navigation_below_title_warns_but_side_rail_does_not(self):
        with tempfile.TemporaryDirectory() as task:
            folder=Path(task)/'definition/pages/a';folder.mkdir(parents=True)
            (folder/'page.json').write_text(json.dumps({'name':'a','width':1920,'height':1080}),encoding='utf-8')
            for name,kind,pos in [('nav','pageNavigator',{'x':0,'y':80,'width':600,'height':40}),('title','textbox',{'x':0,'y':0,'width':600,'height':60})]:
                path=folder/'visuals'/name;path.mkdir(parents=True)
                (path/'visual.json').write_text(json.dumps({'name':name,'position':pos,'visual':{'visualType':kind}}),encoding='utf-8')
            self.assertEqual(design.review(report=task)['warnings'],1)
            path=folder/'visuals/nav/visual.json';v=design.read(path);v['position'].update(width=180,height=900,y=0);path.write_text(json.dumps(v),encoding='utf-8')
            self.assertEqual(design.review(report=task)['warnings'],0)


if __name__=='__main__':unittest.main()
