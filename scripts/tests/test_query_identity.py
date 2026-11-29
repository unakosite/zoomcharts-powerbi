"""Static query identity checks; do not claim model or rendered verification."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
spec = importlib.util.spec_from_file_location('query_validator', ROOT / 'scripts/validate-filter-visuals.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class QueryIdentityTests(unittest.TestCase):
    def test_timeline_starting_template_exposes_calendar_date_filter_identity(self):
        template=json.loads((ROOT/'assets/examples/timeline/binding-template.json').read_text(encoding='utf-8'))
        state=template['query']['queryState']
        self.assertEqual([p['field']['Column']['Property'] for p in state['Category']['projections']],['Year','Quarter','Month','Day'])
        projection=state['DateValue']['projections'][0]
        self.assertEqual(projection['field']['Aggregation']['Function'],3)
        self.assertEqual(projection['field']['Aggregation']['Expression']['Column']['Property'],'Date')
        self.assertEqual(projection['nativeQueryRef'],'Earliest Date')
        self.assertNotEqual(projection['nativeQueryRef'],'Date')

    def setUp(self):
        self.field = {'Column': {'Expression': {'SourceRef': {'Entity': 'Calendar'}}, 'Property': 'Date'}}
        self.aggregate = {'Aggregation': {'Expression': copy.deepcopy(self.field), 'Function': 3}}
        self.cap = {'dataRoles': [{'name': 'Category', 'kind': 'Grouping'}, {'name': 'DateValue', 'kind': 'Measure'}],
                    'dataViewMappings': [{'conditions': [{'Category': {'min': 1}, 'DateValue': {'min': 1}}]}]}

    def findings(self, second_field, native_ref):
        visual = {'query': {'queryState': {
            'Category': {'projections': [{'field': self.field, 'queryRef': 'Calendar.Date', 'nativeQueryRef': 'Date'}]},
            'DateValue': {'projections': [{'field': second_field, 'queryRef': 'Min(Calendar.Date)', 'nativeQueryRef': native_ref}]}}}}
        findings = []
        before = copy.deepcopy(visual)
        validator.check_bindings(visual, self.cap, lambda *args: findings.append(args), 'fixture')
        self.assertEqual(visual, before)
        return findings

    def test_aggregate_and_raw_date_cannot_share_native_name(self):
        self.assertTrue(any(level == 'error' and 'nativeQueryRef' in msg
                            for level, _, msg in self.findings(self.aggregate, 'Date')))

    def test_distinct_native_names_pass(self):
        self.assertEqual(self.findings(self.aggregate, 'Earliest Date'), [])

    def test_same_expression_repeated_across_roles_is_allowed(self):
        self.assertEqual(self.findings(copy.deepcopy(self.field), 'Date'), [])


if __name__ == '__main__':
    unittest.main()
