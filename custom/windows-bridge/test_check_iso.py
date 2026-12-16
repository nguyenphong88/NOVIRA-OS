import unittest
from check_iso import BRIDGE, REQUIRED, verify


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.full = ''.join(f'{pkg} 1\n' for pkg in sorted(REQUIRED - {BRIDGE})) + BRIDGE + ' 0.1~lab11.1\n'

    def test_installed(self):
        verify(self.full.replace('wine64 ', 'wine64:amd64 '), 'ubiquity\n', True)
        verify('wine 1\n', '', False)

    def test_wrong_runtime(self):
        for bad in ('wine32:amd64', 'wine32'):
            with self.assertRaises(ValueError):
                verify(self.full.replace('wine32:i386', bad), '', True)

    def test_installer(self):
        for bad in ('wine32', 'wine32:i386', 'wine64:amd64 1', BRIDGE):
            with self.assertRaises(ValueError):
                verify(self.full, bad, True)

    def test_lab_mismatch(self):
        with self.assertRaises(ValueError):
            verify(self.full.replace('lab11.1', 'lab9'), '', True)
        with self.assertRaises(ValueError):
            verify(self.full, '', False)
