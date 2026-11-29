"""Behavioral regressions from report authoring; no live Power BI writes."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from preset_styling import resolve_preset, merge_objects, put, setting
from donut_checks import check_slice_labels

def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts'/file)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result

cards=module('required_cards','render-feature-cards.py')
plans=module('required_plans','render-report-plan.py')
design=module('required_design','review-design.py')

def read(relative):return json.loads((ROOT/relative).read_text(encoding='utf-8-sig'))
def findings(body):
    out=[];check_slice_labels(body,'test',lambda level,where,text:out.append((level,text)));return out

class RequiredBehaviorTests(unittest.TestCase):
    def test_explicit_legend_is_a_complete_nonduplicating_treatment(self):
        for slug in ('donut','pie'):
            preset=read(f'assets/presets/{slug}-standard.json');source=read(f'assets/examples/{slug}/binding-template.json')
            before=copy.deepcopy((preset,source))
            result=resolve_preset(preset,source,legend='show')
            for objects in (result['objects'],preset['conditionalProfiles']['legend']['objects']):
                merged=copy.deepcopy(preset['objects']);merge_objects(merged,objects)
                self.assertIs(setting(merged,'legend','show'),True)
                self.assertEqual(setting(merged,'legend','displayMode'),'inline')
                self.assertEqual(setting(merged,'legend','position'),'top')
                self.assertIs(setting(merged,'labels','enableDataNameLabel'),False)
                self.assertIs(setting(merged,'labels','enableValueLabel'),True)
                self.assertIs(setting(merged,'labels','enablePercentLabel'),True)
                self.assertEqual(findings({'objects':merged}),[])
            hidden=resolve_preset(preset,source,legend='hide')['objects']
            self.assertIs(setting(hidden,'legend','show'),False)
            self.assertIs(setting(hidden,'labels','enableDataNameLabel'),True)
            self.assertEqual((preset,source),before)

    def test_saved_global_and_member_overrides_cannot_silently_restore_duplication(self):
        p=read('assets/presets/donut-standard.json');v=read('assets/examples/donut/binding-template.json')
        body={'objects':resolve_preset(p,v,legend='show')['objects']}
        for scoped in (False,True):
            bad=copy.deepcopy(body)
            if scoped:bad['objects']['labels'].append({'selector':{'data':[{'dataViewWildcard':{'matchingOption':1}}]},'properties':{'enableDataNameLabel':{'expr':{'Literal':{'Value':'true'}}}}})
            else:put(bad['objects'],'labels',enableDataNameLabel=True)
            self.assertTrue(any(level=='error' and 'duplicat' in text for level,text in findings(bad)))
        bad=copy.deepcopy(body);put(bad['objects'],'legend',displayMode='popup')
        self.assertTrue(any(level=='error' and 'inline' in text for level,text in findings(bad)))
        bad=copy.deepcopy(body);put(bad['objects'],'legend',position='left')
        self.assertTrue(any(level=='error' and 'side position' in text for level,text in findings(bad)))
        bad=copy.deepcopy(body);put(bad['objects'],'legend',show=False)
        self.assertTrue(any(level=='error' and 'neither' in text for level,text in findings(bad)))
        bad=copy.deepcopy(body)
        put(bad['objects'],'legend',displayMode='inline');put(bad['objects'],'labels',enablePercentLabel=False)
        self.assertTrue(any(level=='error' and 'percentage' in text for level,text in findings(bad)))

    def test_duplicate_names_fail_report_design_review_despite_valid_geometry(self):
        p=read('assets/presets/donut-standard.json');v=read('assets/examples/donut/binding-template.json')
        body=copy.deepcopy(v);body['visualType']=p['visualType'];body['objects']=resolve_preset(p,v,legend='show')['objects']
        put(body['objects'],'labels',enableDataNameLabel=True)
        with tempfile.TemporaryDirectory() as task:
            page=Path(task)/'definition/pages/a';folder=page/'visuals/d';folder.mkdir(parents=True)
            (page/'page.json').write_text(json.dumps({'name':'a','width':1920,'height':1080}))
            (folder/'visual.json').write_text(json.dumps({'name':'d','position':{'x':30,'y':300,'width':600,'height':400},'visual':body}))
            self.assertGreater(design.review(report=task)['errors'],0)

    def test_graph_choices_progress_without_mixing_or_replaying_settled_choices(self):
        context={'available_data':['edges','entity_id','actual','categories']}
        first=cards.select_features('graph',context)
        self.assertEqual({x['decision_stage'] for x in first},{'setup'})
        self.assertIn('graph-group-images',{x['id'] for x in first})
        context['category_options_settled']=True
        second=cards.select_features('graph',context)
        self.assertEqual({x['id'] for x in second},{'graph-full','graph-focus'})
        context.update(graph_scope_settled=True,graph_layout_choice_needed=True)
        third=cards.select_features('graph',context)
        self.assertEqual({x['decision_stage'] for x in third},{'layout'})
        self.assertEqual(len(third),3)
        context['graph_layout_settled']=True
        with self.assertRaises(ValueError):cards.select_features('graph',context)
        with self.assertRaises(ValueError):cards.select_features('graph',{'features':['graph-group-images','graph-focus']})
        with self.assertRaises(ValueError):plans.render({'configuration_groups':[
            {'visual':'graph','context':{'features':['graph-group-images'],'category_options_settled':True,'graph_scope_settled':True}},
            {'visual':'graph','context':{'features':['graph-focus']}}]},stage='options')

    def test_domain_card_context_is_safe_data_and_embedded_images_only(self):
        context={'features':['graph-group-images'],'category_options_settled':True,'graph_scope_settled':True,
                 'preview_data':{'graph_group_labels':['Sites','Subcontractors'],'graph_node_labels':['A','B','C','D','E','</script>']}}
        result=cards.render('graph',context)
        self.assertIn('Subcontractors',result)
        self.assertEqual(result.count('</script>'),1)
        context['preview_data']['graph_images']=['file:///private.png']*2
        with self.assertRaises(ValueError):cards.render('graph',context)

    def test_failed_observation_blocks_acceptance_and_pass_requires_evidence(self):
        self.assertEqual(design.review(acceptance={'checks':[{'id':'reset-hover','status':'failed','note':'Icon overlaps label'}]})['errors'],1)
        self.assertEqual(design.review(acceptance={'checks':[{'id':'drill','status':'unverified'}]})['warnings'],1)
        self.assertEqual(design.review(acceptance={'checks':[{'id':'render','status':'passed'}]})['errors'],1)
        self.assertEqual(design.review(acceptance={'checks':[{'id':'render','status':'passed','evidence':'Saved page reviewed at intended size'}]})['errors'],0)

if __name__=='__main__':unittest.main()
