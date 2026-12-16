import json
from pathlib import Path
import tempfile
import unittest

from preview9 import configure, FALLBACK, HANDLER, TYPES
from check_iso import verify, REQUIRED, P9_GRAPHICS


class Preview9(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        apps = self.root / 'usr/share/applications'
        apps.mkdir(parents=True)
        for name, cmd in ((HANDLER, 'novira-windows-bridge'), (FALLBACK, 'caramos-app-center --windows-file')):
            (apps / name).write_text('[Desktop Entry]\nExec=/usr/bin/' + cmd +
                                     ' %f\nMimeType=' + ';'.join(TYPES) + ';\n')
        self.skel = self.root / 'etc/skel'
        self.mime = self.skel / '.config/mimeapps.list'
        self.mime.parent.mkdir(parents=True)
        self.mime.write_text('[Default Applications]\ntext/plain=xed.desktop\n')
        self.backup = self.skel / '.local/state/novira/mime.json'

    def test_twice(self):
        configure(self.root)
        configure(self.root)
        text = self.mime.read_text()
        for mime in TYPES:
            self.assertEqual(text.count(mime + '=' + HANDLER), 1)
        self.assertIn('text/plain=xed.desktop', text)
        self.assertEqual(json.loads(self.backup.read_bytes()), dict.fromkeys(TYPES, FALLBACK))

    def test_preserve_existing(self):
        self.mime.write_text(self.mime.read_text() + TYPES[0] + '=test.desktop\n')
        with self.assertRaises(ValueError):
            configure(self.root)
        self.assertFalse(self.backup.exists())
        self.assertIn('test.desktop', self.mime.read_text())

    def test_manifest(self):
        packages = dict.fromkeys(REQUIRED | P9_GRAPHICS, '1')
        packages.update(dict.fromkeys(('wine', 'wine32:i386', 'wine64'), '9.0~repack-4build3'))
        packages['novira-windows-bridge'] = '0.1~lab12.4'
        text = ''.join(f'{k} {v}\n' for k, v in packages.items())
        verify(text, 'ubiquity', True, True)
        for wrong in (text.replace('lab12.4', 'lab12.1'), text.replace('libgl1:i386', 'libgl1'),
                      text + 'wine64 2\n', text.replace('wine32:i386 9.', 'wine32:i386 8.')):
            with self.assertRaises(ValueError):
                verify(wrong, '', True, True)
        with self.assertRaises(ValueError):
            verify(text, 'libvulkan1:i386', True, True)
