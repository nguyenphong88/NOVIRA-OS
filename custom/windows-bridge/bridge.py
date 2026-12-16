#!/usr/bin/python3 -I
"""NOVIRA Windows Bridge. Experimental local-only GTK launcher."""
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
if __name__ == '__main__':
    sys.path.insert(0, '/usr/lib/novira-windows-bridge')
from native_icon import extract_icon
from runtime_catalog import RUNTIMES as CATALOG, identify_runtime

VC14 = {r.sha256: r.architecture for r in CATALOG if r.id.startswith('vc14-') and r.executable}
RUNTIMES = ('Có thể chọn Visual C++ v14 trong NOVIRA Windows Bridge. '
            'Chưa kiểm chứng DirectX bổ sung. '
            '.NET Framework bị tắt trong bản thử nghiệm. Không tự tải thư viện.')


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


def clr_notice(data):
    """Read only PE data directory 14. This cannot identify a Framework version."""
    if len(data) < 64 or data[:2] != b'MZ':
        return ''
    pe = int.from_bytes(data[60:64], 'little')
    if pe < 64 or data[pe:pe + 4] != b'PE\0\0':
        return ''
    size = int.from_bytes(data[pe + 20:pe + 22], 'little')
    optional = data[pe + 24:pe + 24 + size]
    # PE32/PE32+ NumberOfRvaAndSizes and CLR Runtime Header per Microsoft PE Format.
    base = {0x10b: 96, 0x20b: 112}.get(int.from_bytes(optional[:2], 'little'))
    if not base or len(optional) != size or size < base + 15 * 8:
        return ''
    count = int.from_bytes(optional[base - 4:base], 'little')
    clr = optional[base + 14 * 8:base + 15 * 8]
    if count < 15 or not int.from_bytes(clr[:4], 'little') or not int.from_bytes(clr[4:], 'little'):
        return ''
    return ('Tệp khai báo CLR (.NET). Chưa xác định được phiên bản cần dùng. '
            'Bridge đang tắt mscoree nên ứng dụng có thể không mở được.\n')


def runner(prefix, display, auth):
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
            '--bind', str(prefix), '/home/user/prefix']
    # NOVIRA's Lotus profile uses the XIM server on this same X display.
    # Keep --clearenv and never forward arbitrary modifiers or a session bus.
    if os.environ.get('XMODIFIERS') == '@im=fcitx':
        args.extend(['--setenv', 'XMODIFIERS', '@im=fcitx'])
    for name in ('bin', 'lib', 'lib64', 'sbin'):
        args.extend(['--symlink', 'usr/' + name, '/' + name])
    for name in ('fonts', 'ld.so.cache', 'alternatives', 'wine'):
        args.extend(['--ro-bind-try', '/etc/' + name, '/etc/' + name])
    return args


def shm_filter(stream):
    """Avoid XShmPutImage with unrelated SysV segment IDs in private IPC."""
    import ctypes as c
    import errno
    lib = c.CDLL('libseccomp.so.2')
    ctx_type = c.c_void_p
    lib.seccomp_init.argtypes = [c.c_uint32]
    lib.seccomp_init.restype = ctx_type
    lib.seccomp_release.argtypes = [ctx_type]
    lib.seccomp_arch_add.argtypes = [ctx_type, c.c_uint32]
    lib.seccomp_rule_add.argtypes = [ctx_type, c.c_uint32, c.c_int, c.c_uint]
    lib.seccomp_export_bpf.argtypes = [ctx_type, c.c_int]
    lib.seccomp_syscall_resolve_name.argtypes = [c.c_char_p]
    ctx = lib.seccomp_init(0x7fff0000)  # SCMP_ACT_ALLOW
    if not ctx:
        raise RuntimeError('Không khởi tạo được bộ lọc IPC.')
    try:
        syscall = lib.seccomp_syscall_resolve_name(b'shmget')
        if (syscall < 0 or lib.seccomp_arch_add(ctx, 0x40000003) != 0  # AUDIT_ARCH_I386
                or lib.seccomp_rule_add(ctx, 0x00050000 | errno.EPERM, syscall, 0) != 0
                or lib.seccomp_export_bpf(ctx, stream.fileno()) != 0):
            raise RuntimeError('Không tạo được bộ lọc IPC.')
        stream.seek(0)
    finally:
        lib.seccomp_release(ctx)


