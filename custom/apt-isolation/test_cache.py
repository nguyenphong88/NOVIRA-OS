# SPDX-License-Identifier: GPL-3.0-or-later
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cache


class CacheTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / 'build/customos/squashfs'
        self.source = self.root / cache.stage.SOURCE
        self.source.parent.mkdir(parents=True)
        (self.root.parent / 'INTEGRATED').touch()
        original = HERE.parents[1] / 'packages/caramos-ota' / cache.stage.SOURCE
        self.original = original.read_bytes().replace(b'\r\n', b'\n')
        self.source.write_bytes(b'Enabled: no\n' + self.original)
        self.source.chmod(0o644)
        (self.source.parent / 'official.list').write_bytes(
            b'deb https://packages.linuxmint.com zena main\n'
            b'deb https://security.ubuntu.com/ubuntu noble-security main\n'
            b'deb https://fcitx5-lotus.pages.dev/apt/noble noble main\n')
        self.lists = self.root / cache.LISTS
        (self.lists / 'partial').mkdir(parents=True)
        self.backup = self.root.parent / cache.BACKUP
        self.indexes = {self.lists / name: name.encode() for name in cache.NAMES}
        for path, data in self.indexes.items():
            path.write_bytes(data)
        for name in ('lock', 'packages.linuxmint.com_InRelease', 'archive.ubuntu.com_Packages',
                     'fcitx5-lotus.pages.dev_InRelease', 'partial/other', 'ppa.launchpad.net_other'):
            (self.lists / name).write_bytes(b'preserve')

    def snapshot(self):
        return {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}

    def cli(self, action, code=0):
        result = subprocess.run([sys.executable, '-B', HERE / 'cache.py', action, self.root],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertIn('NOV-001', result.stdout + result.stderr)

    def test_roundtrip(self):
        original = self.snapshot()
        self.cli('verify', 2)
        self.cli('apply')
        self.cli('verify')
        self.assertEqual(self.snapshot(), {p: b for p, b in original.items() if p not in self.indexes})
        self.assertEqual({p: (self.backup / p.name).read_bytes() for p in self.indexes}, self.indexes)
        self.assertFalse(cache.run(self.root, 'apply'))
        self.cli('restore')
        self.assertFalse(cache.run(self.root, 'restore'))
        self.assertEqual(self.snapshot(), original)
        self.assertTrue(cache.run(self.root, 'apply'))

    def test_enabled_or_unreviewed(self):
        for data in (self.original, b'Enabled: no\n' + self.original + b'# local\n'):
            self.source.write_bytes(data)
            self.cli('apply', 2)
            self.assertFalse(self.backup.exists())

    def test_bad_variant_or_partial(self):
        for name in (cache.NAMES[0] + '.lz4', 'partial/' + cache.NAMES[1],
                     cache.PREFIX.replace('noble', 'other') + 'Release'):
            path = self.lists / name
            path.write_bytes(b'unknown')
            original = self.snapshot()
            with self.assertRaises(ValueError):
                cache.run(self.root, 'apply')
            self.assertEqual(self.snapshot(), original)
            self.assertFalse(self.backup.exists())
            path.unlink()
        next(iter(self.indexes)).unlink()
        self.cli('apply', 2)
        self.assertFalse(self.backup.exists())

    def test_backup_collision_and_corruption(self):
        self.backup.mkdir()
        self.cli('apply', 2)
        self.backup.rmdir()
        cache.run(self.root, 'apply')
        (self.backup / cache.NAMES[1]).write_bytes(b'changed')
        for action in ('apply', 'restore', 'verify'):
            with self.assertRaises(ValueError):
                cache.run(self.root, action)
        self.assertFalse(any(p.exists() for p in self.indexes))

    def test_interrupted_restore_and_conflict(self):
        cache.run(self.root, 'apply')
        path = next(iter(self.indexes))
        path.write_bytes(b'unknown')
        self.cli('restore', 2)
        self.assertEqual(path.read_bytes(), b'unknown')
        path.write_bytes(self.indexes[path])
        self.assertTrue(cache.run(self.root, 'restore'))
        self.assertEqual({p: p.read_bytes() for p in self.indexes}, self.indexes)

    def test_mount_guard(self):
        for path in (self.lists.parent, next(iter(self.indexes)), self.backup):
            with patch.object(cache, 'mountpoints', return_value={path}), self.assertRaises(ValueError):
                cache.run(self.root, 'apply')
        self.assertFalse(self.backup.exists())

    def test_linux_mountinfo(self):
        data = b'34 1 0:22 / /builder\\040guest/cache rw - ext4 /dev/vda rw\n'
        self.assertEqual(cache.parse_mountinfo(data), {Path('/builder guest/cache')})

    def test_failed_restore_copy_can_retry(self):
        cache.run(self.root, 'apply')
        with patch.object(cache.shutil, 'copyfileobj', side_effect=OSError), self.assertRaises(OSError):
            cache.run(self.root, 'restore')
        self.assertFalse(any(p.exists() for p in self.indexes))
        self.assertTrue(cache.run(self.root, 'restore'))

    def test_links(self):
        path = next(iter(self.indexes))
        alias = self.root.parent / 'alias'
        os.link(path, alias)
        self.cli('apply', 2)
        alias.unlink()
        self.assertFalse(self.backup.exists())

    def test_symlink(self):
        with patch.object(Path, 'is_symlink', autospec=True,
                          side_effect=lambda p: p == self.lists), self.assertRaises(ValueError):
            cache.run(self.root, 'apply')
        self.assertFalse(self.backup.exists())

    def test_rollback_if_unlink_fails(self):
        original = self.snapshot()
        unlink = Path.unlink

        def fail_one(path, *args, **kwargs):
            if path == self.lists / cache.NAMES[2]:
                raise PermissionError
            return unlink(path, *args, **kwargs)

        with patch.object(Path, 'unlink', fail_one), self.assertRaises(PermissionError):
            cache.run(self.root, 'apply')
        self.assertEqual(self.snapshot(), original)


if __name__ == '__main__':
    unittest.main()
