"""Behavioral regressions for intended preset styling beyond schema validity."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from preset_styling import resolve_preset, setting, put
spec=importlib.util.spec_from_file_location('styling_validator',ROOT/'scripts/validate-presets.py')
checks=importlib.util.module_from_spec(spec);spec.loader.exec_module(checks)

def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))

def preset(slug):return read(f'assets/presets/{slug}-standard.json')
def visual(slug):return read(f'assets/examples/{slug}/binding-template.json')
def intent(data,slug):return checks.validate_intent(data,read(f'references/capabilities/{slug}.json'),read(f'references/defaults/{slug}.json'))
def schema(data,slug):return checks.validate_preset(data,read(f'references/capabilities/{slug}.json'))

class StylingTests(unittest.TestCase):
    def test_incoming_breadcrumbs_move_shown_legend_below_without_mutation(self):
        source=visual('donut');put(source.get('visual',source).setdefault('objects',{}),'breadcrumb',show=True)
        before=copy.deepcopy(source)
        resolved=resolve_preset(preset('donut'),source,legend='show')
        self.assertTrue(setting(resolved['objects'],'breadcrumb','show'))
        self.assertEqual(setting(resolved['objects'],'legend','position'),'bottom')
        self.assertEqual(source,before)

    def test_stacked_corners_are_outer_only_for_categories_and_multiple_measures(self):
        for slug in ('combo','combo-bar','timeline'):
            for split in ('category','measures'):
                source=visual(slug)
                role='Legend' if split=='category' else 'Values2'
                source['query']['queryState'][role]=copy.deepcopy(source['query']['queryState']['Values1'])
                before=copy.deepcopy(source)
                resolved=resolve_preset(preset(slug),source,profile='stacked')
                o=resolved['objects']
                self.assertEqual(setting(o,'stacks','columnStackRadius'),8)
                self.assertEqual(setting(o,'seriesDefault','cornerRadius'),0)
                for bound in resolved['resolution']['boundComparableSeries']:
                    n=bound.removeprefix('Values')
                    self.assertEqual(setting(o,'series'+n,'cornerRadius'),0)
                    self.assertEqual(setting(o,'seriesDefault','cornerRadius'+n),0)
                self.assertEqual(schema(resolved,slug),[])
                self.assertEqual(source,before)
                plain=resolve_preset(preset(slug),visual(slug))['objects']
                self.assertEqual(setting(plain,'series1','cornerRadius'),8)

    def test_bound_radius_survives_normalized_slot_precedence(self):
        for slug in ('combo','combo-bar','timeline'):
            source=visual(slug)
            put(source.setdefault('objects',{}),'seriesDefault',cornerRadius1=0)
            resolved=resolve_preset(preset(slug),source)
            objects=resolved['objects']
            self.assertEqual(setting(objects,'series1','cornerRadius'),8)
            self.assertEqual(setting(objects,'seriesDefault','cornerRadius1'),8)
            # Simulate Desktop retaining the normalized slot, dropping direct series.
            del objects['series1']
            self.assertEqual(setting(objects,'seriesDefault','cornerRadius1'),8)
            self.assertEqual(schema(resolved,slug),[])
        direct=resolve_preset(preset('timeseries'),visual('timeseries'))
        self.assertNotIn('seriesDefault',direct['objects'])
        self.assertEqual(setting(direct['objects'],'series1','cornerRadius'),8)
        self.assertEqual(schema(direct,'timeseries'),[])

    def test_column_bar_profile_uses_product_ui_direction_and_effective_radius(self):
        for slug in ('combo','combo-bar','timeline','timeseries','waterfall'):
            data=preset(slug);cap=read(f'references/capabilities/{slug}.json');o=data['objects']
            ui=next(e['displayName'] for e in cap['objects']['fillSettings']['gradientMode']['type']['enumeration'] if e['value']==setting(o,'fillSettings','gradientMode'))
            self.assertEqual(ui,'Horizontal' if slug=='combo-bar' else 'Vertical')
            for prop,value in [('opacity',100),('gradientStep',30),('baseColorLightnessAdjustment',49),('baseColorHueAdjustment',52),('baseColorSaturationAdjustment',50)]:
                self.assertEqual(setting(o,'fillSettings',prop),value)
            self.assertEqual(setting(o,'seriesDefault' if 'seriesDefault' in o else 'series1','cornerRadius'),8)
            self.assertEqual(schema(data,slug),[])
            put(o,'fillSettings',opacity=0)
            self.assertTrue(any('opacity' in f['path'] for f in intent(data,slug)))

    def test_area_fill_is_separate_from_opaque_column_endpoints(self):
        for slug in ('timeline','timeseries'):
            area=resolve_preset(preset(slug),visual(slug))['objects']
            columns=resolve_preset(preset(slug),visual(slug),series_treatment='columns')['objects']
            self.assertEqual(setting(area,'fillSettings','opacity'),0)
            self.assertEqual(setting(area,'fillSettings','baseColorHueAdjustment'),50)
            self.assertEqual(setting(columns,'fillSettings','opacity'),100)
            self.assertEqual(setting(columns,'series1','cornerRadius'),8)

    def test_scatter_id_grain_defaults_uniform_but_group_and_manual_colors_survive(self):
        source=visual('scatter');data=preset('scatter')
        self.assertEqual(setting(resolve_preset(data,source)['objects'],'nodes','colorMode'),'fixed')
        for role in ('legend','nodeSettingsCategory','nodeColor'):
            grouped=copy.deepcopy(source);grouped['query']['queryState'][role]=copy.deepcopy(next(iter(source['query']['queryState'].values())))
            self.assertIsNone(setting(resolve_preset(data,grouped)['objects'],'nodes','colorMode'))
        source['objects']={};put(source['objects'],'nodes',colorMode='dynamic')
        result=resolve_preset(data,source)
        self.assertIsNone(setting(result['objects'],'nodes','colorMode'))
        self.assertEqual(setting(source['objects'],'nodes','colorMode'),'dynamic')

    def test_single_series_area_matches_direct_and_normalized_type_and_color(self):
        for slug in ('timeline','timeseries','line'):
            with self.subTest(slug=slug):
                data=preset(slug);source=visual(slug);before=copy.deepcopy((data,source))
                resolved=resolve_preset(data,source,series_color='#167F7A');objects=resolved['objects']
                self.assertEqual(setting(objects,'series1','type'),'area')
                self.assertEqual(setting(objects,'fillSettings','gradient'),'derived')
                self.assertEqual(objects['series1'][0]['properties']['lineColor'],objects['series1'][0]['properties']['fillColor'])
                if slug!='timeseries':
                    self.assertEqual(setting(objects,'seriesDefault','type1'),'area')
                    self.assertEqual(setting(objects,'seriesDefault','type'),'area')
                self.assertEqual(schema(resolved,slug),[])
                self.assertEqual((data,source),before)

    def test_area_default_preserves_columns_split_and_multiple_series(self):
        source=visual('timeline');source['objects']={};put(source['objects'],'series1',type='columns')
        self.assertEqual(resolve_preset(preset('timeline'),source)['resolution']['seriesTreatment'],'columns')
        source=visual('timeline')
        source['query']['queryState']['Values25']=copy.deepcopy(source['query']['queryState']['Values1'])
        self.assertIsNone(resolve_preset(preset('timeline'),source,label_series='all')['resolution']['seriesTreatment'])
        del source['query']['queryState']['Values25']
        source['query']['queryState']['Legend']=copy.deepcopy(source['query']['queryState']['Category'])
        self.assertIsNone(resolve_preset(preset('timeline'),source)['resolution']['seriesTreatment'])
        preserved=resolve_preset(preset('timeline'),visual('timeline'),series_treatment='preserve')
        self.assertEqual(preserved['resolution']['seriesTreatment'],'columns')

    def test_supported_gradients_and_unsupported_products_are_not_conflated(self):
        for slug in ('combo','combo-bar','donut','pie','line','timeline','timeseries','network','waterfall'):
            self.assertEqual(setting(preset(slug)['objects'],'fillSettings','gradient'),'derived')
        for slug in ('map','shape-map'):
            self.assertEqual(setting(preset(slug)['objects'],'nodes','pieFillMode'),'derived')
        for slug in ('scatter','bubble','graph'):
            self.assertNotIn('fillSettings',preset(slug)['objects'])

    def test_named_slice_legend_resolution_respects_labels_and_explicit_choices(self):
        for slug in ('donut','pie'):
            with self.subTest(slug=slug):
                data=preset(slug);source=visual(slug)
                before=copy.deepcopy((data,source))
                labelled=resolve_preset(data,source)
                self.assertIs(setting(labelled['objects'],'legend','show'),False)
                self.assertEqual(schema(labelled,slug),[])
                self.assertEqual((data,source),before)
                # Values without category names need an identifying legend.
                source['objects']={}
                put(source['objects'],'labels',enableDataNameLabel=False)
                unlabelled=resolve_preset(data,source)
                self.assertIs(setting(unlabelled['objects'],'legend','show'),True)
                self.assertEqual(schema(unlabelled,slug),[])
                self.assertIs(setting(resolve_preset(data,source,legend='hide')['objects'],'legend','show'),False)
                # Suppressing all labels is another genuine identification gap.
                put(source['objects'],'labels',enableDataNameLabel=True,show=False)
                self.assertIs(setting(resolve_preset(data,source)['objects'],'legend','show'),True)
                self.assertIs(setting(resolve_preset(data,visual(slug),legend='show')['objects'],'legend','show'),True)
                # A scoped selector is not a proven global label override.
                source=visual(slug)
                source['objects']={'labels':[{'selector':{'id':'state'},'properties':{'show':{'expr':{'Literal':{'Value':'false'}}}}}]}
                self.assertIs(setting(resolve_preset(data,source)['objects'],'legend','show'),False)

    def test_bare_numeric_literals_are_rejected_before_desktop_can_ignore_them(self):
        data=preset('graph')
        data['objects']['outsideLabels'][0]['properties']['fontSize']['expr']['Literal']['Value']='18'
        self.assertTrue(any('explicit type suffix' in x['message'] for x in schema(data,'graph')))

    def test_transparent_label_fill_does_not_allow_an_inherited_border(self):
        data=preset('combo')
        put(data['conditionalProfiles']['stacked']['objects'],'seriesValueLabelsDefault',backgroundLineWidth=1)
        self.assertEqual(schema(data,'combo'),[])
        self.assertTrue(any('backgroundLineWidth' in x['path'] for x in intent(data,'combo')))

    def test_node_magnitude_cannot_restore_automatic_label_scaling(self):
        for slug in ('scatter','bubble','graph','network'):
            data=preset(slug);put(data['objects'],'outsideLabels',fontSizeMode='auto')
            self.assertEqual(schema(data,slug),[])
            self.assertTrue(any('fontSizeMode' in x['path'] for x in intent(data,slug)))

    def test_map_profile_does_not_restore_unrequested_node_outlines(self):
        data=preset('map');put(data['objects'],'nodes',enableOutline=True)
        self.assertEqual(schema(data,'map'),[])
        self.assertTrue(any('enableOutline' in x['path'] for x in intent(data,'map')))

    def test_shape_map_node_outlines_and_context_boundaries_remain_visible(self):
        data=preset('shape-map');put(data['objects'],'nodes',outlineWidth=0)
        self.assertEqual(schema(data,'shape-map'),[])
        self.assertTrue(any('outlineWidth' in x['path'] for x in intent(data,'shape-map')))
        for slug in ('map','shape-map'):
            data=preset(slug);put(data['objects'],'shapeLayer10',outlineColorOpacity=0)
            self.assertEqual(schema(data,slug),[])
            self.assertTrue(any('outlineColorOpacity' in x['path'] for x in intent(data,slug)))

    def test_all_resolved_styling_scenarios_pass(self):
        result=checks.validate_all()
        self.assertEqual(result['findings'],[])
        self.assertGreaterEqual(result['stylingScenarioCount'],40)
        self.assertTrue(all(case['status']=='passed' for cases in result['stylingScenarios'].values() for case in cases))

    def test_valid_unit_change_is_rejected_when_it_reinterprets_source_sizes(self):
        for slug in ('timeline','timeseries','waterfall','graph','network','map','shape-map'):
            with self.subTest(slug=slug):
                data=preset(slug);put(data['objects'],'advanced',fontSizeUnit='pt')
                self.assertEqual(schema(data,slug),[])
                self.assertTrue(any('fontSizeUnit' in x['path'] for x in intent(data,slug)))

    def test_unjustified_responsive_font_disable_is_a_style_failure(self):
        data=preset('donut');put(data['objects'],'advanced',responsiveFonts='off')
        self.assertEqual(schema(data,'donut'),[])
        self.assertTrue(any('responsiveFonts' in x['path'] for x in intent(data,'donut')))

    def test_valid_properties_that_break_product_baselines_fail_intent(self):
        for slug,group,prop,value in [('map','nodes','valueLocation','inside'),('donut','labels','connectorType','curved'),('line','seriesDefault','type','columns')]:
            with self.subTest(slug=slug):
                data=preset(slug);put(data['objects'],group,**{prop:value})
                self.assertEqual(schema(data,slug),[])
                self.assertTrue(intent(data,slug))

    def test_all_timeseries_slots_have_consistent_lines_and_visible_values(self):
        data=preset('timeseries')
        for index in range(1,26):
            self.assertEqual(setting(data['objects'],f'series{index}','type'),'line')
            self.assertIs(setting(data['objects'],f'series{index}','valueLabelsEnabled'),True)
            self.assertEqual(setting(data['objects'],f'seriesValueLabels{index}','valueLabelPosition'),'aboveValue')

    def test_valid_mixed_type_and_missing_slot_are_both_style_failures(self):
        data=preset('timeseries');put(data['objects'],'series25',type='columns',valueLabelsEnabled=False)
        self.assertEqual(schema(data,'timeseries'),[])
        self.assertTrue(intent(data,'timeseries'))
        del data['objects']['series25']
        self.assertEqual(schema(data,'timeseries'),[])
        self.assertTrue(intent(data,'timeseries'))

    def test_single_series_hides_redundant_legend_and_two_series_shows_it(self):
        for slug in ('combo','combo-bar','line','timeline','timeseries'):
            with self.subTest(slug=slug):
                source=visual(slug)
                self.assertIs(setting(resolve_preset(preset(slug),source)['objects'],'legend','show'),False)
                state=source['query']['queryState']
                measure=copy.deepcopy(state['Values1'])
                del state['Values1'];state['Values2']=measure;state['Values25']=copy.deepcopy(measure)
                self.assertIs(setting(resolve_preset(preset(slug),source,label_series='all')['objects'],'legend','show'),True)

    def test_selective_labels_across_all_five_series_families(self):
        for slug in ('combo','combo-bar','line','timeline','timeseries'):
            source=visual(slug);state=source['query']['queryState']
            measure=copy.deepcopy(state.pop('Values1'))
            state['Values2']=measure;state['Values25']=copy.deepcopy(measure)
            original=copy.deepcopy(source)
            with self.assertRaisesRegex(ValueError, 'analytical meaning'):
                resolve_preset(preset(slug),source)
            resolved=resolve_preset(preset(slug),source,label_series='Values25')
            self.assertEqual(resolved['resolution']['labelledSeries'],['Values25'])
            group=lambda n: f'series{n}' if slug=='timeseries' else 'seriesDefault'
            prop=lambda n: 'valueLabelsEnabled' if slug=='timeseries' else f'valueLabelsEnabled{n}'
            self.assertIs(setting(resolved['objects'],group(2),prop(2)),False)
            self.assertIs(setting(resolved['objects'],group(25),prop(25)),True)
            self.assertEqual(source,original)
            if slug!='timeseries':
                self.assertIs(setting(resolved['objects'],'seriesDefault','customize2'),True)
                self.assertIs(setting(resolved['objects'],'seriesDefault','useDefaults2'),False)
                self.assertEqual(setting(resolved['objects'],'seriesDefault','type2'),'line' if slug=='line' else 'columns')
            self.assertEqual(schema(resolved,slug),[])
            explicit=resolve_preset(preset(slug),source,label_series='Values2')
            self.assertEqual(explicit['resolution']['labelledSeries'],['Values2'])
            all_labels=resolve_preset(preset(slug),source,label_series='all')
            self.assertEqual(all_labels['resolution']['labelledSeries'],['Values2','Values25'])
            no_legend=resolve_preset(preset(slug),source,legend='hide')
            self.assertEqual(no_legend['resolution']['labelledSeries'],['Values2','Values25'])
            with self.assertRaises(ValueError):
                resolve_preset(preset(slug),source,label_series='Values1')

    def test_selected_labels_override_saved_label_card_switches_after_merge(self):
        from preset_styling import merge_objects
        for slug in ('combo','combo-bar','line','timeline'):
            with self.subTest(slug=slug):
                source=visual(slug);state=source['query']['queryState']
                state['Values2']=copy.deepcopy(state['Values1'])
                source['objects']={}
                put(source['objects'],'seriesValueLabelsDefault',show1=True,show2=False)
                put(source['objects'],'seriesDefault',valueLabelsEnabled1=True,valueLabelsEnabled2=False)
                put(source['objects'],'toolbar',zoomOutButton=False)
                before=copy.deepcopy(source)
                for choice,expected in [('Values2',(False,True)),('Values1',(True,False)),('all',(True,True))]:
                    resolved=resolve_preset(preset(slug),source,label_series=choice)
                    merged=copy.deepcopy(source['objects']);merge_objects(merged,resolved['objects'])
                    for n,enabled in enumerate(expected,1):
                        self.assertIs(setting(merged,'seriesValueLabelsDefault',f'show{n}'),enabled)
                        self.assertIs(setting(merged,'seriesDefault',f'valueLabelsEnabled{n}'),enabled)
                    self.assertEqual(schema(resolved,slug),[])
                self.assertEqual(source,before)

    def test_timeseries_does_not_acquire_an_undeclared_label_card(self):
        source=visual('timeseries');source['query']['queryState']['Values25']=copy.deepcopy(source['query']['queryState']['Values1'])
        resolved=resolve_preset(preset('timeseries'),source,label_series='Values25')
        self.assertNotIn('seriesValueLabelsDefault',resolved['objects'])
        self.assertIs(setting(resolved['objects'],'series1','valueLabelsEnabled'),False)
        self.assertIs(setting(resolved['objects'],'series25','valueLabelsEnabled'),True)
        self.assertEqual(schema(resolved,'timeseries'),[])

    def test_categorical_split_shows_legend_without_multiple_measures(self):
        source=visual('combo');source['query']['queryState']['Legend']=copy.deepcopy(source['query']['queryState']['Category'])
        resolved=resolve_preset(preset('combo'),source)
        self.assertIs(setting(resolved['objects'],'legend','show'),True)
        self.assertEqual(setting(resolved['objects'],'legend','displayMode'),'inline')

    def test_waterfall_sequence_is_not_a_second_plotted_series(self):
        source=visual('waterfall');source['query']['queryState']['Values3']=copy.deepcopy(source['query']['queryState']['Values1'])
        self.assertIs(setting(resolve_preset(preset('waterfall'),source)['objects'],'legend','show'),False)
        source['query']['queryState']['Values2']=copy.deepcopy(source['query']['queryState']['Values1'])
        self.assertIs(setting(resolve_preset(preset('waterfall'),source)['objects'],'legend','show'),True)

    def test_graph_category_class_and_scatter_group_enable_legends(self):
        for slug,role in [('graph','categoryClassField'),('scatter','nodeSettingsCategory'),('bubble','legend')]:
            source=visual(slug);first=next(iter(source['query']['queryState'].values()))
            source['query']['queryState'][role]=copy.deepcopy(first)
            self.assertIs(setting(resolve_preset(preset(slug),source)['objects'],'legend','show'),True)

    def test_network_requires_a_deliberate_legend_decision(self):
        with self.assertRaises(ValueError):resolve_preset(preset('network'),visual('network'))
        for choice,expected in [('show',True),('hide',False)]:
            self.assertIs(setting(resolve_preset(preset('network'),visual('network'),legend=choice)['objects'],'legend','show'),expected)

    def test_explicit_legend_exception_is_preserved(self):
        source=visual('combo');source['query']['queryState']['Values2']=copy.deepcopy(source['query']['queryState']['Values1'])
        self.assertIs(setting(resolve_preset(preset('combo'),source,legend='hide')['objects'],'legend','show'),False)

    def test_disabled_legend_profile_is_valid_schema_but_wrong_styling(self):
        data=preset('combo');put(data['conditionalProfiles']['legend']['objects'],'legend',show=False)
        self.assertEqual(schema(data,'combo'),[])
        self.assertTrue(intent(data,'combo'))

    def test_stack_styles_cover_segments_totals_and_every_used_slot(self):
        for slug in ('combo','combo-bar','line','timeline'):
            with self.subTest(slug=slug):
                source=visual(slug);state=source['query']['queryState']
                state['Values25']=copy.deepcopy(state['Values1'])
                resolved=resolve_preset(preset(slug),source,profile='stacked');objects=resolved['objects']
                self.assertEqual(schema(dict(resolved,conditionalProfiles={}),slug),[])
                self.assertEqual(setting(objects,'seriesValueLabelsDefault','valueLabelPosition'),'aboveValue' if slug=='line' else 'insideCenter')
                self.assertEqual(setting(objects,'seriesValueLabelsDefault','useStackedValue'),'false')
                self.assertIs(setting(objects,'seriesDefault','totalValueLabelsEnabled'),True)
                self.assertIs(setting(objects,'seriesTotalValueLabelsDefault','fontStyleBold'),True)
                for index in (1,25):
                    self.assertEqual(setting(objects,'seriesDefault',f'stack{index}'),'s1')
                    self.assertEqual(setting(objects,'seriesDefault',f'display{index}'),'stacked')
                    self.assertIs(setting(objects,'seriesDefault',f'totalValueLabelsEnabled{index}'),True)

    def test_bound_stack_labels_do_not_depend_on_save_sensitive_inheritance_flags(self):
        for slug in ('combo','combo-bar','line','timeline'):
            source=visual(slug);source['query']['queryState']['Values25']=copy.deepcopy(source['query']['queryState']['Values1'])
            objects=resolve_preset(preset(slug),source,profile='stacked')['objects']
            for index in (1,25):
                for group in ('seriesValueLabelsDefault','seriesTotalValueLabelsDefault'):
                    self.assertIs(setting(objects,group,f'useDefaults{index}'),False)
                    properties=objects[group][0]['properties']
                    for prop in ('valueLabelPosition','fontStyleBold','backgroundColorOpacity','backgroundLineWidth','fontColor'):
                        if prop in properties:
                            self.assertEqual(properties[prop+str(index)],properties[prop])

    def test_outside_segment_labels_and_plain_totals_fail_intent_despite_valid_enums(self):
        for group,prop,value in [('seriesValueLabelsDefault','valueLabelPosition','outsideTop'),('seriesTotalValueLabelsDefault','fontStyleBold',False),('seriesDefault','totalValueLabelsEnabled',False)]:
            data=preset('combo');put(data['conditionalProfiles']['stacked']['objects'],group,**{prop:value})
            self.assertEqual(schema(data,'combo'),[])
            self.assertTrue(intent(data,'combo'))

    def test_standard_profile_does_not_acquire_stack_defaults(self):
        for slug,position in [('combo','outsideTop'),('combo-bar','outsideTop'),('line','aboveValue'),('timeline','outsideTop')]:
            objects=resolve_preset(preset(slug),visual(slug))['objects']
            self.assertEqual(setting(objects,'seriesValueLabelsDefault','valueLabelPosition'),position)
            self.assertIsNone(setting(objects,'seriesDefault','totalValueLabelsEnabled'))

    def test_resolution_preserves_inputs_and_unrelated_toolbar_settings(self):
        data=preset('combo');source=visual('combo');source['query']['queryState']['Legend']=copy.deepcopy(source['query']['queryState']['Category'])
        before=copy.deepcopy((data,source));result=resolve_preset(data,source,profile='stacked')
        self.assertEqual((data,source),before)
        self.assertEqual(result['objects']['toolbar'],data['objects']['toolbar'])

    def test_incompatible_identity_and_inapplicable_stack_are_rejected(self):
        source=visual('combo');source['visualType']='SyntheticPinIdentity'
        with self.assertRaises(ValueError):resolve_preset(preset('combo'),source)
        with self.assertRaises(ValueError):resolve_preset(preset('map'),visual('map'),profile='stacked')
        with self.assertRaises(ValueError):resolve_preset(preset('combo'),visual('combo'),profile='stacked')

    def test_cli_writes_separate_resolved_objects_without_modifying_visual(self):
        with tempfile.TemporaryDirectory(prefix='preset-style-') as directory:
            source=Path(directory)/'visual.json';target=Path(directory)/'resolved.json'
            value=visual('combo');value['query']['queryState']['Legend']=copy.deepcopy(value['query']['queryState']['Category'])
            source.write_text(json.dumps(value),encoding='utf-8');before=source.read_bytes()
            result=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/resolve-preset.py'),'--visual','combo','--visual-json',str(source),'--profile','stacked','--output',str(target)],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            self.assertEqual(source.read_bytes(),before)
            resolved=json.loads(target.read_text(encoding='utf-8'))
            self.assertIs(setting(resolved['objects'],'legend','show'),True)
            self.assertEqual(setting(resolved['objects'],'seriesValueLabelsDefault','valueLabelPosition'),'insideCenter')
            result=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/resolve-preset.py'),'--visual','combo','--visual-json',str(source),'--output',str(source)],capture_output=True,text=True)
            self.assertEqual(result.returncode,2)
            self.assertEqual(source.read_bytes(),before)

if __name__=='__main__':unittest.main()
