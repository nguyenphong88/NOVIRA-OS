#!/usr/bin/python3 -I
"""Offline R3B checks. Never edit Wine files or infer a window from a lock."""
import ctypes
import fcntl
import hashlib
import os
from pathlib import Path
import pwd
import runpy
import stat
import subprocess
import sys

KEY = 'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8'
BACKUP = '.zalo-26.11.12-before-117'
BRIDGE = '0.1~lab12.21'
ENGINE = '11.7~noble-1+novira1'


def version(package):
    result = subprocess.run(['/usr/bin/dpkg-query', '-W', '-f=${Status} ${Version}', package],
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    return result.stdout.removeprefix('install ok installed ') if result.returncode == 0 else '—'


def rename_once(parent, old, new):
    # Linux renameat2(RENAME_NOREPLACE) also refuses an empty destination directory.
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.renameat2(parent, os.fsencode(old), parent, os.fsencode(new), 1):
        raise OSError(ctypes.get_errno(), 'renameat2')


def examine(home, api, request=None):
    uid = os.getuid()
    base = home / '.local/share/novira/bridge'
    current = base / KEY
    saved = base / BACKUP
    if not os.path.lexists(base):
        return 'missing', None
    if base.resolve(strict=True) != base:
        raise ValueError
    for path in [base, *base.parents]:
        info = path.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != uid or info.st_mode & 0o022:
            raise ValueError
        if path == home:
            break
    present = os.path.lexists(current)
    archived = os.path.lexists(saved)
    marker = current.with_suffix('.zalo117')
    if not present and (not archived or os.path.lexists(marker)):
        return 'missing', None
    source = current if present else saved
    parent = os.open(base, os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY)
    try:
        fd = os.open(source.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY, dir_fd=parent)
        try:
            info = os.fstat(fd)
            if info.st_uid != uid or info.st_mode & 0o077:
                raise ValueError
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return 'busy', None
            identity = (info.st_dev, info.st_ino)
            modern = api['zalo_runtime'](current)
            target = source / 'drive_c' / api['ZALO_MAIN']
            if api['installed_file'](source, target) != (api['ZALO_MAIN'], 'x86', api['ZALO_SHA']):
                return 'unknown', None
            if modern:
                return 'modern', None
            if present and archived:
                return 'conflict', None
            action = 'archive' if present else 'restore'
            if request is None:
                return action, identity
            if (request != (action, identity) or os.path.lexists(marker)
                    or not os.path.samestat(info, os.stat(source.name, dir_fd=parent, follow_symlinks=False))
                    or not os.path.samestat(os.fstat(parent), base.lstat())):
                raise ValueError
            rename_once(parent, source.name, BACKUP if present else KEY)
            return ('saved' if present else 'restored'), None
        finally:
            os.close(fd)
    finally:
        os.close(parent)


MESSAGES = {
    'version': 'Cần Preview 10 R3B, Bridge lab12.21 và Wine 11.7 riêng. Kiểm tra phiên bản trước.',
    'missing': 'Không thấy môi trường Zalo 26.11.12 đã ghim. Kiểm tra phiên bản bộ cài.',
    'unknown': 'Không xác minh được ứng dụng hoặc quyền thư mục. Giữ nguyên dữ liệu để kiểm tra.',
    'modern': 'Đã xác minh tệp Zalo và dấu Wine 11.7. Khóa đang rảnh. Nếu vẫn lỗi, chụp thông báo sau lần mở đầu tiên.',
    'busy': 'Bridge đang giữ khóa. Có thể Wine chưa thoát dù không thấy Zalo. Lưu công việc rồi khởi động lại. Mở công cụ này trước Zalo.',
    'conflict': 'Đã có cả môi trường cũ và bản lưu. Không ghi đè.',
    'archive': 'Đúng Zalo 26.11.12 nhưng thiếu dấu Wine 11.7. Có thể đã cài bằng Wine 9. Bạn có thể giữ riêng thư mục cũ rồi cài mới.',
    'restore': 'Đã lưu riêng môi trường cũ. Hãy mở lại ZaloSetup 26.11.12 trong Tệp để cài bằng Wine 11.7. Có thể hoàn tác trước khi cài.',
    'saved': 'Đã giữ riêng thư mục cũ. Nhấp đúp bộ cài vừa kiểm tra trong Tệp, chọn Tiếp tục với Wine 11.7 rồi Cài thông thường.',
    'restored': 'Đã đặt lại thư mục cũ. Bridge vẫn chặn khởi chạy bằng Wine 9.',
    'setup': 'Bộ cài không khớp ZaloSetup 26.11.12 đã thử. Chưa chuyển dữ liệu.',
    'changed': 'Trạng thái đã thay đổi. Kiểm tra lại trước khi tiếp tục.',
}


def check(request=None, setup=None):
    bridge = version('novira-windows-bridge')
    wine = version('novira-wine-zalo-lab')
    details = f'Bridge {bridge}  ·  Wine riêng {wine}'
    if (bridge, wine) != (BRIDGE, ENGINE):
        return ('version', None), details
    try:
        api = runpy.run_path('/usr/bin/novira-windows-bridge')
        api['check_zalo_engine']()
        if request and request[0] == 'archive':
            if not setup or not setup.is_file() or setup.suffix.lower() != '.exe':
                return ('setup', None), details
            with setup.open('rb') as src:
                if hashlib.file_digest(src, 'sha256').hexdigest() != KEY:
                    return ('setup', None), details
        result = examine(Path(pwd.getpwuid(os.getuid()).pw_dir), api, request)
        if request and result[0] in ('archive', 'restore'):
            result = 'changed', None
        return result, details
    except (ValueError, OSError, ImportError, RuntimeError, AttributeError, KeyError):
        return ('unknown', None), details


def main():
    if not os.getuid() or os.geteuid() != os.getuid():
        raise SystemExit('Chỉ chạy bằng tài khoản thường.')
    sys.path.insert(0, '/usr/lib/novira-windows-bridge')
    result, details = check()
    if sys.argv[1:] == ['--check']:
        print(details, result[0], sep='\n')
        return
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk

    def ask(title, body, label=None):
        window = Gtk.MessageDialog(text=title)
        window.format_secondary_text(body)
        window.add_button('Hủy' if label else 'Đóng', Gtk.ResponseType.CANCEL)
        if label:
            window.add_button(label, Gtk.ResponseType.OK)
        window.set_default_response(Gtk.ResponseType.CANCEL)
        response = window.run()
        window.destroy()
        while Gtk.events_pending():
            Gtk.main_iteration()
        return response == Gtk.ResponseType.OK

    state = result[0]
    label = {'archive': 'Chọn bộ cài để kiểm tra…', 'restore': 'Hoàn tác…'}.get(state)
    if not ask('Kiểm tra Zalo · ' + state, details + '\n\n' + MESSAGES[state], label):
        return
    setup = None
    if state == 'archive':
        chooser = Gtk.FileChooserDialog(title='Chọn ZaloSetup 26.11.12 để đối chiếu, không chạy',
                                        action=Gtk.FileChooserAction.OPEN)
        chooser.add_button('Hủy', Gtk.ResponseType.CANCEL)
        chooser.add_button('Chọn', Gtk.ResponseType.OK)
        if chooser.run() == Gtk.ResponseType.OK and chooser.get_filename():
            setup = Path(chooser.get_filename())
        chooser.destroy()
        if not setup:
            return
    elif state != 'restore':
        return
    path = '~/.local/share/novira/bridge/' + BACKUP
    if ask('Giữ riêng dữ liệu cũ?' if setup else 'Đặt lại dữ liệu cũ?',
           ('Nếu bộ cài khớp, đổi tên toàn bộ thư mục Zalo cũ thành\n' + path +
            '\n\nBản cài mới sẽ trống. Dữ liệu cũ vẫn trên cùng ổ, chưa có bản sao ở ổ khác. '
            'Có thể hoàn tác trong công cụ này trước khi cài mới. Không chạy bộ cài tự động.'
            if setup else 'Chuyển thư mục sau về vị trí cũ nếu còn trống\n' + path),
           'Kiểm tra và giữ riêng' if setup else 'Đặt lại'):
        done, _ = check(result, setup)
        ask('Kiểm tra Zalo · ' + done[0], MESSAGES[done[0]])


if __name__ == '__main__':
    main()
