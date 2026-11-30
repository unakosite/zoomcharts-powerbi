import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


capture = load('prepare-desktop-capture')
inputs = load('check-build-inputs')


class BuildInputsTests(unittest.TestCase):
    def test_matrix_conversion_inactive_person_is_reported_without_mutation(self):
        with tempfile.TemporaryDirectory() as temp:
            report=Path(temp)
            folder=report/'definition/pages/a/visuals/people'
            folder.mkdir(parents=True)
            path=folder/'visual.json'
            body={'visual':{'visualType':'tableEx','query':{'queryState':{'Values':{'projections':[
                {'queryRef':'People.Team','active':True},
                {'queryRef':'People.Person','active':False},
                {'queryRef':'Sales.Gap'}]}}}}}
            path.write_text(json.dumps(body))
            before=path.read_bytes()
            result=inputs.check(report=report)
            self.assertEqual(result['errors'],0)
            self.assertEqual(result['warnings'],1)
            self.assertEqual(result['findings'][0]['fields'],['People.Person'])
            self.assertEqual(path.read_bytes(),before)
            body['visual']['query']['queryState']['Values']['projections'][1]['active']=True
            path.write_text(json.dumps(body))
            self.assertEqual(inputs.check(report=report)['warnings'],0)

    def test_capture_destinations_and_scope_without_side_effects(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = root / 'Example.Report'
            page = report / 'definition/pages/a'
            page.mkdir(parents=True)
            (page / 'page.json').write_text('{}')
            target = root / 'new-captures'
            argv = capture.prepare(report, target, all_pages=True)
            self.assertEqual(argv[-1], '--all-pages')
            self.assertNotIn('--reload', argv)
            self.assertFalse(target.exists())
            for kwargs in ({}, {'page': 'a'}):
                with self.assertRaises(ValueError):
                    capture.prepare(report, root, **kwargs)
                good = capture.prepare(report, root / 'page.png', **kwargs)
                self.assertIn('--screenshot', good)
            with self.assertRaises(ValueError):
                capture.prepare(report, root / 'page.png', all_pages=True)
            with self.assertRaises(ValueError):
                capture.prepare(report, root / 'page.png', page='missing')
            with self.assertRaises(ValueError):
                capture.prepare(report, root / 'page.png', page='a', all_pages=True)
            self.assertFalse((root / 'page.png').exists())

    def test_collision_is_case_insensitive_and_scoped_to_table(self):
        model = {'tables': [{'name': 'Centers', 'columns': [{'name': 'Reach'}],
                             'measures': [{'name': 'reach'}]}]}
        result = inputs.check(model)
        self.assertEqual(result['errors'], 1)
        self.assertEqual(result['findings'][0]['table'], 'Centers')
        model['tables'][0]['measures'][0]['name'] = 'Recorded reach'
        model['tables'].append({'name': 'Other', 'columns': [{'name': 'Reach'}]})
        self.assertEqual(inputs.check(model)['errors'], 0)

    def test_bookmark_filters_belong_to_container(self):
        with tempfile.TemporaryDirectory() as temp:
            report = Path(temp)
            (report / 'definition/pages').mkdir(parents=True)
            folder = report / 'definition/bookmarks'
            folder.mkdir()
            path = folder / 'reset.bookmark.json'
            body = {'sections': {'a': {'visualContainers': {'v': {'singleVisual': {'filters': []}}}}}}
            path.write_text(json.dumps(body))
            self.assertEqual(inputs.check(report=report)['errors'], 1)
            container = body['sections']['a']['visualContainers']['v']
            container['filters'] = container['singleVisual'].pop('filters')
            path.write_text(json.dumps(body))
            self.assertEqual(inputs.check(report=report)['errors'], 0)
            self.assertEqual(json.loads(path.read_text()), body)

    def test_missing_inputs_do_not_pass(self):
        with self.assertRaises(ValueError):
            inputs.check()
        with self.assertRaises(ValueError):
            inputs.check({'tables': [{'name': 'A', 'columns': ['bad']} ]})


if __name__ == '__main__':
    unittest.main()
