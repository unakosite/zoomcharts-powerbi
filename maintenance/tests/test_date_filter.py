import copy
from datetime import datetime
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str((Path(__file__).resolve().parents[2] / 'scripts')))
from date_filter import inclusive_date_range


class DateFilterTests(unittest.TestCase):
    def test_semantics_include_both_days_and_exclude_outside(self):
        # Evaluate the public comparison enum independently, not the helper's algorithm.
        operators = {0: lambda a, b: a == b, 2: lambda a, b: a >= b, 3: lambda a, b: a < b}
        for start, end in [('2024-02-29', '2024-02-29'), ('2025-12-30', '2025-12-31')]:
            f = inclusive_date_range('Calendar', 'Date', start, end)
            condition = f['Where'][0]['Condition']['And']
            def matches(value):
                return all(operators[c['ComparisonKind']](value, datetime.fromisoformat(
                    c['Right']['Literal']['Value'][9:-1])) for c in
                    [condition['Left']['Comparison'], condition['Right']['Comparison']])
            self.assertTrue(matches(datetime.fromisoformat(start)))
            self.assertTrue(matches(datetime.fromisoformat(end + 'T23:59:59')))
            self.assertFalse(matches(datetime(2024, 2, 28)))
            self.assertFalse(matches(datetime(2026, 1, 1)))
            self.assertEqual(f['From'][0]['Entity'], 'Calendar')

    def test_bad_inputs_and_upper_overflow_are_rejected(self):
        for start, end in [('2025-11-20', '2025-01-02'), ('2025-02-29', '2025-03-01'),
                           ('20250102', '2025-01-02'), ('9999-12-31', '9999-12-31'), (None, '2025-01-02')]:
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                inclusive_date_range('Calendar', 'Date', start, end)

    def test_call_results_are_independent_and_names_are_literal(self):
        first = inclusive_date_range("Calendar's table", 'Business Date', '2025-01-02', '2025-11-19')
        baseline = copy.deepcopy(first)
        first['Where'].clear()
        self.assertEqual(inclusive_date_range("Calendar's table", 'Business Date', '2025-01-02', '2025-11-19'), baseline)


if __name__ == '__main__':
    unittest.main()
