# SPDX-License-Identifier: GPL-3.0-or-later
"""Local capacity cards in Nemo's Computer view. Never mount a volume here."""
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
gi.require_version('Nemo', '3.0')
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, GObject, Gtk, Nemo, Pango

VI = GLib.get_language_names()[0].startswith('vi')


def drive_icon(system, fallback):
    badge = '<path fill="#088bdf" d="M10 16V6h3l6 6V6h3v10h-3l-6-6v6Z"/>' if system else ''
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="44" height="40">
    <linearGradient id="top" x2="0" y2="1">
    <stop stop-color="#fff"/><stop offset="1" stop-color="#aab7c5"/></linearGradient>
    <path d="M2 23L8 10Q9 8 11 8H33Q35 8 36 10L42 23Z" fill="url(#top)" stroke="#8796a3"/>
    <rect x="2" y="22" width="40" height="11" rx="2" fill="#394651" stroke="#becbd7"/>
    <circle cx="8" cy="27.5" r="2" fill="#7bea8b"/>
    <path stroke="#95abbc" stroke-width="2" d="M16 27.5H37"/>{badge}</svg>"""
    try:
        loader = GdkPixbuf.PixbufLoader.new_with_type('svg')
        loader.write(svg.encode())
        loader.close()
        return Gtk.Image.new_from_pixbuf(loader.get_pixbuf())
    except GLib.Error:
        return Gtk.Image.new_from_gicon(fallback, Gtk.IconSize.DIALOG)


def capacity(total, free):
    if total <= 0 or free < 0:
        return None
    free = min(total, free)
    pattern = 'Còn {} trên {}' if VI else '{} free of {}'
    return 1 - free / total, pattern.format(GLib.format_size(free), GLib.format_size(total))


def volumes(monitor):
    yield Gio.File.new_for_path('/'), ('Ổ hệ thống' if VI else 'System drive') + ' (/)', Gio.ThemedIcon.new('drive-harddisk')
    seen = {'/'}
    for mount in monitor.get_mounts():
        root = mount.get_root()
        path = root.get_path()
        if (not root.has_uri_scheme('file') or not path or path in seen or mount.is_shadowed()
                or not mount.get_volume()):
            continue
        seen.add(path)
        yield root, mount.get_name(), mount.get_icon()


def native_overlay(extras):
    # Nemo 6.6.3 src/nemo-window-slot.c packs a location-widget box above
    # a view overlay in each slot. Never search the whole window (split panes).
    slot = extras.get_parent()
    if not isinstance(slot, Gtk.Box) or GObject.type_name(slot.__gtype__) != 'NemoWindowSlot':
        return None
    children = slot.get_children()
    if len(children) == 2 and children[0] == extras and isinstance(children[1], Gtk.Overlay):
        return children[1]
    return None


class DriveStrip(Gtk.Box):
    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=3, margin=8)
        self.monitor = Gio.VolumeMonitor.get()
        self.token = None
        self.native = None
        self.hooks = [self.monitor.connect(s, self.refresh)
                      for s in ('mount-added', 'mount-removed', 'mount-changed')]
        self.connect('destroy', self.closed)
        self.connect('parent-set', self.reparented)
        header = Gtk.Box(spacing=6)
        heading = Gtk.Label(xalign=0)
        heading.set_markup('<b>' + ('Thiết bị và ổ đĩa' if VI else 'Devices and drives') + '</b>')
        header.pack_start(heading, True, True, 0)
        # Keep the original Computer view available on demand. In particular
        # Nemo retains all mounting, unmounting and authentication handling.
        self.switch = Gtk.ToggleButton(relief=Gtk.ReliefStyle.NONE)
        self.switch.connect('toggled', self.switch_view)
        header.pack_end(self.switch, False, False, 0)
        self.pack_start(header, False, False, 0)
        self.row = Gtk.FlowBox(valign=Gtk.Align.START, column_spacing=6, row_spacing=6)
        self.row.set_min_children_per_line(1)
        self.row.set_max_children_per_line(6)
        self.row.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.row.set_activate_on_single_click(False)
        self.row.connect('child-activated', self.open_card)
        self.scroll = Gtk.ScrolledWindow()
        self.scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        self.scroll.set_min_content_height(90)
        self.scroll.add(self.row)
        self.pack_start(self.scroll, True, True, 0)
        self.refresh()
        self.show_all()

    def reparented(self, _widget, old_parent):
        # Nemo removes the location widget on navigation. A monitor callback
        # can keep the object alive after removal, so do not wait for destroy.
        if old_parent is not None:
            self.closed()
            return
        extras = self.get_parent()
        overlay = native_overlay(extras)
        if (overlay is None or overlay.get_no_show_all() or not overlay.get_visible()
                or not overlay.get_child_visible()):
            # If Nemo changes its layout, leave its native view intact.
            self.set_no_show_all(True)
            self.hide()
            self.closed()
            return
        slot = extras.get_parent()
        self.native = (slot, extras, overlay, slot.query_child_packing(extras))
        # Nemo packs location bars without fill. Let the scroller occupy the
        # unused space so the heading stays at the top even on a tall screen.
        extras.set_child_packing(self, True, True, 0, Gtk.PackType.START)
        # The Computer slot also contains an expanding location widget.
        # Keep it available below the drive cards without changing its flags.
        extras.reorder_child(self, 0)
        self.switch_view()

    def switch_view(self, *_):
        if not self.native:
            return
        slot, extras, overlay, packing = self.native
        original = self.switch.get_active()
        if original:
            self.switch.set_label('Xem dung lượng' if VI else 'Show capacity')
        else:
            self.switch.set_label('Gắn và tháo ổ đĩa' if VI else 'Mount and eject drives')
        self.scroll.set_no_show_all(original)
        self.scroll.set_visible(not original)
        overlay.set_no_show_all(not original)
        overlay.set_visible(original)
        expand, fill, padding, position = packing
        slot.set_child_packing(extras, expand or not original, fill or not original, padding, position)

    def closed(self, *_):
        if self.native:
            slot, extras, overlay, packing = self.native
            self.native = None
            if extras.get_parent() == slot:
                slot.set_child_packing(extras, *packing)
            if overlay.get_parent() == slot:
                overlay.set_no_show_all(False)
                overlay.show()
        if self.token:
            self.token.cancel()
        for hook in self.hooks:
            self.monitor.disconnect(hook)
        self.hooks = []

    def refresh(self, *_):
        if self.token:
            self.token.cancel()
        self.token = Gio.Cancellable()
        for child in self.row.get_children():
            child.destroy()
        for file, name, icon in volumes(self.monitor):
            self.row.add(self.card(file, name, icon))
        self.row.show_all()

    def open_card(self, _row, card):
        if self.native and not self.switch.get_active() and card.get_parent() == self.row:
            Gio.Subprocess.new(['/usr/bin/nemo', card.location.get_uri()], Gio.SubprocessFlags.NONE)

    def card_key(self, card, event):
        if event.state & Gtk.accelerator_get_default_mod_mask():
            return False
        if event.keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            self.open_card(self.row, card)
            return True
        if event.keyval == Gdk.KEY_space:
            self.row.select_child(card)
            return True
        return False

    def card(self, file, name, icon):
        card = Gtk.FlowBoxChild()
        card.location = file
        card.set_tooltip_text(name + ' — ' + file.get_path())
        card.get_accessible().set_name(name)
        card.connect('key-press-event', self.card_key)
        line = Gtk.Box(spacing=10, margin=6)
        image = drive_icon(file.get_path() == '/', icon)
        line.pack_start(image, False, False, 0)
        column = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, valign=Gtk.Align.CENTER)
        label = Gtk.Label(label=name, xalign=0)
        space = Gtk.Label(label='…', xalign=0)
        bar = Gtk.ProgressBar()
        bar.set_size_request(172, -1)
        for child in (label, space):
            child.set_max_width_chars(23)
            child.set_ellipsize(Pango.EllipsizeMode.END)
        for child in (label, bar, space):
            column.pack_start(child, False, False, 0)
        line.add(column)
        card.add(line)
        token = self.token

        def loaded(source, result):
            if token.is_cancelled():
                return
            stats = None
            try:
                info = source.query_filesystem_info_finish(result)
                if all(info.has_attribute(k) for k in ('filesystem::size', 'filesystem::free')):
                    stats = capacity(info.get_attribute_uint64('filesystem::size'),
                                     info.get_attribute_uint64('filesystem::free'))
            except GLib.Error:
                pass
            if stats:
                used, text = stats
                bar.set_fraction(used)
                space.set_text(text)
                space.set_tooltip_text(text)
                if used >= 0.9:
                    bar.get_style_context().add_class('error')
            else:
                bar.set_no_show_all(True)
                bar.hide()
                space.set_text('Không rõ dung lượng' if VI else 'Capacity unavailable')

        file.query_filesystem_info_async('filesystem::size,filesystem::free', GLib.PRIORITY_DEFAULT,
                                         token, loaded)
        return card


class NoviraDrives(GObject.GObject, Nemo.LocationWidgetProvider):
    def get_widget(self, uri, window):
        if uri.rstrip('/') == 'computer:':
            return DriveStrip()
        return None