@contextmanager
def exclusive_prefix(prefix):
    # Each bwrap invocation has a private /tmp and its own wineserver. Do not
    # let a second invocation open the same prefix while the first is active.
    import fcntl
    fd = os.open(prefix, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError('Môi trường Windows này đang được dùng. '
                             'Hãy chờ ứng dụng mở hoặc đóng ứng dụng trước khi thử lại.') from None
        yield
    finally:
        os.close(fd)


def execute(args):
    import tempfile
    offset = args.index('--bind')
    if args[offset + 2] != '/home/user/prefix':
        raise ValueError('Môi trường Windows không hợp lệ.')
    with exclusive_prefix(args[offset + 1]), tempfile.TemporaryFile() as stream:
        shm_filter(stream)
        fd = stream.fileno()
        subprocess.run([args[0], '--seccomp', str(fd), *args[1:]], check=True,
                       pass_fds=(fd,), stdin=subprocess.DEVNULL)


def ready(prefix):
    for arch in ('system32', 'syswow64'):
        for file in ('kernel32.dll', 'ntdll.dll', 'msiexec.exe'):
            path = prefix / 'drive_c/windows' / arch / file
            if (not path.is_file() or path.resolve(strict=True) != path
                    or not path.stat().st_size):
                return False
    return True


# Wine's loader may time out before wineboot has populated both architectures.
# Keep the private namespace alive until the server has flushed the prefix.
BOOT = """import subprocess, sys
rc = subprocess.call([sys.argv[1], 'wineboot.exe', sys.argv[2]])
wait = subprocess.call(['/usr/lib/wine/wineserver64', '-w'])
sys.exit(wait or (rc if rc != 53 else 0))
"""


def prepare_with_progress(args):
    """Keep GTK responsive while wineboot initializes both architectures."""
    from concurrent.futures import ThreadPoolExecutor
    from gi.repository import Gtk, GLib
    window = Gtk.Window(title='NOVIRA Windows Bridge')
    window.set_deletable(False)
    window.set_resizable(False)
    window.set_position(Gtk.WindowPosition.CENTER)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    box.set_border_width(20)
    window.add(box)
    spinner = Gtk.Spinner()
    spinner.start()
    box.add(spinner)
    box.add(Gtk.Label(label='Đang chuẩn bị môi trường Windows 32 và 64 bit…\nLần đầu có thể mất vài phút.'))
    window.show_all()
    loop = GLib.MainLoop()
    try:
        with ThreadPoolExecutor(max_workers=1) as executor:
            task = executor.submit(execute, args)
            task.add_done_callback(lambda _: GLib.idle_add(loop.quit))
            loop.run()
            task.result()
    finally:
        # The next call waits synchronously for the installer. Flush the X11
        # unmap now so the progress window cannot remain behind its wizard.
        display = window.get_display()
        window.hide()
        window.destroy()
        display.sync()


def initialize(prefix, display, auth, dialog, progress=None):
    if ready(prefix):
        return True
    if any(prefix.iterdir()):
        if not dialog('Môi trường Windows chưa đầy đủ. Thử cập nhật lại thành phần hệ thống '
                      'trong môi trường này? Hãy sao lưu dữ liệu trước khi tiếp tục.', True):
            return False
        loader, mode = '/usr/lib/wine/wine64', '--update'
    else:
        loader, mode = '/usr/bin/wine', '--init'
    init = runner(prefix, display, auth)
    if mode == '--init':
        # Only the empty prefix is prepared headlessly. Installer UI still uses X11.
        init += ['--unsetenv', 'DISPLAY']
    (progress or execute)(init + ['/usr/bin/python3', '-I', '-S', '-c', BOOT, loader, mode])
    if not ready(prefix):
        raise ValueError('Khởi tạo Windows 32/64 bit chưa hoàn tất. Chưa chạy bộ cài. '
                         'Dữ liệu hiện có được giữ lại.')
    return True


def command(kind, prefix, payload, display, auth):
    if kind not in ('EXE', 'MSI'):
        raise ValueError('Loại tệp chưa hỗ trợ.')
    args = runner(prefix, display, auth)
    args.extend(['--ro-bind', str(payload), '/tmp/setup.' + kind.lower(),
                 '--chdir', '/tmp', '/usr/bin/wine'])
    return args + (['msiexec', '/i', '/tmp/setup.msi'] if kind == 'MSI' else ['/tmp/setup.exe'])


def snapshot(path, payload, *, notices=None):
    # Hash and identify the same bytes, even if the original is edited during copying.
    def opener(name, flags):
        return os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK)

    digest = hashlib.sha256()
    with open(path, 'rb', opener=opener) as src, payload.open('xb') as dest:
        if not stat.S_ISREG(os.fstat(src.fileno()).st_mode):
            raise ValueError('Chỉ mở tệp thông thường.')
        header = src.read(1048576)
        kind, arch = identify(path, header)
        if notices is not None and kind == 'EXE':
            notices.append(clr_notice(header))
        digest.update(header)
        dest.write(header)
        while chunk := src.read(1048576):
            digest.update(chunk)
            dest.write(chunk)
    return kind, arch, digest.hexdigest()


def private_authority(home, auth, uid):
    # This lab targets the LightDM session used by the NOVIRA image.
    if auth != home / '.Xauthority' or home.resolve(strict=True) != home:
        raise ValueError('Cần tệp xác thực X11 của phiên NOVIRA.')
    info = auth.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid != uid or info.st_mode & 0o077:
        raise ValueError('Quyền truy cập tệp xác thực X11 không an toàn.')


def prepare_prefix(home, key, uid, create=True):
    if not re.fullmatch('[0-9a-f]{64}', key) or home.resolve(strict=True) != home:
        raise ValueError('Đường dẫn dữ liệu không hợp lệ.')
    current = home
    for part in (None, '.local', 'share', 'novira', 'bridge', key):
        if part:
            current = current / part
            if create:
                current.mkdir(mode=0o700, exist_ok=True)
        info = current.lstat()
        mask = 0o077 if part == key else 0o022
        label = '~/' + current.relative_to(home).as_posix() if current != home else '~'
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != uid:
            raise ValueError(f'Không xác minh được chủ sở hữu hoặc loại thư mục {label}.')
        if info.st_mode & mask:
            raise ValueError(f'Quyền thư mục {label} quá rộng. Kiểm tra trong Tệp → Thuộc tính → '
                             'Quyền truy cập. NOVIRA chưa thay đổi dữ liệu hoặc quyền.')
    return current


