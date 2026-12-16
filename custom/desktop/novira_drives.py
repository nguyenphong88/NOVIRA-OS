# SPDX-License-Identifier: GPL-3.0-or-later
"""Local capacity cards in Nemo's Computer view. Never mount a volume here."""
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Nemo', '3.0')
from gi.repository import GdkPixbuf, Gio, GLib, GObject, Gtk, Nemo, Pango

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


class DriveStrip(Gtk.Box):
    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=3, margin=8)
        self.monitor = Gio.VolumeMonitor.get()
        self.token = None
        self.hooks = [self.monitor.connect(s, self.refresh)
                      for s in ('mount-added', 'mount-removed', 'mount-changed')]
        self.connect('destroy', self.closed)
        heading = Gtk.Label(xalign=0)
        heading.set_markup('<b>' + ('Thiết bị và ổ đĩa' if VI else 'Devices and drives') + '</b>')
        self.pack_start(heading, False, False, 0)
        self.row = Gtk.Box(spacing=6)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.NEVER)
        scroll.set_min_content_height(82)
        scroll.add(self.row)
        self.pack_start(scroll, False, False, 0)
        self.refresh()
        self.show_all()

    def closed(self, *_):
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
            self.row.pack_start(self.card(file, name, icon), False, False, 0)
        self.row.show_all()

    def card(self, file, name, icon):
        button = Gtk.Button(relief=Gtk.ReliefStyle.NONE)
        button.set_tooltip_text(name + ' — ' + file.get_path())
        button.get_accessible().set_name(name)
        line = Gtk.Box(spacing=10)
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
        button.add(line)
        button.connect('clicked', lambda *_: Gio.Subprocess.new(
            ['/usr/bin/nemo', file.get_uri()], Gio.SubprocessFlags.NONE))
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
        return button


class NoviraDrives(GObject.GObject, Nemo.LocationWidgetProvider):
    def get_widget(self, uri, window):
        if uri.rstrip('/') == 'computer:':
            return DriveStrip()
        return None
