import configparser
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import gi
gi.require_version('Gio', '2.0')
from gi.repository import Gio, GLib

spec = importlib.util.spec_from_file_location('desktop', Path(__file__).parents[1] / 'build.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
SOURCE = Path(__file__).parents[1]
SCHEMAS = Path(os.environ['CUSTOMOS_TEST_SCHEMAS'])
DCONF = Path(os.environ['CUSTOMOS_TEST_DCONF'])


class DesktopTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.stage = self.base / 'stage'
        m.stage(self.stage, DCONF)
        self.root = self.base / 'root'
        self.profile = self.root / 'etc/dconf/profile/user'
        self.profile.parent.mkdir(parents=True)
        self.profile.write_text('user-db:user\nsystem-db:local\n')
        admin = self.root / 'var/lib/dpkg'
        admin.mkdir(parents=True)
        (admin / 'status').touch()
        self.env = {**os.environ, 'DPKG_ROOT': str(self.root)}

    def script(self, script, action, check=True):
        return subprocess.run(['sh', str(self.stage / 'DEBIAN' / script), action],
                              env=self.env, check=check, capture_output=True, text=True)

    def test_all_keys_and_ranges_against_pinned_real_schemas(self):
        source = Gio.SettingsSchemaSource.new_from_directory(str(SCHEMAS), None, False)
        config = configparser.ConfigParser(interpolation=None)
        config.read(SOURCE / 'data/00-customos-desktop')
        for section in config.sections():
            schema_id = section.replace('/', '.')
            if '/custom-keybindings/' in section:
                schema_id = 'org.cinnamon.desktop.keybindings.custom-keybinding'
            schema = source.lookup(schema_id, False)
            self.assertIsNotNone(schema, schema_id)
            for name, text in config[section].items():
                with self.subTest(schema=schema_id, key=name):
                    self.assertTrue(schema.has_key(name))
                    key = schema.get_key(name)
                    value = GLib.Variant.parse(key.get_value_type(), text, None, None)
                    self.assertTrue(key.range_check(value), text)

    def test_profile_precedence_and_no_active_session_mutation(self):
        self.assertEqual((self.stage / 'etc/dconf/profile/user').read_text(), m.PROFILE)
        self.assertTrue((self.stage / 'etc/dconf/db/customos').stat().st_size > 0)
        for name in ('preinst', 'postrm'):
            script = (self.stage / 'DEBIAN' / name).read_text()
            self.assertNotIn('dconf update', script)
            self.assertNotIn('systemctl', script)
        self.assertFalse(list(self.stage.rglob('locks')))
        self.assertFalse((self.stage / 'etc/skel').exists())

    def test_nemo_safe_defaults(self):
        config = configparser.ConfigParser()
        config.read(SOURCE / 'data/00-customos-desktop')
        prefs = config['org/nemo/preferences']
        self.assertEqual(prefs['click-policy'], "'double'")
        self.assertFalse(prefs.getboolean('enable-delete'))
        self.assertFalse(prefs.getboolean('swap-trash-delete'))
        self.assertTrue(prefs.getboolean('confirm-trash'))
        self.assertTrue(config.getboolean('org/nemo/preferences/menu-config', 'selection-menu-move-to-trash'))

    def test_native_appearance_page_and_hidden_compatibility_entry(self):
        module = self.stage / 'usr/share/cinnamon/cinnamon-settings/modules/cs_novira.py'
        page = {'__name__': 'cs_novira'}
        exec(module.read_text(encoding='utf-8'), page)
        self.assertEqual(page['Module'].name, 'novira')
        self.assertEqual(page['Module'].category, 'appear')
        self.assertTrue(page['MENU'])
        launcher = self.stage / 'usr/bin/novira-appearance'
        self.assertTrue(os.access(launcher, os.X_OK))
        self.assertIn('exec /usr/bin/cinnamon-settings novira', launcher.read_text())
        self.assertTrue((SCHEMAS.parents[3] / 'usr/bin/cinnamon-settings').is_file())
        config = configparser.ConfigParser(interpolation=None)
        config.read(self.stage / 'usr/share/applications/novira-appearance.desktop', encoding='utf-8')
        entry = config['Desktop Entry']
        self.assertTrue(entry.getboolean('NoDisplay'))
        self.assertEqual(entry['Exec'], 'novira-appearance')
        self.assertEqual(entry['Name[en]'], 'NOVIRA Appearance')

    def test_launch_targets_and_applet_metadata_exist_in_reference_rootfs(self):
        # A valid GVariant can still name an unavailable applet or application.
        # Check the real pinned rootfs rather than asserting a copy of our list.
        rootfs = SCHEMAS.parents[3]
        for command in ('flameshot', 'nemo', 'gnome-system-monitor', 'cinnamon-settings'):
            target = rootfs / 'usr/bin' / command
            self.assertTrue(target.is_file() or target.is_symlink(), str(target))
        config = configparser.ConfigParser(interpolation=None)
        config.read(SOURCE / 'data/00-customos-desktop')
        applets = GLib.Variant.parse(GLib.VariantType.new('as'),
                                    config['org/cinnamon']['enabled-applets'], None, None).unpack()
        for applet in applets:
            uuid = applet.split(':')[3]
            metadata = rootfs / 'usr/share/cinnamon/applets' / uuid / 'metadata.json'
            with self.subTest(applet=uuid):
                self.assertTrue(metadata.is_file(), str(metadata))
                self.assertEqual(json.loads(metadata.read_text())['uuid'], uuid)
        apps = GLib.Variant.parse(GLib.VariantType.new('as'),
                                 config['org/cinnamon']['favorite-apps'], None, None).unpack()
        for app in apps:
            with self.subTest(application=app):
                self.assertTrue((rootfs / 'usr/share/applications' / app).is_file(), app)

    def test_shell_wrappers_import_real_available_upstream_themes(self):
        rootfs = SCHEMAS.parents[3]
        styles = json.loads((self.stage/'usr/share/cinnamon/styles.d/40_novira.styles').read_text())['styles'][0]
        for mode in ('light', 'dark'):
            variant = styles[mode][0]
            wrapper = self.stage/'usr/share/themes'/variant['cinnamon']/'cinnamon/cinnamon.css'
            text = wrapper.read_text()
            match = re.search(r'@import url\("\.\./\.\./([^/]+)/cinnamon/cinnamon.css"\);', text)
            self.assertIsNotNone(match, mode)
            parent = rootfs/'usr/share/themes'/match.group(1)/'cinnamon/cinnamon.css'
            self.assertTrue(parent.is_file(), str(parent))
            upstream = parent.read_text()
            for selector in ('#panel {', '.panelLeft .applet-box {', '.grouped-window-list-box {',
                             '.panelRight {', '.menu-background #menu-search-entry {'):
                self.assertIn(selector, upstream)
            # Assets remain referenced from the imported upstream stylesheet;
            # the package carries only original local CSS overrides.
            self.assertEqual(text.count('@import'), 1)
            self.assertNotIn('http', text)
            self.assertEqual(variant['gtk'], match.group(1))
            self.assertTrue((rootfs/'usr/share/themes'/variant['gtk']).is_dir())

    def test_ui_preflight_and_rollback(self):
        files = [self.root / path.lstrip('/') for path in m.LEGACY_UI]
        for file in files:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(b'reviewed')
        modified = files[-1]
        modified.write_bytes(b'local edit')
        with patch.dict(m.LEGACY_UI, dict.fromkeys(m.LEGACY_UI, hashlib.sha256(b'reviewed').hexdigest())):
            m.ui_scripts(self.stage)
        self.assertNotEqual(self.script('postinst', 'configure', check=False).returncode, 0)
        self.assertTrue(all(file.exists() for file in files))
        self.assertEqual(modified.read_bytes(), b'local edit')
        modified.write_bytes(b'reviewed')
        self.script('postinst', 'configure')
        self.script('postinst', 'configure')
        self.assertTrue(all(not file.exists() for file in files))
        Path(str(modified) + '.novira-hidden').write_bytes(b'upstream update')
        self.script('postrm', 'remove')
        self.assertEqual(modified.read_bytes(), b'upstream update')
        for file in files[:-1]:
            self.assertEqual(file.read_bytes(), b'reviewed')

    def test_real_dpkg_lifecycle_restores_latest_original_profile(self):
        deb = self.base / 'desktop.deb'
        subprocess.run(['dpkg-deb', '--root-owner-group', '--build', str(self.stage), str(deb)],
                       check=True, capture_output=True)
        def dpkg(*args):
            subprocess.run(['dpkg', '--root', str(self.root), '--force-not-root',
                            '--force-script-chrootless', '--force-depends', *args],
                           check=True, capture_output=True)
        dpkg('--install', str(deb))
        self.assertEqual(self.profile.read_text(), m.PROFILE)
        retained = self.profile.with_name('user.customos-upstream')
        self.assertEqual(retained.read_text(), 'user-db:user\nsystem-db:local\n')
        dpkg('--install', str(deb))
        # Simulate a subsequent upstream dpkg profile update at its diverted path.
        retained.write_text('user-db:user\nsystem-db:local\n# upstream new version\n')
        dpkg('--remove', m.PACKAGE)
        self.assertIn('# upstream new version', self.profile.read_text())
        dpkg('--purge', m.PACKAGE)
        self.assertFalse((self.root / 'etc/dconf/db/customos').exists())

    def test_custom_or_symlink_profile_refused_before_diversion(self):
        self.profile.write_text('user-db:user\nsystem-db:company\nsystem-db:local\n')
        self.assertNotEqual(self.script('preinst', 'install', False).returncode, 0)
        self.assertFalse(self.profile.with_name('user.customos-upstream').exists())
        self.profile.unlink()
        self.profile.symlink_to(self.base / 'other')
        self.assertNotEqual(self.script('preinst', 'install', False).returncode, 0)

    def test_abort_install_restores_profile(self):
        original = self.profile.read_bytes()
        self.script('preinst', 'install')
        self.script('postrm', 'abort-install')
        self.assertEqual(self.profile.read_bytes(), original)

    def test_foreign_diversion_or_database_refused(self):
        database = self.root / 'etc/dconf/db/customos'
        database.parent.mkdir(parents=True)
        database.write_bytes(b'admin database')
        self.assertNotEqual(self.script('preinst', 'install', False).returncode, 0)
        self.assertEqual(database.read_bytes(), b'admin database')
        database.unlink()
        subprocess.run(['dpkg-divert', '--package', 'foreign', '--add', '--rename',
                        '--divert', '/etc/dconf/profile/user.foreign', '/etc/dconf/profile/user'],
                       env=self.env, check=True, capture_output=True)
        self.assertNotEqual(self.script('preinst', 'install', False).returncode, 0)
        self.assertFalse(self.profile.with_name('user.customos-upstream').exists())


if __name__ == '__main__':
    unittest.main()
