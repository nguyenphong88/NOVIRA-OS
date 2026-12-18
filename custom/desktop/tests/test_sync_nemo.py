# SPDX-License-Identifier: GPL-3.0-or-later
import configparser
import os
from pathlib import Path
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
import sync_nemo as m


class NemoShortcutTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.target = self.root / m.SHORTCUT
        self.target.parent.mkdir(parents=True)
        source = BASE.parents[1] / 'config/includes.chroot' / m.SHORTCUT
        self.original = source.read_text(encoding='utf-8').encode()
        self.target.write_bytes(self.original)
        self.target.chmod(0o755)
        self.home = self.root / 'home/qa/Desktop/nemo.desktop'
        self.home.parent.mkdir(parents=True)
        self.home.write_bytes(self.original)

    def test_explorer_offline_only(self):
        for rel in (m.EXPLORER, m.RELOAD):
            (self.root / rel).parent.mkdir(parents=True)
        with self.assertRaises(ValueError):
            m.stage_explorer(self.root, verify=True)
        self.assertTrue(m.stage_explorer(self.root))
        self.assertFalse(m.stage_explorer(self.root))
        self.assertFalse(m.stage_explorer(self.root, verify=True))
        self.assertIn(b'show-reload-icon-toolbar=true', (self.root / m.RELOAD).read_bytes())
        self.assertEqual(self.home.read_bytes(), self.original)

    def test_explorer_conflict_before_writes(self):
        for rel in (m.EXPLORER, m.RELOAD):
            (self.root / rel).parent.mkdir(parents=True)
        (self.root / m.RELOAD).write_bytes(b'custom')
        with self.assertRaises(ValueError):
            m.stage_explorer(self.root)
        self.assertFalse((self.root / m.EXPLORER).exists())
        self.assertEqual((self.root / m.RELOAD).read_bytes(), b'custom')

    def test_local_labels_preserve_actions_and_existing_homes(self):
        self.assertTrue(m.sync(self.root))
        entry = configparser.ConfigParser(interpolation=None)
        entry.read(self.target, encoding='utf-8')
        main = entry['Desktop Entry']
        self.assertEqual(main['Name'], 'File Explorer')
        self.assertEqual(main['Name[vi]'], 'Tệp')
        self.assertIn('thư mục;', main['Keywords[vi]'])
        self.assertEqual(main['Exec'], 'nemo %U')
        self.assertEqual(main['Actions'], 'open-home;open-computer;open-trash;')
        self.assertEqual(self.target.read_bytes().split(b'[Desktop Action', 1)[1],
                         self.original.split(b'[Desktop Action', 1)[1])
        self.assertEqual(self.home.read_bytes(), self.original)
        self.assertFalse(m.sync(self.root))
        if os.name == 'posix':
            self.assertEqual(self.target.stat().st_mode & 0o7777, 0o755)
        self.assertEqual(list(self.target.parent.iterdir()), [self.target])

    def test_grid_is_new_user_only_and_idempotent(self):
        self.assertTrue(m.seed_grid(self.root))
        self.assertFalse(m.seed_grid(self.root))
        grid = self.root / m.GRID
        config = configparser.ConfigParser()
        config.read(grid)
        self.assertEqual(config['desktop-monitor-0']['desktop-grid-adjust'], '69;100;')
        self.assertFalse((self.root / 'home/qa/.config').exists())
        grid.write_bytes(b'custom')
        with self.assertRaises(ValueError):
            m.seed_grid(self.root)
        self.assertEqual(grid.read_bytes(), b'custom')

    @unittest.skipUnless(os.name == 'posix', 'Linux symlinks')
    def test_grid_refuses_redirect(self):
        (self.root / 'etc/skel/.config').symlink_to(self.home.parent, target_is_directory=True)
        with self.assertRaises(ValueError):
            m.seed_grid(self.root)
        self.assertFalse((self.home.parent / 'nemo').exists())

    def test_refuse_modified_before_and_after_sync(self):
        for localized in (False, True):
            self.target.write_bytes(self.original)
            if localized:
                m.sync(self.root)
            altered = self.target.read_bytes().replace(b'Exec=nemo %U', b'Exec=other')
            self.target.write_bytes(altered)
            with self.assertRaises(ValueError):
                m.sync(self.root)
            self.assertEqual(self.target.read_bytes(), altered)

    @unittest.skipUnless(os.name == 'posix', 'Linux symlinks')
    def test_refuse_redirect_to_user_desktop(self):
        self.home.chmod(0o755)
        self.target.unlink()
        self.target.parent.rmdir()
        self.target.parent.symlink_to(self.home.parent, target_is_directory=True)
        with self.assertRaises(ValueError):
            m.sync(self.root)
        self.assertEqual(self.home.read_bytes(), self.original)

    @unittest.skipUnless(os.name == 'posix', 'Linux file permissions')
    def test_refuse_changed_permissions(self):
        self.target.chmod(0o644)
        with self.assertRaises(ValueError):
            m.sync(self.root)
        self.assertEqual(self.target.read_bytes(), self.original)