def installed_file(prefix, path, *, notices=None):
    # Never follow the Wine drive links, or accept targets outside this prefix.
    drive = prefix / 'drive_c'
    if (not path.is_relative_to(drive) or path.resolve(strict=True) != path
            or not path.is_file() or path.suffix.lower() != '.exe'):
        raise ValueError('Chọn một tệp EXE đã cài trong ổ C của ứng dụng.')
    relative = path.relative_to(drive).as_posix()
    if not relative.isprintable() or '\\' in relative or ':' in relative:
        raise ValueError('Tên đường dẫn không được hỗ trợ.')
    with path.open('rb') as src:
        header = src.read(1048576)
        _, arch = identify(path, header)
        if notices is not None:
            notices.append(clr_notice(header))
        digest = hashlib.sha256(header)
        while chunk := src.read(1048576):
            digest.update(chunk)
    return relative, arch, digest.hexdigest()


def prefix_list(home, uid):
    base = home / '.local/share/novira/bridge'
    if not base.exists() or base.resolve(strict=True) != base:
        return []
    rows = []
    for child in sorted(base.iterdir()):
        try:
            prefix = prepare_prefix(home, child.name, uid, create=False)
            drive = prefix / 'drive_c'
            if not drive.is_dir() or drive.resolve(strict=True) != drive:
                continue
            label = 'Ứng dụng chưa đặt tên'
            note = base / (child.name + '.name')
            if note.is_file() and not note.is_symlink() and note.stat().st_size <= 1024:
                name = note.read_text(encoding='utf-8')
                if name.isprintable() and name.strip():
                    label = name
            rows.append((child.name, label))
        except (OSError, ValueError, RuntimeError):
            continue
    return rows


def remember_name(prefix, name):
    # Outside the Wine mount. Only keep a basename, never the source directory.
    if not name.isprintable() or Path(name).name != name:
        return
    try:
        with prefix.with_suffix('.name').open('x', encoding='utf-8') as note:
            note.write(name)
    except FileExistsError:
        pass


def maintenance_command(prefix, display, auth):
    return runner(prefix, display, auth) + ['/usr/bin/wine', 'uninstaller']


def runtime_file(path, digest=None):
    """Names can suppress suggestions, never authorize execution."""
    stem = re.sub(r'[\s._+()\-]', '', path.stem.casefold())
    return (any(r.sha256 == digest for r in CATALOG) or bool(re.match(
        r'^(?:(?:microsoft)?vc(?:runtime|redist|minimumruntime|additionalruntime|(?:\d+)?(?:x86|x64|aio|$))|(?:microsoft)?visualc(?:pp)?(?:redist|runtime|\d|$)'
        r'|dxsetup|dxwebsetup|(?:microsoft)?directx(?:jun|enduser|redist|setup|runtime|\d|$)'
        r'|(?:microsoft)?(?:dotnet|net)(?:fx|framework|runtime|desktop|hosting|\d|$)|ndp\d'
        r'|windowsdesktopruntime)', stem)))


def portable_copy(prefix, payload, name, expected):
    """Persist just the confirmed EXE. Never import adjacent files or replace local state."""
    import shutil
    import tempfile
    if (not name.isprintable() or re.search(r'[<>:"/\\|?*]', name)
            or not name.lower().endswith('.exe') or not Path(name).stem.strip()
            or runtime_file(Path(name), expected)):
        raise ValueError('Tên tệp không phù hợp để chạy portable.')
    drive = prefix / 'drive_c'
    if drive.resolve(strict=True) != drive:
        raise ValueError('Ổ C không hợp lệ.')
    folder = drive / 'NOVIRA Portable'
    folder.mkdir(mode=0o700, exist_ok=True)
    if folder.resolve(strict=True) != folder:
        raise ValueError('Thư mục portable không hợp lệ.')
    target = folder / name
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=folder) as scratch:
            copy = Path(scratch) / name
            shutil.copyfile(payload, copy)
            if shortcut_file(prefix, copy)[1] != expected:
                raise ValueError('Bản sao không khớp tệp đã xác nhận.')
            os.link(copy, target)
    if shortcut_file(prefix, target)[1] != expected:
        raise ValueError('Bản portable đã thay đổi. Giữ nguyên tệp và dữ liệu.')
    return target


def confirm_payload(Gtk, message, portable):
    window = Gtk.MessageDialog(text='NOVIRA Windows Bridge')
    window.add_button('Hủy', Gtk.ResponseType.CANCEL)
    if portable:
        message += ('\n\nNếu đây là ứng dụng portable một tệp, chọn “Chạy portable”. '
                    'Bridge giữ bản sao EXE trong ổ C riêng, không chép tệp bên cạnh. '
                    'Dữ liệu lưu trong đó không nằm cạnh bản gốc.')
        window.add_button('Chạy portable', 1)
    window.add_button('Cài đặt / chạy' if portable else 'Tiếp tục', Gtk.ResponseType.OK)
    window.format_secondary_text(message)
    window.set_default_response(Gtk.ResponseType.CANCEL)
    response = window.run()
    window.destroy()
    while Gtk.events_pending():
        Gtk.main_iteration()
    if response == Gtk.ResponseType.OK:
        return 'setup'
    if portable and response == 1:
        return 'portable'
    return None


def shortcut_file(prefix, path):
    relative, _, digest = installed_file(prefix, path)
    if runtime_file(path, digest):
        raise ValueError('Không tạo lối tắt cho thư viện Windows.')
    return relative, digest


