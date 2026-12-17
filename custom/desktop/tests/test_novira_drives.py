# SPDX-License-Identifier: GPL-3.0-or-later
"""Host-side policy tests plus a real GTK layout test when running under Xvfb."""
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


def load():
    path = Path(__file__).parents[1] / 'novira_drives.py'
    spec = importlib.util.spec_from_file_location('novira_drives', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def stub_module():
    class Box:
        pass

    class Overlay:
        pass

    repo = SimpleNamespace(
        Gtk=SimpleNamespace(Box=Box, Overlay=Overlay, PackType=SimpleNamespace(START=0),
                            accelerator_get_default_mod_mask=lambda: 5),
        Gdk=SimpleNamespace(KEY_Return=13, KEY_KP_Enter=14, KEY_space=32),
        GdkPixbuf=None, Gio=Mock(), Pango=None,
        GLib=SimpleNamespace(get_language_names=lambda: ['en'], format_size=str),
        GObject=SimpleNamespace(GObject=type('Base', (), {}), type_name=str),
        Nemo=SimpleNamespace(LocationWidgetProvider=type('Provider', (), {})))
    with patch.dict(sys.modules, {'gi': Mock(), 'gi.repository': repo}):
        return load()


class Drives(unittest.TestCase):
    def setUp(self):
        self.d = stub_module()
        self.strip = object.__new__(self.d.DriveStrip)
        self.strip.monitor = Mock()
        self.strip.hooks = [4, 5, 6]
        self.strip.token = Mock()
        self.strip.native = None
        self.strip.row = Mock()
        self.strip.scroll = Mock()
        self.strip.switch = Mock()
        self.strip.switch.get_active.return_value = False
        self.extras = Mock()
        self.overlay = Mock(spec=self.d.Gtk.Overlay)
        self.overlay.get_no_show_all = Mock(return_value=False)
        self.slot = Mock(spec=self.d.Gtk.Box)
        self.slot.__gtype__ = 'NemoWindowSlot'
        self.slot.get_children = Mock(return_value=[self.extras, self.overlay])
        self.slot.query_child_packing = Mock(return_value=(False, False, 0, 0))
        self.slot.set_child_packing = Mock()
        for control in (self.extras, self.overlay):
            control.get_parent = Mock(return_value=self.slot)
        for name in ('get_visible', 'get_child_visible', 'set_no_show_all', 'set_visible', 'show'):
            setattr(self.overlay, name, Mock())
        self.strip.get_parent = Mock(return_value=self.extras)

    def test_only_computer_gets_cards(self):
        provider = self.d.NoviraDrives()
        with patch.object(self.d, 'DriveStrip') as make:
            for uri in ('file:///', 'computer:///usb', 'network:///', 'smb://host/'):
                self.assertIsNone(provider.get_widget(uri, None))
            make.assert_not_called()
            self.assertIs(provider.get_widget('computer:///', None), make.return_value)

    def test_mounts_are_local_distinct_and_visible(self):
        monitor = Mock()
        def mount(path, local=True, volume=True, shadow=False):
            m = Mock()
            root = m.get_root.return_value
            root.get_path.return_value = path
            root.has_uri_scheme.return_value = local
            m.get_volume.return_value = volume
            m.is_shadowed.return_value = shadow
            m.get_name.return_value = path
            return m
        monitor.get_mounts.return_value = [
            mount('/'), mount('/usb'), mount('/usb'), mount('/smb', local=False),
            mount('/hidden', shadow=True), mount('/proc', volume=False)]
        self.assertEqual([v[1] for v in self.d.volumes(monitor)], ['System drive (/)', '/usb'])
        self.assertEqual(self.d.capacity(100, 25), (0.75, '25 free of 100'))
        self.assertIsNone(self.d.capacity(0, 0))

    def test_native_view_is_exclusive_and_restored_on_navigation(self):
        s = self.strip
        s.reparented(s, None)
        self.overlay.set_visible.assert_called_once_with(False)
        s.scroll.set_visible.assert_called_once_with(True)
        self.slot.set_child_packing.assert_called_with(self.extras, True, True, 0, 0)
        s.switch.get_active.return_value = True
        s.switch_view()
        self.overlay.set_visible.assert_called_with(True)
        s.scroll.set_visible.assert_called_with(False)
        s.switch.get_active.return_value = False
        s.switch_view()
        s.reparented(s, self.extras)
        s.closed()
        self.overlay.show.assert_called_once()
        self.overlay.set_no_show_all.assert_called_with(False)
        self.slot.set_child_packing.assert_called_with(self.extras, False, False, 0, 0)
        self.assertEqual(s.monitor.disconnect.call_count, 3)

    def test_unknown_layout_does_not_hide_nemo(self):
        self.slot.__gtype__ = 'DifferentTab'
        s = self.strip
        s.hide, s.set_no_show_all = Mock(), Mock()
        s.reparented(s, None)
        s.hide.assert_called_once()
        self.overlay.set_visible.assert_not_called()
        self.slot.set_child_packing.assert_not_called()

    def test_space_selects_enter_opens_and_stale_card_cannot_launch(self):
        s = self.strip
        s.reparented(s, None)
        card = Mock()
        card.location.get_uri.return_value = 'file:///media/user/USB%20A'
        card.get_parent.return_value = s.row
        launch = self.d.Gio.Subprocess.new
        key = lambda value, mods=0: SimpleNamespace(state=mods, keyval=value)
        self.assertTrue(s.card_key(card, key(32)))
        s.row.select_child.assert_called_once_with(card)
        self.assertFalse(s.card_key(card, key(13, 4)))
        launch.assert_not_called()
        self.assertTrue(s.card_key(card, key(13)))
        self.assertEqual(launch.call_args.args[0], ['/usr/bin/nemo', 'file:///media/user/USB%20A'])
        self.assertTrue(s.card_key(card, key(14)))
        card.get_parent.return_value = None
        s.open_card(s.row, card)
        self.assertEqual(launch.call_count, 2)


class GtkIntegration(unittest.TestCase):
    def test_show_all_selection_and_detaching(self):
        try:
            import gi
            gi.require_version('Gtk', '3.0')
            gi.require_version('Nemo', '3.0')
        except (ImportError, ValueError) as err:
            self.skipTest(str(err))
        d = load()
        if not d.Gtk.init_check()[0]:
            self.skipTest('Requires a display or xvfb-run')
        slot = d.Gtk.Box(orientation=d.Gtk.Orientation.VERTICAL)
        extras = d.Gtk.Box(orientation=d.Gtk.Orientation.VERTICAL)
        extras.pack_start(d.Gtk.Box(), True, True, 0)
        overlay = d.Gtk.Overlay()
        slot.pack_start(extras, False, False, 0)
        slot.pack_start(overlay, True, True, 0)
        slot.show_all()
        self.addCleanup(slot.destroy)
        strip = d.DriveStrip()
        with patch.object(d, 'native_overlay', return_value=overlay):
            extras.pack_start(strip, True, False, 0)
        slot.show_all()
        self.assertTrue(extras.query_child_packing(strip).fill)
        self.assertEqual(extras.get_children()[0], strip)
        self.assertFalse(overlay.get_visible())
        self.assertTrue(strip.scroll.get_visible())
        self.assertFalse(strip.row.get_activate_on_single_click())
        first = strip.row.get_child_at_index(0)
        with patch.object(d.Gio.Subprocess, 'new') as launch:
            strip.row.select_child(first)
            launch.assert_not_called()
            strip.row.emit('child-activated', first)
            launch.assert_called_once()
        strip.switch.set_active(True)
        slot.show_all()
        self.assertTrue(overlay.get_visible())
        self.assertFalse(strip.scroll.get_visible())
        strip.switch.set_active(False)
        extras.remove(strip)
        self.assertTrue(overlay.get_visible())
        self.assertEqual(slot.query_child_packing(extras).expand, False)
        self.assertEqual(strip.hooks, [])


if __name__ == '__main__':
    unittest.main()
