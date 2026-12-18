"""Run in an unprivileged Linux guest. No Wine or real user profile needed."""
import fcntl
from pathlib import Path
import runpy
import tempfile
import unittest

installed = Path('/usr/bin/novira-zalo-recovery')
mod = runpy.run_path(str(installed)) if installed.is_file() else None


@unittest.skipUnless(mod, 'Requires Linux guest with the packaged tool')
class RecoveryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.old = self.home / '.local/share/novira/bridge' / mod['KEY']
        self.old.mkdir(parents=True, mode=0o700)
        self.saved = self.old.with_name(mod['BACKUP'])
        (self.old / 'data').write_bytes(b'sample')
        self.api = {'ZALO_MAIN': 'main', 'ZALO_SHA': 'hash', 'zalo_runtime': lambda _: False,
                    'installed_file': lambda *_: ('main', 'x86', 'hash')}

    def test_roundtrip(self):
        choice = self.check()
        self.assertEqual(choice[0], 'archive')
        self.assertEqual(self.check(choice)[0], 'saved')
        self.assertFalse(self.old.exists())
        reverse = self.check()
        self.assertEqual(reverse[0], 'restore')
        self.assertEqual(self.check(reverse)[0], 'restored')
        self.assertEqual((self.old / 'data').read_bytes(), b'sample')

    def check(self, request=None):
        return mod['examine'](self.home, self.api, request)

    def test_busy(self):
        import os
        fd = os.open(self.old, os.O_RDONLY)
        self.addCleanup(os.close, fd)
        choice = self.check()
        fcntl.flock(fd, fcntl.LOCK_EX)
        self.assertEqual(self.check(choice)[0], 'busy')
        self.assertFalse(self.saved.exists())

    def test_invalid(self):
        self.api['installed_file'] = lambda *_: ('main', 'x86', 'other')
        self.assertEqual(self.check()[0], 'unknown')

    def test_modern(self):
        choice = self.check()
        self.api['zalo_runtime'] = lambda _: True
        self.assertEqual(self.check(choice)[0], 'modern')
        self.assertFalse(self.saved.exists())

    def test_conflict(self):
        choice = self.check()
        self.saved.mkdir()
        self.assertEqual(self.check(choice)[0], 'conflict')
        self.assertTrue((self.old / 'data').exists())

    def test_swap(self):
        choice = self.check()
        self.old.rename(self.home / 'first')
        self.old.mkdir(mode=0o700)
        self.assertRaises(ValueError, self.check, choice)

    def test_link(self):
        self.old.rename(self.home / 'outside')
        self.old.symlink_to(self.home / 'outside')
        self.assertRaises(OSError, self.check)

    def test_permissions(self):
        self.old.chmod(0o755)
        self.assertRaises(ValueError, self.check)


if __name__ == '__main__':
    unittest.main()
