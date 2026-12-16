import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import bridge


class ShortcutPolicy(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.prefix = self.home / ('a' * 64)
        self.desktop = self.home / 'Desktop'
        self.desktop.mkdir()

    def exe(self, relative):
        path = self.prefix / 'drive_c' / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        data = bytearray(512)
        data[:2] = b'MZ'
        data[60] = 128
        data[128:134] = b'PE\0\0L\x01'
        data[150] = 2
        path.write_bytes(data)
        return path

    def test_runtime_names_and_pins(self):
        for name in ('VC_REDIST.x64.exe', 'vcredist_x86.exe', 'vc_runtimeMinimum_x86.msi',
                     'NDP48-x86-x64-AllOS-ENU.exe', 'dotnetfx35.exe', '.NET Framework 3.5.exe',
                     'DirectX_Jun2010_redist.exe', 'DXSETUP.exe', 'dxwebsetup.exe',
                     'Microsoft Visual C++ 2015.exe', 'windowsdesktop-runtime-8-x86.exe'):
            with self.subTest(name=name):
                self.assertTrue(bridge.runtime_file(Path(name)))
        for item in bridge.CATALOG:
            self.assertTrue(bridge.runtime_file(Path('renamed.exe'), item.sha256))
        self.assertFalse(bridge.runtime_file(Path('UltraViewer_setup.exe')))

    def test_manual_and_generic_skip_runtime(self):
        exe = self.exe('Program Files/Tools/dxsetup.exe')
        with self.assertRaises(ValueError):
            bridge.shortcut(self.prefix, exe, self.desktop)
        with patch.object(bridge, 'desktop_dir', return_value=self.desktop), self.assertRaises(ValueError):
            bridge.add_start_entry(self.prefix, exe, self.home, self.fail)
        self.assertFalse(list(self.home.rglob('*.desktop')))

    def test_detect_new_application_only(self):
        self.exe('Program Files/Existing/App.exe')
        before = bridge.program_candidates(self.prefix)
        for name in ('unins000', 'Updater', 'Service', 'AppHelper', 'DXSETUP', 'CrashReporter'):
            self.exe('Program Files (x86)/Tools/' + name + '.exe')
        self.exe('Program Files/Common Files/App.exe')
        self.exe('windows/system32/cmd.exe')
        self.assertIsNone(bridge.new_program(self.prefix, before))
        main = self.exe('Program Files (x86)/Tools/UltraViewer.exe')
        self.assertEqual(bridge.new_program(self.prefix, before), main)
        self.exe('users/test/AppData/Local/Programs/Test/Other.exe')
        self.assertIsNone(bridge.new_program(self.prefix, before))
        self.assertIsNone(bridge.new_program(self.prefix, None))

    def test_repair_missing_desktop_keeps_existing_start(self):
        main = self.exe('Program Files/Example/Example.exe')
        start = bridge.shortcut(self.prefix, main, self.home / '.local/share/applications')
        start.write_bytes(b'user-owned')
        with patch.object(bridge, 'desktop_dir', return_value=self.desktop), \
                patch.object(bridge, 'extract_icon', return_value='application-x-executable'):
            messages = []
            bridge.add_start_entry(self.prefix, main, self.home, messages.append)
        self.assertEqual(start.read_bytes(), b'user-owned')
        self.assertIn('Name=Example\n', (self.desktop / start.name).read_text())
        self.assertIn('Không ghi đè', messages[0])
