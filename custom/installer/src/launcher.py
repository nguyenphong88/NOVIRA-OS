#!/usr/bin/python3 -I
"""Validated session bridge to the unmodified Mint Ubiquity installer."""
import os
from pathlib import Path
import pwd
import re
import stat
import subprocess
import sys

ROOT_LAUNCHER = '/usr/lib/customos-installer/launch-root'
PAYLOAD = '/usr/lib/customos-installer/launcher.py'
TRUSTED_PATH = '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin'
PROBE = """import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gtk, Gdk
assert Gtk.init_check()[0], 'GTK display unavailable'
assert Gdk.Display.get_default() is not None, 'GDK display unavailable'
assert Gdk.Cursor.new(Gdk.CursorType.WATCH) is not None, 'GDK cursor unavailable'
"""


class SessionError(Exception):
    pass


def require_live_session(cmdline_path='/proc/cmdline', mountinfo_path='/proc/self/mountinfo'):
    """Require kernel-provided casper boot identity and a read-only live lower root."""
    try:
        if 'boot=casper' not in Path(cmdline_path).read_text().split():
            raise SessionError('Trình cài đặt chỉ dùng trong phiên Live USB của hệ thống.')
        mounts = {}
        for line in Path(mountinfo_path).read_text().splitlines():
            before, after = line.split(' - ', 1)
            fields, filesystem = before.split(), after.split()
            mounts[fields[4]] = (filesystem[0], set(fields[5].split(',')))
        if mounts.get('/', ('', set()))[0] != 'overlay':
            raise SessionError('Không xác minh được filesystem của phiên Live.')
        lower = mounts.get('/rofs', ('', set()))
        if lower[0] != 'squashfs' or 'ro' not in lower[1]:
            raise SessionError('Không xác minh được lớp hệ thống Live chỉ đọc.')
    except (OSError, ValueError, IndexError) as exc:
        raise SessionError('Không xác minh được môi trường Live; trình cài đặt chưa được mở.') from exc


def authority_file(path, uid):
    path = Path(path)
    if not path.is_absolute():
        raise SessionError('XAUTHORITY phải là đường dẫn tuyệt đối.')
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_uid != uid:
            raise SessionError('Tệp xác thực màn hình không thuộc người dùng hiện tại hoặc không phải tệp thường.')
        if info.st_mode & 0o027:
            raise SessionError('Quyền của tệp xác thực màn hình không an toàn.')
        if not info.st_mode & stat.S_IRUSR:
            raise SessionError('Không đọc được tệp xác thực màn hình.')
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        try:
            opened = os.fstat(fd)
            if (opened.st_dev, opened.st_ino) != (info.st_dev, info.st_ino):
                raise SessionError('Tệp xác thực màn hình đã thay đổi. Vui lòng thử lại.')
        finally:
            os.close(fd)
    except OSError as exc:
        raise SessionError('Không tìm thấy hoặc không đọc được tệp xác thực màn hình.') from exc
    return str(path)