def program_candidates(prefix):
    """Bounded scan before and after setup. Any incomplete scan requires manual choice."""
    drive = prefix / 'drive_c'
    roots = [drive / name for name in ('Program Files', 'Program Files (x86)')]
    ignored = {'windows', 'windows nt', 'windows media player', 'common files',
               'internet explorer', 'windows mail', 'windows defender', 'windows photo viewer',
               'microsoft.net', 'microsoft shared', 'windows powershell', 'microsoft visual studio',
               'wine', 'redist', 'redistributables', 'temp', 'cache'}
    try:
        users = drive / 'users'
        if users.is_dir() and users.resolve() == users:
            for index, user in enumerate(users.iterdir()):
                if index >= 32:
                    return None
                if user.is_dir() and user.resolve() == user:
                    roots.append(user / 'AppData/Local/Programs')
        pending = [(p, 0) for p in roots if p.is_dir() and p.resolve() == p]
        found = set()
        remaining = 4096
        while pending:
            folder, depth = pending.pop()
            for child in folder.iterdir():
                remaining -= 1
                if remaining < 0:
                    return None
                if child.is_symlink():
                    continue
                if child.is_dir():
                    if depth < 3 and child.name.casefold() not in ignored:
                        pending.append((child, depth + 1))
                    continue
                if (not depth or child.suffix.lower() != '.exe' or not child.is_file()
                        or runtime_file(child) or re.search(
                            r'unins|uninst|setup|installer|updat|helper|service|daemon|crash|'
                            r'report|repair|driver|patch|elevat|redist|bootstrap|regsvr|msiexec',
                            child.stem, re.I)):
                    continue
                found.add(child)
        return found
    except (OSError, RuntimeError):
        return None


def new_program(prefix, before):
    if before is None:
        return None
    after = program_candidates(prefix)
    if after is None or len(after - before) != 1:
        return None
    path, = after - before
    try:
        shortcut_file(prefix, path)
        return path
    except (OSError, RuntimeError, ValueError):
        return None


def detected_launcher(prefix):
    """Match known main programs only. A name never establishes trust."""
    drive = prefix / 'drive_c'
    roots = [drive / name for name in ('Program Files', 'Program Files (x86)')]
    users = drive / 'users'
    try:
        if users.is_dir() and users.resolve(strict=True) == users:
            for index, user in enumerate(users.iterdir()):
                if index >= 32:
                    return None
                if user.is_symlink() or not user.is_dir():
                    continue
                local = user / 'AppData/Local'
                roots.extend((local, local / 'Programs', user / 'AppData/Roaming'))
        matches = []
        for root in roots:
            for name in ('7-Zip/7zFM.exe', 'Zalo/Zalo.exe', 'ZaloPC/Zalo.exe'):
                path = root / name
                if path.resolve() == path and path.is_file():
                    matches.append(path)
        if len(matches) == 1:
            if matches[0].name == 'Zalo.exe':
                directory = matches[0].parent
                children = []
                for index, child in enumerate(directory.iterdir()):
                    if index >= 256:
                        return None
                    if re.fullmatch(r'Zalo-\d+(?:\.\d+){1,4}', child.name):
                        main = child / 'Zalo.exe'
                        if main.resolve() == main and main.is_file():
                            children.append(main)
                if len(children) > 1:
                    return None
                if children:
                    matches = children
            with matches[0].open('rb') as stream:
                identify(matches[0], stream.read(1048576))
            return matches[0]
    except (OSError, RuntimeError, ValueError):
        pass
    return None


def desktop_dir(home):
    try:
        folder = Path(subprocess.check_output(['/usr/bin/xdg-user-dir', 'DESKTOP'],
                                              text=True, timeout=5).rstrip('\n'))
        if (folder.is_relative_to(home) and folder != home and folder.is_dir()
                and folder.resolve(strict=True) == folder):
            return folder
    except (OSError, RuntimeError, subprocess.SubprocessError):
        pass
    return None


def add_start_entry(prefix, chosen, home, dialog):
    desktop = desktop_dir(home)
    _, digest = shortcut_file(prefix, chosen)
    icon = extract_icon(chosen, home, digest)
    existing = []
    try:
        shortcut(prefix, chosen, home / '.local/share/applications', icon, digest)
    except FileExistsError:
        existing.append('Start')
    if desktop:
        try:
            shortcut(prefix, chosen, desktop, icon, digest, desktop=True)
        except FileExistsError:
            existing.append('màn hình')
        except OSError:
            dialog('Không thể tạo lối tắt trên màn hình.')
    if existing:
        dialog('Không ghi đè lối tắt đã tồn tại trong ' + ', '.join(existing) + '.')


def maintain(prefix, home, display, auth, dialog):
    # Wine can return 1 on closing the uninstaller even after a removal.
    before = detected_launcher(prefix)
    code = 0
    try:
        execute(maintenance_command(prefix, display, auth))
    except subprocess.CalledProcessError as exc:
        code = exc.returncode
    after = detected_launcher(prefix)
    message = (f'Trình gỡ hoặc sửa đã đóng (mã {code}). '
               'Mã này không xác nhận kết quả gỡ.\n')
    if after:
        message += 'Hiện tìm thấy ' + after.name + '.'
    elif before and not before.exists():
        message += 'Không còn tìm thấy ' + before.name + ' ở vị trí cũ.'
    else:
        message += 'Chưa xác định được tệp mở ứng dụng.'
    dialog(message + '\nNOVIRA giữ môi trường và dữ liệu còn lại.')
    review_shortcuts(prefix, home, dialog)


