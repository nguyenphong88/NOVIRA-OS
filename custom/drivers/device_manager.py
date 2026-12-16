#!/usr/bin/python3
"""NOVIRA device view, for an ordinary desktop user. Mint manages installation."""
import os
import subprocess
import threading
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib
from device_inventory import GROUPS, STATUS, inventory

VI = GLib.get_language_names()[0].lower().startswith('vi')


def tr(en, vi):
    return vi if VI else en


class Manager(Gtk.Window):
    def __init__(self):
        super().__init__(title=tr('Device Manager', 'Quản lý thiết bị'))
        self.set_default_size(820, 510)
        self.set_icon_name('computer')
        self.connect('destroy', Gtk.main_quit)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=9, margin=12)
        self.add(box)
        bar = Gtk.Box(spacing=8)
        box.pack_start(bar, False, False, 0)
        self.search = Gtk.SearchEntry()
        self.search.set_placeholder_text(tr('Find a device or driver', 'Tìm thiết bị hoặc driver'))
        self.search.connect('search-changed', self.update)
        bar.pack_start(self.search, True, True, 0)
        self.only = Gtk.CheckButton(label=tr('Needs review', 'Cần kiểm tra'))
        self.only.connect('toggled', self.update)
        bar.add(self.only)
        self.refresh = Gtk.Button(label=tr('Refresh', 'Quét lại'))
        self.refresh.connect('clicked', self.scan)
        bar.add(self.refresh)
        install = Gtk.Button(label=tr('Additional drivers…', 'Cài driver bổ sung…'))
        install.connect('clicked', self.install)
        bar.add(install)
        self.store = Gtk.TreeStore(str, str, str, str, str)
        self.tree = Gtk.TreeView(model=self.store, enable_tree_lines=True)
        col = Gtk.TreeViewColumn(tr('Device', 'Thiết bị'))
        icon = Gtk.CellRendererPixbuf()
        col.pack_start(icon, False)
        col.add_attribute(icon, 'icon-name', 0)
        cell = Gtk.CellRendererText()
        col.pack_start(cell, True)
        col.add_attribute(cell, 'text', 1)
        self.tree.append_column(col)
        for i, title in enumerate((tr('Status', 'Trạng thái'), tr('Driver / match', 'Driver / gợi ý'),
                                   tr('Address', 'Địa chỉ')), 2):
            self.tree.append_column(Gtk.TreeViewColumn(title, Gtk.CellRendererText(), text=i))
        for col in self.tree.get_columns():
            col.set_resizable(True)
        scroll = Gtk.ScrolledWindow(shadow_type=Gtk.ShadowType.IN)
        scroll.add(self.tree)
        box.pack_start(scroll, True, True, 0)
        self.note = Gtk.Label(xalign=0, wrap=True)
        box.add(self.note)
        self.rows = []
        self.scan()

    def install(self, *_):
        try:
            subprocess.Popen(['/usr/bin/driver-manager'])
        except OSError as exc:
            self.note.set_text(str(exc))

    def scan(self, *_):
        self.refresh.set_sensitive(False)
        self.note.set_text(tr('Reading local hardware…', 'Đang đọc thiết bị…'))

        def worker():
            try:
                GLib.idle_add(self.loaded, list(inventory()), '')
            except Exception as exc:
                GLib.idle_add(self.loaded, [], str(exc))

        threading.Thread(target=worker, daemon=True).start()

    def loaded(self, rows, error):
        self.rows = rows
        self.refresh.set_sensitive(True)
        self.update()
        if error:
            self.note.set_text(error)
        return False

    def update(self, *_):
        self.store.clear()
        query = self.search.get_text().casefold().strip()
        groups = {}
        for row in self.rows:
            if self.only.get_active() and row.state == 'bound':
                continue
            en, vi, icon = GROUPS[row.group]
            fields = [row.name, tr(*STATUS[row.state]), row.driver, row.bus]
            if query not in ' '.join([en, vi] + fields).casefold():
                continue
            groups.setdefault(row.group, []).append(fields)
        count = sum(map(len, groups.values()))
        for key in sorted(groups, key=lambda k: tr(*GROUPS[k][:2])):
            en, vi, icon = GROUPS[key]
            label = f'{tr(en, vi)} ({len(groups[key])})'
            node = self.store.append(None, [icon, label, '', '', ''])
            for fields in sorted(groups[key]):
                self.store.append(node, [icon if fields[1] == tr(*STATUS['bound']) else 'dialog-question'] + fields)
        if query or self.only.get_active():
            self.tree.expand_all()
        else:
            self.tree.expand_row(Gtk.TreePath.new_first(), False)
        self.note.set_text(f'{count} / {len(self.rows)}  ·  ' + tr(
            'Local detection only. Some devices need no separate driver.',
            'Kết quả từ máy này. Một số thiết bị không cần driver riêng.'))


if __name__ == '__main__':
    if os.geteuid() == 0:
        raise SystemExit('Run as desktop user')
    window = Manager()
    window.show_all()
    Gtk.main()
