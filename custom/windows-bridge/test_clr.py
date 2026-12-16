from pathlib import Path
import hashlib
import os
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import bridge


def executable(plus=False):
    data = bytearray(512)
    data[:2] = b'MZ'
    data[60] = 128
    data[128:132] = b'PE\0\0'
    base = 112 if plus else 96
    struct.pack_into('<H', data, 132, 0x8664 if plus else 0x14c)
    struct.pack_into('<HHH', data, 148, base + 128, 2, 0x20b if plus else 0x10b)
    struct.pack_into('<I', data, 152 + base - 4, 16)
    struct.pack_into('<II', data, 152 + base + 112, 0x1000, 72)
    return data


class ClrConfirmation(unittest.TestCase):
    def test_only_declared_directory(self):
        for plus in (True, False):
            data = executable(plus)
            offset = 152 + (112 if plus else 96)
            self.assertIn('mscoree', bridge.clr_notice(data))
            self.assertEqual('', bridge.clr_notice(data[:offset + 119]))
            for pos, value in ((148, 96), (offset - 4, 14), (offset + 112, 0), (offset + 116, 0)):
                bad = data.copy()
                struct.pack_into('<I', bad, pos, value)
                self.assertEqual('', bridge.clr_notice(bad))
        for bad in (b'', b'MZ', b'CLR .NET', b'MZ' + b'\xff' * 512):
            self.assertEqual('', bridge.clr_notice(bad))

    def test_installed_confirmation_cancel(self):
        with TemporaryDirectory() as folder, patch.object(bridge, 'execute') as run:
            prefix = Path(folder).resolve()
            exe = prefix / 'drive_c/App/Example.exe'
            exe.parent.mkdir(parents=True)
            exe.write_bytes(executable())
            digest = hashlib.sha256(exe.read_bytes()).hexdigest()
            notices = []
            args, name, arch = bridge.installed_command(
                prefix, b'App/Example.exe'.hex(), digest, ':0', 'auth', notices=notices)
            self.assertIn('winemenubuilder.exe=d;mscoree,mshtml=d', args)
            dialog = Mock(return_value=False)
            self.assertFalse(bridge.confirm_installed(dialog, name, arch, digest, notices))
            message, confirm = dialog.call_args.args
            self.assertTrue(confirm)
            self.assertIn('CLR', message)
            self.assertIn(digest, message)
            self.assertIn('ngoại tuyến', message)
            run.assert_not_called()

    @unittest.skipUnless(os.name == 'posix', 'Linux snapshot flags required')
    def test_snapshot_hint_for_same_payload(self):
        with TemporaryDirectory() as folder:
            src = Path(folder) / 'Example.exe'
            dest = Path(folder) / 'payload'
            src.write_bytes(executable(True))
            notes = []
            kind, arch, digest = bridge.snapshot(src, dest, notices=notes)
            self.assertEqual((kind, arch), ('EXE', 'x64'))
            self.assertEqual(digest, hashlib.sha256(dest.read_bytes()).hexdigest())
            self.assertEqual(notes, [bridge.clr_notice(dest.read_bytes())])
