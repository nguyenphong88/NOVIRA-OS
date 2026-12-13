#!/usr/bin/python3
"""Per-user theme choice and opt-in migration for the default Start instance."""
import json
import os
from pathlib import Path

MENU = {}


def menu_plan(data, saved=None):
    if not MENU or (saved is not None and (not isinstance(saved, list) or not saved
                                            or len(set(saved)) != len(saved))):
        raise ValueError
    changes = {}
    for key in MENU if saved is None else saved:
        old, new = MENU[key]
        setting = data[key]
        value = setting['value']
        if (type(value) is not type(old) or type(setting['default']) is not type(new)
                or setting['default'] != new):
            raise ValueError
        if saved is not None:
            if value != new:
                raise ValueError
            changes[key] = old
        elif value == old:
            changes[key] = new
    return changes


def change_menu(Gio, GLib, Gtk, vi):
    path = Path(GLib.get_user_config_dir()) / 'cinnamon/spices/Cinnamenu@json/0.json'
    backup = path.with_name('0.novira-restore')
    if (path.resolve(strict=True) != path or not path.is_file() or path.stat().st_uid != os.getuid()
            or path.stat().st_size > 1024**2 or backup.is_symlink()):
        raise ValueError
    file = Gio.File.new_for_path(str(path))
    _, content, tag = file.load_contents(None)
    data = json.loads(bytes(content))
    restore = backup.exists()
    if restore and (not backup.is_file() or backup.stat().st_uid != os.getuid() or backup.stat().st_size > 4096):
        raise ValueError
    changes = menu_plan(data, json.loads(backup.read_text()) if restore else None)
    if not changes:
        return 'Đã dùng bố cục mới hoặc tùy chọn riêng.' if vi else 'Already updated or customized.'
    title = (('Khôi phục Start' if vi else 'Restore Start') if restore else
             ('Áp dụng Start NOVIRA' if vi else 'Apply NOVIRA Start'))
    confirm = Gtk.MessageDialog(text=title)
    confirm.add_button('Hủy' if vi else 'Cancel', Gtk.ResponseType.CANCEL)
    confirm.add_button(title, Gtk.ResponseType.OK)
    confirm.set_default_response(Gtk.ResponseType.CANCEL)
    confirm.format_secondary_text(
        (('Trở về các mặc định cũ, có thể bật lại tìm kiếm web.' if vi else
          'Restore old defaults. This may re-enable web search.') if restore else
         ('Chuyển các mặc định cũ sang danh sách, thanh ghim bên trái và tìm kiếm cục bộ. '
          'Giữ mục đã ghim. Mở lại đây để hoàn tác.' if vi else
          'Update old defaults to list view, left sidebar and local search. Keep pins. Return here to undo.')))
    result = confirm.run()
    confirm.destroy()
    if result != Gtk.ResponseType.OK:
        return None
    for key, value in changes.items():
        data[key]['value'] = value
    if not restore:
        with backup.open('x') as out:
            json.dump(list(changes), out)
    try:
        file.replace_contents(json.dumps(data, ensure_ascii=False, indent=4).encode(), tag, False,
                              Gio.FileCreateFlags.PRIVATE, None)
    except GLib.Error:
        if not restore:
            backup.unlink()
        raise
    if restore:
        backup.unlink()
    try:
        Gio.bus_get_sync(Gio.BusType.SESSION, None).call_sync(
            'org.Cinnamon', '/org/Cinnamon', 'org.Cinnamon', 'updateSetting',
            GLib.Variant('(ssss)', ('Cinnamenu@json', '0', next(iter(changes)), '')),
            None, Gio.DBusCallFlags.NONE, 5000, None)
    except GLib.Error:
        return ('Đã lưu. Nếu Start chưa đổi, hãy đăng xuất rồi đăng nhập lại.' if vi else
                'Saved. If Start still looks unchanged, sign out and back in.')
    return None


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
    if MENU:
        dialog.add_button('Start…', 3)
    current = Gio.Settings.new('org.cinnamon.theme').get_string('name')
    label = Gtk.Label(label=('Giao diện hiện tại' if vi else 'Current theme') + ' · ' + current)
    dialog.get_content_area().pack_start(label, True, True, 16)
    dialog.show_all()
    choice = dialog.run()
    dialog.destroy()
    if choice == 3:
        try:
            message = change_menu(Gio, GLib, Gtk, vi)
        except (OSError, ValueError, TypeError, KeyError, GLib.Error):
            message = ('Không thể đồng bộ Start. Kiểm tra cấu hình Cinnamenu và mở lại Giao diện.' if vi
                       else 'Unable to update Start. Check Cinnamenu settings and reopen Appearance.')
        if message:
            info = Gtk.MessageDialog(text=message)
            info.add_button('Đóng' if vi else 'Close', Gtk.ResponseType.CLOSE)
            info.run()
            info.destroy()
        return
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
