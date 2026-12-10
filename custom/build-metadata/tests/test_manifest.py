import importlib.util
from pathlib import Path
import tempfile
import unittest
import subprocess

spec = importlib.util.spec_from_file_location('manifest', Path(__file__).parents[1] / 'manifest.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / 'root'
        self.casper = self.base / 'casper'
        self.admin = self.root / 'var/lib/dpkg'
        self.admin.mkdir(parents=True)
        self.casper.mkdir()
        self.removal = self.casper / 'filesystem.manifest-remove'
        self.removal.write_bytes(b'ubiquity\r\nabsent-package\n')
        self.status = self.admin / 'status'
        self.status.write_text('''Package: alpha
Status: install ok installed
Architecture: amd64
Version: 1:2.0~rc1-3
Description: fixture

Package: library
Status: hold ok installed
Architecture: amd64
Multi-Arch: same
Version: 2.1
Description: fixture

Package: library
Status: install ok installed
Architecture: i386
Multi-Arch: same
Version: 2.1
Description: fixture

Package: old
Status: deinstall ok config-files
Architecture: all
Version: 3
Description: fixture

Package: partial
Status: install ok unpacked
Architecture: all
Version: 4
Description: fixture
''')

    def test_real_dpkg_query_multiarch_filter_and_determinism(self):
        before = self.status.read_bytes(), self.removal.read_bytes()
        first = m.regenerate(self.root, self.casper)
        target = self.casper / 'filesystem.manifest'
        self.assertEqual(target.read_bytes(), b'alpha 1:2.0~rc1-3\nlibrary:amd64 2.1\nlibrary:i386 2.1\n')
        self.assertEqual(first, m.regenerate(self.root, self.casper))
        self.assertEqual(before, (self.status.read_bytes(), self.removal.read_bytes()))
        self.assertEqual(target.stat().st_mode & 0o777, 0o644)
        self.assertEqual(set(p.name for p in self.casper.iterdir()), {'filesystem.manifest', 'filesystem.manifest-remove'})

    def test_check_does_not_create_manifest(self):
        self.assertFalse(m.regenerate(self.root, self.casper, True)['written'])
        self.assertFalse((self.casper / 'filesystem.manifest').exists())

    def test_policy_files_fail_without_replacing_existing_manifest(self):
        target = self.casper / 'filesystem.manifest'
        target.write_bytes(b'original')
        for name in ('filesystem.manifest-desktop', 'filesystem.manifest-minimal-remove'):
            policy = self.casper / name
            policy.write_bytes(b'policy')
            with self.assertRaisesRegex(ValueError, 'Unsupported installer policy'):
                m.regenerate(self.root, self.casper)
            self.assertEqual(target.read_bytes(), b'original')
            policy.unlink()

    def test_symlink_destination_and_status_rejected(self):
        outside = self.base / 'outside'
        outside.write_bytes(b'preserve')
        target = self.casper / 'filesystem.manifest'
        target.symlink_to(outside)
        with self.assertRaises(ValueError):
            m.regenerate(self.root, self.casper)
        self.assertEqual(outside.read_bytes(), b'preserve')
        target.unlink()
        self.status.unlink()
        self.status.symlink_to(outside)
        with self.assertRaises(ValueError):
            m.regenerate(self.root, self.casper)

    def test_empty_duplicate_corrupt_query_rejected(self):
        for query in ('', 'install ok installed\ta\t1\ninstall ok installed\ta\t1\n',
                      'install reinstreq installed\ta\t1\n', 'not-a-row',
                      'install ok installed\ta;bad\t1\n'):
            with self.subTest(query=query), self.assertRaises(ValueError):
                m.inventory(query)

    def test_output_inside_rootfs_rejected(self):
        nested = self.root / 'casper'
        nested.mkdir()
        with self.assertRaises(ValueError):
            m.regenerate(self.root, nested)

    def test_dpkg_failure_preserves_previous_inventory(self):
        target = self.casper / 'filesystem.manifest'
        target.write_bytes(b'previous-valid-inventory\n')
        self.status.write_text('this is not a DPKG database\n')
        with self.assertRaises(subprocess.CalledProcessError):
            m.regenerate(self.root, self.casper)
        self.assertEqual(target.read_bytes(), b'previous-valid-inventory\n')
        self.assertFalse(list(self.casper.glob('.customos-manifest-*')))


if __name__ == '__main__':
    unittest.main()
