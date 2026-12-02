"""Compatibility and failure behavior for shared metadata and standalone exports."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
SCRIPTS = (Path(__file__).resolve().parents[2] / 'scripts')
sys.path.insert(0, str(SCRIPTS))
import metadata_store as store
spec = importlib.util.spec_from_file_location('legacy_export', SCRIPTS.parent / 'maintenance/scripts/export-legacy-metadata.py')
exporter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter)


class MetadataStoreTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='zc-metadata-')
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / 'skill'
        for folder in ['catalog', 'defaults', 'documentation', 'capabilities']:
            (self.root / 'references' / folder).mkdir(parents=True)
        self.defaults = self.root / 'references/defaults/example.json'
        self.docs = self.root / 'references/documentation/example.jsonl'
        self.shared = self.root / 'references/catalog/shared-metadata.json'
        self.common = {'schemaVersion': 1,
            'defaults': {'workbook': {'provenance': {'hash': 'synthetic'}, 'guide': [{'value': None}]}},
            'documentation': {'example': {'kind': 'user_supplied_docx', 'network_verified': False}}}
        self.compact = {'schemaVersion': 1, 'visual': 'Example', 'visualId': 'example',
            'properties': [{'propertyKey': 'style.zero', 'default': 0},
                           {'propertyKey': 'style.null', 'default': None},
                           {'propertyKey': 'style.false', 'default': False},
                           {'propertyKey': 'style.absent'}],
            '_metadata': {'format': store.DEFAULTS_FORMAT, 'shared': 'workbook'}}
        self.write(self.shared, self.common)
        self.write(self.defaults, self.compact)

    def write(self, path, value):
        path.write_text(json.dumps(value), encoding='utf-8')

    def test_restores_defaults_preserving_absent_null_zero_and_false(self):
        value = store.read(self.defaults)
        self.assertNotIn('_metadata', value)
        self.assertEqual(value['schemaVersion'], 1)
        self.assertEqual(value['provenance'], {'hash': 'synthetic'})
        rows = value['properties']
        self.assertIs(type(rows[0]['default']), int)
        self.assertIsNone(rows[1]['default'])
        self.assertIs(rows[2]['default'], False)
        self.assertNotIn('default', rows[3])
        self.assertTrue(all(row['visual'] == 'Example' for row in rows))

    def test_legacy_json_and_capabilities_need_no_shared_file(self):
        self.shared.unlink()
        value = {'schemaVersion': 1, 'objects': {'M': None, 'm': False}, 'properties': [{'visual': 'Different'}]}
        path = self.root / 'references/capabilities/example.json'
        self.write(path, value)
        self.assertEqual(store.read(path), value)

    def test_legacy_articles_keep_absent_source_and_null_source(self):
        self.shared.unlink()
        pages = [{'content': 'plain'}, {'source': None, 'content': None}]
        self.docs.write_text('\n'.join(map(json.dumps, pages)), encoding='utf-8')
        self.assertEqual(store.read_articles(self.docs), pages)

    def test_restores_primary_and_supplemental_sources_with_local_issues(self):
        article = {'url': 'docx://example/test', 'source_issues': [{'topic': 'foreign URL'}],
                   'needs_verification': True, 'content': None,
                   'source': {'$sourceMetadata': 'example', 'original_url': 'http://localhost/a'},
                   'supplemental_source': {'$sourceMetadata': 'example', 'original_url': 'http://localhost/b'}}
        self.docs.write_text(json.dumps(article), encoding='utf-8')
        actual = store.read_articles(self.docs)[0]
        self.assertTrue(actual['needs_verification'])
        self.assertEqual(actual['source_issues'], article['source_issues'])
        self.assertEqual(actual['source']['original_url'], 'http://localhost/a')
        self.assertEqual(actual['supplemental_source']['original_url'], 'http://localhost/b')
        self.assertIs(actual['source']['network_verified'], False)

    def test_unknown_default_format_and_reference_fail(self):
        for marker in [{'format': 'future', 'shared': 'workbook'},
                       {'format': store.DEFAULTS_FORMAT, 'shared': '../outside'},
                       {'format': store.DEFAULTS_FORMAT, 'shared': None}]:
            value = copy.deepcopy(self.compact)
            value['_metadata'] = marker
            self.write(self.defaults, value)
            with self.assertRaises(ValueError):
                store.read(self.defaults)

    def test_conflicting_default_metadata_and_visual_fail(self):
        for change in ['provenance', 'visual']:
            value = copy.deepcopy(self.compact)
            if change == 'visual':
                value['properties'][0]['visual'] = 'Other'
            else:
                value['provenance'] = None
            self.write(self.defaults, value)
            with self.assertRaises(ValueError):
                store.read(self.defaults)

    def test_missing_shared_store_fails_instead_of_returning_partial_data(self):
        self.shared.unlink()
        with self.assertRaises(OSError):
            store.read(self.defaults)

    def test_unknown_or_conflicting_document_sources_fail(self):
        for source in [{'$sourceMetadata': '../outside'}, {'$sourceMetadata': None},
                       {'$sourceMetadata': 'example', 'kind': 'different'}]:
            self.docs.write_text(json.dumps({'source': source}), encoding='utf-8')
            with self.assertRaises(ValueError):
                store.read_articles(self.docs)

    def test_shared_version_is_checked(self):
        self.common['schemaVersion'] = 2
        self.write(self.shared, self.common)
        with self.assertRaises(ValueError):
            store.read(self.defaults)

    def test_independent_expanded_sources_do_not_share_mutable_values(self):
        self.common['documentation']['example']['nested'] = {'items': [1]}
        self.write(self.shared, self.common)
        self.docs.write_text('\n'.join([json.dumps({'source': {'$sourceMetadata': 'example'}})] * 2), encoding='utf-8')
        pages = store.read_articles(self.docs)
        pages[0]['source']['nested']['items'].append(2)
        self.assertEqual(pages[1]['source']['nested']['items'], [1])

    def test_export_materializes_standalone_files_and_keeps_capabilities(self):
        self.docs.write_text(json.dumps({'source': {'$sourceMetadata': 'example', 'original_url': 'x'}, 'content': 'body'}), encoding='utf-8')
        cap = self.root / 'references/capabilities/example.json'
        cap.write_bytes(b'{"objects": {"M": null, "m": false}}\n')
        output = self.base / 'export'
        with patch.object(exporter, 'SKILL', self.root):
            exporter.export_skill(output)
        defaults = json.loads((output / 'references/defaults/example.json').read_text())
        self.assertNotIn('_metadata', defaults)
        self.assertEqual(defaults, store.read(self.defaults))
        article = json.loads((output / 'references/documentation/example.jsonl').read_text())
        self.assertNotIn('$sourceMetadata', article['source'])
        self.assertEqual((output / 'references/capabilities/example.json').read_bytes(), cap.read_bytes())

    def test_export_refuses_existing_output_and_source_subdirectories(self):
        for output in [self.root, self.root / 'nested', self.base]:
            with patch.object(exporter, 'SKILL', self.root), self.assertRaises(ValueError):
                exporter.export_skill(output)
        self.assertFalse((self.root / 'nested').exists())

    def test_invalid_export_input_is_rejected_before_destination_creation(self):
        self.shared.unlink()
        output = self.base / 'export'
        with patch.object(exporter, 'SKILL', self.root), self.assertRaises(OSError):
            exporter.export_skill(output)
        self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
