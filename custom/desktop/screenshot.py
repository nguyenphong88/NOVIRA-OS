#!/usr/bin/python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Save one full-screen PNG on Print, retaining Ctrl+V on Cinnamon X11."""
from datetime import datetime
import os
from pathlib import Path
import subprocess


def save_png(pictures, data, now):
    folder = pictures / 'Screenshots'
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    if folder.is_symlink() or not folder.is_dir():
        raise OSError('Invalid screenshot folder')
    stem = now.strftime('Screenshot %Y-%m-%d %H-%M-%S')
    for index in range(1000):
        path = folder / (stem + (f' ({index})' if index else '') + '.png')
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_BINARY', 0), 0o600)
        except FileExistsError:
            continue
        try:
            with os.fdopen(fd, 'wb') as stream:
                stream.write(data)
                stream.flush()
                os.fsync(fd)
        except OSError:
            path.unlink(missing_ok=True)
            raise
        return path
    raise FileExistsError('No free screenshot name')


def main():
    import gi
    gi.require_version('Gtk', '3.0')
    gi.require_version('Gdk', '3.0')
    from gi.repository import Gdk, GLib, Gtk
    vi = GLib.get_language_names()[0].startswith('vi')

    def notify(title, body):
        subprocess.run(['/usr/bin/notify-send', '-a', 'NOVIRA', '-i', 'applets-screenshooter',
                        '-t', '3500', '--', title, GLib.markup_escape_text(body)], check=False)

    root = Gdk.get_default_root_window()
    pix = Gdk.pixbuf_get_from_window(root, 0, 0, root.get_width(), root.get_height()) if root else None
    if not pix:
        notify('Không chụp được màn hình' if vi else 'Screenshot failed', 'Win+Shift+S')
        return 1
    clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
    clipboard.set_image(pix)
    clipboard.set_can_store([Gtk.TargetEntry.new('image/png', 0, 0)])
    clipboard.store()
    try:
        pictures = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_PICTURES)
        ok, png = pix.save_to_bufferv('png', [], [])
        if not ok:
            raise OSError('PNG')
        path = save_png(Path(pictures) if pictures else Path.home() / 'Pictures', png, datetime.now())
    except (GLib.Error, OSError):
        notify('Không lưu được ảnh' if vi else 'Could not save screenshot',
               'Vẫn có thể dán bằng Ctrl+V.' if vi else 'You can still paste with Ctrl+V.')
        status = 1
    else:
        notify('Đã lưu ảnh màn hình' if vi else 'Screenshot saved', str(path))
        status = 0
    if not root.get_display().supports_clipboard_persistence():
        clipboard.connect('owner-change', lambda cb, event: Gtk.main_quit() if event.owner is None else None)
        Gtk.main()
    return status


if __name__ == '__main__':
    raise SystemExit(main())
