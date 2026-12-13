"""Run on the host audit copy or against the original Linux build rootfs."""
import ast
import configparser
import copy
import importlib.util
import json
import os
from pathlib import Path
import unittest

DESKTOP = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('start_menu', DESKTOP / 'start_menu.py')
menu = importlib.util.module_from_spec(spec)
spec.loader.exec_module(menu)
if 'CUSTOMOS_BRANDING_ROOTFS' in os.environ:
    APPLET = Path(os.environ['CUSTOMOS_BRANDING_ROOTFS']) / 'usr/share/cinnamon/applets/Cinnamenu@json'
elif 'CUSTOMOS_TEST_SCHEMAS' in os.environ:
    APPLET = Path(os.environ['CUSTOMOS_TEST_SCHEMAS']).parents[3] / 'usr/share/cinnamon/applets/Cinnamenu@json'
else:
    APPLET = DESKTOP.parents[1] / 'artifacts/upstream-audit/runtime-review/Cinnamenu@json'
    if not APPLET.is_dir():
        APPLET = None


class DesktopDefaults(unittest.TestCase):
    def test_native_launchers_and_shortcuts(self):
        db = configparser.ConfigParser(interpolation=None)
        db.read(DESKTOP / 'data/00-customos-desktop', encoding='utf8')
        favorites = ast.literal_eval(db['org/cinnamon']['favorite-apps'])
        self.assertEqual(favorites[0], 'nemo.desktop')
        self.assertIn('org.gnome.SystemMonitor.desktop', favorites)
        keys = 'org/cinnamon/desktop/keybindings'
        self.assertIn('<Super>e', ast.literal_eval(db[keys + '/media-keys']['home']))
        enabled = ast.literal_eval(db[keys]['custom-list'])
        for name, binding, command in (
                ('custom0', '<Super><Shift>s', 'flameshot gui'),
                ('customos-settings', '<Super>i', 'cinnamon-settings'),
                ('customos-system-monitor', '<Control><Shift>Escape', 'gnome-system-monitor')):
            self.assertEqual(enabled.count(name), 1)
            shortcut = db[keys + '/custom-keybindings/' + name]
            self.assertEqual(ast.literal_eval(shortcut['binding']), [binding])
            self.assertEqual(ast.literal_eval(shortcut['command']), command)
        for icon in ('computer', 'network', 'trash'):
            self.assertTrue(db.getboolean('org/nemo/desktop', icon + '-icon-visible'))
        self.assertTrue(db.getboolean('org/nemo/desktop', 'volumes-visible'))


@unittest.skipIf(APPLET is None, 'Provide CUSTOMOS_BRANDING_ROOTFS to test the pinned applet')
class MenuTests(unittest.TestCase):
    def test_real_schemas_preserve_history_and_local_search(self):
        for version in ('4.0', '5.8'):
            schema = json.loads((APPLET / version / 'settings-schema.json').read_text(encoding='utf8'))
            original = copy.deepcopy(schema)
            menu.configure(schema, version)
            for key, value in {'open-on-category': 4, 'sidebar-placement': 2,
                               'applications-view-mode': 0, 'sidebar-favorites': 1,
                               'web-search-option': 0, 'overlay-key': 'Super_L::Super_R',
                               'enable-web-history-search': False,
                               'enable-home-folder-search': True}.items():
                self.assertEqual(schema[key]['default'], value, (version, key))
            for key in menu.DEFAULTS:
                schema[key]['default'] = original[key]['default']
            self.assertEqual(original, schema)
            schema['open-on-category']['options']['All applications'] = 999
            before = copy.deepcopy(schema)
            with self.assertRaises(ValueError):
                menu.configure(schema, version)
            self.assertEqual(before, schema)

    def test_store_suggestions_removed_and_installed_aliases_retained(self):
        js = (APPLET / '5.8/caramosSearch.js').read_text(encoding='utf8')
        result = menu.local_search(js)
        self.assertIn('task manager', result)
        self.assertIn('file explorer', result)
        self.assertIn('this pc', result)
        self.assertNotIn('= appCenterFiles();', result)
        self.assertIn('const exported =', result)
        with self.assertRaises(ValueError):
            menu.local_search(js.replace('= appCenterFiles();', '= changed();'))
