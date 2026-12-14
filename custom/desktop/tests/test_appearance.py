from pathlib import Path
import json
import os
import runpy
import tempfile
import unittest
from unittest.mock import Mock
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[1]
desktop = runpy.run_path(str(BASE / 'build.py'))
appearance = runpy.run_path(str(BASE / 'appearance.py'))


class AppearanceTests(unittest.TestCase):
    def test_packaged_menu_round_trip_and_conflicts(self):
        ns = {'__name__': 'test'}
        exec(desktop['appearance_source'](), ns)
        values = {k: dict(default=new, value=old) for k, (old, new) in ns['MENU'].items()}
        values['custom-menu-width']['value'] = 738
        values['web-search-option']['value'] = 0
        values['recent-apps'] = {'value': ['demo.desktop']}
        original = json.dumps(values)
        plan = ns['menu_plan'](values)
        self.assertEqual(len(plan), 7)
        self.assertFalse({'custom-menu-width', 'web-search-option', 'recent-apps'} & plan.keys())
        for key, value in plan.items():
            values[key]['value'] = value
        self.assertFalse(ns['menu_plan'](values))
        with self.assertRaises(KeyError):
            ns['menu_plan'](values, ['recent-apps'])
        for key, value in ns['menu_plan'](values, list(plan)).items():
            values[key]['value'] = value
        self.assertEqual(json.dumps(values), original)
        with self.assertRaises(ValueError):
            ns['menu_plan'](values, list(plan))

    def test_modes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            desktop['install_themes'](root)
            style = json.loads((root / 'usr/share/cinnamon/styles.d/40_novira.styles').read_text())['styles'][0]
            for mode in ('light', 'dark'):
                changes = appearance['settings_for'](style, mode)
                self.assertEqual(changes[-1][-1], 'NOVIRA' if mode == 'light' else 'NOVIRA-Dark')
                self.assertFalse(any('background' in schema for schema, _, _ in changes))

    def test_rollback(self):
        settings = Mock()
        settings.set_string.side_effect = [True, False]
        settings.get_user_value.return_value = None
        with self.assertRaises(RuntimeError):
            appearance['apply'](lambda _: settings, [('a', 'k', 'v'), ('b', 's', 'r')])
        settings.reset.assert_called_once_with('k')

    def test_bad_collection(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / 'Ha-Long.png').write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError, 'Unapproved'):
                desktop['install_landscapes'](Path(folder) / 'root', folder, '')

    def test_owner_uhd(self):
        source = Path(os.environ.get('NOVIRA_TEST_UHD_DIR', BASE.parents[1] / 'artifacts/novira-landscapes/UHD'))
        if not source.exists():
            self.skipTest('Local approved artwork unavailable')
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            config = desktop['install_landscapes'](root, source, (BASE / 'data/00-customos-desktop').read_text())
            self.assertEqual(config.count('Ha-Long.png'), 2)
            self.assertIn('Hoi-An.png', config)
            collection = root / 'usr/share/cinnamon-background-properties/novira.xml'
            self.assertEqual(collection.read_bytes(),
                             (root / 'usr/share/gnome-background-properties/novira-vietnam.xml').read_bytes())
            items = ET.parse(collection).getroot()
            self.assertEqual(len(items), 8)
            for item in items:
                self.assertTrue((root / item.findtext('filename').lstrip('/')).is_file())


if __name__ == '__main__':
    unittest.main()
