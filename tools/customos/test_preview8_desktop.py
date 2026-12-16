# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline checks for the user ZIP, no session or real home required."""
from pathlib import Path
import runpy
import tempfile
import unittest

SRC = Path(__file__).resolve().parents[2] / 'custom/desktop'
module = runpy.run_path(str(SRC / 'preview8_desktop.py'))
UUID = module['UUID']
deploy = module['deploy']


class Settings:
    def __init__(self):
        self.items = ['panel-menu@novira']

    def get_strv(self, key):
        return self.items[:]

    def set_strv(self, key, items):
        self.items = items[:]
        return True

    def get_user_value(self, key):
        return self.items


class DesktopTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        base = self.home / 'payload'
        base.mkdir()
        deploy.__globals__['BASE'] = base
        for f in [SRC / 'novira_drives.py', *(SRC / 'data' / UUID).iterdir()]:
            out = base / f.relative_to(SRC / 'data' if f.parent.name == UUID else SRC)
            out.parent.mkdir(exist_ok=True)
            out.write_bytes(f.read_bytes())
        self.settings = Settings()
        self.tray = {'PROFILE': Path('profile'), 'apply': self.apply}
        self.saved = self.home / '.novira-tray-v1.backup'
        self.file = self.home / '.local/share/nemo-python/extensions/novira_drives.py'

    def apply(self, undo=False):
        if undo:
            self.saved.unlink()
        else:
            self.saved.write_bytes(b'new')

    def change(self, undo=False):
        deploy(self.home, self.settings, lambda: None, self.tray, undo)

    def test_idempotent_preserves_unrelated_extensions(self):
        self.change()
        self.change()
        self.assertEqual(self.settings.items.count(UUID), 1)
        self.settings.items.append('user-extension')
        self.change(True)
        self.change(True)
        self.assertEqual(self.settings.items, ['panel-menu@novira', 'user-extension'])
        self.assertFalse(self.file.exists())
        self.assertFalse(self.saved.exists())

    def test_previous_tray_kept(self):
        self.saved.write_bytes(b'old')
        self.change()
        self.change(True)
        self.assertEqual(self.saved.read_bytes(), b'old')

    def test_local_edits_untouched(self):
        self.change()
        self.file.write_bytes(b'local')
        with self.assertRaises(ValueError):
            self.change(True)
        self.assertEqual(self.file.read_bytes(), b'local')

    def test_unowned_file(self):
        self.file.parent.mkdir(parents=True)
        self.file.write_bytes(b'local')
        with self.assertRaises(ValueError):
            self.change()
        self.assertEqual(self.file.read_bytes(), b'local')

    def test_rollback(self):
        def fail():
            raise ValueError('schema mismatch')
        self.tray['apply'] = fail
        with self.assertRaises(ValueError):
            self.change()
        self.assertFalse(self.file.exists())
        self.assertNotIn(UUID, self.settings.items)


if __name__ == '__main__':
    unittest.main()
