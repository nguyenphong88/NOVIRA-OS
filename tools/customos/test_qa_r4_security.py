"""Host-side regression tests for the R4 offline report. No APT calls."""
import hashlib
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location('r4_security', Path(__file__).with_name('qa-r4-security.py'))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class SignedIndexes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        prefix = 'security.ubuntu.com_ubuntu_dists_noble-security_'
        (self.base / (prefix + 'InRelease')).write_bytes(b'untrusted raw bytes')
        self.text = 'Origin: Ubuntu\nSuite: noble-security\nCodename: noble\nDate: fixture\nSHA256:\n'
        for part in ['main', 'universe', 'restricted', 'multiverse']:
            self.path = self.base / (prefix + part + '_binary-amd64_Packages')
            data = part.encode()
            self.path.write_bytes(data)
            self.text += f' {hashlib.sha256(data).hexdigest()} {len(data)} {part}/binary-amd64/Packages\n'

    def read(self):
        return [f.read() for f in audit.signed_indexes(self.base)]

    def test_authenticated_output_only(self):
        with patch.object(subprocess, 'check_output', return_value=self.text.encode()) as verify:
            self.assertEqual(self.read(), [b'main', b'universe', b'restricted', b'multiverse'])
            self.assertEqual(verify.call_args.kwargs['input'], b'untrusted raw bytes')

    def test_failed_verification(self):
        with patch.object(subprocess, 'check_output', side_effect=subprocess.CalledProcessError(1, 'gpgv')):
            with self.assertRaises(subprocess.CalledProcessError):
                self.read()

    def test_different_suite_or_duplicate_hash(self):
        for text in (self.text.replace('noble-security', 'noble-updates'),
                     self.text + self.text.splitlines()[-1] + '\n'):
            with patch.object(subprocess, 'check_output', return_value=text.encode()):
                with self.assertRaises(ValueError):
                    self.read()

    def test_mismatching_bytes(self):
        self.path.write_bytes(b'MULTIVERSE')
        with patch.object(subprocess, 'check_output', return_value=self.text.encode()):
            with self.assertRaises(ValueError):
                self.read()

    def test_distinct_binary_thresholds(self):
        rows = {f'pkg{i}': dict(installed='1', review=[['2', 'USN']], advisory_severity='High')
                for i in range(17)}
        for name, floor in [('telnet', '0.17+2.5-3ubuntu4.2'), ('inetutils-telnet', '2:2.5-3ubuntu4.2')]:
            rows[name] = dict(installed='1', review=[['1.1', 'USN'], [floor, 'USN']], advisory_severity='High')
        data = audit.prepare(dict(
            candidates=rows,
            inventory_sha256='dfbb022834a29bfeb1fe1bd8bd917625729a915a5ff5d8ec5a11fb72df29fdec',
            feed_sha256='20e1337c5f4478ec65b32a82375cf95e9fa30813519611ad45fdc9bb6727a341'))
        self.assertIn(b'telnet 1 0.17+2.5-3ubuntu4.2\n', data)
        self.assertIn(b'inetutils-telnet 1 2:2.5-3ubuntu4.2\n', data)


if __name__ == '__main__':
    unittest.main()
