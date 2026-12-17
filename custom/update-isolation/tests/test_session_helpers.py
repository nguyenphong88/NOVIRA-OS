"""The original scripts stay untouched. Exercise real pinned source bytes when available."""
import ast
from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage_session_helpers as helpers


class SessionHelpers(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.data = {
            helpers.SOUND: b'#!/bin/sh\n# test sound helper\n',
            helpers.ALARM: b'#!/bin/sh\n# test alarm helper\n',
            helpers.UNIT: b'[Unit]\nPartOf=pipewire-pulse.service\n',
            helpers.DESKTOP: f'[Desktop Entry]\nName=Calendar\nExec=/{helpers.ALARM}\nHidden=false\n'.encode(),
        }
        for name, data in self.data.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.pins = {name: sha256(data).hexdigest() for name, data in self.data.items()}

    def test_one_service_one_launcher_and_unchanged_scripts(self):
        with patch.object(helpers, 'PINS', self.pins):
            with self.assertRaises(ValueError):
                helpers.stage(self.root, check=True)
            self.assertFalse((self.root / helpers.LEVEL).exists())
            self.assertEqual(4, helpers.stage(self.root))
            self.assertEqual(0, helpers.stage(self.root))
            self.assertEqual(0, helpers.stage(self.root, check=True))
        for src, dest in ((helpers.SOUND, helpers.LEVEL), (helpers.ALARM, helpers.REMINDER)):
            self.assertEqual((self.root / src).read_bytes(), self.data[src])
            self.assertEqual((self.root / dest).read_bytes(), self.data[src])
            self.assertFalse((self.root / dest).samefile(self.root / src))
        self.assertEqual((self.root / helpers.UNIT).read_bytes(), self.data[helpers.UNIT])
        self.assertEqual(len(list(self.root.rglob('*.service'))), 1)
        self.assertEqual(len(list(self.root.rglob('*.desktop'))), 1)
        drop_in = (self.root / helpers.DROP_IN).read_text()
        self.assertIn(f'ExecStart=\nExecStart=/{helpers.LEVEL}\n', drop_in)
        alarm = (self.root / helpers.DESKTOP).read_text()
        self.assertIn(f'Exec=/{helpers.REMINDER}\nHidden=false\n', alarm)

    def test_unknown_inputs_stop_before_writing(self):
        with patch.object(helpers, 'PINS', self.pins):
            for name, data in self.data.items():
                path = self.root / name
                path.write_bytes(data + b'# changed\n')
                with self.assertRaises(ValueError):
                    helpers.stage(self.root)
                self.assertFalse((self.root / helpers.LEVEL).exists())
                path.write_bytes(data)

    def test_foreign_override_preserved(self):
        override = self.root / helpers.DROP_IN
        override.parent.mkdir(parents=True)
        override.write_bytes(b'local')
        with patch.object(helpers, 'PINS', self.pins), self.assertRaises(ValueError):
            helpers.stage(self.root)
        self.assertEqual(override.read_bytes(), b'local')
        self.assertFalse((self.root / helpers.REMINDER).exists())
        self.assertEqual((self.root / helpers.DESKTOP).read_bytes(), self.data[helpers.DESKTOP])

    def test_repository_sources_match_dev30(self):
        source = Path(__file__).resolve().parents[3] / 'packages/caramos-ota'
        if not source.is_dir():
            self.skipTest('Full upstream checkout required for source comparisons')
        migration = (source / 'usr/lib/python3/dist-packages/caramos_ota_update/migrations'
                     / '20261010120100_lighten_desktop_session/migration.py')
        tree = ast.parse(migration.read_text(encoding='utf8'))
        alarm = next(ast.literal_eval(item.value) for item in tree.body
                     if isinstance(item, ast.Assign) and isinstance(item.targets[0], ast.Name)
                     and item.targets[0].id == 'ALARM_NOTIFY_WRAPPER_SCRIPT')
        self.assertEqual(sha256(alarm.encode()).hexdigest(), helpers.PINS[helpers.ALARM])
        for name in (helpers.UNIT, helpers.SOUND):
            unix = (source / name).read_text(encoding='utf8').encode()
            self.assertEqual(sha256(unix).hexdigest(), helpers.PINS[name])