def manage(Gtk, home, uid, display, auth, dialog):
    while manage_once(Gtk, home, uid, display, auth, dialog):
        pass  # Re-read retained environments after maintenance.
    return 0


def manage_once(Gtk, home, uid, display, auth, dialog):
    rows = prefix_list(home, uid)
    if not rows:
        dialog('Chưa có ứng dụng Windows trong tài khoản này.')
        return 0
    window = Gtk.Dialog(title='Ứng dụng Windows')
    window.set_border_width(12)
    window.add_buttons('Đóng', Gtk.ResponseType.CLOSE, 'Gỡ hoặc sửa…', 1,
                       'Thư viện…', 4, 'Thêm lối tắt…', 2, 'Mở…', 3)
    box = window.get_content_area()
    box.set_spacing(10)
    box.add(Gtk.Label(label='Môi trường được giữ lại sau khi gỡ. Chọn theo tên bộ cài và mã rút gọn.'))
    picker = Gtk.ComboBoxText()
    for key, label in rows:
        picker.append(key, f'{label[:48]}  ·  {key[:12]}')
    picker.set_active(0)
    box.add(picker)
    window.show_all()
    action = window.run()
    key = picker.get_active_id()
    window.destroy()
    if key not in dict(rows) or action not in (1, 2, 3, 4):
        return 0
    prefix = prepare_prefix(home, key, uid, create=False)
    if action == 4:
        library_for_prefix(Gtk, prefix, dict(rows)[key], home, uid, display, auth, dialog)
        return True
    if action == 1:
        if not dialog(f'Mở danh sách gỡ hoặc sửa của {key[:12]}?\n'
                      'Trình gỡ có thể xóa dữ liệu của phần mềm. Hãy sao lưu trước. '
                      'NOVIRA giữ thư mục Wine và lối tắt. Chỉ tiếp tục nếu tin cậy ứng dụng. '
                      'Dùng chung phiên X11.', True):
            return 0
        private_authority(home, auth, uid)
        prefix = prepare_prefix(home, key, uid, create=False)
        maintain(prefix, home, display, auth, dialog)
        return True
    else:
        chosen = detected_launcher(prefix) or choose_file(Gtk, prefix / 'drive_c')
        if not chosen:
            return 0
        if action == 2:
            add_start_entry(prefix, chosen, home, dialog)
            return 0
        notices = []
        relative, arch, digest = installed_file(prefix, chosen, notices=notices)
        if not confirm_installed(dialog, relative, arch, digest, notices):
            return 0
        private_authority(home, auth, uid)
        prefix = prepare_prefix(home, key, uid, create=False)
        args, _, _ = installed_command(prefix, relative.encode().hex(), digest, display, auth)
    execute(args)
    return 0


def entry_data(key, relative, digest, icon='application-x-executable', legacy=False):
    if not re.fullmatch('[0-9a-f]{64}', key):
        raise ValueError('Mã ứng dụng không hợp lệ.')
    label = Path(relative).stem.strip()
    if not label or len(label) > 128:
        raise ValueError('Tên ứng dụng không hợp lệ.')
    if not legacy:
        label = {'7zfm': '7-Zip File Manager', 'zalo': 'Zalo'}.get(label.lower(), label)
    else:
        label += ' (NOVIRA)'
    if not icon.isprintable() or '\\' in icon:
        raise ValueError('Icon không hợp lệ.')
    # Desktop Exec accepts only fixed code and hexadecimal data. No shell or remote arguments.
    command = f'/usr/bin/novira-windows-bridge --installed {key} {relative.encode().hex()} {digest}'
    entry = ('[Desktop Entry]\nType=Application\nTerminal=false\nCategories=Utility;\n'
             f'Name={label}\nIcon={icon}\nExec={command}\n')
    return 'novira-win-' + hashlib.sha256(command.encode()).hexdigest() + '.desktop', entry


def stale_entry(prefix, path):
    """Only review unchanged Bridge-generated shortcuts for this prefix."""
    if path.resolve(strict=True) != path or not path.is_file() or path.stat().st_size > 16384:
        return None
    raw = path.read_bytes()
    match = re.search(rb' --installed ([a-f0-9]{64}) ([a-f0-9]{2,8192}) ([a-f0-9]{64})\n$', raw)
    if not match or match[1].decode() != prefix.name:
        return None
    relative = bytes.fromhex(match[2].decode()).decode()
    if (not relative.isprintable() or '\\' in relative or ':' in relative
            or '..' in Path(relative).parts or Path(relative).is_absolute()
            or Path(relative).suffix.lower() != '.exe'):
        return None
    digest = match[3].decode()
    name, entry = entry_data(prefix.name, relative, digest)
    variants = [entry, entry_data(prefix.name, relative, digest, legacy=True)[1]]
    icon = prefix.parent.parent.parent / 'icons/novira-bridge' / (digest + '.png')
    variants.append(entry_data(prefix.name, relative, digest, icon.as_posix())[1])
    if name != path.name or raw not in [item.encode() for item in variants]:
        return None
    exe = prefix / 'drive_c' / relative
    if exe.resolve() != exe:
        return None
    try:
        if installed_file(prefix, exe)[2] != match[3].decode():
            return relative, 'Tệp ứng dụng đã thay đổi.'
    except FileNotFoundError:
        return relative, 'Không tìm thấy tệp ứng dụng.'
    return None


