# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the provider contract without a display or real files."""
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch


def load():
    gi = MagicMock()
    repo = gi.repository
    for space, name in [(repo.GObject, 'GObject'), (repo.Nemo, 'MenuProvider'),
                        (repo.Gtk, 'Entry'), (repo.Gtk, 'SearchEntry'),
                        (repo.Gtk, 'Box'), (repo.Gtk, 'ToggleButton')]:
        setattr(space, name, type(name, (MagicMock,), {}))
    spec = importlib.util.spec_from_file_location(
        'nemo_explorer', Path(__file__).resolve().parents[1] / 'nemo_explorer.py')
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {'gi': gi, 'gi.repository': repo}):
        spec.loader.exec_module(module)
    return module


class ExplorerTests(unittest.TestCase):
    def setUp(self):
        self.m = load()
        self.window = MagicMock()
        self.window.__gtype__ = SimpleNamespace(name='NemoWindow')
        self.button = self.m.Gtk.ToggleButton()
        self.button.get_active.side_effect = [False, True]
        self.entry = Mock(serial=1)
        self.entry.get_text.return_value = 'Hồ sơ 2026'
        self.entry.get_toplevel.return_value = self.window
        self.target = self.m.Gtk.Entry()
        self.window.get_focus.return_value = self.target
        self.target.get_text.return_value = self.entry.get_text.return_value
        self.m.Gtk.Buildable.get_name.return_value = 'file_search_entry'

    def submit(self):
        with patch.object(self.m, 'search_button', return_value=self.button):
            self.m.submit(self.entry, self.button)

    def test_native_search(self):
        self.submit()
        self.button.clicked.assert_called_once()
        self.target.set_text.assert_called_once_with('Hồ sơ 2026')
        self.m.GLib.timeout_add.call_args.args[1]()
        self.target.emit.assert_called_once_with('activate')

    def test_find_action_ignores_hidden_pane_and_translated_label(self):
        container = type('Container', (MagicMock,), {})
        self.m.Gtk.Container = container
        self.m.Gtk.Notebook = self.m.Gtk.ScrolledWindow = self.m.Gtk.MenuBar = type('Stop', (), {})
        window, hidden, shown = container(), container(), container()
        hidden.__gtype__ = shown.__gtype__ = SimpleNamespace(name='NemoToolbar')
        hidden.get_visible.return_value = False
        shown.get_visible.return_value = True
        window.get_children.return_value = [hidden, shown]
        self.button.__gtype__ = SimpleNamespace(name='GtkToggleButton')
        hidden.get_children.return_value = [self.button]
        shown.get_children.return_value = []
        self.button.get_related_action.return_value.get_name.return_value = 'Search'
        self.assertIsNone(self.m.search_button(window))
        shown.get_children.return_value = [self.button]
        self.assertIs(self.m.search_button(window), self.button)

    def test_navigation_cancels_pending_activation(self):
        self.submit()
        self.entry.serial += 1
        self.m.GLib.timeout_add.call_args.args[1]()
        self.target.emit.assert_not_called()

    def test_invalid_pattern(self):
        self.target.get_icon_activatable.return_value = False
        self.submit()
        self.m.GLib.timeout_add.call_args.args[1]()
        self.target.emit.assert_not_called()

    def test_never_write_to_other_fields(self):
        self.m.Gtk.Buildable.get_name.return_value = 'location'
        self.submit()
        self.target.set_text.assert_not_called()
        self.m.GLib.timeout_add.assert_not_called()

    def test_folder_label_and_single_entry(self):
        box = self.m.Gtk.Box()
        self.button.get_parent.return_value = box
        folder = Mock()
        folder.get_name.return_value = 'Tài liệu'
        with patch.object(self.m, 'search_button', return_value=self.button):
            self.m.VI = True
            self.m.attach(self.window, folder)
            entry = box.pack_start.call_args.args[0]
            entry.set_placeholder_text.assert_called_with('Tìm kiếm trong Tài liệu')
            entry.get_name.return_value = self.m.ENTRY_NAME
            box.get_children.return_value = [entry]
            self.m.VI = False
            folder.get_name.return_value = 'Downloads'
            self.m.attach(self.window, folder)
            entry.set_placeholder_text.assert_called_with('Search Downloads')
            box.pack_start.assert_called_once()

    def test_desktop_refresh(self):
        provider = self.m.NoviraExplorer()
        self.window.__gtype__.name = 'NemoDesktopWindow'
        for vi, label in [(True, 'Làm mới'), (False, 'Refresh')]:
            self.m.VI = vi
            item, = provider.get_background_items(self.window, Mock())
            self.assertEqual(self.m.Nemo.MenuItem.call_args.kwargs['label'], label)
            _, callback, desktop = item.connect_object.call_args.args
            callback(desktop)
            self.window.emit.assert_called_with('reload')
        self.assertEqual(provider.get_file_items(self.window, []), [])
