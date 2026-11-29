"""Synthetic skill/helper checks; these do not establish live Power BI behavior."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'scripts'))
from graph_filter_checks import check_link_scope
from bookmark_state import visual_state
import donut_checks

def module(name, filename):
    spec=importlib.util.spec_from_file_location(name, ROOT/'scripts'/filename)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result

cards=module('relationship_cards','render-feature-cards.py')
plans=module('relationship_plans','render-report-plan.py')
design=module('relationship_design','review-design.py')
validator=module('relationship_validator','validate-filter-visuals.py')

def expr(raw):return {'expr':{'Literal':{'Value':raw}}}
def settings(**kwargs):return [{'properties':{key:expr(value) for key,value in kwargs.items()}}]


class RelationshipSafeguardsTests(unittest.TestCase):
    def test_dimension_scope_rejects_zero_filled_rows_wrong_ids_and_changed_endpoints(self):
        links=[dict(id='1',source='A',target='X'),dict(id='2',source='A',target='Y'),dict(id='3',source='B',target='Z')]
        original=copy.deepcopy(links)
        self.assertTrue(check_link_scope(links, links)['passed'])
        self.assertTrue(check_link_scope(links, links[:2], ['A'])['passed'])
        self.assertEqual(check_link_scope(links, links[:2], ['A'])['expected_connected_nodes'],3)
        self.assertEqual(check_link_scope(links, links, ['A'])['unexpected_ids'],['3'])
        self.assertFalse(check_link_scope(links, [links[0],links[2]], ['A'])['passed'])
        changed=copy.deepcopy(links[:2]);changed[1]['target']='Z'
        self.assertEqual(check_link_scope(links,changed,['A'])['changed_endpoints'],['2'])
        self.assertTrue(check_link_scope(links, [], ['ISOLATED'])['passed'])
        self.assertEqual(check_link_scope(links, [], [])['expected_links'],0)
        with self.assertRaises(ValueError):check_link_scope(links,links+[links[0]])
        self.assertEqual(links,original)

    def test_both_reset_sort_directions_and_parameter_projections_survive(self):
        measure={'Measure':{'Expression':{'SourceRef':{'Entity':'Sites'}},'Property':'Connections'}}
        for direction,expected in [('Descending',2),('Ascending',1)]:
            visual={'query':{'queryState':{'Values':{'projections':[{'field':measure}]}},
                             'sortDefinition':{'sort':[{'field':measure,'direction':direction}]}}}
            result=visual_state(visual)
            self.assertEqual(result['singleVisual']['orderBy'],[{'Expression':measure,'Direction':expected}])
            self.assertEqual(result['singleVisual']['activeProjections']['Values'],[measure])

    def test_graph_cards_preserve_unresolved_scope_and_group_images_without_images(self):
        context={'features':['graph-full'],'available_data':['edges','entity_id','actual','categories']}
        chosen=cards.select_features('graph',context,limit=1)
        self.assertEqual([f['id'] for f in chosen],['graph-full','graph-focus'])
        setup=cards.select_features('graph',dict(context,features=[],decision_stage='setup'))
        self.assertEqual([f['id'] for f in setup],['graph-group-colors','graph-group-shapes','graph-group-images'])
        self.assertEqual(setup[-1]['missing'],['images'])
        self.assertEqual(context['features'],['graph-full'])
        context.update(graph_scope_settled=True,category_options_settled=True)
        self.assertEqual([f['id'] for f in cards.select_features('graph',context)],['graph-full'])
        with self.assertRaises(ValueError):cards.select_features('graph',{'graph_scope_settled':True,'category_options_settled':True})
        self.assertEqual({f['id'] for f in cards.select_features('graph')},{'graph-full','graph-focus'})
        for value in ('yes',1,None):
            with self.assertRaises(ValueError):cards.select_features('graph',{'graph_scope_settled':value})
        html=cards.render('graph',{'features':['graph-group-images'],'category_options_settled':True,'graph_scope_settled':True})
        self.assertIn('data:image/png;base64,',html)
        self.assertNotIn('__FEATURE_CARD_DATA__',html)

    def test_graph_wireframe_keeps_common_shapes_and_rejects_invalid_edges(self):
        plan=json.loads((ROOT/'assets/wireframes/example-graph-plan.json').read_text())
        self.assertIs(plans.validate(plan),plan)
        self.assertEqual({n.get('shape','circle') for n in plan['pages'][0]['panels'][0]['nodes']},{'circle'})
        self.assertIn('data-graph-link',plans.render(plan))
        for mutation in ('endpoint','duplicate','position','image'):
            bad=copy.deepcopy(plan);panel=bad['pages'][0]['panels'][0]
            if mutation=='endpoint':panel['links'][0]['target']='missing'
            elif mutation=='duplicate':panel['nodes'][1]['id']='A'
            elif mutation=='position':panel['nodes'][0]['x']=float('nan')
            else:panel['nodes'][0]['image']='javascript:alert(1)'
            with self.assertRaises(ValueError):plans.validate(bad)

    def test_donut_gradients_match_supported_bar_settings_and_legends_inline(self):
        expected={'opacity':'100L','gradientStep':'30L','baseColorLightnessAdjustment':'49L','baseColorHueAdjustment':'52L','baseColorSaturationAdjustment':'50L'}
        for slug in ('donut','pie','combo','combo-bar'):
            preset=json.loads((ROOT/f'assets/presets/{slug}-standard.json').read_text())
            props=preset['objects']['fillSettings'][0]['properties']
            for key,value in expected.items():self.assertEqual(props[key],expr(value))
            self.assertEqual(preset['conditionalProfiles']['legend']['objects']['legend'][0]['properties']['displayMode'],expr("'inline'"))
            if slug in ('donut','pie'):self.assertNotIn('gradientMode',props)

    def test_legend_cannot_replace_donut_slice_values_and_percentages(self):
        visual={'objects':{'labels':settings(show='true',enableValueLabel='true',enablePercentLabel='true'),
                           'legend':settings(show='true',displayMode="'inline'")}}
        def findings(v):
            result=[];donut_checks.check_slice_labels(v,'test',lambda level,path,message:result.append((level,message)));return result
        self.assertEqual(findings(visual),[])
        for key in ('show','enableValueLabel','enablePercentLabel'):
            bad=copy.deepcopy(visual);bad['objects']['labels'][0]['properties'][key]=expr('false')
            self.assertTrue(any(level=='error' for level,_ in findings(bad)))
        bad=copy.deepcopy(visual);bad['objects']['legend']=settings(show='true',displayMode="'popup'")
        self.assertTrue(any('inline' in text for _,text in findings(bad)))

    def test_inline_legend_policy_for_every_declaring_product(self):
        for cap in validator.load_snapshots([]).values():
            options=cap.get('objects',{}).get('legend',{}).get('displayMode',{}).get('type',{}).get('enumeration',[])
            if not any(option.get('value')=='inline' for option in options):continue
            preset=json.loads((ROOT/f"assets/presets/{cap['visualId']}-standard.json").read_text())
            self.assertEqual(preset['conditionalProfiles']['legend']['objects']['legend'][0]['properties']['displayMode'],expr("'inline'"))

    def test_only_observed_donut_enum_encodings_are_normalized_with_warning(self):
        cap=validator.load_snapshots([])['donut']
        for (group,prop),(raw,value) in donut_checks.OBSERVED_INSIDE_ENUMS.items():
            objects={group:settings(**{prop:raw})};original=copy.deepcopy(objects);findings=[]
            validator.check_formatting({'objects':objects},cap,lambda *args:findings.append(args),'test')
            self.assertEqual([item[0] for item in findings],['warning'])
            self.assertEqual(objects,original)
            for bad in ('99D',raw.replace('D','L'),raw[:-1]+'.5D'):
                findings=[];validator.check_formatting({'objects':{group:settings(**{prop:bad})}},cap,lambda *args:findings.append(args),'test')
                self.assertIn('error',[item[0] for item in findings])
            restricted=copy.deepcopy(cap);restricted['objects'][group][prop]['type']['enumeration']=[{'value':'99'}]
            findings=[];validator.check_formatting({'objects':objects},restricted,lambda *args:findings.append(args),'test')
            self.assertIn('error',[item[0] for item in findings])
            numeric_metadata=copy.deepcopy(cap);numeric_metadata['objects'][group][prop]['type']['enumeration']=[{'value':int(value)}]
            findings=[];validator.check_formatting({'objects':objects},numeric_metadata,lambda *args:findings.append(args),'test')
            self.assertEqual(findings,[],'Use newer numeric metadata directly; do not force a legacy string alias')

    def test_repeated_measure_or_category_needs_switch_or_simultaneous_reason(self):
        a=dict(id='a',kind='bar',title='Value by region',x=20,y=150,w=350,h=250,analysis={'measure_ids':['Value'],'category_ids':['Region']})
        b=dict(id='b',kind='bar',title='Other analysis',x=400,y=150,w=350,h=250)
        for identity in ({'measure_ids':['Value'],'category_ids':['Trade']},{'measure_ids':['Count'],'category_ids':['Region']}):
            b['analysis']=identity;plan={'width':1280,'height':720,'pages':[{'name':'Overview','purpose':'detail','panels':[a,b]}]}
            self.assertIn('REPEATED_ANALYSIS',{f['code'] for f in design.review(plan)['findings']})
            b['simultaneous_comparison_reason']='Compare the two views side by side for this decision'
            self.assertNotIn('REPEATED_ANALYSIS',{f['code'] for f in design.review(plan)['findings']})
            del b['simultaneous_comparison_reason']


if __name__=='__main__':unittest.main()
