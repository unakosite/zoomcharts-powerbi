"""Exercise preset coverage and reject cross-product identities and invalid settings."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('preset_validator',ROOT/'scripts/validate-presets.py')
presets=importlib.util.module_from_spec(spec)
spec.loader.exec_module(presets)

class PresetTests(unittest.TestCase):
    def setUp(self):
        self.cap=presets.read(ROOT/'references/capabilities/combo.json')
        self.preset=presets.read(ROOT/'assets/presets/combo-standard.json')

    def test_all_supported_products_have_valid_presets(self):
        result=presets.validate_all()
        registry=presets.read(ROOT/'references/catalog/filter-visuals.json')
        self.assertEqual(set(result['checked']),{v['id'] for v in registry['visuals']})
        self.assertEqual(len(result['checked']),14)
        self.assertEqual(result['findings'],[])

    def test_cross_product_identity_is_rejected(self):
        self.preset['visualType']='wrong-product'
        self.assertTrue(presets.validate_preset(self.preset,self.cap))

    def test_undeclared_toolbar_property_is_rejected(self):
        cap=presets.read(ROOT/'references/capabilities/combo-bar.json')
        preset=presets.read(ROOT/'assets/presets/combo-bar-standard.json')
        preset['objects']['toolbar'][0]['properties']['location']={'expr':{'Literal':{'Value':"'outside'"}}}
        self.assertTrue(presets.validate_preset(preset,cap))

    def test_wrong_boolean_type_is_rejected(self):
        self.preset['objects']['toolbar'][0]['properties']['show']={'expr':{'Literal':{'Value':"'true'"}}}
        self.assertTrue(presets.validate_preset(self.preset,self.cap))

    def test_invalid_enum_is_rejected(self):
        self.preset['objects']['legend'][0]['properties']['displayMode']={'expr':{'Literal':{'Value':"'unknown'"}}}
        self.assertTrue(presets.validate_preset(self.preset,self.cap))

    def test_unverified_expression_remains_incomplete(self):
        self.preset['objects']['toolbar'][0]['properties']['show']={'expr':{'Measure':{}}}
        result=presets.validate_preset(self.preset,self.cap)
        self.assertTrue(any(f['level']=='incomplete' for f in result))

    def test_member_selector_is_not_a_generic_preset(self):
        self.preset['objects']['legend'][0]['selector']={'id':'invented'}
        self.assertTrue(presets.validate_preset(self.preset,self.cap))

    def test_empty_profile_is_rejected(self):
        self.preset['objects']={}
        self.assertTrue(presets.validate_preset(self.preset,self.cap))

if __name__=='__main__':
    unittest.main()
