import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('feature_cards', ROOT / 'scripts/render-feature-cards.py')
cards = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cards)


class FeatureCardsTests(unittest.TestCase):
    def test_additional_feature_support_matrix(self):
        expected={'additional-others':{'donut','pie'},'additional-proportional':{'combo','combo-bar','timeline','timeseries'},'additional-band':{'combo','combo-bar','line','timeline','timeseries'},'additional-selection':{'scatter','bubble'},'additional-auras':{'map','shape-map'},'additional-link-width':{'graph'},'additional-change':{'combo','combo-bar','line','timeline','timeseries'}}
        for key,products in expected.items():
            feature=next(f for f in cards.catalog() if f['id']==key)
            self.assertEqual(set(feature['products']),products)
            for product in products:
                self.assertIn(key,{f['id'] for f in cards.select_features(product,mode='gallery')})
                self.assertNotIn('__ADDITIONAL_FEATURE_SKETCHES__',cards.render(product,{'features':[key]},mode='gallery'))
        self.assertEqual(sum(len(products) for products in expected.values()),21)

    def test_additional_readiness_and_planning_stage_are_specific(self):
        for product,key,available,missing in [
            ('combo','additional-band',['categories','actual','target'],['reference_range']),
            ('map','additional-auras',['coordinates','location_id','categories'],['aura_groups']),
            ('graph','additional-link-width',['edges','entity_id','actual'],['link_weights']),
            ('timeseries','additional-proportional',['date','actual','composition','series'],['numeric_columns'])]:
            selected=cards.select_features(product,{'features':[key],'available_data':available})
            self.assertEqual(selected[0]['missing'],missing)
        self.assertEqual(cards.select_features('scatter',{'features':['additional-selection'],'available_data':['entity_id','x','y']})[0]['readiness'],'ready')
        self.assertEqual(cards.select_features('line',{'features':['additional-change'],'available_data':['categories','actual']})[0]['readiness'],'ready')
        with self.assertRaises(ValueError):
            cards.select_features('donut',{'features':['donut-kpi','additional-others']})
        supplied=cards.render('map',{'features':['map-reach','additional-auras'],'preview_data':{'radius_km':80}},mode='gallery')
        self.assertNotIn('"western_europe":',supplied)
        self.assertIn('"additional_geography":',supplied)

    def test_network_product_contract_and_staged_readiness(self):
        gallery = cards.select_features('network', mode='gallery')
        self.assertEqual(len(gallery), 11)
        self.assertEqual(sum(f['decision_stage'] == 'layout' for f in gallery), 5)
        self.assertFalse({'network-paths', 'network-direction', 'network-layout-packed'} & {f['id'] for f in gallery})
        text = cards.select_features('network', {'features': ['network-text'], 'available_data': ['paths', 'actual']})[0]
        self.assertEqual(text['readiness'], 'ready')
        labels = cards.select_features('network', {'features': ['network-link-labels'], 'available_data': ['paths', 'actual']})[0]
        self.assertEqual(labels['missing'], ['link_labels'])
        self.assertTrue(all(f['decision_stage'] == 'layout' for f in cards.select_features('network', {'decision_stage': 'layout'})))
        html = cards.render('network', mode='gallery')
        self.assertNotIn('__NETWORK_FEATURE_SKETCHES__', html)
        images = cards.render('network', {'features': ['network-images']})
        self.assertIn('"network_images": ["data:image/png;base64,', images)
        self.assertNotIn('"network_images":', cards.render('network', {'features': ['network-text']}))

    def test_discovery_gallery_is_independent_and_preserves_no_data_readiness(self):
        features=cards.select_features('donut',mode='gallery')
        self.assertTrue({'donut-kpi','slice-label-backgrounds','slice-icons','slice-change'}.issubset({f['id'] for f in features}))
        self.assertTrue(all(f['readiness']=='unknown' for f in features))
        html=cards.render('donut',mode='gallery')
        self.assertNotIn('__FEATURE_CARD_SKETCHES__',html)
        self.assertIn('"mode": "gallery"',html)
        self.assertNotIn('donut-kpi',{f['id'] for f in cards.select_features('pie',mode='gallery')})

    def test_approved_donut_menu_and_default_filtering(self):
        features=cards.select_features('donut',mode='gallery')
        self.assertEqual([f['id'] for f in features],['donut-kpi','category-drill','slice-change','slice-label-backgrounds','slice-icons','donut-half','donut-3d','additional-others'])
        self.assertNotIn('chart-filter',{f['id'] for f in cards.catalog()})
        html=cards.render('donut',mode='gallery')
        for token in ('__ROUND_FEATURE_SKETCHES__','__FEATURE_CARD_STYLE__'):
            self.assertNotIn(token,html)
        self.assertNotIn('donut-half',{f['id'] for f in cards.select_features('pie',mode='gallery')})

    def test_approved_pie_menu_and_product_specific_shape_options(self):
        features = cards.select_features('pie', mode='gallery')
        self.assertEqual([f['id'] for f in features], ['category-drill','slice-change','slice-label-backgrounds','slice-icons','pie-half','pie-3d','additional-others'])
        for product, foreign in [('pie', 'donut-half'), ('donut', 'pie-half')]:
            with self.assertRaises(ValueError):
                cards.select_features(product, {'features':[foreign]})
        planned = cards.select_features('pie', {'features':['pie-half','pie-3d'], 'available_data':['categories','actual']})
        self.assertTrue(all(f['readiness']=='ready' for f in planned))
        html = cards.render('pie', mode='gallery')
        self.assertNotIn('__PIE_FEATURE_SKETCHES__', html)
        self.assertIn('function renderPiePreview(', html)

    def test_approved_combo_cards_are_product_scoped_and_available_for_planning(self):
        for product in ['combo','combo-bar']:
            features=cards.select_features(product,mode='gallery')
            self.assertEqual(len(features),12)
            self.assertFalse({'series-colors','multiple-series'} & {f['id'] for f in features})
            by_id={f['id']:f for f in features}
            self.assertEqual(by_id['category-drill']['title'],'Drill down on click')
            self.assertEqual(by_id['stack-contributions']['title'],'Stacked chart — explain the total')
            self.assertEqual(by_id['mixed-series']['title'],'Combine multiple chart types')
            planned=cards.select_features(product,{'features':['cluster-comparison'],'available_data':['categories','actual','composition']})
            self.assertEqual(planned[0]['title'],'Clustered — split by legend')
            self.assertEqual(planned[0]['readiness'],'ready')
            self.assertNotIn('__COMBO_FEATURE_SKETCHES__',cards.render(product,mode='gallery'))
        self.assertIn('multiple-series',{f['id'] for f in cards.select_features('line',mode='gallery')})
        self.assertEqual(next(f for f in cards.select_features('pie',mode='gallery') if f['id']=='category-drill')['title'],'Drill down')

    def test_approved_line_cards_and_explicit_configuration_preservation(self):
        features=cards.select_features('line',mode='gallery')
        self.assertEqual([f['id'] for f in features],['category-drill','threshold','multiple-series','line-patterns','additional-band','additional-change'])
        self.assertEqual(features[0]['title'],'Drill down on click')
        self.assertEqual(features[1]['title'],'Compare with a benchmark')
        drill=cards.select_features('line',{'features':['category-drill'],'available_data':['categories','actual','hierarchy']})
        self.assertEqual(drill[0]['readiness'],'ready')
        for feature in ['stack-contributions','series-colors']:
            self.assertEqual(cards.select_features('line',{'features':[feature]})[0]['id'],feature)
        html=cards.render('line',mode='gallery')
        self.assertIn('data-point-click',html)
        self.assertIn('mouse-pointer-2',html)

    def test_approved_scatter_and_bubble_cards_and_drill_prerequisites(self):
        for product,count in [('scatter',7),('bubble',8)]:
            features=cards.select_features(product,mode='gallery')
            self.assertEqual(len(features),count)
            self.assertEqual(features[0]['id'],product+'-drill')
            self.assertNotIn('point-context',{f['id'] for f in features})
            styled=next(f for f in features if f['id']=='point-categories')
            self.assertEqual(styled['title'],'Style point groups differently')
            drill=cards.select_features(product,{'features':[product+'-drill'],'available_data':['entity_id','x','y']})
            self.assertEqual(drill[0]['missing'],['hierarchy'])
            html=cards.render(product,mode='gallery')
            self.assertNotIn('__POINT_FEATURE_SKETCHES__',html)
        size=cards.select_features('bubble',{'features':['bubble-size'],'available_data':['entity_id','x','y']})
        self.assertEqual(size[0]['missing'],['size'])

    def test_approved_graph_cards_and_portrait_only_planning(self):
        features=cards.select_features('graph',mode='gallery')
        self.assertEqual(len(features),17)
        full=next(f for f in features if f['id']=='graph-full')
        self.assertEqual(full['title'],'Open the full network on initial load')
        html=cards.render('graph',{'features':['graph-cards']})
        self.assertIn('person_card_image',html)
        self.assertIn('data-person-card',html)
        self.assertNotIn('__GRAPH_FEATURE_SKETCHES__',html)
        image='data:image/png;base64,AAAA'
        custom=cards.render('graph',{'features':['graph-group-images'],'preview_data':{'graph_images':[image,image]}})
        self.assertIn(image,custom)

    def test_graph_additions_preserve_bindings_and_layout_planning(self):
        context={'decision_stage':'layout','graph_layout_choice_needed':True,'graph_scope_settled':True,'category_options_settled':True}
        layouts=cards.select_features('graph',context)
        self.assertEqual({f['id'] for f in layouts},{'graph-layout-dynamic','graph-layout-radial','graph-layout-hierarchy','graph-layout-big-data','graph-layout-static'})
        self.assertTrue(all(f['decision_stage']=='layout' for f in layouts))
        ready=cards.select_features('graph',{'features':['graph-text'],'available_data':['edges','entity_id','actual']})[0]
        self.assertEqual(ready['readiness'],'ready')
        missing=cards.select_features('graph',{'features':['graph-link-labels'],'available_data':['paths','actual']})[0]['missing']
        self.assertEqual(missing,['edges','entity_id','link_labels'])
        self.assertNotIn('"network_images":',cards.render('graph',{'features':['graph-text']}))

    def test_approved_map_cards_geography_and_legacy_context_isolation(self):
        features=cards.select_features('map',mode='gallery')
        self.assertEqual(len(features),10)
        self.assertFalse({'map-size','map-reference'} & {f['id'] for f in features})
        self.assertEqual(next(f for f in features if f['id']=='map-cluster')['title'],'Group nearby nodes into clusters')
        html=cards.render('map',mode='gallery')
        self.assertIn('western_europe',html)
        self.assertNotIn('__MAP_FEATURE_SKETCHES__',html)
        western=json.loads((cards.ASSETS/'western-europe-map.json').read_text())
        self.assertEqual(western['radius_km'],500)
        self.assertEqual([p['name'] for p in western['locations']],['London','Madrid','Berlin'])
        self.assertEqual(len(json.loads((cards.ASSETS/'france-regions.json').read_text())['regions']),13)
        self.assertIn('map-size',{f['id'] for f in cards.select_features('map',{'features':['map-size']})})
        self.assertEqual(next(f for f in cards.select_features('shape-map',mode='gallery') if f['id']=='map-cluster')['title'],'Group nearby nodes into clusters')

    def test_shape_map_defaults_and_lasso_respect_product_contract(self):
        features=cards.select_features('shape-map',mode='gallery')
        self.assertEqual(len(features),9)
        self.assertFalse({'map-custom-shapes','map-size','map-reference'} & {f['id'] for f in features})
        image=next(f for f in features if f['id']=='map-category-icons')
        self.assertIn('Base64',image['description'])
        self.assertNotIn('geometry',next(f for f in features if f['id']=='map-shape-conditional')['needs'])
        html=cards.render('shape-map',mode='gallery')
        self.assertIn('"western_europe":',html)
        self.assertNotIn('"france_regions":',html)
        for product in ('map','shape-map'):
            lasso=cards.select_features(product,{'features':['map-lasso'],'available_data':['coordinates','location_id']})[0]
            self.assertEqual(lasso['missing'],['filter_path'])
            self.assertEqual(lasso['decision_stage'],'interactions')
        self.assertIn('map-custom-shapes',{f['id'] for f in cards.select_features('map',mode='gallery')})

    def test_approved_waterfall_cards_and_planning_inputs(self):
        features=cards.select_features('waterfall',mode='gallery')
        self.assertEqual(len(features),8)
        by_id={f['id']:f for f in features}
        self.assertEqual(by_id['waterfall-sequence']['title'],'Control the column sequence')
        self.assertIn('wider',by_id['waterfall-clustered']['description'])
        sequence=cards.select_features('waterfall',{'features':['waterfall-sequence'],'available_data':['bridge']})
        self.assertEqual(sequence[0]['missing'],['sequence'])
        comments=cards.select_features('waterfall',{'features':['waterfall-comments'],'available_data':['bridge','comments']})
        self.assertEqual(comments[0]['readiness'],'ready')
        html=cards.render('waterfall',mode='gallery')
        self.assertNotIn('__WATERFALL_FEATURE_SKETCHES__',html)
        self.assertIn('data-change-arrow',html)
        self.assertIn('data-comment-marker',html)

    def test_approved_timeline_cards_and_timeseries_isolation(self):
        features=cards.select_features('timeline',mode='gallery')
        self.assertEqual(len(features),11)
        self.assertFalse({'series-colors','multiple-series'} & {f['id'] for f in features})
        by_id={f['id']:f for f in features}
        self.assertEqual(by_id['mixed-series']['title'],'Combine multiple chart types')
        self.assertEqual(by_id['time-navigation']['title'],'Drill into days and select a period')
        ready=cards.select_features('timeline',{'features':['time-navigation'],'available_data':['date','actual']})
        self.assertEqual(ready[0]['readiness'],'ready')
        self.assertIn('multiple-series',{f['id'] for f in cards.select_features('timeline',{'features':['multiple-series']})})
        self.assertEqual(next(f for f in cards.select_features('timeseries',mode='gallery') if f['id']=='time-navigation')['title'],'Drill into days and select a period')
        self.assertNotIn('__TIMELINE_FEATURE_SKETCHES__',cards.render('timeline',mode='gallery'))

    def test_approved_timeseries_cards_require_column_evidence_and_no_legend_field(self):
        features=cards.select_features('timeseries',mode='gallery')
        self.assertEqual(len(features),11)
        self.assertTrue(all('numeric_columns' in f['needs'] for f in features))
        self.assertFalse(any('categories' in f['needs'] for f in features))
        cluster=next(f for f in features if f['id']=='cluster-comparison')
        self.assertEqual(cluster['title'],'Clustered — compare series')
        missing=cards.select_features('timeseries',{'features':['time-navigation'],'available_data':['date','actual']})
        self.assertEqual(missing[0]['missing'],['numeric_columns'])
        ready=cards.select_features('timeseries',{'features':['cluster-comparison'],'available_data':['date','actual','series','numeric_columns']})
        self.assertEqual(ready[0]['readiness'],'ready')
        self.assertEqual(next(f for f in cards.select_features('timeline',mode='gallery') if f['id']=='cluster-comparison')['title'],'Clustered — split by legend')

    def test_comparison_readiness_includes_reference_and_product_grain(self):
        result=cards.select_features('timeline',{'features':['reference-series'],'available_data':['categories','actual','date']},mode='gallery')
        self.assertEqual(result[0]['missing'],['target'])
        images=cards.select_features('pie',{'features':['slice-icons'],'available_data':['categories','actual']},mode='gallery')
        self.assertEqual(images[0]['missing'],['images'])

    def test_conditional_custom_rows_require_real_reference_values(self):
        context = {'preview_data': {'rows': [
            {'label': 'Below', 'value': 30}, {'label': 'Above', 'value': 120}]}}
        feature = next(f['id'] for f in cards.catalog() if f['preview'] == 'conditional' and 'combo' in f['products'])
        context['features'] = [feature]
        with self.assertRaisesRegex(ValueError, 'reference_values'):
            cards.render('combo', context)
        context['preview_data']['reference_values'] = [40, 100]
        self.assertIn('"reference_values": [40, 100]', cards.render('combo', context))

    def test_contextual_comparisons_validate_series_and_matching_finite_values(self):
        preview = {'rows': [{'label': 'Jan', 'value': 24}, {'label': 'Feb', 'value': 19}],
                   'series_labels': ['Actual tickets', 'Forecast tickets'], 'unit': 'tickets',
                   'reference_values': [30, 28], 'secondary_values': [30, 28], 'secondary_axis': 'shared'}
        self.assertEqual(cards.preview_context({'preview_data': preview}), preview)
        for key, bad in [('reference_values', [30]), ('secondary_values', [True, 4]),
                         ('secondary_axis', 'automatic'), ('series_labels', ['Actual'])]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                cards.preview_context({'preview_data': dict(preview, **{key: bad})})

    def test_category_map_options_survive_limit_and_missing_images(self):
        context = {'available_data':['categories','coordinates','location_id','size'],
                   'features':['map-size']}
        selected = cards.select_features('map', context, limit=1)
        self.assertEqual([f['id'] for f in selected], ['map-size','map-category-colors','map-category-icons'])
        self.assertEqual(selected[-1]['missing'], ['images'])
        self.assertEqual(context['features'], ['map-size'])
        context['category_options_settled'] = True
        self.assertEqual(len(cards.select_features('map', context)), 1)

    def test_contextual_preview_preserves_geometry_identity_and_rejects_false_distance(self):
        geo=json.loads((cards.ASSETS/'baltic-map.json').read_text(encoding='utf-8'))
        rows=[{'name':city['name'],'value':120} for city in geo['cities']]
        result=cards.render('map',{'features':['map-size'],'preview_data':{'unit':'requests','scope':'Baltic illustrative subset','locations':rows}})
        self.assertIn('requests',result)
        rows[0]['name']='Unrelated city'
        with self.assertRaises(ValueError):cards.render('map',{'preview_data':{'locations':rows}})
        with self.assertRaises(ValueError):cards.render('map',{'preview_data':{'radius_km':15}})

    def test_type_identity_options_need_real_categories_and_images(self):
        features=cards.select_features('map',{'available_data':['coordinates','location_id','categories'],
            'features':['map-category-colors','map-category-icons']})
        self.assertEqual(features[0]['readiness'],'ready')
        self.assertEqual(features[1]['missing'],['images'])

    def test_all_fourteen_filter_products_have_cataloged_coverage(self):
        products = {p for f in cards.catalog() for p in f['products']}
        self.assertEqual(products, {'donut', 'pie', 'combo', 'combo-bar', 'line', 'scatter',
                                   'bubble', 'waterfall', 'graph', 'network', 'map',
                                   'shape-map', 'timeline', 'timeseries'})
        for product in products:
            self.assertTrue(cards.select_features(product))
            self.assertNotIn('__FEATURE_CARD_DATA__', cards.render(product))

    def test_readiness_does_not_infer_missing_data(self):
        self.assertTrue(all(f['readiness'] == 'unknown' for f in cards.select_features('combo')))
        self.assertTrue(all(f['readiness'] == 'needs_data'
                            for f in cards.select_features('combo', {'available_data': []})))

    def test_relevant_ready_features_rank_ahead_of_missing_inputs(self):
        result = cards.select_features('combo', {'available_data': ['categories', 'actual', 'target'],
                                                'opportunities': ['comparison']})
        self.assertEqual(result[0]['id'], 'actual-target')
        self.assertEqual(result[0]['readiness'], 'ready')

    def test_map_reach_needs_distance_not_marker_size(self):
        context = {'available_data': ['coordinates', 'location_id', 'size'],
                   'features': ['map-reach', 'map-size']}
        result = cards.select_features('map', context)
        self.assertEqual(result[0]['missing'], ['reach_distance'])
        self.assertEqual(result[1]['readiness'], 'ready')

    def test_feature_readiness_includes_product_base_inputs(self):
        result = cards.select_features('timeline', {'available_data': ['categories', 'actual', 'target'],
                                                   'features': ['actual-target']})
        self.assertEqual(result[0]['missing'], ['date'])
        result = cards.select_features('graph', {'available_data': ['filter_path', 'actual'],
                                                'features': ['graph-focus']})
        self.assertEqual(result[0]['missing'], ['edges', 'entity_id'])

    def test_explicit_order_is_preserved_and_foreign_feature_rejected(self):
        result = cards.select_features('combo', {'features': ['threshold', 'actual-target', 'threshold']})
        self.assertEqual([f['id'] for f in result], ['threshold', 'actual-target'])
        with self.assertRaises(ValueError):
            cards.select_features('donut', {'features': ['map-reach']})
        ids = [f['id'] for f in cards.catalog() if 'combo' in f['products']]
        self.assertEqual(len(cards.select_features('combo', {'features': ids}, mode='gallery')), len(ids))
        with self.assertRaises(ValueError):cards.select_features('combo', {'features': ids})

    def test_context_types_and_tokens_are_checked(self):
        for context in [[], {'features': 'threshold'}, {'question': 123},
                        {'available_data': ['imagined_field']}, {'opportunities': [False]}]:
            with self.subTest(context=context), self.assertRaises(ValueError):
                cards.select_features('combo', context)
        with self.assertRaises(ValueError):
            cards.select_features('combo-pin')

    def test_question_cannot_break_out_of_script_element(self):
        attack = '</script><script>alert("x")</script>&'
        result = cards.render('combo', {'question': attack})
        self.assertEqual(result.count('</script>'), 1)
        self.assertNotIn(attack, result)
        self.assertIn('\\u003c/script\\u003e', result)

    def test_evidence_paths_and_unique_ids(self):
        features = cards.catalog()
        self.assertEqual(len(features), len({f['id'] for f in features}))
        for feature in features:
            self.assertTrue(feature['needs'])
            self.assertTrue(feature['tradeoff'])
            for source in feature['sources']:
                self.assertTrue((ROOT / source).is_file(), source)

    def test_geographic_previews_have_sourced_projected_boundaries(self):
        geo = json.loads((cards.ASSETS / 'baltic-map.json').read_text(encoding='utf-8'))
        self.assertIn('natural-earth-vector', geo['source_url'])
        self.assertIn('d3-geo', geo['projection'])
        self.assertTrue({'LVA', 'LTU', 'EST'}.issubset({p['id'] for p in geo['overview']['paths']}))
        self.assertEqual(sum(c['value'] for c in geo['cities']), 360)
        self.assertEqual(len(geo['stores']), 6)
        for c in geo['cities']:
            self.assertTrue(0 <= c['x'] <= 320 and 0 <= c['y'] <= 192)

    def test_cli_will_not_overwrite_prior_preview(self):
        with tempfile.TemporaryDirectory() as task:
            dest = Path(task) / 'cards.html'
            cmd = [sys.executable, '-B', str(ROOT / 'scripts/render-feature-cards.py'),
                   '--visual', 'map', '--output', str(dest)]
            first = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            before = dest.read_bytes()
            second = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(second.returncode, 0)
            self.assertEqual(before, dest.read_bytes())


if __name__ == '__main__':
    unittest.main()