def review_shortcuts(prefix, home, dialog):
    for folder in (home / '.local/share/applications', desktop_dir(home)):
        if folder:
            review_folder(prefix, folder, dialog)


def review_folder(prefix, folder, dialog):
    if not folder.is_dir() or folder.resolve() != folder:
        return
    for path in folder.glob('novira-win-*.desktop'):
        try:
            stale = stale_entry(prefix, path)
            if not stale:
                continue
            relative, reason = stale
            if dialog(f'{reason}\n{relative}\n{folder.name} · Chuyển riêng lối tắt cũ vào Thùng rác? '
                      'Không xóa dữ liệu ứng dụng.', True):
                if stale != stale_entry(prefix, path):
                    dialog('Trạng thái đã thay đổi. Giữ nguyên lối tắt.')
                    continue
                from gi.repository import Gio, GLib
                try:
                    Gio.File.new_for_path(str(path)).trash(None)
                except GLib.Error:
                    dialog('Không thể chuyển lối tắt vào Thùng rác. Giữ nguyên lối tắt.')
        except (ValueError, OSError, RuntimeError):
            dialog('Không kiểm tra được lối tắt. Giữ nguyên tệp.')


def shortcut(prefix, path, folder, icon='application-x-executable', expected=None, desktop=False):
    relative, digest = shortcut_file(prefix, path)
    if expected is not None and digest != expected:
        raise ValueError('Tệp đã thay đổi khi tạo lối tắt.')
    name, entry = entry_data(prefix.name, relative, digest, icon)
    folder.mkdir(parents=True, exist_ok=True)
    if folder.resolve(strict=True) != folder:
        raise ValueError('Thư mục ứng dụng không hợp lệ.')
    target = folder / name
    with target.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(entry)
        stream.flush()
        if desktop and os.name == 'posix':
            os.fchmod(stream.fileno(), 0o700)
    return target


ZALO_RUN = """import subprocess, sys, time
started = time.monotonic()
rc = subprocess.call(sys.argv[1:])
wait = subprocess.call(['/usr/lib/wine/wineserver64', '-w'])
sys.exit(rc or wait or (1 if time.monotonic() - started < 4 else 0))
"""


def confirm_installed(dialog, relative, arch, digest, notices):
    return dialog(f'Chạy {relative} ({arch})?\nSHA-256: {digest}\n' + ''.join(notices) +
                  'Chưa xác minh chữ ký. Chạy ngoại tuyến, dùng chung màn hình X11. '
                  'Chỉ mở nếu tin cậy.', True)


def installed_command(prefix, encoded, expected, display, auth, *, notices=None):
    if not re.fullmatch('[0-9a-f]{2,8192}', encoded):
        raise ValueError('Đường dẫn không hợp lệ.')
    path = prefix / 'drive_c' / bytes.fromhex(encoded).decode()
    try:
        relative, arch, digest = installed_file(prefix, path, notices=notices)
    except FileNotFoundError:
        raise ValueError('Lối tắt không còn trỏ tới ứng dụng. Kiểm tra lại trong NOVIRA Windows Bridge.') from None
    if digest != expected or relative.encode().hex() != encoded:
        raise ValueError('Tệp đã thay đổi. Kiểm tra ứng dụng và tạo lại lối tắt.')
    args = runner(prefix, display, auth)
    guest_path = '/home/user/prefix/drive_c/' + relative
    args.extend(['--chdir', guest_path.rsplit('/', 1)[0], '/usr/bin/wine', guest_path])
    if path.name.lower() == 'zalo.exe':
        # Keep the namespace alive if the initial launcher hands off to a child.
        args[-2:] = ['/usr/bin/python3', '-I', '-S', '-c', ZALO_RUN,
                     '/usr/bin/wine', guest_path, '--disable-gpu']
    return args, relative, arch


def choose_file(Gtk, drive=None, title=None):
    window = Gtk.FileChooserDialog(title=title or ('Chọn ứng dụng đã cài' if drive else 'Chọn EXE hoặc MSI'),
                                   action=Gtk.FileChooserAction.OPEN)
    window.add_buttons('Hủy', Gtk.ResponseType.CANCEL, 'Chọn', Gtk.ResponseType.OK)
    window.set_local_only(True)
    if drive:
        window.set_current_folder(str(drive))
    filt = Gtk.FileFilter()
    filt.set_name('EXE' if drive else 'EXE, MSI')
    filt.add_pattern('*.[eE][xX][eE]')
    if not drive:
        filt.add_pattern('*.[mM][sS][iI]')
    window.add_filter(filt)
    name = window.get_filename() if window.run() == Gtk.ResponseType.OK else None
    window.destroy()
    return Path(name) if name else None


