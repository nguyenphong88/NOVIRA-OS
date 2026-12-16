from pathlib import Path
import tempfile
import unittest

import stage


class LabRemoval(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        source = Path(__file__).resolve().parents[2] / 'packages/caramos-ota'
        for name in [*stage.FILES, stage.POLICY]:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((source / name).read_bytes().replace(b'\r\n', b'\n'))
        self.entry = self.root / stage.ENTRY
        self.policy = self.root / stage.POLICY

    def test_p6_hidden_entry_and_restage(self):
        hidden = self.entry.with_suffix('.desktop.novira-hidden')
        self.entry.rename(hidden)
        self.assertEqual(stage.stage(self.root), 15)
        self.assertFalse(hidden.exists())
        self.assertFalse((self.root / stage.LAB).exists())
        for name in stage.FILES:
            self.assertFalse((self.root / name).exists())
        self.assertEqual(stage.digest(self.policy.read_bytes()), stage.CLEAN)
        self.assertNotIn(stage.ACTION.encode(), self.policy.read_bytes())
        self.assertEqual(stage.stage(self.root), 0)

    def test_original_entry(self):
        self.assertEqual(stage.stage(self.root), 15)
        self.assertFalse(self.entry.exists())

    def test_local_changes_abort_before_removal(self):
        for name in ('usr/bin/caramos-lab', stage.LAB + '/unknown', 'var/lib/caramos-ota/lab'):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            original = path.read_bytes() if path.exists() else None
            path.write_bytes(b'preserve')
            with self.assertRaises(ValueError):
                stage.stage(self.root)
            self.assertEqual(path.read_bytes(), b'preserve')
            self.assertTrue(self.entry.exists())
            self.assertEqual(stage.digest(self.policy.read_bytes()), stage.ORIGINAL)
            if original is None:
                path.unlink()
            else:
                path.write_bytes(original)
