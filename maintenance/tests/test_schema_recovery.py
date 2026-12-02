import importlib.util
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('recovery',(Path(__file__).resolve().parents[2] / 'scripts')/'recover-desktop-schemas.py')
recovery=importlib.util.module_from_spec(spec);spec.loader.exec_module(recovery)
VERSION='2.159.1231.0'
URL='https://download.microsoft.com/download/example/PBIDesktop.exe'
MANIFEST=f'''PackageIdentifier: Microsoft.PowerBI
PackageVersion: {VERSION}
InstallerType: burn
Installers:
- Architecture: x64
  InstallerUrl: {URL}
  InstallerSha256: {'a'*64}
ManifestType: installer
'''


class RecoveryTests(unittest.TestCase):
    def test_exact_manifest_source(self):
        self.assertEqual(recovery.manifest_installer(MANIFEST,VERSION),(URL,'a'*64))

    def test_wrong_release_rejected(self):
        with self.assertRaisesRegex(ValueError,'mismatch'):
            recovery.manifest_installer(MANIFEST,'2.160.0.0')

    def test_other_package_rejected(self):
        with self.assertRaisesRegex(ValueError,'mismatch'):
            recovery.manifest_installer(MANIFEST.replace('Microsoft.PowerBI','Someone.PowerBI'),VERSION)

    def test_ambiguous_installer_rejected(self):
        with self.assertRaisesRegex(ValueError,'ambiguous'):
            recovery.manifest_installer(MANIFEST.replace('ManifestType:',f'  InstallerUrl: {URL}\nManifestType:'),VERSION)

    def test_hash_is_mandatory(self):
        with self.assertRaisesRegex(ValueError,'SHA-256'):
            recovery.manifest_installer(MANIFEST.replace('a'*64,'not-a-hash'),VERSION)

    def test_untrusted_downloads_rejected(self):
        for url in [URL.replace('download.microsoft.com','example.com'),URL+'?query=1',URL+'#x',URL.replace('https:','http:'),URL.replace('https://','https://user:pass@')]:
            with self.subTest(url=url),self.assertRaises(ValueError):
                recovery.trusted_url(url,'download.microsoft.com')

    def test_installer_layout_not_guessed(self):
        with self.assertRaisesRegex(ValueError,'Burn'):
            recovery.manifest_installer(MANIFEST.replace('burn','msi'),VERSION)

    def test_cabinet_ranges_use_bounds_and_header(self):
        def cabinet():
            b=bytearray(40);b[:4]=b'MSCF';struct.pack_into('<I',b,8,40);b[24:26]=b'\x03\x01';return b
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/'archive';f.write_bytes(b'prefix'+cabinet()+b'tail'+cabinet()+b'MSCF')
            self.assertEqual(recovery.cabinet_ranges(f),[(6,40),(50,40)])
            f.write_bytes(b'prefix'+cabinet())
            with self.assertRaisesRegex(ValueError,'cabinets not found'):
                recovery.cabinet_ranges(f)

    def test_range_copy_is_exact_and_fails_on_truncation(self):
        with tempfile.TemporaryDirectory() as td:
            a=Path(td)/'a';a.write_bytes(b'0123456789')
            recovery.copy_range(a,Path(td)/'b',2,4)
            self.assertEqual((Path(td)/'b').read_bytes(),b'2345')
            with self.assertRaisesRegex(ValueError,'Truncated'):
                recovery.copy_range(a,Path(td)/'c',9,4)

    def test_mapping_keys_cannot_be_paths_or_switches(self):
        self.assertEqual(recovery.safe_key('fil_A0.abc'),'fil_A0.abc')
        for key in ['../outside','/absolute','-switch','a\\b','*','']:
            with self.subTest(key=key),self.assertRaises(ValueError):recovery.safe_key(key)

    def test_tool_warnings_fail_and_remain_in_logs(self):
        with tempfile.TemporaryDirectory() as td:
            command=recovery.Commands(Path(td))
            response=subprocess.CompletedProcess(['7z'],1,'Warnings: 1\nArchive is incomplete','')
            with patch.object(recovery.subprocess,'run',return_value=response),self.assertRaisesRegex(ValueError,'warning'):
                command.run('extract',['7z'])
            self.assertEqual(json.loads((Path(td)/'commands.json').read_text())[0]['stdout'],response.stdout)

    def test_stderr_not_silenced_even_with_zero_exit(self):
        with tempfile.TemporaryDirectory() as td:
            response=subprocess.CompletedProcess(['tool'],0,'','Publisher verification warning')
            with patch.object(recovery.subprocess,'run',return_value=response),self.assertRaisesRegex(ValueError,'Publisher verification warning'):
                recovery.Commands(Path(td)).run('verify',['tool'])

    def test_stdout_warning_not_silenced_with_zero_exit(self):
        with tempfile.TemporaryDirectory() as td:
            response=subprocess.CompletedProcess(['7z'],0,'WARNINGS:\nUnexpected archive tail','')
            with patch.object(recovery.subprocess,'run',return_value=response),self.assertRaisesRegex(ValueError,'warning'):
                recovery.Commands(Path(td)).run('extract',['7z'])
            self.assertIn('Unexpected archive tail',(Path(td)/'commands.json').read_text())

    def test_timeout_retains_partial_warning_output(self):
        with tempfile.TemporaryDirectory() as td:
            failure=subprocess.TimeoutExpired(['tool'],180,output=b'Partial output',stderr=b'Verification warning')
            with patch.object(recovery.subprocess,'run',side_effect=failure),self.assertRaisesRegex(ValueError,'timed out'):
                recovery.Commands(Path(td)).run('verify',['tool'])
            result=json.loads((Path(td)/'commands.json').read_text())[0]
            self.assertTrue(result['timedOut'])
            self.assertEqual(result['stderr'],'Verification warning')
            self.assertEqual(result['stdout'],'Partial output')

    def test_existing_output_is_never_reused_or_removed(self):
        with tempfile.TemporaryDirectory() as td:
            sentinel=Path(td)/'keep';sentinel.write_text('keep')
            argv=['recover','--version',VERSION,'--schema','https://developer.microsoft.com/json-schemas/test/schema.json','--output',td]
            with patch.object(recovery.sys,'argv',argv),self.assertRaises(SystemExit) as error:
                recovery.main()
            self.assertEqual(error.exception.code,2)
            self.assertEqual(sentinel.read_text(),'keep')


if __name__=='__main__':unittest.main()