def session_environment(env, uid, home, runtime_base='/run/user'):
    display = env.get('DISPLAY', '')
    if not re.fullmatch(r':[0-9]{1,5}(?:\.[0-9]{1,3})?', display):
        raise SessionError('Hãy mở trình cài đặt từ màn hình Cinnamon đang đăng nhập (phiên X11).')
    authority = authority_file(env.get('XAUTHORITY') or str(Path(home) / '.Xauthority'), uid)
    runtime = Path(runtime_base) / str(uid)
    try:
        info = runtime.lstat()
        bus = (runtime / 'bus').lstat()
    except OSError as exc:
        raise SessionError('Không tìm thấy phiên đăng nhập đồ họa. Hãy đăng nhập lại rồi thử lại.') from exc
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != uid or info.st_mode & 0o077:
        raise SessionError('Thư mục phiên đăng nhập không an toàn.')
    if not stat.S_ISSOCK(bus.st_mode) or bus.st_uid != uid:
        raise SessionError('D-Bus của phiên đăng nhập không hợp lệ.')
    if env.get('XDG_RUNTIME_DIR', str(runtime)) != str(runtime):
        raise SessionError('XDG_RUNTIME_DIR không khớp người dùng hiện tại.')
    address = f'unix:path={runtime}/bus'
    supplied = env.get('DBUS_SESSION_BUS_ADDRESS', address)
    if supplied != address and not re.fullmatch(re.escape(address) + r',guid=[0-9a-fA-F]{32}', supplied):
        raise SessionError('D-Bus không khớp phiên đăng nhập hiện tại.')
    result = {
        'PATH': TRUSTED_PATH, 'HOME': str(home), 'DISPLAY': display,
        'XAUTHORITY': authority, 'XDG_RUNTIME_DIR': str(runtime),
        'DBUS_SESSION_BUS_ADDRESS': address,
        'XDG_DATA_DIRS': '/usr/local/share:/usr/share',
        'PYTHONNOUSERSITE': '1', 'PYTHONSAFEPATH': '1',
        'WEBKIT_DISABLE_COMPOSITING_MODE': '1',
        'GDK_BACKEND': 'x11',
    }
    for key in ('LANG', 'LANGUAGE', 'LC_CTYPE', 'LC_MESSAGES'):
        value = env.get(key, '')
        if value and len(value) <= 128 and re.fullmatch(r'[A-Za-z0-9_.:@-]+', value):
            result[key] = value
    return result


def trusted_file(path, executable=False):
    """Require root-owned, non-writable-by-others resolved path and ancestors."""
    try:
        literal = Path(path)
        for item in (literal, *literal.parents):
            info = item.lstat()
            if info.st_uid != 0 or (not stat.S_ISLNK(info.st_mode) and info.st_mode & 0o022):
                raise SessionError('Đường dẫn trình cài đặt không thuộc hệ thống tin cậy.')
        target = Path(path).resolve(strict=True)
        for item in (target, *target.parents):
            info = item.stat()
            if info.st_uid != 0 or info.st_mode & 0o022:
                raise SessionError('Thành phần cài đặt hệ thống có quyền không an toàn.')
        info = target.stat()
        if not stat.S_ISREG(info.st_mode) or (executable and not info.st_mode & 0o111):
            raise SessionError('Thành phần cài đặt hệ thống không hợp lệ.')
    except OSError as exc:
        raise SessionError('Thiếu trình cài đặt hệ thống.') from exc


def privileged_environment(session, directory_check=None):
    """Keep user GTK configuration out of the privileged installer process."""
    allowed = {'PATH', 'DISPLAY', 'XAUTHORITY', 'XDG_RUNTIME_DIR', 'DBUS_SESSION_BUS_ADDRESS',
               'XDG_DATA_DIRS', 'PYTHONNOUSERSITE', 'PYTHONSAFEPATH',
               'WEBKIT_DISABLE_COMPOSITING_MODE', 'GDK_BACKEND', 'LANG', 'LANGUAGE',
               'LC_CTYPE', 'LC_MESSAGES', 'SUDO_UID', 'SUDO_GID', 'SUDO_USER'}
    clean = {key: value for key, value in session.items() if key in allowed}
    clean.update({'HOME': '/root', 'USER': 'root', 'LOGNAME': 'root',
                  'XDG_CONFIG_HOME': '/root/.config', 'XDG_CONFIG_DIRS': '/etc/xdg',
                  'XDG_CACHE_HOME': '/root/.cache', 'XDG_DATA_HOME': '/root/.local/share'})
    for directory in ('/', '/root', '/root/.config', '/root/.cache', '/root/.local', '/root/.local/share'):
        if directory_check:
            directory_check(directory)
            continue
        entry = Path(directory)
        if entry.exists() or entry.is_symlink():
            info = entry.lstat()
            if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
                raise SessionError('Thư mục cấu hình privileged không an toàn.')
    return clean


def show_error(message):
    print('CustomOS Installer: ' + message, file=sys.stderr)
    try:
        import gi
        gi.require_version('Gtk', '3.0')
        from gi.repository import Gtk
        if not Gtk.init_check()[0]:
            return
        dialog = Gtk.MessageDialog(message_type=Gtk.MessageType.ERROR,
                                   buttons=Gtk.ButtonsType.CLOSE,
                                   text='Không thể mở trình cài đặt')
        dialog.format_secondary_text(message)
        dialog.run()
        dialog.destroy()
    except Exception:
        pass  # No graphical session: the error remains on stderr; never reboot.


