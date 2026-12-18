# SPDX-License-Identifier: GPL-3.0-or-later
"""Nemo 6.6.3 toolbar and Desktop background menu for NOVIRA."""
import gi

gi.require_version('Gtk', '3.0')
gi.require_version('Nemo', '3.0')
from gi.repository import GLib, GObject, Gtk, Nemo

VI = GLib.get_language_names()[0].startswith('vi')
ENTRY_NAME = 'novira-folder-search'


def children(widget):
    if isinstance(widget, Gtk.Container):
        for child in widget.get_children():
            yield child
            # Never traverse folder contents, tabs or arbitrary embedded views.
            if not isinstance(child, (Gtk.Notebook, Gtk.ScrolledWindow, Gtk.MenuBar)):
                yield from children(child)


def search_button(window):
    for toolbar in children(window):
        if toolbar.__gtype__.name != 'NemoToolbar' or not toolbar.get_visible():
            continue
        for button in children(toolbar):
            if isinstance(button, Gtk.ToggleButton):
                action = button.get_related_action()
                if action and action.get_name() == 'Search':
                    return button
    return None


def submit(entry, button):
    text = entry.get_text()
    window = entry.get_toplevel()
    if not text.strip() or not button.is_sensitive() or search_button(window) != button:
        return
    if button.get_active():
        return
    button.clicked()
    # Nemo focuses the file pattern when opening its query editor. Never type
    # into the location bar, the content pattern or another window.
    target = window.get_focus()
    if (not isinstance(target, Gtk.Entry)
            or Gtk.Buildable.get_name(target) != 'file_search_entry'):
        return
    target.set_text(text)
    target.set_position(-1)
    serial = entry.serial

    def finish():
        if (serial == entry.serial and entry.get_toplevel() == window
                and window.get_focus() == target and target.get_text() == text
                and button.get_active() and target.is_sensitive()
                and target.get_icon_activatable(Gtk.EntryIconPosition.SECONDARY)):
            target.emit('activate')
        return False

    # NemoQueryEditor validates regular expressions after 100 ms.
    GLib.timeout_add(160, finish)


def attach(window, folder):
    button = search_button(window)
    if button is None:
        return
    box = button.get_parent()
    if not isinstance(box, Gtk.Box):
        return
    entry = next((w for w in box.get_children()
                  if isinstance(w, Gtk.SearchEntry) and w.get_name() == ENTRY_NAME), None)
    if entry is None:
        entry = Gtk.SearchEntry()
        entry.set_name(ENTRY_NAME)
        entry.set_width_chars(20)
        entry.set_max_width_chars(22)
        entry.serial = 0
        entry.connect('activate', submit, button)
        box.pack_start(entry, False, False, 0)
        box.reorder_child(entry, 0)
        entry.set_no_show_all(True)
        button.bind_property('active', entry, 'visible',
                             GObject.BindingFlags.INVERT_BOOLEAN | GObject.BindingFlags.SYNC_CREATE)
    entry.serial += 1
    entry.set_text('')
    name = folder.get_name() or ''
    hint = (('Tìm trong ' if VI else 'Search ') + name).strip()
    entry.set_tooltip_text(hint)
    entry.set_placeholder_text(hint)
    entry.get_accessible().set_name(hint)


class NoviraExplorer(GObject.GObject, Nemo.MenuProvider):
    def get_file_items(self, window, files):
        return []

    def get_background_items(self, window, folder):
        if not window or not folder:
            return []
        kind = window.__gtype__.name
        if kind == 'NemoDesktopWindow':
            label = 'Làm mới' if VI else 'Refresh'
            item = Nemo.MenuItem(name='NoviraExplorer::Refresh', label=label,
                                 tip=label + ' (F5)', icon='view-refresh')
            item.connect_object('activate', lambda desktop: desktop.emit('reload'), window)
            return [item]
        if kind == 'NemoWindow':
            attach(window, folder)
        return []
