"""Run in a Linux QA session after installing the UI adapter, no installer/launcher invoked."""
import os
from unittest.mock import Mock

import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Adw, Gtk

from caramos_app_center.customos_policy import browse_catalog, load_packaged_catalog
from caramos_app_center.ui import novira_craft as craft


def main():
    if os.geteuid() == 0 or not __debug__:
        raise SystemExit('Use a regular QA user and Python with assertions enabled.')
    Adw.init()
    catalog = browse_catalog(load_packaged_catalog())
    window = Gtk.Window()
    view = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    window.set_child(view)
    window.installed = set()
    window.catalog = view.catalog = catalog
    window.show_section = Mock()
    window.search_view = Mock()
    window._launch = Mock()
    try:
        for step_id, count in [('office', 4), ('media', 2), ('browser', 0)]:
            group = Adw.ExpanderRow(title=step_id)
            rows = list(craft.picker_rows(view, step_id))
            assert len(rows) == count
            for row in rows:
                group.add_row(row)
                assert row.get_activatable_widget().get_label() == 'ArtCraft Launcher'
        group = craft.search_group(view, 'wordcraft', 'office')
        view.append(group)
        row = group.get_row_at_index(0)
        assert row.get_title() == 'WordCraft'
        assert group.get_row_at_index(1) is None
        assert craft.search_group(view, 'wordcraft', 'graphics') is None
        row.get_activatable_widget().emit('clicked')
        window.show_section.assert_called_once_with('search')
        window.search_view.open_catalog_app.assert_called_once_with(catalog.app(craft.LAUNCHER))
        window._launch.assert_not_called()
        window.installed.add(craft.LAUNCHER)
        row.get_activatable_widget().emit('clicked')
        window._launch.assert_called_once_with('ai.storyteller.artcraft-launcher.desktop')
        print('Craft GTK row construction and routing OK (launcher calls simulated)')
    finally:
        window.destroy()


if __name__ == '__main__':
    main()
