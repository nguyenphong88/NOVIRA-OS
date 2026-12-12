import os
from pathlib import Path
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
import sync_skel as m


class DesktopTemplate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / 'usr/share/applications' / m.LAUNCHER
        self.dst = self.root / 'etc/skel/Desktop' / m.LAUNCHER
        for f in (self.src, self.dst):
            f.parent.mkdir(parents=True)
        upstream = BASE.parents[1] / 'packages/caramos-app-center/usr/share/applications' / m.LAUNCHER
        original = upstream.read_text(encoding='utf8')
        self.dst.write_bytes(original.encode())
        self.src.write_bytes(original.replace('Name=CaramOS App Center','Name=App Center')
                             .replace('Name[vi]=App Center CaramOS','Name[vi]=Kho ứng dụng')
                             .replace('Icon=caramos-logo','Icon=customos-app-center').encode())

    def test_sync_once(self):
        self.assertTrue(m.sync(self.root))
        self.assertEqual(self.src.read_bytes(), self.dst.read_bytes())
        if os.name == 'posix':
            self.assertEqual(self.dst.stat().st_mode & 0o7777, 0o755)
        self.assertFalse(m.sync(self.root))
        self.assertEqual(list(self.dst.parent.iterdir()), [self.dst])

    def test_unknown_contents(self):
        for f in (self.src, self.dst):
            original = f.read_bytes()
            f.write_bytes(b'local edit')
            before = self.dst.read_bytes()
            with self.assertRaises(ValueError):
                m.sync(self.root)
            self.assertEqual(before, self.dst.read_bytes())
            f.write_bytes(original)

    @unittest.skipUnless(os.name == 'posix', 'Linux staged filesystem')
    def test_link_to_home(self):
        personal = self.root / 'home/user/Desktop' / m.LAUNCHER
        personal.parent.mkdir(parents=True)
        self.dst.rename(personal)
        self.dst.symlink_to(personal)
        with self.assertRaises(ValueError):
            m.sync(self.root)
