from pathlib import Path
import hashlib
import os
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import bridge


class Zalo(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name).resolve()
        self.desktop = self.home / 'Desktop'
        self.desktop.mkdir()
        self.prefix = self.home / '.local/share/novira/bridge' / ('a' * 64)
        self.outer = self.prefix / 'drive_c/users/test/AppData/Local/Programs/Zalo/Zalo.exe'
        self.main = self.outer.parent / 'Zalo-26.11.12/Zalo.exe'
        self.main.parent.mkdir(parents=True)
        data = bytearray(512)
        data[:2] = b'MZ'
        data[60] = 128
        data[128:134] = b'PE\0\0L\x01'
        data[150] = 2
        self.main.write_bytes(data)
        self.outer.write_bytes(data + b'outer')
        self.digest = hashlib.sha256(data).hexdigest()

    def test_versioned_zalo_and_shortcuts(self):
        self.assertEqual(bridge.detected_launcher(self.prefix), self.main)
        icon = (self.home / '.local/share/icons/novira-bridge' / (self.digest + '.png')).as_posix()
        with patch.object(bridge, 'desktop_dir', return_value=self.desktop), \
                patch.object(bridge, 'extract_icon', return_value=icon):
            bridge.add_start_entry(self.prefix, self.main, self.home, self.fail)
        start, = (self.home / '.local/share/applications').glob('*.desktop')
        desktop, = self.desktop.glob('*.desktop')
        self.assertEqual(start.read_bytes(), desktop.read_bytes())
        if os.name == 'posix':
            self.assertEqual(desktop.stat().st_mode & 0o777, 0o700)
        self.assertIn('Name=Zalo\nIcon=' + icon + '\n', start.read_text(encoding='utf8'))
        key, encoded, digest = start.read_text(encoding='utf8').split('--installed ')[1].split()
        self.assertEqual(key, self.prefix.name)
        self.assertEqual(digest, self.digest)
        args, _, _ = bridge.installed_command(self.prefix, encoded, digest, ':0', 'auth')
        self.assertIn('--disable-gpu', args)
        self.assertTrue(args[-2].endswith('/Zalo-26.11.12/Zalo.exe'))
        self.assertIn('wineserver64', bridge.ZALO_RUN)
        self.main.unlink()
        self.assertIsNotNone(bridge.stale_entry(self.prefix, desktop))

    def test_multiple_versions_need_manual_choice(self):
        another = self.outer.parent / 'Zalo-26.11.13/Zalo.exe'
        another.parent.mkdir()
        another.write_bytes(self.main.read_bytes())
        self.assertIsNone(bridge.detected_launcher(self.prefix))

    def test_init_separate_from_app(self):
        with TemporaryDirectory() as folder, patch.object(bridge, 'ready', side_effect=[False, True]), \
                patch.object(bridge, 'execute') as run:
            self.assertTrue(bridge.initialize(Path(folder), ':0', 'auth', self.fail))
            self.assertIn('--unsetenv', run.call_args.args[0])
            self.assertNotIn('--unsetenv', bridge.runner(self.prefix, ':0', 'auth'))