def runtime_picker(Gtk):
    window = Gtk.Dialog(title='Thư viện Windows')
    window.add_button('Đóng', Gtk.ResponseType.CANCEL)
    window.add_button('Chọn bộ cài thư viện…', Gtk.ResponseType.OK)
    box = window.get_content_area()
    box.set_border_width(16)
    box.set_spacing(12)
    combo = Gtk.ComboBoxText()
    for item in CATALOG:
        combo.append_text(item.title)
    box.add(combo)
    info = Gtk.Label(xalign=0)
    info.set_line_wrap(True)
    info.set_max_width_chars(55)
    box.add(info)
    source = Gtk.LinkButton.new_with_label(CATALOG[0].url, 'Nguồn Microsoft (mở trình duyệt)')
    box.add(source)

    def refresh(widget):
        item = CATALOG[widget.get_active()]
        status = 'Có thể cài riêng cho ứng dụng' if item.executable else 'Chỉ kiểm tra SHA-256'
        info.set_text(f'{status}\n{item.filename}\n\n{item.caution}')
        source.set_uri(item.url)
        source.set_visited(False)

    combo.connect('changed', refresh)
    combo.set_active(0)
    window.show_all()
    try:
        if window.run() == Gtk.ResponseType.OK:
            return CATALOG[combo.get_active()]
    finally:
        window.destroy()


def verify_library(item, path, payload):
    kind, _, digest = snapshot(path, payload)
    if kind != 'EXE' or identify_runtime(digest) != item:
        raise ValueError('Bộ cài không khớp thư viện hoặc kiến trúc đã chọn.')
    return digest


def library_for_prefix(Gtk, prefix, label, home, uid, display, auth, dialog):
    """Target a retained environment even when the original installer is gone."""
    import tempfile
    item = runtime_picker(Gtk)
    if not item:
        return
    path = choose_file(Gtk, title='Chọn ' + item.filename)
    if not path:
        return
    with tempfile.TemporaryDirectory() as tmp:
        payload = Path(tmp) / 'library.exe'
        digest = verify_library(item, path, payload)
        if not item.executable or digest not in VC14:
            dialog(item.title + '\nSHA-256 khớp. Chưa chạy bộ cài.\n' + item.caution)
            return
        if not dialog(f'Cài {item.title} cho {label[:64]}?\n'
                      f'Môi trường: {prefix.name}\nSHA-256 thư viện: {digest}\n'
                      'Chỉ cài nếu ứng dụng cần đúng kiến trúc này. Chạy ngoại tuyến, '
                      'dùng chung màn hình X11. Hãy sao lưu dữ liệu trước.', True):
            return
        private_authority(home, auth, uid)
        current = prepare_prefix(home, prefix.name, uid, create=False)
        if current != prefix or not ready(current):
            raise ValueError('Môi trường chưa sẵn sàng. Chưa chạy bộ cài thư viện.')
        execute(command('EXE', current, payload, display, auth))


def prepare_vc14(path, payload):
    kind, _, digest = snapshot(path, payload)
    # The bootstrapper PE machine is not necessarily the runtime architecture.
    if kind != 'EXE' or digest not in VC14:
        raise ValueError('Cần gói Visual C++ v14 14.52.37025 x86 hoặc x64 đúng SHA-256 đã duyệt.')
    return VC14[digest], digest


def error_message(exc):
    if isinstance(exc, subprocess.CalledProcessError):
        return ('Tiến trình đã dừng hoặc bị hủy (mã %d). '
                'Kiểm tra trạng thái ứng dụng trước khi thử lại.' % exc.returncode)
    if isinstance(exc, OSError):
        return 'Không truy cập được tệp hoặc tài nguyên hệ thống. Kiểm tra quyền và dung lượng trống.'
    return 'Không thể chạy ứng dụng.\n' + str(exc)


