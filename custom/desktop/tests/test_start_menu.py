"""Run on the host audit copy or against the original Linux build rootfs."""
import ast
import configparser
import copy
import importlib.util
import json
import os
import shutil
import subprocess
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
    @unittest.skipUnless(shutil.which('node'), 'Node needed to exercise generated JS')
    def test_session_language_and_local_help(self):
        def function(js, name):
            start = js.index('function ' + name + '(')
            return js[start:js.index('\n}', start) + 2]

        def check(js, assertions):
            program = '''
const assert = require('node:assert/strict');
let languages = ['en_US.UTF-8', 'vi', 'C'];
const GLib = {get_language_names: () => languages};
const TEXT_DOMAIN = 'panel';
const Gettext = {gettext: () => 'translated', dgettext: () => 'translated',
                 dngettext: () => 'translated'};
let launched = [];
const imports = {gi: {GLib}, ui: {applet: {IconApplet: class {
    set_applet_icon_symbolic_name() {}
    set_applet_tooltip(text) { this.title = text; }
}}}, misc: {util: {spawn: args => launched.push(args)}}};
'''
            script = program + '\n{\n' + js + '\n' + assertions + '\n}\n'
            subprocess.run(['node', '-'], input=script.encode(), check=True)

        for version in ('4.0', '5.8'):
            source = (APPLET / version / 'utils.js').read_text(encoding='utf8')
            check(function(menu.menu_translation(source), '_'), '''
assert.equal(_('Settings'), 'Settings');
languages = ['vi_VN', 'en'];
assert.equal(_('Settings'), 'translated');
languages = ['fr_FR', 'en'];
assert.equal(_('Settings'), 'translated');
''')
        for kind in ('control-center', 'printers'):
            source = (APPLET.parent / f'caramos-{kind}@caramos/applet.js').read_text(encoding='utf8')
            js = menu.panel_translation(source)
            check(function(js, '_') + '\n' + function(js, 'ngettext'), '''
assert.equal(_('Settings'), 'Settings');
assert.equal(ngettext('job', 'jobs', 1), 'job');
assert.equal(ngettext('job', 'jobs', 2), 'jobs');
languages = ['vi', 'en'];
assert.equal(_('Settings'), 'translated');
assert.equal(ngettext('job', 'jobs', 2), 'translated');
''')
        source = (APPLET / '5.8/caramosSearch.js').read_text(encoding='utf8')
        check(function(menu.local_search(source), 'language'), '''
assert.equal(language(), 'en');
languages = ['vi_VN.UTF-8', 'en_US'];
assert.equal(language(), 'vi');
''')
        source = (APPLET.parent / 'caramos-help@caramos/applet.js').read_bytes().decode()
        uri = 'file:///usr/share/doc/novira/help.html'
        with self.assertRaises(ValueError):
            menu.help_applet(source + ' ', 'NOVIRA', uri)
        check(menu.help_applet(source, 'NOVIRA', uri), '''
assert.equal(main().title, 'NOVIRA Help');
languages = ['vi_VN', 'en'];
assert.equal(main().title, 'Trợ giúp NOVIRA');
assert.deepEqual(launched, []);
main().on_applet_clicked();
assert.deepEqual(launched, [['/usr/bin/xdg-open', 'file:///usr/share/doc/novira/help.html']]);
''')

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
