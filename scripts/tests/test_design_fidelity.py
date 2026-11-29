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
