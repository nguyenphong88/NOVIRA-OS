import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import importlib.util

spec = importlib.util.spec_from_file_location('driver_stage', Path(__file__).with_name('stage.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Drivers(unittest.TestCase):
    def test_preview6(self):
        repo = Path(__file__).resolve().parents[2]
        source = Path(os.environ.get('NOVIRA_P6_ROOT', repo/'artifacts/qa/p6-settings'))
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name in (*m.PINS, m.NATIVE):
                src = source/name
                if not src.exists():
                    src = repo/'packages/caramos-ota'/name
                path = root/name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(src.read_bytes().replace(b'\r\n', b'\n'))
            guide = root/'usr/share/doc/novira/help.html'
            guide.parent.mkdir(parents=True)
            guide.write_bytes((repo/'custom/branding/help.html').read_bytes())
            manager = root/m.MANAGER
            manager.write_bytes(b'fixture')
            with self.assertRaises(ValueError):
                m.stage(root)
            with patch.object(m, 'MANAGER_PIN', hashlib.sha256(manager.read_bytes()).hexdigest()):
                original = (root/m.DESK).read_bytes()
                (root/m.DESK).write_bytes(original + b'# changed\n')
                with self.assertRaises(ValueError):
                    m.stage(root)
                self.assertNotEqual((root/m.CHECK).read_bytes(), m.REDIRECT)
                (root/m.DESK).write_bytes(original)
                m.stage(root)
                m.stage(root)
            for name in (m.AUTO, m.MENU):
                self.assertIn(b'Hidden=true', (root/name).read_bytes())
            self.assertIn(b'exec /usr/bin/driver-manager', (root/m.CHECK).read_bytes())
            self.assertIn(b'file:///usr/share/doc/novira/help.html', (root/m.HELP).read_bytes())
            offline = (root/m.DESK).read_bytes()
            self.assertNotIn(b'urlopen', offline)
            self.assertNotIn(b'vietnamlinuxfamily.net', offline)
            self.assertNotIn(b'CARAMOS_DRIVER_CHECK_HELP_URL', offline)
