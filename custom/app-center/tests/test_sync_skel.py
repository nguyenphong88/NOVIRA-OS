import os
from pathlib import Path
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]
UPSTREAM = Path(os.environ.get('CUSTOMOS_UPSTREAM_APP_CENTER', BASE.parents[1] / 'packages/caramos-app-center'))
sys.path.insert(0, str(BASE))
import sync_skel as m


class DesktopTemplate(unittest.TestCase):
    def test_secondary_launchers(self):
        upstream = UPSTREAM
        entries = {}
        for name in m.EXTRA:
            path = self.root/name
            path.parent.mkdir(parents=True, exist_ok=True)
            entries[path] = (upstream/name).read_text(encoding='utf8').encode()
            path.write_bytes(entries[path])
        path.write_bytes(b'local edit')
        with self.assertRaises(ValueError):
            m.sync_extra(self.root, upstream)
        for original, data in entries.items():
            if original != path:
                self.assertEqual(original.read_bytes(), data)
        path.write_bytes(entries[path])
        self.assertEqual(m.sync_extra(self.root, upstream), 4)
        self.assertEqual(m.sync_extra(self.root, upstream), 0)
        for path, data in entries.items():
            new = path.read_bytes()
            self.assertIn('Name[vi]=Kho ứng dụng'.encode(), new)
            self.assertIn(b'Icon=customos-app-center', new)
            def preserved(content):
                return [line for line in content.splitlines()
                        if not line.startswith((b'Name=', b'Name[vi]=', b'Icon='))]
            if path.name.endswith('-link.desktop'):
                self.assertNotIn(b'vietnamlinuxfamily', new)
                self.assertNotIn(b'MimeType=', new)
                self.assertNotIn(b'%u', new)
                self.assertIn(b'Hidden=true', new)
                continue
            if path.name.endswith('-windows.desktop'):
                self.assertNotIn(b'CaramOS', new)
                path.write_bytes(new.replace(b'program\n', b'program on CaramOS\n')
                                 .replace('Windows\n'.encode(), 'Windows trên CaramOS\n'.encode()))
                self.assertEqual(m.sync_extra(self.root, upstream), 1)
                self.assertEqual(path.read_bytes(), new)
                data = data.replace(b' on CaramOS\n', b'\n').replace(' trên CaramOS\n'.encode(), b'\n')
            self.assertEqual(preserved(data), preserved(new))

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / 'usr/share/applications' / m.LAUNCHER
        self.dst = self.root / 'etc/skel/Desktop' / m.LAUNCHER
        for f in (self.src, self.dst):
            f.parent.mkdir(parents=True)
        upstream = UPSTREAM / 'usr/share/applications' / m.LAUNCHER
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
