#!/usr/bin/python3
"""One-shot theme choice. No wallpaper, profile or system writes."""
import json
from pathlib import Path


def settings_for(style, mode):
    variant = style[mode][0]
    return [('org.cinnamon.desktop.interface', 'gtk-theme', variant['gtk']),
            ('org.cinnamon.desktop.interface', 'icon-theme', variant['icons']),
            ('org.cinnamon.desktop.wm.preferences', 'theme', variant['gtk']),
            ('org.gnome.desktop.interface', 'color-scheme',
             'prefer-dark' if mode == 'dark' else 'default'),
            ('org.cinnamon.theme', 'name', variant['cinnamon'])]


def apply(settings, changes):
    pending = []
    for schema, key, value in changes:
        obj = settings(schema)
        if not obj.is_writable(key):
            raise RuntimeError(schema + '.' + key)
        pending.append((obj, key, value, obj.get_user_value(key)))
    done = []
    try:
        for obj, key, value, old in pending:
            if not obj.set_string(key, value):
                raise RuntimeError(key)
            done.append((obj, key, old))
    except Exception:
        for obj, key, old in reversed(done):
            if old is None:
                obj.reset(key)
            else:
                obj.set_value(key, old)
        raise


def main():
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gio, GLib, Gtk
    vi = GLib.get_language_names()[0].split('_')[0].split('.')[0] == 'vi'
    style = json.loads(Path('/usr/share/cinnamon/styles.d/40_novira.styles').read_text())['styles'][0]
    dialog = Gtk.Dialog(title='Giao diện NOVIRA' if vi else 'NOVIRA Appearance')
    dialog.set_border_width(16)
    dialog.add_button('Hủy' if vi else 'Cancel', Gtk.ResponseType.CANCEL)
    dialog.add_button('Sáng' if vi else 'Light', 1)
    dialog.add_button('Tối' if vi else 'Dark', 2)
    current = Gio.Settings.new('org.cinnamon.theme').get_string('name')
    label = Gtk.Label(label=('Giao diện hiện tại' if vi else 'Current theme') + ' · ' + current)
    dialog.get_content_area().pack_start(label, True, True, 16)
    dialog.show_all()
    choice = dialog.run()
    dialog.destroy()
    if choice not in (1, 2):
        return
    try:
        apply(Gio.Settings.new, settings_for(style, 'dark' if choice == 2 else 'light'))
    except (RuntimeError, GLib.Error) as exc:
        error = Gtk.MessageDialog(message_type=Gtk.MessageType.ERROR, buttons=Gtk.ButtonsType.CLOSE,
                                  text='Không thể đổi giao diện' if vi else 'Cannot apply theme')
        error.format_secondary_text(str(exc))
        error.run()
        error.destroy()
    finally:
        Gio.Settings.sync()


if __name__ == '__main__':
    main()
