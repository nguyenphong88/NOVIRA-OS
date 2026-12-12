from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import associations
import bridge


class Tests(unittest.TestCase):
    def test_pe(self):
        for machine, arch in [(b'L\x01', 'x86'), (b'd\x86', 'x64')]:
            data = bytearray(512)
            data[:2] = b'MZ'
            data[60] = 128
            data[128:134] = b'PE\0\0' + machine
            data[150] = 2
            self.assertEqual(bridge.identify(Path('Tệp.EXE'), data), ('EXE', arch))
            data[151] = 32
            with self.assertRaises(ValueError):
                bridge.identify(Path('dll.exe'), data)

    def test_untrusted(self):
        for name in ('a.exe', 'a.msi', 'a.bat'):
            with self.assertRaises(ValueError):
                bridge.identify(Path(name), b'wrong')

    def test_msi(self):
        args = bridge.command('MSI', 'prefix', 'file; false', ':0', 'auth')
        self.assertEqual(args[-3:], ['msiexec', '/i', '/tmp/setup.msi'])
        self.assertIn('file; false', args)
        self.assertIn('--unshare-all', args)

    def test_restore(self):
        defaults = dict.fromkeys(associations.TYPES, 'original.desktop')
        def mime(op, value, key):
            if op == 'query':
                return defaults[key]
            defaults[key] = value
        with TemporaryDirectory() as tmp, patch.object(associations, 'mime', mime):
            target = Path(tmp) / 'backup'
            associations.configure(target, True)
            self.assertEqual(set(defaults.values()), {associations.HANDLER})
            defaults[associations.TYPES[0]] = 'changed.desktop'
            associations.configure(target, False)
            self.assertEqual(set(defaults.values()), {'original.desktop', 'changed.desktop'})
