import hashlib
import io
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import native_icon as icon


def fixture():
    from PIL import Image
    png = io.BytesIO()
    Image.new('RGBA', (32, 32), (25, 40, 160, 255)).save(png, 'PNG')
    data = png.getvalue()
    pe = bytearray(1024)
    pe[:2] = b'MZ'
    struct.pack_into('<I', pe, 60, 64)
    struct.pack_into('<4s2xH12xH2x', pe, 64, b'PE\0\0', 1, 224)
    struct.pack_into('<H', pe, 88, 0x10b)
    struct.pack_into('<II', pe, 88 + 112, 4096, 512)
    struct.pack_into('<III', pe, 88 + 224 + 12, 4096, 512, 512)
    for offset, items in [(0, [(3, 32), (14, 64)]), (32, [(9, 96)]), (64, [(1, 128)]),
                          (96, [(1, 160)]), (128, [(1, 176)])]:
        struct.pack_into('<H', pe, 512 + offset + 14, len(items))
        for i, (key, ptr) in enumerate(items):
            struct.pack_into('<II', pe, 528 + offset + i * 8, key, ptr | (0x80000000 if offset < 96 else 0))
    struct.pack_into('<II', pe, 672, 4096 + 256, len(data))
    struct.pack_into('<II', pe, 688, 4096 + 192, 20)
    struct.pack_into('<HHHBBBBHHIH', pe, 704, 0, 1, 1, 32, 32, 0, 0, 1, 32, len(data), 9)
    pe[768:768 + len(data)] = data
    return bytes(pe)


class Icons(unittest.TestCase):
    def test_large_dib_truncated_group_size(self):
        pe = bytearray(fixture()[:768])
        size = 270376
        struct.pack_into('<I', pe, 88 + 116, size + 256)
        struct.pack_into('<I', pe, 88 + 224 + 16, size + 256)
        struct.pack_into('<I', pe, 676, size)
        struct.pack_into('<HHHBBBBHHIH', pe, 704, 0, 1, 1, 0, 0, 0, 0, 1, 32, 8232, 9)
        pe += bytes(size)
        struct.pack_into('<IiiHHI', pe, 768, 40, 256, 512, 1, 32, 0)
        self.assertEqual(len(icon._icon(io.BytesIO(pe))), size + 22)
        for offset in (718, 716, 784, 676):
            damaged = pe.copy()
            damaged[offset] ^= 1
            with self.assertRaises(ValueError):
                icon._icon(io.BytesIO(damaged))

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.exe = self.home / 'Simple.exe'
        self.exe.write_bytes(fixture())
        self.digest = hashlib.sha256(self.exe.read_bytes()).hexdigest()
        self.target = self.home / '.local/share/icons/novira-bridge' / (self.digest + '.png')

    @patch.object(icon, '_decode', side_effect=icon._convert)
    def test_png_from_pe(self, decode):
        from PIL import Image
        for _ in range(2):
            self.assertEqual(icon.extract_icon(self.exe, self.home, self.digest), str(self.target))
        with Image.open(self.target) as result:
            self.assertEqual(result.size, (32, 32))
            self.assertEqual(result.getpixel((0, 0)), (25, 40, 160, 255))
        self.target.write_bytes(b'custom')
        self.assertEqual(icon.extract_icon(self.exe, self.home, self.digest), icon.FALLBACK)
        self.assertEqual(self.target.read_bytes(), b'custom')

    @patch.object(icon, '_decode')
    def test_invalid(self, decode):
        for bad in ('0' * 64, '../bad'):
            self.assertEqual(icon.extract_icon(self.exe, self.home, bad), icon.FALLBACK)
        content = self.exe.read_bytes()
        for data in (content[:600], content[:784] + b'\xff' * 8 + content[792:], b'nothing' * 60):
            self.exe.write_bytes(data)
            self.assertEqual(icon.extract_icon(self.exe, self.home, hashlib.sha256(data).hexdigest()), icon.FALLBACK)
        decode.assert_not_called()

    @patch.object(icon.subprocess, 'run', side_effect=subprocess.TimeoutExpired('decode', 8))
    def test_no_host_fallback(self, sub):
        self.assertEqual(icon.extract_icon(self.exe, self.home, self.digest), icon.FALLBACK)
        self.assertIn('--unshare-all', sub.call_args.args[0])
        self.assertFalse(self.target.exists())

    @unittest.skipUnless(os.name == 'posix', 'POSIX symbolic links')
    @patch.object(icon, '_decode', side_effect=icon._convert)
    def test_symlinks(self, decode):
        link = self.home / 'link.exe'
        link.symlink_to(self.exe)
        self.assertEqual(icon.extract_icon(link, self.home, self.digest), icon.FALLBACK)
        (self.home / '.local').symlink_to(self.home)
        self.assertEqual(icon.extract_icon(self.exe, self.home, self.digest), icon.FALLBACK)
        self.assertFalse(self.target.exists())
