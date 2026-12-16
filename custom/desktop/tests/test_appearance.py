from pathlib import Path
import json
import os
import runpy
import tempfile
import unittest
from unittest.mock import Mock, patch
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[1]
desktop = runpy.run_path(str(BASE / 'build.py'))
appearance = runpy.run_path(str(BASE / 'appearance.py'))


class AppearanceTests(unittest.TestCase):
    def test_session_language_precedes_fallback(self):
        for names in (['en_US.UTF-8', 'vi_VN'], ['de_DE', 'vi'], ['C'], []):
            strings = appearance['labels'](appearance['vietnamese'](names))
            self.assertTrue(all(text.replace('…', '').isascii() for text in strings.values()))
            self.assertEqual(strings['title'], 'NOVIRA Appearance')
            self.assertEqual(strings['start'], 'Start menu layout')
        for name in ('vi_VN.UTF-8', 'vi', 'vi-VN'):
            strings = appearance['labels'](appearance['vietnamese']([name, 'en_US']))
            self.assertEqual(strings['title'], 'Giao diện NOVIRA')
            self.assertEqual((strings['light'], strings['dark']), ('Sáng', 'Tối'))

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

    def test_settings_page_is_lazy_and_localized(self):
        ns = {'__name__': 'cs_novira'}
        exec(desktop['appearance_source'](), ns)
        for locale, title, buttons in (
                ('en_US.UTF-8', 'NOVIRA Appearance', ['Light', 'Dark', 'Apply or restore…']),
                ('vi_VN.UTF-8', 'Giao diện NOVIRA', ['Sáng', 'Tối', 'Áp dụng hoặc khôi phục…'])):
            widgets, gi, side = Mock(), Mock(), Mock()
            gi.GLib.get_language_names.return_value = [locale, 'vi']
            with patch.dict('sys.modules', {'SettingsWidgets': side, 'gi.repository': gi,
                                             'xapp.GSettingsWidgets': widgets}):
                module = ns['Module'](Mock())
                self.assertEqual(side.SidePage.call_args.args[0], title)
                widgets.SettingsPage.assert_not_called()
                module.loaded = False
                module.on_module_selected()
                module.loaded = True
                module.on_module_selected()
                module.sidePage.add_widget.assert_called_once_with(widgets.SettingsPage.return_value)
                self.assertEqual([c.kwargs['label'] for c in gi.Gtk.Button.call_args_list], buttons)
                gi.Gio.Settings.new.return_value.set_string.assert_not_called()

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
