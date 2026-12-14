#!/usr/bin/python3 -I
"""Explicit per-user lab opt-in with rollback. Never run as a postinst."""
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

HANDLER = 'novira-windows-bridge.desktop'
TYPES = ('application/vnd.microsoft.portable-executable', 'application/x-msi',
         'application/x-msdownload', 'application/x-ms-dos-executable',
         'application/x-dosexec', 'application/x-ms-installer')


def mime(*args):
    return subprocess.check_output(['/usr/bin/xdg-mime', *args], text=True, timeout=20).strip()


def validate_handlers(handlers):
    if (not isinstance(handlers, dict) or set(handlers) != set(TYPES)
            or any(not isinstance(v, str) or v == HANDLER
                   or not re.fullmatch(r'[\w][\w.+-]*\.desktop', v) for v in handlers.values())):
        raise ValueError('Không xác minh được ứng dụng mặc định để khôi phục.')


def configure(file, enable):
    current = {t: mime('query', 'default', t) for t in TYPES}
    if enable:
        validate_handlers(current)
        file.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with file.open('x', encoding='utf-8') as out:
            json.dump(current, out)
        try:
            for t in TYPES:
                mime('default', HANDLER, t)
            if any(mime('query', 'default', t) != HANDLER for t in TYPES):
                raise RuntimeError('Handler change failed')
        except Exception:
            configure(file, False)
            raise
    else:
        if not stat.S_ISREG(file.lstat().st_mode):
            raise ValueError('Tệp sao lưu không hợp lệ.')
        previous = json.loads(file.read_text(encoding='utf-8'))
        validate_handlers(previous)
        # Some MIME aliases resolve to the same registration. Query before each change.
        for t in TYPES:
            if mime('query', 'default', t) == HANDLER:
                mime('default', previous[t], t)
                if mime('query', 'default', t) != previous[t]:
                    raise RuntimeError('Restore failed')
        if any(mime('query', 'default', t) == HANDLER for t in TYPES):
            raise RuntimeError('Restore incomplete')
        file.unlink()


def settings(file):
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk

    restore = file.exists()
    title = 'Khôi phục liên kết tệp?' if restore else 'Mở EXE và MSI bằng NOVIRA?'
    question = Gtk.MessageDialog(text=title)
    question.add_button('Hủy', Gtk.ResponseType.CANCEL)
    question.format_secondary_text(
        'Chỉ khôi phục liên kết hiện đang dùng Windows Bridge. Ứng dụng và dữ liệu vẫn được giữ.'
        if restore else
        'Khi bạn nhấp đúp trong Tệp, NOVIRA sẽ hỏi trước khi chạy. '
        'Mở lại mục này để khôi phục ứng dụng mặc định trước khi gỡ Windows Bridge.')
    question.add_button('Khôi phục' if restore else 'Bật nhấp đúp', Gtk.ResponseType.OK)
    question.set_default_response(Gtk.ResponseType.CANCEL)
    result = question.run()
    question.destroy()
    if result != Gtk.ResponseType.OK:
        return 0
    try:
        configure(file, not restore)
        status = 'Đã khôi phục liên kết.' if restore else 'Đã bật nhấp đúp EXE và MSI.'
        code = 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        status, code = 'Không thể hoàn tất thay đổi. Kiểm tra liên kết EXE và MSI trong Thuộc tính tệp.', 1
    info = Gtk.MessageDialog(text='NOVIRA Windows Bridge')
    info.add_button('Đóng', Gtk.ResponseType.CLOSE)
    info.format_secondary_text(status)
    info.run()
    info.destroy()
    return code


if __name__ == '__main__':
    if os.geteuid() == 0 or sys.argv[1:] not in (['enable'], ['restore'], ['--settings'], ['--offer']):
        sys.exit('Use enable, restore or --settings as a desktop user')
    import pwd
    file = Path(pwd.getpwuid(os.geteuid()).pw_dir) / '.local/state/novira/mime.json'
    if sys.argv[1] == '--offer' and file.exists():
        # Reinstalling must never offer to undo an earlier opt-in.
        sys.exit(0)
    if sys.argv[1] in ('--settings', '--offer'):
        sys.exit(settings(file))
    configure(file, sys.argv[1] == 'enable')