def launch_user(env, uid, home, runner=subprocess.run, validator=session_environment):
    if uid <= 0:
        raise SessionError('Hãy mở trình cài đặt bằng người dùng đang đăng nhập, không chạy bằng root.')
    require_live_session()
    clean = validator(env, uid, home)
    trusted_file(ROOT_LAUNCHER, executable=True)
    # sudoers preserves only the listed session fields for this one fixed command.
    completed = runner(['/usr/bin/sudo', '--non-interactive', '--', ROOT_LAUNCHER], env=clean, check=False)
    if completed.returncode:
        raise SessionError('Không thể xác minh phiên đồ họa hoặc quyền cài đặt. Hãy mở lại từ Cinnamon. Không có cài đặt nào được xác nhận thành công.')


def launch_root(env):
    if os.getuid() != 0 or os.geteuid() != 0:
        raise SessionError('Thiếu quyền cho trình cài đặt hệ thống.')
    if sys.argv != [ROOT_LAUNCHER]:
        raise SessionError('Lệnh cài đặt không hợp lệ.')
    require_live_session()
    try:
        uid_text = env['SUDO_UID']
        if not re.fullmatch(r'[1-9][0-9]*', uid_text):
            raise ValueError('invalid uid')
        user = pwd.getpwuid(int(uid_text))
        if env.get('SUDO_USER') != user.pw_name or env.get('SUDO_GID') != str(user.pw_gid):
            raise ValueError('sudo identity mismatch')
    except (KeyError, ValueError) as exc:
        raise SessionError('Không xác minh được người dùng yêu cầu cài đặt.') from exc
    for path in (ROOT_LAUNCHER, PAYLOAD, '/usr/bin/python3', '/usr/bin/ubiquity',
                 '/usr/lib/ubiquity/bin/ubiquity', '/usr/lib/udisks2/udisks2-inhibit'):
        trusted_file(path, executable=True)
    for path in ('/usr/lib/ubiquity/ubiquity/frontend/gtk_ui.py',
                 '/usr/lib/ubiquity/ubiquity/misc.py'):
        trusted_file(path)
    clean = session_environment(env, user.pw_uid, user.pw_dir)
    clean.update({'USER': user.pw_name, 'LOGNAME': user.pw_name,
                  'SUDO_UID': str(user.pw_uid), 'SUDO_GID': str(user.pw_gid),
                  'SUDO_USER': user.pw_name})
    os.chdir('/')
    try:
        probe = subprocess.run(['/usr/bin/python3', '-I', '-c', PROBE],
                               env=clean, cwd='/', user=user.pw_uid,
                               group=user.pw_gid, extra_groups=[],
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                               timeout=15, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise SessionError('Không kiểm tra được kết nối màn hình. Trình cài đặt chưa được mở.') from exc
    if probe.returncode:
        raise SessionError('Không kết nối được màn hình đồ họa. Trình cài đặt chưa được mở; máy sẽ không tự khởi động lại bởi bước kiểm tra này.')
    # Recheck the user-controlled cookie path immediately before original Ubiquity.
    authority_file(clean['XAUTHORITY'], user.pw_uid)
    # The unprivileged probe may use user configuration; the privileged installer may not.
    clean = privileged_environment(clean)
    # Respect the original wrapper's own interpreter/shebang.
    os.execve('/usr/bin/ubiquity', ['/usr/bin/ubiquity', 'gtk_ui'], clean)


def main():
    try:
        if sys.argv[0] == ROOT_LAUNCHER:
            launch_root(os.environ)
        else:
            if len(sys.argv) != 1:
                raise SessionError('Trình cài đặt không nhận tham số tùy ý.')
            user = pwd.getpwuid(os.getuid())
            launch_user(os.environ, user.pw_uid, user.pw_dir)
    except (SessionError, OSError) as exc:
        # Root must not load GTK using a possibly invalid user session.
        if os.geteuid() == 0:
            print('CustomOS Installer: ' + str(exc), file=sys.stderr)
        else:
            show_error(str(exc))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