def main():
    runtime = False
    manager = False
    installed = len(sys.argv) == 5 and sys.argv[1] == '--installed'
    if os.geteuid() == 0 or (not installed and len(sys.argv) not in (1, 2)):
        return 2
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk
    import pwd
    import tempfile

    def dialog(message, confirm=False):
        window = Gtk.MessageDialog(text='NOVIRA Windows Bridge')
        window.add_button('Hủy' if confirm else 'Đóng', Gtk.ResponseType.CANCEL)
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
        if len(sys.argv) == 1:
            start = Gtk.MessageDialog(text='NOVIRA Windows Bridge')
            start.add_button('Đóng', Gtk.ResponseType.CLOSE)
            start.format_secondary_text('Chỉ mở tệp từ nguồn bạn tin cậy.\n' + RUNTIMES)
            start.add_button('Nhấp đúp EXE/MSI', 1)
            start.add_button('Thư viện…', 3)
            start.add_button('Quản lý…', 4)
            start.add_button('Mở tệp…', 2)
            result = start.run()
            start.destroy()
            if result == 1:
                return subprocess.call(['/usr/bin/novira-bridge-associations', '--settings'])
            if result not in (2, 3, 4):
                return 0
            manager = result == 4
            runtime = result == 3
            if runtime:
                item = runtime_picker(Gtk)
                if not item:
                    return 0
                lib = choose_file(Gtk, title='Chọn ' + item.filename)
                if not lib:
                    return 0
                if not item.executable:
                    with tempfile.TemporaryDirectory() as tmp:
                        verify_library(item, lib, Path(tmp) / 'library.exe')
                    dialog(item.title + '\nSHA-256 khớp. Chưa chạy bộ cài.\n' + item.caution)
                    return 0
            if not manager:
                path = choose_file(Gtk, title='Chọn tệp EXE/MSI gốc của ứng dụng cần Visual C++' if runtime else None)
                if not path:
                    return 0
        elif not installed:
            path = Path(sys.argv[1])
        if not (installed or manager) and (not path.is_file() or path.is_symlink() or not path.name.isprintable()):
            raise ValueError('Chỉ mở tệp cục bộ thông thường.')
        uid = os.geteuid()
        home = Path(pwd.getpwuid(uid).pw_dir)
        auth = Path(os.getenv('XAUTHORITY', home / '.Xauthority'))
        private_authority(home, auth, uid)
        display = os.getenv('DISPLAY', '')
        for binary in ('/usr/bin/bwrap', '/usr/bin/wine'):
            if not Path(binary).is_file() or not os.access(binary, os.X_OK):
                raise ValueError('Thiếu thành phần bắt buộc: ' + binary)
        if manager:
            return manage(Gtk, home, uid, display, auth, dialog)
        if installed:
            key, encoded, expected = sys.argv[2:]
            prefix = prepare_prefix(home, key, uid, create=False)
            notices = []
            _, relative, arch = installed_command(prefix, encoded, expected, display, auth, notices=notices)
            if not confirm_installed(dialog, relative, arch, expected, notices):
                return 0
            private_authority(home, auth, uid)
            prefix = prepare_prefix(home, key, uid, create=False)
            args, _, _ = installed_command(prefix, encoded, expected, display, auth)
            execute(args)
            return 0
        with tempfile.TemporaryDirectory() as tmp:
            payload = Path(tmp) / 'payload'
            notices = []
            kind, arch, key = snapshot(path, payload, notices=notices)
            if runtime:
                if any(key == r.sha256 for r in CATALOG):
                    raise ValueError('Chọn bộ cài gốc của ứng dụng cần thư viện.')
                vc = Path(tmp) / 'vc.exe'
                target, digest = prepare_vc14(lib, vc)
                if digest != item.sha256:
                    raise ValueError('Bộ cài không khớp kiến trúc đã chọn.')
                if not dialog(f'Cài Visual C++ v14 14.52.37025 ({target}) cho {path.name}?\n'
                              f'SHA-256 thư viện: {digest}\nSHA-256 ứng dụng: {key}\n'
                              'Chỉ chạy bộ cài thư viện. Chưa xác nhận tương thích. '
                              'Dùng chung phiên X11. Sau đó mở lại đúng tệp ứng dụng.', True):
                    return 0
                private_authority(home, auth, uid)
                prefix = prepare_prefix(home, key, uid)
                remember_name(prefix, path.name)
                if not initialize(prefix, display, auth, dialog, prepare_with_progress):
                    return 0
                execute(command('EXE', prefix, vc, display, auth))
                return 0
            if any(key == r.sha256 for r in CATALOG):
                dialog('Mở NOVIRA Windows Bridge → Thư viện để chọn đúng môi trường ứng dụng.')
                return 0
            if re.match(r'ultraviewer(?:_setup|setup)', path.name, re.I):
                dialog('Nếu bộ cài yêu cầu tải .NET 2.0 SP2, quá trình có thể dừng ở bước '
                       'ExtractTemporaryFile. Bridge đang chạy ngoại tuyến. Chưa hỗ trợ điều khiển từ xa.')
            action = 'Cài đặt' if kind == 'MSI' else 'Chạy'
            detail = arch if arch != '?' else 'chưa rõ kiến trúc'
            skip_links = runtime_file(path, key)
            links = ('Không tạo lối tắt cho thư viện.\n' if skip_links else
                     'Tạo lối tắt Start và màn hình cho bản portable hoặc ứng dụng nhận diện được.\n')
            mode = confirm_payload(Gtk, f'{action} {path.name} ({kind}, {detail})?\nSHA-256: {key}\n'
                          f'{links}' + ''.join(notices) +
                          'Chưa xác minh chữ ký, nhà phát hành hay tương thích.\n'
                          'Chỉ tiếp tục nếu bạn tin nguồn tệp. Chế độ thử ngoại tuyến, '
                          'dùng chung màn hình X11. Wine không bảo đảm an toàn.\n' + RUNTIMES,
                          kind == 'EXE' and not skip_links)
            if not mode:
                return 0
            private_authority(home, auth, uid)
            prefix = prepare_prefix(home, key, uid)
            remember_name(prefix, path.name)
            if not initialize(prefix, display, auth, dialog, prepare_with_progress):
                return 0
            if mode == 'portable':
                with exclusive_prefix(prefix):
                    chosen = portable_copy(prefix, payload, path.name, key)
                    relative = chosen.relative_to(prefix / 'drive_c').as_posix()
                    args, _, _ = installed_command(prefix, relative.encode().hex(), key, display, auth)
                execute(args)
                if shortcut_file(prefix, chosen)[1] != key:
                    raise ValueError('Bản portable đã thay đổi. Chưa tạo lối tắt.')
                add_start_entry(prefix, chosen, home, dialog)
                return 0
            before = None if skip_links else program_candidates(prefix)
            execute(command(kind, prefix, payload, display, auth))
            if skip_links:
                return 0
            drive = prefix / 'drive_c'
            chosen = detected_launcher(prefix) or new_program(prefix, before)
            if chosen:
                add_start_entry(prefix, chosen, home, dialog)
            elif drive.is_dir() and drive.resolve() == drive and dialog(
                    'Nếu đã cài xong ứng dụng, bạn có muốn chọn tệp EXE để tạo lối tắt trong Start và màn hình? '
                    'Bấm Hủy để bỏ qua.', True):
                chosen = choose_file(Gtk, drive)
                if chosen:
                    add_start_entry(prefix, chosen, home, dialog)
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.CalledProcessError) as exc:
        dialog(error_message(exc))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
