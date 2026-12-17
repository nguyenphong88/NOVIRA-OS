"""Offline tests. VM login, X11 transition and live package updates are separate."""
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage_login as login
import system_info


class LoginTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.session = self.root / login.SESSION
        self.session.parent.mkdir(parents=True)
        self.session.write_bytes(b'[Desktop Entry]\nType=Application\nExec=cinnamon-session-cinnamon\n')

    def test_reject_wrong_and_hidden_session(self):
        source = self.session.read_bytes()
        for bad in (source + b'Hidden=true\n', source.replace(b'-cinnamon', b'-wayland')):
            self.session.write_bytes(bad)
            with self.assertRaises(ValueError):
                login.stage(self.root)
        self.assertFalse((self.root / login.CONF).exists())

    def test_preserve_existing_admin_override(self):
        for name in (login.CONF, login.LAUNCHER, login.VISIBLE + '/unexpected.desktop'):
            path = self.root / name
            path.parent.mkdir(parents=True)
            path.write_bytes(b'local')
            with self.assertRaises(ValueError):
                login.stage(self.root)
            self.assertEqual(path.read_bytes(), b'local')
            path.unlink()
        with self.assertRaises(ValueError):
            login.stage(self.root, check=True)
        self.assertFalse((self.root / login.CONF).exists())

    @unittest.skipUnless(os.name == 'posix', 'Linux symlinks and permissions')
    def test_stage_twice_keep_other_desktop_files(self):
        fallback = self.session.with_name('fallback.desktop')
        fallback.write_bytes(b'recovery')
        login.stage(self.root)
        login.stage(self.root)
        login.stage(self.root, check=True)
        self.assertEqual(fallback.read_bytes(), b'recovery')
        directory = self.root / login.VISIBLE
        self.assertEqual([f.resolve() for f in directory.iterdir()], [self.session])
        self.assertEqual((self.root / login.LAUNCHER).stat().st_mode & 0o777, 0o755)
        config = (self.root / login.CONF).read_text()
        self.assertIn('sessions-directory=/' + login.VISIBLE, config)
        self.assertNotIn('autologin', config)
        self.assertNotIn('password', config)
        self.assertIn('user-session=cinnamon', config)

    @unittest.skipUnless(os.name == 'posix', 'Linux symlinks and permissions')
    def test_foreign_symlink(self):
        path = self.root / login.VISIBLE / 'cinnamon.desktop'
        path.parent.mkdir(parents=True)
        path.symlink_to('missing')
        with self.assertRaises(ValueError):
            login.stage(self.root)
        self.assertEqual(path.readlink(), Path('missing'))


class ReportTests(unittest.TestCase):
    def test_changed_report_api_is_not_adapted(self):
        class App:
            def __init__(self, application_id, flags):
                pass
        class Window:
            def __init__(self, application):
                pass

            def create_info_row(self, key, value):
                pass
        app = SimpleNamespace(MintReportWindow=Window, MyApplication=App,
                              Gio=SimpleNamespace(ApplicationFlags=SimpleNamespace(HANDLES_COMMAND_LINE=8)),
                              Gtk=SimpleNamespace(get_major_version=lambda: 3), _=str)
        self.assertTrue(system_info.supports_presentation(app))
        Window.create_info_row = lambda self, setting: None
        self.assertFalse(system_info.supports_presentation(app))

    def test_fallback_uses_original_binary_without_losing_arguments(self):
        args = ['/usr/local/bin/mintreport', '--gpu']
        with patch.dict(sys.modules, {'app': None}), patch.object(sys, 'argv', args), \
                patch.object(sys, 'path', sys.path.copy()), \
                patch.object(os, 'execv', side_effect=SystemExit) as fallback:
            with self.assertRaises(SystemExit):
                system_info.main()
        fallback.assert_called_once_with('/usr/bin/mintreport', ['/usr/bin/mintreport', '--gpu'])

    @patch.object(system_info.platform, 'machine', return_value='x86_64')
    def test_only_changes_header_and_two_rows(self, _machine):
        class Image:
            def set_from_icon_name(self, name, _size):
                self.name = name

        class Box:
            def __init__(self, header):
                self.context = Mock()
                self.context.has_class.return_value = header
                self.image = Image()

            def get_style_context(self):
                return self.context

            def get_children(self):
                return [self.image]

        logo, other = Box(True), Box(False)

        class Window:
            def __init__(self, application):
                self.builder = Mock()
                self.builder.get_objects.return_value = [object(), logo, other]
                self.window = Mock()

            def create_info_row(self, key, value):
                return key, value

        gtk = SimpleNamespace(Box=Box, Image=Image, CssProvider=Mock(),
                              STYLE_PROVIDER_PRIORITY_APPLICATION=600,
                              IconSize=SimpleNamespace(DIALOG=6))
        app = SimpleNamespace(MintReportWindow=Window, Gtk=gtk, _=lambda key: 'vi-' + key)
        system_info.install_presentation(app, dict(product_name='Test', display_version='2'))
        win = app.MintReportWindow(None)
        self.assertEqual(logo.image.name, 'novira-system')
        self.assertFalse(hasattr(other.image, 'name'))
        logo.context.add_provider.assert_called_once()
        for field, old, new in [('Operating System', 'Linux Mint', 'Test 2 - Cinnamon 64-bit'),
                                ('Desktop Environment', 'Cinnamon None', 'Cinnamon'),
                                ('Desktop Environment', 'Cinnamon 6.6', 'Cinnamon 6.6'),
                                ('Linux Kernel', '7.0-generic', '7.0-generic')]:
            key = app._(field)
            self.assertEqual(win.create_info_row(key, old), (key, new))
