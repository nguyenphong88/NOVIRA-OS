#!/usr/bin/python3 -I
"""NOVIRA Windows Bridge. Experimental local-only GTK launcher."""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys


def identify(path, data):
    ext = path.suffix.lower()
    if ext == '.msi' and data.startswith(bytes.fromhex('d0cf11e0a1b11ae1')) and len(data) >= 512:
        return 'MSI', '?'
    if ext == '.exe' and data.startswith(b'MZ') and len(data) >= 64:
        offset = int.from_bytes(data[60:64], 'little')
        pe = bytes(data[offset:offset+24])
        if offset >= 64 and len(pe) == 24 and pe[:4] == b'PE\0\0':
            arch = {b'L\x01': 'x86', b'd\x86': 'x64'}.get(pe[4:6])
            flags = int.from_bytes(pe[22:24], 'little')
            if arch and flags & 2 and not flags & 0x2000:
                return 'EXE', arch
    raise ValueError('Tệp EXE/MSI không hợp lệ hoặc kiến trúc chưa hỗ trợ.')


def command(kind, prefix, payload, display, auth):
    if not re.fullmatch(r':[0-9]+(?:\.0)?', display):
        raise ValueError('Cần phiên Cinnamon X11 cục bộ.')
    sock = '/tmp/.X11-unix/X' + display[1:].split('.')[0]
    args = ['/usr/bin/bwrap', '--unshare-all', '--die-with-parent', '--new-session',
            '--clearenv', '--setenv', 'HOME', '/home/user', '--setenv', 'PATH', '/usr/bin:/bin',
            '--setenv', 'LANG', 'vi_VN.UTF-8', '--setenv', 'DISPLAY', display,
            '--setenv', 'WINEPREFIX', '/home/user/prefix',
            '--setenv', 'WINEDLLOVERRIDES', 'winemenubuilder.exe=d;mscoree,mshtml=d',
            '--ro-bind', '/usr', '/usr', '--proc', '/proc', '--dev', '/dev',
            '--tmpfs', '/tmp', '--ro-bind', sock, sock,
            '--ro-bind', str(auth), '/home/user/.Xauthority',
            '--bind', str(prefix), '/home/user/prefix',
            '--ro-bind', str(payload), '/tmp/setup.' + kind.lower()]
    for name in ('bin', 'lib', 'lib64', 'sbin'):
        args.extend(['--symlink', 'usr/' + name, '/' + name])
    for name in ('fonts', 'ld.so.cache', 'alternatives', 'wine'):
        args.extend(['--ro-bind-try', '/etc/' + name, '/etc/' + name])
    args.extend(['--chdir', '/tmp', '/usr/bin/wine'])
    return args + (['msiexec', '/i', '/tmp/setup.msi'] if kind == 'MSI' else ['/tmp/setup.exe'])


def main():
    if os.geteuid() == 0 or len(sys.argv) != 2:
        return 2
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk
    import tempfile

    def dialog(message, confirm=False):
        window = Gtk.MessageDialog(text='NOVIRA Windows Bridge',
                                   buttons=Gtk.ButtonsType.CANCEL if confirm else Gtk.ButtonsType.CLOSE)
        window.format_secondary_text(message)
        if confirm:
            window.add_button('Tiếp tục', Gtk.ResponseType.OK)
            window.set_default_response(Gtk.ResponseType.CANCEL)
        result = window.run()
        window.destroy()
        while Gtk.events_pending():
            Gtk.main_iteration()
        return result == Gtk.ResponseType.OK

    try:
        path = Path(sys.argv[1])
        if not path.is_file() or path.is_symlink() or not path.name.isprintable():
            raise ValueError('Chỉ mở tệp cục bộ thông thường.')
        with tempfile.TemporaryDirectory() as tmp:
            payload = Path(tmp) / 'payload'
            digest = hashlib.sha256()
            with path.open('rb') as src, payload.open('xb') as dest:
                kind, arch = identify(path, src.read(1048576))
                src.seek(0)
                while chunk := src.read(1048576):
                    digest.update(chunk)
                    dest.write(chunk)
            key = digest.hexdigest()
            prefix = Path.home() / '.local/share/novira/bridge' / key
            args = command(kind, prefix, payload, os.getenv('DISPLAY', ''),
                           os.getenv('XAUTHORITY', Path.home() / '.Xauthority'))
            action = 'Cài đặt' if kind == 'MSI' else 'Chạy'
            if not dialog(f'{action} {path.name} ({kind}, {arch})?\nSHA-256: {key}\n'
                          'Chưa xác minh chữ ký, nhà phát hành hay tương thích.\n'
                          'Chỉ tiếp tục nếu bạn tin nguồn tệp. Chế độ thử ngoại tuyến, '
                          'dùng chung màn hình X11. Wine không bảo đảm an toàn.', True):
                return 0
            prefix.mkdir(mode=0o700, parents=True, exist_ok=True)
            if prefix.is_symlink() or prefix.resolve() != prefix:
                raise ValueError('Đường dẫn dữ liệu không hợp lệ.')
            subprocess.run(args, check=True, stdin=subprocess.DEVNULL)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        dialog('Không thể chạy ứng dụng.\n' + str(exc))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
