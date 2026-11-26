"""Version-scoped Waterfall schemas and label intent; no runtime rendering claims."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'scripts'))
spec = importlib.util.spec_from_file_location('waterfall_validator', ROOT/'scripts/validate-filter-visuals.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)
from preset_styling import put


class WaterfallSchemaTests(unittest.TestCase):
    def setUp(self):
        self.cap = validator.load_snapshots([])['waterfall']
        self.visual = {'objects': copy.deepcopy(json.loads((ROOT/'assets/presets/waterfall-standard.json').read_text())['objects'])}
        put(self.visual['objects'], 'license', lastVersionUsed='v1.12.122.0')
        put(self.visual['objects'], 'changeTotalValueLabels', show1=True, valueLabelPosition1='outsideTop')

    def schema(self):
        findings=[]
        used=validator.check_formatting(self.visual,self.cap,lambda *f:findings.append(f),'waterfall')
        return findings,used

    def styling(self, profile='standard'):
        findings=[]
        validator.check_waterfall_styling(self.visual,lambda *f:findings.append(f),'waterfall',profile)
        return findings

    def test_exact_saved_version_checks_modern_positive_negative_and_total_properties(self):
        for suffix in ('1','4','2'):
            put(self.visual['objects'],'changeTotalValueLabels',**{
                'show'+suffix:True,'valueLabelPosition'+suffix:'outsideTop','fontSize'+suffix:12,
                'fontFamily'+suffix:'Segoe UI','fontStyle'+suffix:'bold','decimals'+suffix:'1'})
        before=copy.deepcopy(self.visual)
        findings,used=self.schema()
        self.assertEqual(findings,[])
        self.assertEqual(len(used),1)
        self.assertEqual(used[0]['sourcePackageVersion'],'1.12.122.0')
        self.assertEqual(self.visual,before)
        self.assertNotIn('changeTotalValueLabels',self.cap['objects'])

    def test_base_version_presets_still_pass_without_supplement(self):
        self.visual['objects'].pop('changeTotalValueLabels')
        self.visual['objects'].pop('license')
        self.assertEqual(self.schema(),([],[]))
        self.assertEqual(self.styling(),[])

    def test_unknown_earlier_later_and_missing_saved_versions_remain_incomplete(self):
        for version in ('v1.12.115.0','v1.12.124.0','unknown',None):
            with self.subTest(version=version):
                self.visual['objects'].pop('license',None)
                if version:put(self.visual['objects'],'license',lastVersionUsed=version)
                findings,used=self.schema()
                self.assertEqual(used,[])
                self.assertTrue(any(level=='incomplete' and 'changeTotalValueLabels' in message for level,_,message in findings))

    def test_different_guid_cannot_use_supplement(self):
        self.cap['visualGuid']+='1'
        self.assertEqual(self.schema()[1],[])
        self.assertTrue(any(f[0]=='incomplete' for f in self.schema()[0]))

    def test_conflicting_saved_versions_cannot_establish_coverage(self):
        self.visual['objects']['license'].append({'properties':{
            'lastVersionUsed':{'expr':{'Literal':{'Value':"'v1.12.124.0'"}}}}})
        self.assertEqual(self.schema()[1],[])
        self.assertTrue(any(f[0]=='incomplete' for f in self.schema()[0]))

    def test_unrelated_unknown_groups_are_still_incomplete(self):
        self.visual['objects']['inventedGroup']=[]
        self.assertTrue(any(f[0]=='incomplete' and 'inventedGroup' in f[2] for f in self.schema()[0]))

    def test_boolean_enum_font_and_unknown_property_errors_are_detected(self):
        original=copy.deepcopy(self.visual)
        for prop,value in [('show1','true'),('valueLabelPosition1','invented'),('fontSize1','large'),
                           ('fontStyle2','heavy'),('displayUnit4','billions'),('invented1',True)]:
            with self.subTest(prop=prop):
                self.visual=copy.deepcopy(original)
                put(self.visual['objects'],'changeTotalValueLabels',**{prop:value})
                self.assertTrue(any(level=='error' and prop in message for level,_,message in self.schema()[0]))

    def test_fill_types_are_checked_for_each_series(self):
        for suffix in ('1','2','4'):
            self.visual['objects']['changeTotalValueLabels'][0]['properties']['fontColor'+suffix]={
                'solid':{'color':{'expr':{'Literal':{'Value':'true'}}}}}
        findings,_=self.schema()
        self.assertEqual(sum(level=='error' and 'fontColor' in message for level,_,message in findings),3)

    def test_intended_visible_outside_top_labels_pass_both_schema_and_profile(self):
        self.assertEqual(self.schema()[0],[])
        self.assertEqual(self.styling(),[])

    def test_valid_schema_does_not_accept_hidden_or_repositioned_default_labels(self):
        self.visual['objects'].pop('series1')
        self.visual['objects'].pop('seriesValueLabels1')
        put(self.visual['objects'],'changeTotalValueLabels',show1=False,valueLabelPosition1='insideCenter')
        self.assertEqual(self.schema()[0],[])
        findings=self.styling()
        self.assertEqual(len(findings),2)
        self.assertTrue(all(level=='warning' and 'standard styling' in message for level,_,message in findings))

    def test_conflicting_old_and_new_label_formats_warn_without_profile(self):
        put(self.visual['objects'],'changeTotalValueLabels',show1=False,valueLabelPosition1='insideCenter')
        findings=self.styling(None)
        self.assertEqual(len(findings),2)
        self.assertTrue(all('settings conflict' in f[2] for f in findings))

    def test_negative_and_total_label_choices_are_not_forced_to_positive_defaults(self):
        put(self.visual['objects'],'changeTotalValueLabels',show2=False,show4=True,
            valueLabelPosition2='insideCenter',valueLabelPosition4='outsideBottom')
        self.assertEqual(self.schema()[0],[])
        self.assertEqual(self.styling(),[])

    def test_exact_number_format_covers_axis_and_all_three_label_classes(self):
        put(self.visual['objects'],'valueAxis1',displayUnit='',valueDecimal='0')
        for suffix in ('1','2','4'):
            put(self.visual['objects'],'seriesValueLabels'+suffix,displayUnit='',decimals='0')
            put(self.visual['objects'],'changeTotalValueLabels',**{'displayUnit'+suffix:'','decimals'+suffix:'0'})
        self.assertEqual(self.schema()[0],[])
        self.assertEqual(self.styling(),[])

    def test_number_format_conflicts_warn_for_positive_negative_and_total(self):
        for suffix in ('1','2','4'):
            put(self.visual['objects'],'seriesValueLabels'+suffix,displayUnit='',decimals='0')
            put(self.visual['objects'],'changeTotalValueLabels',**{'displayUnit'+suffix:'K','decimals'+suffix:'1'})
        self.assertEqual(self.schema()[0],[])
        findings=self.styling(None)
        self.assertEqual(len(findings),6)
        for suffix in ('1','2','4'):
            self.assertTrue(any('displayUnit'+suffix in f[2] for f in findings))
            self.assertTrue(any('decimals'+suffix in f[2] for f in findings))

    def test_fractional_scaled_formats_are_not_rejected_as_styling_regressions(self):
        for suffix in ('1','2','4'):
            put(self.visual['objects'],'seriesValueLabels'+suffix,displayUnit='K',decimals='2')
            put(self.visual['objects'],'changeTotalValueLabels',**{'displayUnit'+suffix:'K','decimals'+suffix:'2'})
        put(self.visual['objects'],'valueAxis1',displayUnit='K',valueDecimal='2')
        self.assertEqual(self.schema()[0],[])
        self.assertEqual(self.styling(),[])

    def test_numeric_zero_cannot_replace_string_precision_enum(self):
        put(self.visual['objects'],'changeTotalValueLabels',decimals2=0)
        put(self.visual['objects'],'valueAxis1',valueDecimal=0)
        findings,_=self.schema()
        for prop in ('decimals2','valueDecimal'):
            self.assertTrue(any(level=='error' and prop in message for level,_,message in findings))

    def test_saved_combined_format_does_not_require_readding_deprecated_properties(self):
        for suffix in ('1','2','4'):
            self.visual['objects']['seriesValueLabels'+suffix]=[{'properties':{}}]
            put(self.visual['objects'],'changeTotalValueLabels',**{'displayUnit'+suffix:'','decimals'+suffix:'0'})
        self.visual['objects']['series1']=[{'properties':{}}]
        before=copy.deepcopy(self.visual)
        self.assertEqual(self.schema()[0],[])
        self.assertEqual(self.styling(),[])
        self.assertEqual(self.visual,before)


if __name__=='__main__':unittest.main()
