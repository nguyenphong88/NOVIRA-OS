"""Exercise the real dpkg-divert against a user-owned temporary root/database."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]
ENTRY = '/usr/share/ubiquity-slideshow/slides/index.html'
PACKAGE = 'customos-branding-ubiquity'


@unittest.skipUnless(shutil.which('dpkg-divert') and os.name == 'posix', 'Linux dpkg-divert required')
class DiversionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / 'root'
        (self.root / 'var/lib/dpkg').mkdir(parents=True)
        (self.root / 'var/lib/dpkg/status').write_text('')
        self.entry = self.root / ENTRY.lstrip('/')
        self.entry.parent.mkdir(parents=True)
        self.entry.write_text('UPSTREAM\n')
        self.alternate = self.entry.with_name(self.entry.name + '.customos-upstream')
        binary = Path(self.temp.name) / 'bin'
        binary.mkdir()
        wrapper = binary / 'dpkg-divert'
        wrapper.write_text('#!/bin/sh\nexec /usr/bin/dpkg-divert --root "$BRANDING_TEST_ROOT" "$@"\n')
        wrapper.chmod(0o755)
        self.env = dict(os.environ, PATH=str(binary) + ':' + os.environ['PATH'], BRANDING_TEST_ROOT=str(self.root))

    def tearDown(self):
        self.temp.cleanup()

    def script(self, name, action, check=True):
        return subprocess.run(['/bin/sh', str(BASE / 'debian' / (PACKAGE + '.' + name)), action], env=self.env, capture_output=True, text=True, check=check)

    def test_install_upgrade_remove_and_purge_restore_latest_upstream(self):
        self.script('preinst', 'install')
        self.assertEqual(self.alternate.read_text(), 'UPSTREAM\n')
        self.assertFalse(self.entry.exists())
        target = self.root / 'usr/share/customos/branding/slideshow/slides/index.html'
        target.parent.mkdir(parents=True)
        target.write_text('CUSTOM\n')
        self.entry.symlink_to('../../customos/branding/slideshow/slides/index.html')
        self.assertEqual(self.entry.read_text(), 'CUSTOM\n')
        self.script('preinst', 'upgrade')
        self.script('preinst', 'upgrade')
        self.script('postrm', 'abort-upgrade')
        self.assertEqual(self.entry.read_text(), 'CUSTOM\n')
        # A dependency upgrade writes its entry to the diverted upstream path.
        self.alternate.write_text('UPSTREAM V2\n')
        self.entry.unlink()  # dpkg removes integration-owned payload before postrm remove.
        self.script('postrm', 'remove')
        self.assertEqual(self.entry.read_text(), 'UPSTREAM V2\n')
        self.assertFalse(self.alternate.exists())
        self.script('postrm', 'purge')
        self.assertEqual(self.entry.read_text(), 'UPSTREAM V2\n')

    def test_aborted_fresh_install_restores_original(self):
        self.script('preinst', 'install')
        self.script('postrm', 'abort-install')
        self.assertEqual(self.entry.read_text(), 'UPSTREAM\n')

    def test_foreign_diversion_is_rejected_without_mutation(self):
        subprocess.run(['dpkg-divert', '--package', 'other-package', '--add', '--rename', '--divert', ENTRY + '.other', ENTRY], env=self.env, check=True, capture_output=True)
        result = self.script('preinst', 'install', check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn('Another package', result.stderr)
        self.assertEqual((self.root / (ENTRY.lstrip('/') + '.other')).read_text(), 'UPSTREAM\n')
        self.assertFalse(self.alternate.exists())


if __name__ == '__main__':
    unittest.main()
