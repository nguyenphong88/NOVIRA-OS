# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stage


class StageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / 'build/customos/squashfs'
        self.target = self.root / stage.SOURCE
        self.parts = self.target.parent
        self.parts.mkdir(parents=True)
        self.marker = self.root.parent / 'INTEGRATED'
        self.marker.touch()
        package = HERE.parents[1] / 'packages/caramos-ota' / stage.SOURCE
        # Windows checkout may be CRLF. Only the fixture reproduces Git LF.
        self.original = package.read_bytes().replace(b'\r\n', b'\n')
        self.target.write_bytes(self.original)
        self.target.chmod(0o644)
        self.official = self.parts / 'official-package-repositories.list'
        self.official.write_bytes(b'deb https://packages.linuxmint.com zena main\n'
                                  b'deb https://security.ubuntu.com/ubuntu noble-security main\n')
        self.lotus = self.parts / 'fcitx5-lotus.list'
        self.lotus.write_bytes(b'deb [arch=amd64 signed-by=/etc/apt/keyrings/fcitx5-lotus.gpg] '
                               b'https://fcitx5-lotus.pages.dev/apt/noble noble main\n')
        (self.parts / 'admin.list').write_bytes(b'deb https://example.invalid noble main\n')
        (self.parts / 'caramos-ppa.sources.save').write_bytes(b'untouched')

    def snapshot(self):
        return {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}

    def cli(self, action, expected=0):
        result = subprocess.run([sys.executable, '-B', HERE / 'stage.py', action, self.root],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stderr)
        self.assertIn('NOV-001', result.stdout + result.stderr)

    def test_roundtrip(self):
        before = self.snapshot()
        self.cli('verify', 2)
        self.assertEqual(self.snapshot(), before)
        self.cli('apply')
        self.assertEqual(self.snapshot(), {**before, self.target: b'Enabled: no\n' + self.original})
        self.assertEqual(stage.check(self.root), 0)
        self.cli('verify')
        self.assertFalse(stage.run(self.root, 'apply'))
        self.cli('restore')
        self.assertFalse(stage.run(self.root, 'restore'))
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(stage.check(self.root), 1)

    def test_reject_unknown_even_when_disabled(self):
        for data in (self.original.replace(b'\n', b'\r\n'), self.original + b'# local\n',
                     stage.DISABLE * 2 + self.original, b'Enabled: no\n# local\n'):
            self.target.write_bytes(data)
            before = self.snapshot()
            for action in ('apply', 'verify', 'restore'):
                with self.assertRaises(ValueError):
                    stage.run(self.root, action)
            self.assertEqual(self.snapshot(), before)

    def test_duplicate_and_malformed(self):
        for data in (self.original, b'URIs: missing-fields\n', b'\xff'):
            (self.parts / 'personal.sources').write_bytes(data)
            before = self.snapshot()
            with self.assertRaises(ValueError):
                stage.run(self.root, 'apply')
            self.assertEqual(self.snapshot(), before)

    def test_missing_marker(self):
        self.marker.unlink()
        self.cli('apply', 2)
        self.assertEqual(self.target.read_bytes(), self.original)

    def test_no_other_active_sources(self):
        for source in self.parts.glob('*.list'):
            source.write_bytes(b'# disabled')
        self.cli('apply', 2)
        self.assertEqual(self.target.read_bytes(), self.original)

    def test_link_refused(self):
        os.link(self.target, self.root / 'alias')
        self.cli('apply', 2)
        self.assertEqual(self.target.read_bytes(), self.original)

    def test_rollback_on_failed_check(self):
        before = self.snapshot()
        with patch.object(stage, 'check', return_value=2), self.assertRaises(ValueError):
            stage.run(self.root, 'apply')
        self.assertEqual(self.snapshot(), before)

    def test_reintroduced_after_upgrade(self):
        stage.run(self.root, 'apply')
        self.target.write_bytes(self.original)
        self.cli('verify', 2)
        self.assertTrue(stage.run(self.root, 'apply'))


if __name__ == '__main__':
    unittest.main()
