import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from image_state import BUS, ID, HSTS, finalize


@unittest.skipUnless(os.name == 'posix', 'Linux filesystem semantics required')
class ImageState(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.identity = self.root / ID
        self.identity.parent.mkdir()
        self.identity.write_bytes(b'1' * 32 + b'\n')
        bus = self.root / BUS
        bus.parent.mkdir(parents=True)
        bus.symlink_to('/etc/machine-id')

    def test_repack(self):
        hsts = self.root / HSTS
        hsts.parent.mkdir()
        hsts.write_text('test')
        log = self.root / 'var/log/apt/history.log'
        log.parent.mkdir(parents=True)
        log.write_text('test')
        with self.assertRaises(ValueError):
            finalize(self.root, verify=True)
        finalize(self.root)
        finalize(self.root)
        finalize(self.root, verify=True)
        self.assertEqual(self.identity.read_bytes(), b'')
        self.assertFalse(hsts.exists())
        self.assertEqual(log.read_bytes(), b'')

    def test_links(self):
        f = self.root / 'other'
        self.identity.rename(f)
        self.identity.symlink_to(f)
        with self.assertRaises(ValueError):
            finalize(self.root)
        self.identity.unlink()
        os.link(f, self.identity)
        with self.assertRaises(ValueError):
            finalize(self.root)
        self.assertEqual(f.stat().st_size, 33)

    def test_refuse_personal_state(self):
        folder = self.root / 'home'
        folder.mkdir()
        (folder / 'local').mkdir()
        with self.assertRaises(ValueError):
            finalize(self.root)
        self.assertEqual(self.identity.stat().st_size, 33)
