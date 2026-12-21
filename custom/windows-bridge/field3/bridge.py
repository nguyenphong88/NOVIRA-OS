#!/usr/bin/python3 -I
"""NOVIRA Windows Bridge. Experimental offline-first GTK launcher."""
from contextlib import contextmanager, ExitStack
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
from typing import NamedTuple
if __name__ == '__main__':
    sys.path.insert(0, '/usr/lib/novira-windows-bridge')
from native_icon import extract_icon
import office_bundle as office
import bridge_policy
import runtime_fetch
import office_runtime
import itax_pager
from bridge_updates import stable_id
from runtime_catalog import RUNTIMES as CATALOG, identify_runtime, pe_imports

VC14 = {r.sha256: r.architecture for r in CATALOG if r.id.startswith('vc14-') and r.executable}
RUNTIMES = ('Có thể chọn Visual C++ v14 trong NOVIRA Windows Bridge. '
            'Chưa kiểm chứng DirectX bổ sung. '
            'Chỉ tải Wine Mono hoặc Gecko cho bộ cài đã nhận diện khi bạn xác nhận. '
            'Không tự cài .NET Framework của Microsoft.')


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


class PrefixBusy(ValueError):
    pass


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
            if Path(prefix).name == office.ZALO_SETUP:
                raise PrefixBusy('Zalo đang bận. Dùng Alt+Tab để tìm cửa sổ Zalo.\n'
                                 'Nếu vừa thoát, đợi một lát rồi mở lại từ biểu tượng Zalo.') from None
            raise PrefixBusy('Khóa môi trường Windows đang được dùng. Chưa xác định trạng thái ứng dụng. '
                             'Hãy chờ thao tác trước hoàn tất rồi thử lại.') from None
        yield
    finally:
        os.close(fd)


def execute(args):
    offset = args.index('--bind')
    if args[offset + 2] != '/home/user/prefix':
        raise ValueError('Môi trường Windows không hợp lệ.')
    with exclusive_prefix(args[offset + 1]):
        _run_locked(args)


def _run_locked(args, *, xml_viewer=False, direct_zalo=False, audio=False, network=None, session=None):
    import tempfile
    bridge_policy.guard_offline(args)
    prefix = Path(args[args.index('--bind') + 1])
    devel = zalo_runtime(prefix) or managed_engine(prefix)
    xml_ready = office_runtime.xml_enabled(prefix)
    if xml_viewer and not xml_ready:
        raise ValueError('Môi trường XML đã thay đổi. Chưa mở ứng dụng.')
    if xml_ready:
        check_zalo_engine()
        devel = True
    if not devel and prefix.name == office.ZALO_SETUP and (ZALO_RUN in args or '/tmp/setup.exe' in args):
        raise ValueError(ZALO_LEGACY)
    if devel:
        # Only the pinned Zalo installer (auto-launch) and installed main.
        # Other profiles also use adapt_zalo, including the tax viewer.
        if prefix.name == office.ZALO_SETUP and args[-2:] in (
                ['/usr/bin/wine', '/tmp/setup.exe'],
                ['/usr/bin/wine', '/home/user/prefix/drive_c/' + ZALO_MAIN]):
            pos = args.index('--proc')
            args = args[:pos] + ['--setenv', 'XLIBBUFFERSIZE', '2'] + args[pos:]
        args = adapt_zalo(args)
        if direct_zalo:
            args = _with_zalo_ui_fonts(args, prefix)
            args = _with_zalo_zone(args, prefix)
            args = _with_zalo_cpu(args, prefix)
        bridge_policy.guard_offline(args)
    if audio:
        if not direct_zalo or not devel:
            raise ValueError('Âm thanh chỉ dành cho phiên Zalo đã chọn.')
        args = zalo_audio(args, prefix)
    if direct_zalo:
        if not devel or prefix.name != office.ZALO_SETUP:
            raise ValueError('Không đúng môi trường Zalo.')
        args = zalo_network(args, prefix, network)
        if session is not None:
            args = zalo_field_args(args, prefix, *session)
    with tempfile.TemporaryFile() as stream:
        shm_filter(stream)
        fd = stream.fileno()
        command = [args[0], '--seccomp', str(fd), *args[1:]]
        if xml_viewer:
            if prefix.name != office.ITAX.sha256 or args[-3:] != [
                    '-Dorg.eclipse.swt.browser.IEVersion=11001', '-jar', 'itaxviewer.jar']:
                raise ValueError('Sai môi trường iTaxViewer.')
            itax_pager.run_viewer(command, fd)
        else:
            subprocess.run(command, check=True, pass_fds=(fd,), stdin=subprocess.DEVNULL)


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


def _progress_timer(glib, window, delayed, visible):
    """GTK thread only. Hiding the wait notice never ends the worker or its lock."""
    timer = None
    attempts = 120

    def observe():
        nonlocal attempts, timer
        attempts -= 1
        if window.get_visible():
            if visible():
                window.hide()
            elif attempts:
                return True
        timer = None
        return False

    def reveal():
        nonlocal timer
        timer = None
        if visible is None or not visible():
            window.show_all()
            # A late Wine window may appear minutes after the initial timeout.
            # Only installed Zalo supplies the existing, non-activating XRes check.
            if delayed and visible is not None:
                timer = glib.timeout_add(5000, observe)
        return False

    def cancel():
        nonlocal timer
        if timer is not None:
            glib.source_remove(timer)
            timer = None

    timer = glib.timeout_add(15000 if delayed else 1000, reveal)
    return cancel


def with_progress(message, operation, *args, background=False, delayed=False, visible=None,
                  cancel_download=None):
    """Run file or Wine work off GTK's main thread, and propagate failures."""
    from concurrent.futures import ThreadPoolExecutor
    from gi.repository import Gtk, GLib
    window = Gtk.Window(title='NOVIRA Windows Bridge')
    if background:
        # The installer owns the foreground, including any license and data prompts.
        window.set_focus_on_map(False)
        window.set_keep_below(True)
    window.set_deletable(False)
    window.set_resizable(False)
    window.set_position(Gtk.WindowPosition.CENTER)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
    box.set_border_width(20)
    window.add(box)
    spinner = Gtk.Spinner()
    spinner.start()
    box.add(spinner)
    label = Gtk.Label(label=message)
    box.add(label)
    if cancel_download is not None:
        stop = Gtk.Button(label='Hủy tải')
        def cancel(widget):
            cancel_download.set()
            widget.set_sensitive(False)
            label.set_text('Đang hủy tải…')
        stop.connect('clicked', cancel)
        box.add(stop)
    if delayed:
        hide = Gtk.Button(label='Ẩn')
        hide.connect('clicked', lambda *_: window.hide())
        box.add(hide)
    cancel_timer = None
    if delayed or not background:
        cancel_timer = _progress_timer(GLib, window, delayed, visible)
    else:
        window.show_all()
    loop = GLib.MainLoop()
    try:
        with ThreadPoolExecutor(max_workers=1) as executor:
            task = executor.submit(operation, *args)
            task.add_done_callback(lambda _: GLib.idle_add(loop.quit))
            loop.run()
            return task.result()
    finally:
        if cancel_timer is not None:
            cancel_timer()
        # Flush X11 before another dialog or the installer takes focus.
        display = window.get_display()
        window.hide()
        window.destroy()
        display.sync()


def prepare_with_progress(args):
    return with_progress('Đang chuẩn bị môi trường Windows 32 và 64 bit…\nLần đầu có thể mất vài phút.',
                         execute, args)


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


# An installer can hand off to another process before the registry is saved.
# Keep the private namespace and prefix lock until its wineserver finishes.
WAIT_RUN = """import subprocess, sys
rc = subprocess.call(sys.argv[1:])
wait = subprocess.call(['/usr/lib/wine/wineserver64', '-w'])
sys.exit(rc or wait)
"""


def wine_command(*args):
    return ['/usr/bin/python3', '-I', '-S', '-c', WAIT_RUN, '/usr/bin/wine', *args]


WINE117 = """import subprocess, sys
if subprocess.check_output([sys.argv[1], '--version']).split()[:1] != [b'wine-11.7']:
    sys.exit(117)
""" + WAIT_RUN


def mono_command(prefix, args, *command):
    """Only exact, reviewed x86 MSI profiles may use the Mono loader."""
    if prefix.name not in office.MANAGED:
        raise ValueError('Chưa duyệt Wine Mono cho ứng dụng này.')
    verify_htkk_mono(prefix)
    result = list(args)
    i = result.index('WINEDLLOVERRIDES') + 1
    if result[i] != 'winemenubuilder.exe=d;mscoree,mshtml=d':
        raise ValueError('Cấu hình Wine không phù hợp.')
    result[i] = 'winemenubuilder.exe=d;mshtml=d;mscoree=b'
    return result + ['/usr/bin/python3', '-I', '-S', '-c', WINE117, '/usr/bin/wine', *command]


def verify_htkk_mono(prefix):
    try:
        office.check_file(prefix, office.MONO_CORE)
    except (ValueError, OSError) as exc:
        raise ValueError('Không xác minh được Wine Mono 11.0.0. Giữ nguyên dữ liệu. '
                         'Kiểm tra lại thư viện trong môi trường ứng dụng trước khi mở.') from exc


MONO_CACHE = Path('/opt/novira/bridge-runtimes')
PREPARING = 'Đang phân tích và bổ sung tài nguyên cần thiết…'


def managed_engine(prefix):
    """Never migrate an existing prefix or silently fall back to a different engine."""
    if prefix.name not in office.MANAGED:
        return False
    marker = prefix.with_suffix('.mono117')
    if not os.path.lexists(marker):
        if prefix.name == office.CRM.sha256:
            raise ValueError('Thiếu cấu hình Wine của CRM. Hãy kiểm tra môi trường cũ.')
        return False  # Legacy HTKK still requires WINE117 for its managed commands.
    info = marker.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid()
            or info.st_mode & 0o022 or info.st_size != 64 or marker.read_bytes() != prefix.name.encode()):
        raise ValueError('Không xác minh được cấu hình Wine. Giữ nguyên dữ liệu để kiểm tra.')
    check_zalo_engine()
    return True


def verified_cache(pin=office.MONO):
    # An administrator must provision the pinned offline MSI separately.
    source = MONO_CACHE / pin.name
    if source.resolve(strict=True) != source:
        raise ValueError('Không dùng liên kết cho thư viện ngoại tuyến.')
    for part in (source, *source.parents):
        info = part.stat()
        if info.st_uid != 0 or info.st_mode & 0o022:
            raise ValueError('Quyền kho thư viện không an toàn. Hãy kiểm tra gói ngoại tuyến.')
    office.check_file(MONO_CACHE, pin)
    return source


def prepare_managed(prefix, display, auth, staged=None):
    """Fresh profile only. No app or license dialogs until setup verifies successfully."""
    if prefix.name not in office.MANAGED:
        raise ValueError('Chưa duyệt môi trường.')
    check_zalo_engine()
    source = verified_cache() if staged is None else staged
    if staged is not None:
        if source.name != office.MONO.name:
            raise ValueError('Sai gói Mono.')
        office.check_file(source.parent, office.MONO)
    with exclusive_prefix(prefix):
        if any(prefix.iterdir()):
            raise ValueError('Môi trường đã có dữ liệu. Kiểm tra bản cài cũ trước khi tiếp tục.')
        fd = os.open(prefix.with_suffix('.mono117'), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'wb') as marker:
            marker.write(prefix.name.encode())
    prepare_vietnamese(prefix, prefix.name, display, auth)
    with exclusive_prefix(prefix):
        if not managed_engine(prefix) or not ready(prefix) or os.path.lexists(prefix / 'drive_c/windows/mono'):
            raise ValueError('Môi trường đã thay đổi. Chưa chạy bộ cài.')
        path = '/tmp/' + office.MONO.name
        if staged is not None:
            office.check_file(source.parent, office.MONO)
        args = runner(prefix, display, auth) + ['--ro-bind', str(source), path, '--chdir', '/tmp']
        _run_locked(args + ['/usr/bin/python3', '-I', '-S', '-c', WINE117, '/usr/bin/wine',
                            r'C:\windows\syswow64\msiexec.exe', '/i', path, '/qn', '/norestart'])
        verify_htkk_mono(prefix)


def managed_install(prefix, payload, display, auth):
    with exclusive_prefix(prefix):
        if not managed_engine(prefix):
            raise ValueError('Thiếu cấu hình Wine 11.7.')
        if prefix.name == office.CRM.sha256:
            office.check_file(payload.parent, office.FilePin(payload.name, office.CRM.size, prefix.name))
            args = runner(prefix, display, auth) + ['--ro-bind', str(payload), '/tmp/setup.msi',
                                                    '--chdir', '/tmp']
            args = mono_command(prefix, args, 'msiexec', '/i', '/tmp/setup.msi')
        elif prefix.name == office.MSI.sha256:
            for pin in (office.MSI, office.CAB):
                office.check_file(payload.parent, pin)
            args = htkk_command(prefix, payload, display, auth, mono=True)
        else:
            raise ValueError('Sai bộ cài.')
        _run_locked(args)
        main = detected_launcher(prefix)
        if not main:
            raise ValueError('Chưa thấy đúng tệp ứng dụng sau cài. Kiểm tra bộ cài hoặc thao tác hủy. '
                             'Dữ liệu được giữ lại, chưa tạo lối tắt.')
        return main


def prepare_htkk_mono(Gtk, prefix, display, auth, dialog, scratch):
    """Choose a local package. No network, registry emulation or generic runtime installer."""
    if prefix.name != office.MSI.sha256:
        raise ValueError('Môi trường không phải HTKK.')
    mono = prefix / 'drive_c/windows/mono'
    if mono.is_symlink() or mono.exists():
        with_progress('Đang kiểm tra Wine Mono của HTKK…', verify_htkk_mono, prefix)
        return dialog('Dùng Wine Mono 11.0.0 đã có trong môi trường HTKK này?\n'
                      'Đã đối chiếu mscorlib.dll. Chưa xác minh toàn bộ thư viện. '
                      'Chỉ thử trên Wine 11.7 với dữ liệu giả.', True)
    pin = office.MONO
    source = choose_file(Gtk, title='Chọn tệp ngoại tuyến cho HTKK — ' + pin.name)
    if source is None:
        return False
    if source.name != pin.name:
        raise ValueError('Cần đúng tệp ' + pin.name)
    staged = scratch / pin.name

    def copy():
        with staged.open('xb') as dest:
            office.check_file(source.parent, pin, dest)

    with_progress('Đang đối chiếu bộ cài Wine Mono…', copy)
    if not dialog(f'Cài {pin.name} riêng cho HTKK 5.8.6 rồi tiếp tục cài HTKK?\n'
                  f'SHA-256: {pin.sha256}\nMôi trường: {prefix.name}\n'
                  'Chỉ thử với Wine 11.7. Không cài .NET Microsoft. '
                  'Chạy ngoại tuyến và dùng chung X11. Chưa xác minh chữ ký.', True):
        return False

    def install():
        with exclusive_prefix(prefix):
            office.check_file(scratch, pin)
            path = '/tmp/' + pin.name
            args = runner(prefix, display, auth) + ['--ro-bind', str(staged), path, '--chdir', '/tmp']
            _run_locked(args + ['/usr/bin/python3', '-I', '-S', '-c', WINE117, '/usr/bin/wine',
                                r'C:\windows\syswow64\msiexec.exe', '/i', path])
            verify_htkk_mono(prefix)

    with_progress('Đang cài Wine Mono vào môi trường HTKK…', install, background=True)
    return True


def htkk_command(prefix, msi, display, auth, *, mono=False):
    if msi.name != office.MSI.name or prefix.name != office.MSI.sha256:
        raise ValueError('Cần đúng bộ cài và môi trường HTKK.')
    args = runner(prefix, display, auth)
    for pin in (office.MSI, office.CAB):
        args.extend(['--ro-bind', str(msi.parent / pin.name), '/tmp/' + pin.name])
    args += ['--chdir', '/tmp']
    if mono:
        return mono_command(prefix, args, 'msiexec', '/i', '/tmp/HTKK.msi')
    return args + wine_command('msiexec', '/i', '/tmp/HTKK.msi')


def command(kind, prefix, payload, display, auth):
    if kind not in ('EXE', 'MSI'):
        raise ValueError('Loại tệp chưa hỗ trợ.')
    args = runner(prefix, display, auth)
    args.extend(['--ro-bind', str(payload), '/tmp/setup.' + kind.lower(),
                 '--chdir', '/tmp'])
    args += wine_command()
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
            imports = pe_imports(header)
            notices.append(clr_notice(header) + (f'Bảng nhập {arch} tham chiếu ' + ', '.join(imports)
                           + '. Có thể đã đi kèm ứng dụng. Không tự cài thêm.\n' if imports else ''))
        digest.update(header)
        dest.write(header)
        while chunk := src.read(1048576):
            digest.update(chunk)
            dest.write(chunk)
    return kind, arch, digest.hexdigest()


def inspect_payload(path, payload, notices):
    """Do not start any Windows program or create a prefix before confirmation."""
    kind, arch, key = snapshot(path, payload, notices=notices)
    if key == office.CRM.sha256:
        return path, 'MSI', 'x86', key, False
    if key == office.CRM_SETUP:
        raise ValueError('Hãy mở TCSOFTCRMv5.0.8.msi cùng bộ dùng thử. Chưa chạy setup.exe.')
    if key == office.MISA_SETUP:
        notices.append('MISA SME 2026 R8.1 cần NCryptoki Online. Chưa có bộ ngoại tuyến đã duyệt.\n')
    if key == office.ITAX.sha256:
        notices.append('iTaxViewer 2.9.3 kèm Java 8 x86. Đọc XML chưa ổn định.\n')
    if kind == 'MSI' and key != office.MSI.sha256:
        notices.append('Chưa xác định được thư viện cho MSI này. Không tự cài thêm.\n')
    if key == office.ULTRA.sha256:
        notices.append('UltraViewer 6.6.133 yêu cầu tải .NET Framework 2.0 và Service Pack 2 '
                       'trên môi trường mới. Chưa hỗ trợ cài ngoại tuyến hoặc điều khiển từ xa.\n')
    if key not in (office.MSI.sha256, office.SETUP.sha256):
        return path, kind, arch, key, False
    try:
        key = office.htkk_key(path)
    except (OSError, ValueError) as exc:
        raise ValueError('Cần bộ HTKK gốc, có HTKK.msi và Data1.cab đúng mã băm '
                         'trong cùng thư mục. Chưa chạy tệp nào.') from exc
    notices[:] = ['Chỉ chạy HTKK.msi với Data1.cab đã đối chiếu. Không chạy setup.exe.\n'
                  f'SHA-256 Data1.cab: {office.CAB.sha256}\n'
                  'HTKK yêu cầu .NET 3.5. Thử riêng Wine Mono 11.0.0 với Wine 11.7. '
                  'Cần chọn hoặc xác nhận thư viện riêng trước khi cài. Chỉ dùng dữ liệu giả.\n']
    return path.parent / office.MSI.name, 'MSI', 'Intel', key, True


def inspect_with_progress(path, payload, notices):
    if path.stat().st_size >= 8 * 1024 * 1024 or path.name in (office.MSI.name, office.SETUP.name):
        return with_progress('Đang kiểm tra tệp và tính SHA-256…\nChưa chạy ứng dụng Windows.',
                             inspect_payload, path, payload, notices)
    return inspect_payload(path, payload, notices)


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
    return runner(prefix, display, auth) + wine_command('uninstaller')


def runtime_file(path, digest=None):
    """Names can suppress suggestions, never authorize execution."""
    stem = re.sub(r'[\s._+()\-]', '', path.stem.casefold())
    return (digest == office.MONO.sha256 or any(r.sha256 == digest for r in CATALOG) or bool(re.match(
        r'^(?:(?:microsoft)?vc(?:runtime|redist|minimumruntime|additionalruntime|(?:\d+)?(?:x86|x64|aio|$))|(?:microsoft)?visualc(?:pp)?(?:redist|runtime|\d|$)'
        r'|dxsetup|dxwebsetup|(?:microsoft)?directx(?:jun|enduser|redist|setup|runtime|\d|$)'
        r'|(?:microsoft)?(?:dotnet|net)(?:fx|framework|runtime|desktop|hosting|\d|$)|ndp\d'
        r'|windowsdesktopruntime|wine(?:mono|gecko))', stem)))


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


VI_FACES = ('Tahoma', 'Arial', 'Segoe UI', 'MS Sans Serif', 'Microsoft Sans Serif')
VI_SETUP = frozenset((office.ULTRA.sha256, office.ZALO_SETUP, office.ITAX.sha256, *office.MANAGED))
VI_DIR = Path('/usr/share/fonts/truetype/liberation')


def local_fonts():
    """Require local distribution fonts. No download, user-supplied path, or global edit."""
    files = []
    for style in ('Regular', 'Bold', 'Italic', 'BoldItalic'):
        src = VI_DIR / ('LiberationSans-' + style + '.ttf')
        if (src.resolve(strict=True) != src or not src.is_file()
                or not 0 < src.stat().st_size <= 4 * 1024 * 1024):
            raise ValueError('Không xác minh được phông Liberation Sans.')
        props = subprocess.check_output(['/usr/bin/fc-query', '--format=%{family}|%{lang}', str(src)],
                                        text=True).split('|')
        if props[0] != 'Liberation Sans' or 'vi' not in props[1:]:
            raise ValueError('Phông Liberation Sans thiếu hỗ trợ tiếng Việt.')
        files.append(src)
    return files


def prepare_vietnamese(prefix, key, display, auth):
    """Only on explicit selection, in a pristine environment before any installer runs."""
    import tempfile
    if key not in VI_SETUP or key != prefix.name:
        raise ValueError('Chưa hỗ trợ tùy chọn phông cho ứng dụng này.')
    with exclusive_prefix(prefix):
        if any(prefix.iterdir()):
            raise ValueError('Chỉ dùng phông thử nghiệm khi tạo môi trường mới. Giữ nguyên dữ liệu cũ.')
        sources = local_fonts()
        if not initialize(prefix, display, auth, lambda *_: False, _run_locked):
            raise ValueError('Môi trường đã thay đổi. Chưa chạy bộ cài.')
        fonts = prefix / 'drive_c/windows/Fonts'
        if not ready(prefix) or fonts.resolve(strict=True) != fonts or not fonts.is_dir():
            raise ValueError('Không thể chuẩn bị thư mục phông riêng.')
        for source in sources:
            with (fonts / source.name).open('xb') as out:
                out.write(source.read_bytes())
        settings = [f'"{face}"="Liberation Sans"' for face in VI_FACES]
        lines = ['Windows Registry Editor Version 5.00', '',
                 r'[HKEY_CURRENT_USER\Software\Wine\Fonts\Replacements]', *settings, '']
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / 'vi.reg'
            data.write_bytes('\r\n'.join(lines).encode('utf-16'))
            args = runner(prefix, display, auth) + ['--ro-bind', str(data), '/tmp/vi.reg']
            _run_locked(args + wine_command('reg.exe', 'import', r'Z:\tmp\vi.reg'))
        registry = prefix / 'user.reg'
        if registry.resolve(strict=True) != registry or not registry.is_file():
            raise ValueError('Không xác minh được cấu hình Wine.')
        section = registry.read_text('utf-8').partition(r'[Software\\Wine\\Fonts\\Replacements]')[2]
        if not set(settings).issubset(section.split('\n[', 1)[0].splitlines()):
            raise ValueError('Chưa xác minh được thay thế phông. Chưa chạy bộ cài.')


def confirm_payload(Gtk, message, portable, *, vietnamese=False, zalo=False):
    window = Gtk.MessageDialog(text='NOVIRA Windows Bridge')
    window.add_button('Hủy', Gtk.ResponseType.CANCEL)
    if zalo:
        window.set_property('text', 'Cài Zalo PC 26.11.12?')
        extra = Gtk.Expander(label='Chi tiết tệp và quyền truy cập')
        detail = Gtk.Label(label=message, selectable=True, xalign=0)
        detail.set_line_wrap(True)
        detail.set_max_width_chars(60)
        extra.add(detail)
        window.get_message_area().pack_start(extra, False, False, 0)
        extra.show_all()
        message = ('Bộ cài và Zalo tự mở đều ngoại tuyến, không có âm thanh.\n'
                   'Sau khi cài, thoát bằng Ctrl+Q rồi mở từ biểu tượng Zalo.\n'
                   'Bridge sẽ hỏi quyền mạng nếu bạn chưa chọn.\n'
                   'Bridge tự tạo biểu tượng trong Start và trên màn hình.\n'
                   'Chỉ cài nếu bạn tin nguồn tệp. Chưa xác minh chữ ký.')
    elif portable:
        message += ('\n\nNếu đây là ứng dụng portable một tệp, chọn “Chạy portable”. '
                    'Bridge giữ bản sao EXE trong ổ C riêng, không chép tệp bên cạnh. '
                    'Dữ liệu lưu trong đó không nằm cạnh bản gốc.')
        window.add_button('Chạy portable', 1)
    elif vietnamese:
        message += ('\n\nTùy chọn “Dùng phông Việt và cài” chép Liberation Sans có sẵn vào '
                    'môi trường mới của riêng ứng dụng và thay thế 5 tên phông trong Wine. '
                    'Đã thử chữ ở bộ cài UltraViewer. Chưa xác nhận tương thích ứng dụng.')
        window.add_button('Dùng phông Việt và cài', 2)
    window.add_button('Cài Zalo' if zalo else
                      ('Cài đặt / chạy' if portable else 'Tiếp tục'), Gtk.ResponseType.OK)
    window.format_secondary_text(message)
    window.set_default_response(Gtk.ResponseType.CANCEL)
    response = window.run()
    window.destroy()
    while Gtk.events_pending():
        Gtk.main_iteration()
    if response == Gtk.ResponseType.OK:
        return 'vietnamese' if zalo else 'setup'
    if portable and response == 1:
        return 'portable'
    if not portable and vietnamese and response == 2:
        return 'vietnamese'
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
               'wine', 'redist', 'redistributables', 'temp', 'cache', 'jre', 'jdk'}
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
    if before is None or prefix.name in (office.ITAX.sha256, office.MSI.sha256):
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
        if prefix.name == office.CRM.sha256:
            main = drive / office.CRM_MAIN
            return main if installed_file(prefix, main) == (office.CRM_MAIN, 'x86', office.CRM_MAIN_SHA256) else None
        if prefix.name == office.MSI.sha256:
            # Both MSI shortcuts use the Project directory and this CAB member.
            main = drive / office.HTKK_MAIN
            _, arch, digest = installed_file(prefix, main)
            return main if arch == 'x86' and digest == office.HTKK_MAIN_SHA256 else None
        if prefix.name == office.ITAX.sha256:
            # This installer also ships a private Java runtime with many executables.
            main = drive / office.ITAX_MAIN
            _, arch, digest = installed_file(prefix, main)
            return main if arch == 'x86' and digest == office.ITAX_MAIN_SHA256 else None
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


def add_start_entry(prefix, chosen, home, dialog, *, installer=None):
    desktop = desktop_dir(home)
    _, digest = shortcut_file(prefix, chosen)
    if prefix.name == office.CRM.sha256 and installer is not None:
        icon = extract_icon(chosen, home, digest, crm_msi=installer)
    else:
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
        picker.append(key, f'{label[:48]}  ·  ID {stable_id(key)[:12]}  ·  {key[:12]}')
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
        relative, _, digest = installed_file(prefix, chosen)
        open_shortcut(home, uid, key, relative.encode().hex(), digest, display, auth, dialog)
    return 0


def entry_data(key, relative, digest, icon='application-x-executable', legacy=False):
    if not re.fullmatch('[0-9a-f]{64}', key):
        raise ValueError('Mã ứng dụng không hợp lệ.')
    label = Path(relative).stem.strip()
    if not label or len(label) > 128:
        raise ValueError('Tên ứng dụng không hợp lệ.')
    if not legacy:
        label = {'7zfm': '7-Zip File Manager', 'zalo': 'Zalo'}.get(label.lower(), label)
        if (key == office.ITAX.sha256 and relative == office.ITAX_MAIN
                and digest == office.ITAX_MAIN_SHA256):
            label = 'iTax Viewer'
        if (key, relative, digest) == (office.CRM.sha256, office.CRM_MAIN, office.CRM_MAIN_SHA256):
            label = 'TCSOFTCRMv5.0.8'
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
    return write_entry(folder, name, entry, desktop)


def write_entry(folder, name, entry, desktop):
    if not re.fullmatch(r'novira-win-[0-9a-f]{64}\.desktop', name):
        raise ValueError('Tên lối tắt không hợp lệ.')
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


ZALO_MAIN = 'users/wine/AppData/Local/Programs/Zalo/Zalo-26.11.12/Zalo.exe'
ZALO_SHA = '7d5e8900760f998ae965294ae86c434d27b254fcdba668a84c3d7ec176890641'
ZALO_ENGINE = Path('/opt/novira/wine-11.7/opt/wine-devel')
ZALO_SESSION = ('Đang mở Zalo… Bạn có thể ẩn thông báo này.\n'
                'Nếu cửa sổ đang ở phía sau, dùng Alt+Tab để chuyển đến Zalo.')
ZALO_LEGACY = ('Môi trường Zalo cũ thiếu dấu xác nhận Wine 11.7. Bản cài bằng Wine 9 có thể treo '
               'khi mở từ Start hoặc màn hình.\nBridge giữ nguyên dữ liệu, không tự chuyển Wine '
               'hoặc chạy lại bộ cài. Hãy sao lưu và kiểm tra môi trường cũ trước khi khôi phục.')


def check_zalo_engine():
    """Only a separately provisioned, administrator-controlled runtime."""
    for rel in ('bin/wine', 'bin/wineserver', 'lib/wine/i386-windows/ntdll.dll',
                'lib/wine/x86_64-windows/ntdll.dll'):
        file = ZALO_ENGINE / rel
        if file.resolve(strict=True) != file or not file.is_file():
            raise ValueError('Thiếu Wine 11.7 riêng. Kiểm tra gói Wine đã duyệt trước khi tiếp tục.')
        for part in (file, *file.parents):
            info = part.stat()
            if info.st_uid != 0 or info.st_mode & 0o022:
                raise ValueError('Quyền thư mục Wine 11.7 không an toàn.')


def zalo_runtime(prefix):
    if prefix.name != office.ZALO_SETUP:
        return False
    marker = prefix.with_suffix('.zalo117')
    if not os.path.lexists(marker):
        return False
    info = marker.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size != 64
            or info.st_uid != os.getuid() or info.st_mode & 0o022
            or marker.read_bytes() != ZALO_SHA.encode()):
        raise ValueError('Không xác minh được lựa chọn Wine của Zalo.')
    check_zalo_engine()
    return True


def require_zalo_engine(prefix):
    if not zalo_runtime(prefix):
        raise ValueError(ZALO_LEGACY)


def check_zalo_sibling(prefix):
    """Never turn a known cross-version install into a second, empty profile."""
    other = {office.ZALO_SETUP: office.ZALO_OLD_SETUP,
             office.ZALO_OLD_SETUP: office.ZALO_SETUP}.get(prefix.name)
    if other is None:
        return
    if prefix.parent.resolve() != prefix.parent:
        raise ValueError('Đường dẫn dữ liệu Zalo không hợp lệ.')
    # A partial installation can have lost Zalo.exe. Fail closed even on
    # errors inspecting the directory, before interactive or /S setup.
    current = prefix.parent
    for part in (prefix.name, 'drive_c', *Path(ZALO_MAIN).parents[1].parts):
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            break
        if not stat.S_ISDIR(info.st_mode):
            raise ValueError('Đường dẫn Zalo không hợp lệ. Chưa chạy bộ cài.')
    else:
        raise ValueError('Thư mục Zalo đã tồn tại. Chưa cài đè. Hãy kiểm tra lối tắt và sao lưu dữ liệu.')
    try:
        prefix.with_name(other).lstat()
    except FileNotFoundError:
        return
    raise ValueError('Đã có thư mục của phiên bản Zalo khác. Bộ cài có thể hỏi xóa dữ liệu. '
                     'Bridge chưa hỗ trợ nâng hoặc hạ giữa 26.11.11 và 26.11.12. '
                     'Giữ nguyên dữ liệu. Hãy mở phiên bản đã cài từ Start hoặc màn hình.')


def existing_zalo(home, uid, dialog, *, repair=False):
    """Opening the pinned installer a second time must never launch or reconfigure Wine."""
    try:
        prefix = prepare_prefix(home, office.ZALO_SETUP, uid, create=False)
    except FileNotFoundError:
        return False
    with exclusive_prefix(prefix):
        if not any(prefix.iterdir()):
            return False
        require_zalo_engine(prefix)
        target = prefix / 'drive_c' / ZALO_MAIN
        if not ready(prefix) or not os.path.lexists(target):
            raise ValueError('Đã có dữ liệu Zalo nhưng chưa xác minh được bản cài. '
                             'Giữ nguyên dữ liệu để kiểm tra, chưa chạy lại ZaloSetup.')
        if installed_file(prefix, target) != (ZALO_MAIN, 'x86', ZALO_SHA):
            raise ValueError('Tệp Zalo đã thay đổi. Không cài đè hoặc tự mở ứng dụng.')
    intro = '' if repair else 'Bạn vừa chọn bộ cài ZaloSetup. '
    if dialog(intro + 'Zalo PC 26.11.12 đã có trong máy.\n'
              'Hãy mở Zalo từ Start hoặc màn hình. Chỉ kiểm tra và bổ sung lối tắt còn thiếu?\n'
              'Không chạy lại bộ cài hoặc mở Zalo. Giữ nguyên lối tắt đã có.', True):
        with exclusive_prefix(prefix):
            require_zalo_engine(prefix)
            if not ready(prefix):
                raise ValueError('Môi trường Zalo đã thay đổi. Chưa tạo lối tắt.')
            report = PendingZalo(prefix, home).publish()
        dialog(report)
    return True


def pulse_socket():
    uid = os.geteuid()
    root = Path('/run/user') / str(uid)
    socket = root / 'pulse/native'
    for node in (root, socket.parent, socket):
        info = node.lstat()
        valid = (stat.S_ISSOCK(info.st_mode) if node == socket else
                 stat.S_ISDIR(info.st_mode) and not info.st_mode & 0o022)
        if not valid or not uid or info.st_uid != uid or node.resolve(strict=True) != node:
            raise ValueError('Đường dẫn dịch vụ âm thanh không hợp lệ.')
    return str(socket)


def zalo_audio(args, prefix):
    bridge_policy.guard_offline(args)
    if (prefix.name != office.ZALO_SETUP or args[args.index('--bind') + 1] != str(prefix)
            or args[-2:] != ['/opt/wine-devel/bin/wine', '/home/user/prefix/drive_c/' + ZALO_MAIN]
            or 'PULSE_SERVER' in args):
        raise ValueError('Chỉ mở âm thanh cho Zalo đã cài.')
    require_zalo_engine(prefix)
    pos = args.index('--proc')
    return args[:pos] + audio_mount() + args[pos:]


def audio_mount():
    return ['--ro-bind', pulse_socket(), '/run/novira-pulse',
            '--setenv', 'PULSE_SERVER', 'unix:/run/novira-pulse']


class ZaloAccess(NamedTuple):
    previous: bool | None
    online: bool
    remember: bool = False


def saved_zalo_access(folder):
    """False includes an R7 veto or malformed grant. Only absence of both means ask."""
    try:
        (folder / 'zalo-offline').lstat()
    except FileNotFoundError:
        grant = folder / 'zalo-network-r7'
        try:
            grant.lstat()
        except FileNotFoundError:
            return None
        return valid_zalo_grant(grant)
    return False


def choose_zalo_access():
    """GTK thread. No persistence until all prompts and the second EXE check pass."""
    from gi.repository import Gtk
    window = Gtk.MessageDialog(text='Cho phép Zalo dùng mạng?')
    try:
        window.format_secondary_text(
            'Zalo cần Internet để đăng nhập, nhắn tin và gửi tệp.\n'
            'Nếu cho phép, Zalo và các tiến trình con cũng có thể truy cập '
            'mạng nội bộ và dịch vụ trên máy.\n\n'
            'Bạn có thể đổi lựa chọn tại Bridge → Zalo → Mạng Zalo.')
        remember = Gtk.CheckButton(label='Ghi nhớ lựa chọn cho Zalo 26.11.12')
        remember.set_active(False)
        window.get_message_area().add(remember)
        window.add_button('Hủy', Gtk.ResponseType.CANCEL)
        window.add_button('Mở ngoại tuyến', 1)
        window.add_button('Cho phép mạng', 2)
        window.set_default_response(Gtk.ResponseType.CANCEL)
        window.show_all()
        result = window.run()
        if result in (1, 2):
            return ZaloAccess(None, result == 2, remember.get_active())
    finally:
        window.destroy()


def zalo_full_access(folder):
    return saved_zalo_access(folder) is True


def valid_zalo_grant(flag):
    try:
        info = flag.lstat()
    except FileNotFoundError:
        return False
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.geteuid()
            or info.st_mode & 0o077 or info.st_size != len(ZALO_SHA)):
        return False
    with os.fdopen(os.open(flag, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
        return (os.path.samestat(info, os.fstat(stream.fileno()))
                and stream.read(len(ZALO_SHA) + 1) == ZALO_SHA.encode())


def create_zalo_choice(folder, online):
    flag = folder / ('zalo-network-r7' if online else 'zalo-offline')
    with os.fdopen(os.open(flag, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'wb') as fp:
        if online:
            fp.write(ZALO_SHA.encode())


def set_zalo_access(folder, enable):
    # Preserve the R7 veto even if the transition fails midway.
    offline = folder / 'zalo-offline'
    grant = folder / 'zalo-network-r7'
    if not enable:
        if not os.path.lexists(offline):
            create_zalo_choice(folder, False)
        if valid_zalo_grant(grant):
            grant.unlink()
        return
    if os.path.lexists(grant) and not valid_zalo_grant(grant):
        raise ValueError('Dấu quyền mạng không hợp lệ. Giữ nguyên tệp.')
    veto = os.path.lexists(offline)
    if veto and (offline.is_symlink() or not offline.is_file() or offline.stat().st_size):
        raise ValueError('Dấu ngoại tuyến không hợp lệ. Giữ nguyên tệp.')
    if not os.path.lexists(grant):
        create_zalo_choice(folder, True)
    if veto:
        offline.unlink()
    if not zalo_full_access(folder):
        raise ValueError('Chưa xác minh được quyền mạng Zalo.')


def confirmed_zalo_access(folder, choice):
    """Serialize with settings. An old prompt cannot override another launch's choice."""
    if choice is None:
        return False
    with exclusive_prefix(folder):
        current = saved_zalo_access(folder)
        if (not isinstance(choice, ZaloAccess) or type(choice.online) is not bool
                or type(choice.remember) is not bool or choice.previous is not current
                or (current is not None and (choice.online is not current or choice.remember))):
            raise ValueError('Quyền mạng đã thay đổi. Hãy mở lại Zalo.')
        if choice.remember:
            # First decision only. Never delete a veto or replace an existing file.
            create_zalo_choice(folder, choice.online)
            if saved_zalo_access(folder) is not choice.online:
                raise ValueError('Không thể xác nhận lựa chọn mạng. Chưa mở Zalo.')
        return choice.online is True


def zalo_network(args, prefix, choice=None):
    # Only the verified installed app can use R7's explicit full-network mode.
    # Keep the Wine mount, PID and IPC namespaces, seccomp and cleared env.
    bridge_policy.guard_offline(args)
    require_zalo_engine(prefix)
    opt = '/opt/wine-devel/bin/'
    guest = '/home/user/prefix/drive_c/' + ZALO_MAIN
    setup = args[-2:] == [opt + 'wine', '/tmp/setup.exe']
    installed = args[-2:] == [opt + 'wine', guest]
    if (prefix.name != office.ZALO_SETUP or not (setup or installed)
            or args[args.index('--bind') + 1] != str(prefix)):
        raise ValueError('Không đúng lệnh Zalo.')
    if setup or not confirmed_zalo_access(prefix.parent, choice):
        return args
    options = ['--share-net']
    for name in ('/etc/resolv.conf', '/etc/hosts', '/etc/nsswitch.conf',
                 '/etc/ssl/certs', '/etc/services', '/etc/protocols'):
        options.extend(['--ro-bind' if name == '/etc/resolv.conf' else '--ro-bind-try',
                        name, name])
    return args[:2] + options + args[2:]


def setup_running(prefix):
    # Only look while this process holds the pinned setup lock. A process
    # name alone is never sufficient. No X11/GTK calls in the worker.
    import zalo_focus
    if not os.path.lexists(prefix / 'drive_c' / ZALO_MAIN):
        return False
    for entry in Path('/proc').iterdir():
        if not entry.name.isdecimal():
            continue
        try:
            if (entry / 'comm').read_bytes().strip() == b'CrBrowserMain' and zalo_focus.session(
                    prefix, int(entry.name), os.getpid(), None, None, setup=True):
                return True
        except (OSError, ValueError, IndexError):
            continue
    return False


def monitor_setup(pending, stopped):
    # Reparenting or a short-lived browser must not strand the user. The
    # installer lock is still held. Only a no-follow, hash-pinned snapshot
    # may produce an entry, never an elapsed time or an unverified filename.
    target = pending.prefix / 'drive_c' / ZALO_MAIN
    for tick in range(300):
        if stopped.wait(2):
            return
        if tick < 2:
            if not setup_running(pending.prefix):
                continue
        elif tick not in (2, 5, 10, 20) and tick % 30:
            continue
        elif not os.path.lexists(target):
            continue
        try:
            pending.publish()
            return
        except (ValueError, OSError, RuntimeError):
            continue


def install_zalo(prefix, payload, display, auth, home):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    with exclusive_prefix(prefix):
        args = zalo_setup_command(prefix, payload, display, auth, 'interactive')
        pending = PendingZalo(prefix, home)
        stopped = Event()
        with ThreadPoolExecutor(max_workers=1) as pool:
            observer = pool.submit(monitor_setup, pending, stopped)
            try:
                _run_locked(args, direct_zalo=True)
            except subprocess.CalledProcessError as exc:
                failure = exc
            else:
                failure = None
            finally:
                stopped.set()
            observer.result()
        if not pending.handled and os.path.lexists(prefix / 'drive_c' / ZALO_MAIN):
            try:
                pending.publish()
            except (ValueError, OSError, RuntimeError):
                if failure is None:
                    raise ValueError('Chưa tạo đủ lối tắt. Mở Bridge → Zalo → Khôi phục lối tắt.') from None
        if failure is not None:
            raise failure


def choose_zalo_engine(prefix):
    check_zalo_engine()
    with exclusive_prefix(prefix):
        if any(prefix.iterdir()):
            raise ValueError('Không đổi Wine của môi trường Zalo hiện có.')
        if zalo_runtime(prefix):
            return
        marker = prefix.with_suffix('.zalo117')
        fd = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, 'wb') as out:
            out.write(ZALO_SHA.encode())


# Only the pinned Wine 11.7 build in this Zalo QA package.
_ZALO_UI_FONTS = (
    ('tahoma.ttf', 'Regular', '90f1abad4da0ce03da5d2277ee75a9600ce812d37c90eab76e0838ffa7937e55'),
    ('tahomabd.ttf', 'Bold', '508a2acc88cd6abdd399ae79c9965db43fba75a46bb115117b55d2be2272d889'),
)


def _trusted_font(path):
    if path.resolve(strict=True) != path or not path.is_file() or not 0 < path.stat().st_size < 4194304:
        return False
    for part in (path, *path.parents):
        info = part.stat()
        if info.st_uid or info.st_mode & 0o022:
            return False
    return True


def _zalo_font_mounts():
    # On different or missing distro fonts keep the stock renderer for both weights.
    mounts = []
    try:
        for name, style, digest in _ZALO_UI_FONTS:
            rel = 'share/wine/fonts/' + name
            original = ZALO_ENGINE / rel
            source = VI_DIR / ('LiberationSans-' + style + '.ttf')
            if not _trusted_font(original) or not _trusted_font(source):
                return []
            if hashlib.sha256(original.read_bytes()).hexdigest() != digest:
                return []
            description = subprocess.check_output(
                ['/usr/bin/fc-query', '--format=%{family}|%{charset}', str(source)],
                env={'PATH': '/usr/bin:/bin', 'HOME': '/nonexistent', 'LC_ALL': 'C'},
                timeout=4, text=True, stderr=subprocess.DEVNULL)
            family, charset = description.split('|')
            if 'Liberation Sans' not in family.split(','):
                return []
            missing = set(range(0x1EA0, 0x1EFA))
            for part in charset.split():
                low, _, high = part.partition('-')
                missing.difference_update(range(max(int(low, 16), 0x1EA0),
                                                min(int(high or low, 16) + 1, 0x1EFA)))
            if missing:
                return []
            mounts.extend(['--ro-bind', str(source), '/opt/wine-devel/' + rel])
    except (OSError, ValueError, subprocess.SubprocessError):
        return []
    return mounts


def _with_zalo_ui_fonts(args, prefix):
    if (prefix.name != office.ZALO_SETUP or args[-2:] != [
            '/opt/wine-devel/bin/wine', '/home/user/prefix/drive_c/' + ZALO_MAIN]):
        return args
    bridge_policy.guard_offline(args)
    at = args.index('--proc')
    if (args.count('--proc') != 1 or args.count('/opt/wine-devel') != 1
            or args[args.index('--bind') + 1] != str(prefix)
            or any(a.startswith('/opt/wine-devel/share/wine/fonts') for a in args)
            or not any(args[i:i+3] == ['--ro-bind', str(ZALO_ENGINE), '/opt/wine-devel']
                       for i in range(at-2))):
        raise ValueError('Không xác minh được đường dẫn phông của Zalo.')
    return args[:at] + _zalo_font_mounts() + args[at:]


def _with_zalo_cpu(args, prefix):
    if (prefix.name != office.ZALO_SETUP or args[-2:] != [
            '/opt/wine-devel/bin/wine', '/home/user/prefix/drive_c/' + ZALO_MAIN]):
        return args
    bridge_policy.guard_offline(args)
    if args.count('--proc') != 1 or any(p == '/sys' or p.startswith('/sys/') for p in args):
        raise ValueError('Không xác minh được ánh xạ CPU cho Zalo.')
    # Wine needs this one list to populate the volatile CentralProcessor keys.
    online = '/sys/devices/system/cpu/online'
    at = args.index('--proc')
    return args[:at] + ['--ro-bind', online, online] + args[at:]


def _zalo_zone():
    # Use only the system selection in the already read-only /usr tree, never inherited TZ.
    try:
        selected = Path('/etc/localtime').resolve(strict=True)
        if selected == Path('/etc/localtime'):
            name = None
        else:
            name = selected.relative_to('/usr/share/zoneinfo').as_posix()
            if (not re.fullmatch(r'[A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+)*', name)
                    or name.split('/')[0] in ('posix', 'right', 'localtime', 'posixrules')):
                return []
        for part in (selected, *selected.parents):
            info = part.stat()
            if info.st_uid or info.st_mode & 0o022:
                return []
        if not stat.S_ISREG(selected.stat().st_mode) or not 44 <= selected.stat().st_size <= 1048576:
            return []
        with selected.open('rb') as stream:
            if stream.read(4) != b'TZif':
                return []
        if name is None:
            return ['--ro-bind', '/etc/localtime', '/etc/localtime']
        return ['--symlink', str(selected), '/etc/localtime', '--setenv', 'TZ', name]
    except (OSError, RuntimeError, ValueError):
        return []


def _with_zalo_zone(args, prefix):
    if (prefix.name != office.ZALO_SETUP or args[-2:] != [
            '/opt/wine-devel/bin/wine', '/home/user/prefix/drive_c/' + ZALO_MAIN]):
        return args
    bridge_policy.guard_offline(args)
    at = args.index('--proc')
    if ('TZ' in args or '/etc/localtime' in args or args.count('--proc') != 1
            or not any(args[i:i+3] == ['--ro-bind', '/usr', '/usr'] for i in range(at-2))):
        raise ValueError('Không xác minh được cấu hình múi giờ.')
    return args[:at] + _zalo_zone() + args[at:]


def adapt_zalo(args):
    """Preserve all bwrap flags and use the matching wineserver for every operation."""
    opt = '/opt/wine-devel'
    i = args.index('--proc')
    result = args[:i] + ['--ro-bind', str(ZALO_ENGINE), opt,
                         '--setenv', 'PATH', opt + '/bin:/usr/bin:/bin',
                         '--setenv', 'LIBGL_ALWAYS_SOFTWARE', '1'] + args[i:]
    for index, value in enumerate(result):
        if value in ('/usr/bin/wine', '/usr/lib/wine/wine64'):
            result[index] = opt + '/bin/wine'
        elif value in (BOOT, WAIT_RUN, ZALO_RUN, WINE117):
            result[index] = value.replace('/usr/lib/wine/wineserver64', opt + '/bin/wineserver')
    return result


def zalo_setup_command(prefix, payload, display, auth, mode):
    if prefix.name != office.ZALO_SETUP:
        raise ValueError('Sai môi trường cài Zalo.')
    require_zalo_engine(prefix)
    check_zalo_sibling(prefix)
    if detected_launcher(prefix) is not None or os.path.lexists(prefix / 'drive_c' / ZALO_MAIN):
        raise ValueError('Đã có Zalo. Chưa chạy lại bộ cài. Hãy dùng lối tắt Zalo.')
    with payload.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != office.ZALO_SETUP:
            raise ValueError('Bộ cài Zalo đã thay đổi.')
    args = command('EXE', prefix, payload, display, auth)
    if mode == 'install-only':
        args.append('/S')
    # A child started by Setup inherits Wine's virtual desktop. Leave
    # window management to Cinnamon, as on subsequent shortcut launches.
    elif mode != 'interactive':
        raise ValueError('Chưa chọn cách cài Zalo.')
    return args


def copy_pending_zalo(prefix, target):
    """Wine may still write to drive_c. Never follow any directory or file links."""
    if prefix.name != office.ZALO_SETUP:
        raise ValueError('Sai bộ cài Zalo.')
    from contextlib import ExitStack
    with ExitStack() as stack:
        directory = None
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        for part in (prefix, 'drive_c', *Path(ZALO_MAIN).parts[:-1]):
            directory = os.open(part, flags, dir_fd=directory)
            stack.callback(os.close, directory)
        fd = os.open('Zalo.exe', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        src = stack.enter_context(os.fdopen(fd, 'rb'))
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid()
                or not 64 <= info.st_size <= 512 * 1024 * 1024):
            raise ValueError('Tệp Zalo chưa sẵn sàng.')
        sha = hashlib.sha256()
        size = 0
        with target.open('xb') as out:
            while block := src.read(1024 * 1024):
                size += len(block)
                if size > info.st_size:
                    raise ValueError('Zalo đang thay đổi.')
                sha.update(block)
                out.write(block)
        if size != info.st_size or sha.hexdigest() != ZALO_SHA:
            raise ValueError('Chưa khớp mã SHA-256 của Zalo.')


class PendingZalo:
    """Publish only a pinned launcher. Do not infer that the installer has exited."""
    def __init__(self, prefix, home):
        self.prefix = prefix
        self.home = home
        self.handled = False

    def __call__(self):
        return self.publish()

    def publish(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            snapshot = Path(tmp) / 'Zalo.exe'
            copy_pending_zalo(self.prefix, snapshot)
            icon = extract_icon(snapshot, self.home, ZALO_SHA)
        name, entry = entry_data(self.prefix.name, ZALO_MAIN, ZALO_SHA, icon)
        reports = []
        for folder, label, is_desktop in (
                (self.home / '.local/share/applications', 'Start', False),
                (desktop_dir(self.home), 'Màn hình', True)):
            if folder is None:
                reports.append(label + ' chưa xác định được thư mục')
                continue
            try:
                write_entry(folder, name, entry, is_desktop)
                reports.append(label + ' đã tạo')
            except FileExistsError:
                reports.append(label + ' đã có tệp, giữ nguyên')
        self.handled = True
        return '\n'.join(reports)


ZALO_RUN = """import subprocess, sys, time
started = time.monotonic()
# Electron can fail in uv_pipe_open when the caller collects output via a pipe.
rc = subprocess.call(sys.argv[1:], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
wait = subprocess.call(['/usr/lib/wine/wineserver64', '-w'])
sys.exit(rc or wait or (1 if time.monotonic() - started < 4 else 0))
"""


def confirm_installed(dialog, relative, arch, digest, notices, *, reading=False):
    return dialog(f'Mở ứng dụng {relative} ({arch})?\nSHA-256: {digest}\n' + ''.join(notices) +
                  bridge_policy.OFFLINE + '\nChưa xác minh chữ ký. Chạy ngoại tuyến, dùng chung màn hình X11. '
                  'Chỉ mở nếu tin cậy.', True, **({'reading': True} if reading else {}))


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
    args.extend(['--chdir', guest_path.rsplit('/', 1)[0]])
    if prefix.name == office.CRM.sha256:
        if (relative, arch, digest) != (office.CRM_MAIN, 'x86', office.CRM_MAIN_SHA256):
            raise ValueError('Tệp CRM đã thay đổi. Kiểm tra bộ cài trước khi mở.')
        args = mono_command(prefix, args, guest_path)
    elif prefix.name == office.MSI.sha256 and relative == office.HTKK_MAIN:
        if digest != office.HTKK_MAIN_SHA256 or arch != 'x86':
            raise ValueError('Tệp HTKK không còn khớp với bộ cài đã xác minh.')
        explorer = prefix / 'drive_c/windows/explorer.exe'
        if explorer.resolve(strict=True) != explorer or not explorer.is_file():
            raise ValueError('Thiếu Wine Explorer trong môi trường HTKK.')
        if notices is not None:
            notices[:] = ['HTKK 5.8.6 với Wine Mono 11.0.0 và màn hình Wine riêng. '
                          'Yêu cầu Wine 11.7. Chỉ thử với dữ liệu giả. '
                          'Chưa kiểm tra nghiệp vụ hoặc toàn bộ thư viện.\n']
        args = mono_command(prefix, args, r'C:\windows\explorer.exe',
                            '/desktop=NV23,1024x700', r'.\HTKK.exe')
    elif prefix.name == office.ITAX.sha256 and relative == office.ITAX_MAIN:
        if digest != office.ITAX_MAIN_SHA256 or arch != 'x86':
            raise ValueError('Bản iTax Viewer đã thay đổi. Chưa chạy Java.')
        office.check_itax_java(path.parent)
        if office_runtime.xml_enabled(prefix):
            check_zalo_engine()
            args = office_runtime.xml_command(prefix, args, ZALO_ENGINE)
            if notices is not None:
                notices.append('iTaxViewer 2.9.3 chưa ký. Java 8u112, Gecko và bộ MSXML3 x86 riêng. '
                               'Dùng PageUp/PageDown để cuộn. Chế độ đọc thử chặn nhấp và chọn chữ '
                               'trong vùng tài liệu khi nhận diện được cửa sổ ở tỉ lệ 100%. '
                               'Nhấn phím như Shift sau khi nhấp vào tài liệu có thể làm ứng dụng thoát. '
                               'Chỉ dùng XML giả. Không ký hoặc nộp. Chờ nếu bảng còn trắng.\n')
            args += ['/usr/bin/python3', '-I', '-S', '-c', WINE117, '/usr/bin/wine',
                     r'jre\bin\java.exe', '-Dorg.eclipse.swt.browser.IEVersion=11001', '-jar', 'itaxviewer.jar']
            return args, relative, arch
        if notices is not None:
            notices.append('Bản thử iTax Viewer không ký. Mở trên màn hình riêng của Wine.\n'
                           'Java 8u112 đi kèm. Có thể trắng tài liệu hoặc thoát khi in.\n'
                           'jre/bin/java.exe -jar itaxviewer.jar\n'
                           'SHA-256 Java: ' + office.ITAX_JAVA['jre/bin/java.exe'] + '\n'
                           'SHA-256 JAR: ' + office.ITAX_JAVA['itaxviewer.jar'] + '\n'
                           'Chỉ thử với tệp giả. Chưa kiểm tra toàn bộ thư viện và chứng thư.\n')
        # Don't search the application directory for the Wine desktop process.
        explorer = prefix / 'drive_c/windows/explorer.exe'
        if explorer.resolve(strict=True) != explorer or not explorer.is_file():
            raise ValueError('Không tìm thấy Wine Explorer trong môi trường iTax Viewer.')
        args += wine_command(r'C:\windows\explorer.exe', '/desktop=NV23,1024x700',
                             r'jre\bin\java.exe', '-jar', 'itaxviewer.jar')
    elif path.name.lower() == 'zalo.exe':
        # Keep the namespace alive if the initial launcher hands off to a child.
        args += ['/usr/bin/python3', '-I', '-S', '-c', ZALO_RUN,
                 '/usr/bin/wine', guest_path]
        if zalo_runtime(prefix):
            if (relative, arch, digest) != (ZALO_MAIN, 'x86', ZALO_SHA):
                raise ValueError('Bản Zalo đã thay đổi. Cần kiểm tra lại trước khi mở.')
            if notices is not None:
                notices.append('Thử nghiệm Zalo PC với Wine 11.7 riêng và GDI.\n')
        else:
            args.append('--disable-gpu')
    else:
        args += wine_command(guest_path)
    return args, relative, arch


def select_export(names):
    from gi.repository import Gtk
    window = Gtk.Dialog(title='Chọn XML thử nghiệm từ HTKK')
    window.add_button('Hủy', Gtk.ResponseType.CANCEL)
    ok = window.add_button('Kiểm tra tệp', Gtk.ResponseType.OK)
    window.set_default_response(Gtk.ResponseType.CANCEL)
    box = window.get_content_area()
    box.set_border_width(18)
    box.set_spacing(10)
    box.add(Gtk.Label(label='Chỉ dùng mẫu giả đã xuất ở gốc ổ C của HTKK.\nKhông ký hoặc nộp hồ sơ.'))
    combo = Gtk.ComboBoxText()
    for name in names:
        combo.append_text(name)
    ok.set_sensitive(False)
    combo.connect('changed', lambda item: ok.set_sensitive(item.get_active() >= 0))
    box.add(combo)
    window.show_all()
    try:
        return combo.get_active_text() if window.run() == Gtk.ResponseType.OK else None
    finally:
        window.destroy()


def request_export(home, uid, dialog):
    source = prepare_prefix(home, office.MSI.sha256, uid, create=False)
    with exclusive_prefix(source):
        choices = office_runtime.export_choices(source)
    if not choices:
        raise ValueError('Hãy xuất mẫu XML giả vào gốc ổ C trong HTKK, tối đa 1 MiB, rồi thoát HTKK.')
    name = select_export(sorted(choices))
    if not name:
        return None
    if name not in choices:
        raise ValueError('Chọn lại tệp từ HTKK.')
    with exclusive_prefix(source):
        data = office_runtime.read_export(source, name, choices[name])
    if dialog(f'Chia sẻ một bản sao chỉ đọc của {name} ({len(data)} byte) với iTaxViewer?\n'
              f'SHA-256: {hashlib.sha256(data).hexdigest()}\n'
              'Trong iTaxViewer, chọn Mở → C:\\NVXML\\mau.xml. Bản sao tạm được dọn khi thoát. '
              'Ứng dụng vẫn có thể lưu thông tin trong môi trường riêng. Chỉ dùng dữ liệu giả.', True):
        return data
    return None


def open_shortcut(home, uid, key, encoded, expected, display, auth, dialog, *, audio=False, options=None):
    """A slow digest must not look like an ignored click. Confirm on the GTK thread."""
    if audio and (key, encoded, expected) != (office.ZALO_SETUP, ZALO_MAIN.encode().hex(), ZALO_SHA):
        raise ValueError('Âm thanh chỉ dành cho Zalo PC 26.11.12.')
    notices = []

    def verify():
        private_authority(home, auth, uid)
        prefix = prepare_prefix(home, key, uid, create=False)
        if key == office.ZALO_SETUP:
            with exclusive_prefix(prefix):
                result = installed_command(prefix, encoded, expected, display, auth, notices=notices)
                if Path(result[1]).name.lower() == 'zalo.exe':
                    require_zalo_engine(prefix)
                return result
        return installed_command(prefix, encoded, expected, display, auth, notices=notices)

    try:
        checked, relative, arch = with_progress('Đang kiểm tra ứng dụng và mã SHA-256…\nChưa chạy tệp.', verify)
    except PrefixBusy:
        if audio:
            raise PrefixBusy('Bridge đang bận. Nếu thấy Zalo, hãy lưu và thoát bằng Ctrl+Q. Đợi phiên cũ kết thúc rồi thử lại.') from None
        if (key, encoded, expected) == (office.ZALO_SETUP, ZALO_MAIN.encode().hex(), ZALO_SHA):
            import zalo_focus
            prefix = prepare_prefix(home, key, uid, create=False)
            if zalo_runtime(prefix) and zalo_focus.existing(prefix, encoded, expected, activate=True):
                return
        raise
    if (key, relative, arch, expected) == (office.ZALO_SETUP, ZALO_MAIN, 'x86', ZALO_SHA):
        prefix = prepare_prefix(home, key, uid, create=False)
        require_zalo_engine(prefix)
        import zalo_focus
        if audio:
            try:
                pulse_socket()
            except OSError:
                raise ValueError('Không tìm thấy dịch vụ âm thanh của phiên này.') from None
        previous = saved_zalo_access(prefix.parent)
        access = choose_zalo_access() if previous is None else ZaloAccess(previous, previous)
        if access is None:
            return
        extra = {}
        capture = False
        if options is not None:
            selected = options(home, audio)
            if selected is None:
                return
            audio, folder, camera, capture = selected
            extra['session'] = (folder, camera)
        elif audio:
            network = ('Phiên này sẽ dùng mạng, gồm cả mạng nội bộ.' if access.online else 'Chế độ ngoại tuyến.')
            if not dialog('Mở Zalo với âm thanh cho lần chạy này?\n' + network + '\n' +
                          'Zalo và các tiến trình con có thể phát, ghi từ micrô, thu âm thanh '
                          'hệ thống và điều khiển dịch vụ âm thanh trong suốt phiên, kể cả khi '
                          'thu nhỏ. Thoát bằng Ctrl+Q để kết thúc phiên. Chưa hỗ trợ camera.', True):
                return

        def launch():
            with exclusive_prefix(prefix):
                private_authority(home, auth, uid)
                require_zalo_engine(prefix)
                cmd, path, cpu = installed_command(prefix, encoded, expected, display, auth)
                if (path, cpu, expected) != (ZALO_MAIN, 'x86', ZALO_SHA):
                    raise ValueError('Ứng dụng đã thay đổi.')
                _run_locked(cmd, direct_zalo=True, audio=audio, network=access, **extra)

        with capture_shortcut(capture):
            with_progress(ZALO_SESSION, launch, background=True, delayed=True,
                          visible=lambda: zalo_focus.existing(prefix, encoded, expected))
        return
    if (key in office.MANAGED and (relative, expected) == office.MANAGED[key][1:] and arch == 'x86'):
        if not dialog('Mở ' + office.MANAGED[key][0] + ' ngoại tuyến?\n'
                      'Bản thử nghiệm dùng chung màn hình X11. Chỉ dùng dữ liệu giả.', True):
            return
        prefix = prepare_prefix(home, key, uid, create=False)
        with exclusive_prefix(prefix):
            args, _, _ = verify()
            _run_locked(args)
        return
    viewer = (key, relative, arch, expected) == (office.ITAX.sha256, office.ITAX_MAIN, 'x86', office.ITAX_MAIN_SHA256)
    xml = viewer and '-Dorg.eclipse.swt.browser.IEVersion=11001' in checked
    choice = confirm_installed(dialog, relative, arch, expected, notices, reading=xml)
    if not choice:
        return
    if viewer:
        prefix = prepare_prefix(home, key, uid, create=False)
        if office_runtime.xml_enabled(prefix) != xml:
            raise ValueError('Môi trường XML đã thay đổi. Chưa mở ứng dụng.')
        if xml:
            import tempfile
            transfer = choice in ('export', 'print')
            data = request_export(home, uid, dialog) if transfer else None
            if transfer and data is None:
                return
            if choice == 'print':
                import itax_print
                if any(not os.access('/usr/bin/' + tool, os.X_OK) for tool in ('prlimit', 'pdfinfo', 'pdftoppm')):
                    raise ValueError('Cần util-linux và poppler-utils để xem bản in. Có thể mở lại và bỏ chọn PDF.')

            def needs_html32():
                with exclusive_prefix(prefix):
                    return not office_runtime.html32_ready(prefix)

            repair = with_progress('Đang kiểm tra bộ hiển thị tờ khai…', needs_html32)
            if repair and not dialog(
                    'Sửa hiển thị trang trắng cho riêng iTaxViewer?\n'
                    'Bridge sẽ sao lưu ba tệp registry Wine vào thư mục riêng có đuôi .before-html32, '
                    'sau đó đăng ký lại MSHTML 32-bit có sẵn của Wine 11.7. '
                    'Không tải thêm và không tự khôi phục. Chọn Hủy để giữ nguyên và dừng.', True):
                return

            def open_xml():
                import select
                with exclusive_prefix(prefix), ExitStack() as stack:
                    args, _, _ = verify()
                    if not office_runtime.xml_enabled(prefix) or '-Dorg.eclipse.swt.browser.IEVersion=11001' not in args:
                        raise ValueError('Môi trường XML đã thay đổi. Chưa mở ứng dụng.')
                    if data is not None:
                        temp = stack.enter_context(tempfile.TemporaryDirectory(dir='/dev/shm'))
                        args = office_runtime.attach_export(prefix, args, Path(temp), data)
                    ensure_html32(prefix, display, auth, repair=repair)
                    helper = '/usr/lib/novira-windows-bridge/itax_pager.py'
                    pager_cmd = ['/usr/bin/python3', '-IB', helper]
                    if choice == 'read' or transfer:
                        pager_cmd.append('--read')
                    job = None
                    if choice == 'print':
                        job = itax_print.PrintJob(prefix)
                        stack.enter_context(job.watch())
                    with subprocess.Popen(pager_cmd, stdin=subprocess.PIPE,
                                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as pager:
                        try:
                            if (not select.select([pager.stdout], [], [], 20)[0]
                                    or pager.stdout.readline(32) != b'PAGER_READY\n'):
                                raise ValueError('Không khởi tạo được phím cuộn iTaxViewer trên X11.')
                            _run_locked(args, xml_viewer=True)
                        finally:
                            pager.stdin.close()
                    return job
            job = with_progress('Đang mở iTaxViewer…', open_xml, background=True, delayed=True)
            if choice == 'print':
                if not job.error and not job.seen:
                    dialog('iTaxViewer đã đóng. Chưa thấy bản in mới nên chưa lưu PDF.\n'
                           'Để tạo PDF, mở lại XML, bấm In một lần rồi chờ in xong trước khi đóng.')
                    return
                pages = with_progress('Đang tạo bản xem trước…', itax_print.render, job.result())
                if itax_print.offer(pages, home):
                    dialog('Đã lưu bản in dạng ảnh trong thư mục NOVIRA-PDF của bạn.')
            return
    args, _, _ = with_progress('Đang kiểm tra lại tệp đã xác nhận…', verify)
    execute(args)


def choose_file(Gtk, drive=None, title=None, *, dll=False):
    window = Gtk.FileChooserDialog(title=title or ('Chọn ứng dụng đã cài' if drive else 'Chọn EXE hoặc MSI'),
                                   action=Gtk.FileChooserAction.OPEN)
    window.add_buttons('Hủy', Gtk.ResponseType.CANCEL, 'Chọn', Gtk.ResponseType.OK)
    window.set_local_only(True)
    if drive:
        window.set_current_folder(str(drive))
    filt = Gtk.FileFilter()
    filt.set_name('DLL' if dll else 'EXE' if drive else 'EXE, MSI')
    filt.add_pattern('*.[dD][lL][lL]' if dll else '*.[eE][xX][eE]')
    if not drive and not dll:
        filt.add_pattern('*.[mM][sS][iI]')
    window.add_filter(filt)
    name = window.get_filename() if window.run() == Gtk.ResponseType.OK else None
    window.destroy()
    return Path(name) if name else None


def runtime_picker(Gtk):
    window = Gtk.Dialog(title='Thư viện Windows')
    window.add_button('Đóng', Gtk.ResponseType.CANCEL)
    window.add_button('Kiểm tra DLL…', 80)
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
        response = window.run()
        if response == 80:
            window.hide()
            verify_private_dialog(Gtk)
        if response == Gtk.ResponseType.OK:
            return CATALOG[combo.get_active()]
    finally:
        window.destroy()


def verify_private_dialog(Gtk):
    selected = choose_file(Gtk, title='Chọn msxml3.dll hoặc oleaut32.dll x86 để kiểm tra', dll=True)
    if selected is None:
        return
    if selected.name == office_runtime.MSXML.name:
        office_runtime.validate_local(office.ITAX.sha256, selected.parent)
        report = ('Hai tệp MSXML3 x86 khớp SHA-256. Mở bộ cài iTaxViewer 2.9.3 '
                  'và chọn thư mục này nếu bạn có quyền sử dụng chúng.')
    elif selected.name == office_runtime.OLE.name:
        office_runtime.validate_local(office.ULTRA.sha256, selected.parent)
        report = ('OLEAUT32 x86 khớp SHA-256. UltraViewer 6.6.133 còn lỗi mở hai cửa sổ. '
                  'Chưa cho phép cài thư viện này.')
    else:
        raise ValueError('Chọn đúng msxml3.dll hoặc oleaut32.dll x86.')
    notice = Gtk.MessageDialog(text='Chưa cài hay đăng ký DLL')
    notice.add_button('Đóng', Gtk.ResponseType.CLOSE)
    notice.format_secondary_text(report)
    try:
        notice.run()
    finally:
        notice.destroy()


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
    if isinstance(exc, (PrefixBusy, itax_pager.DocumentEventError)):
        return str(exc)
    if isinstance(exc, subprocess.CalledProcessError):
        if exc.returncode == 117 and isinstance(exc.cmd, list) and WINE117 in exc.cmd:
            return 'Thử nghiệm HTKK với Wine Mono chỉ dành cho Wine 11.7. Kiểm tra phiên bản Wine.'
        if (isinstance(exc.cmd, list) and '/tmp/setup.exe' in exc.cmd
                and any(Path(item).name == office.ZALO_SETUP for item in exc.cmd if isinstance(item, str))):
            return ('Bộ cài hoặc phiên Zalo đã dừng (mã %d). Chưa xác nhận cài xong. '
                    'Hãy kiểm tra Start hoặc mở Bridge → Zalo → Khôi phục lối tắt. '
                    'Không cài đè.' % exc.returncode)
        return ('Tiến trình đã dừng hoặc bị hủy (mã %d). '
                'Kiểm tra trạng thái ứng dụng trước khi thử lại.' % exc.returncode)
    if isinstance(exc, OSError):
        return 'Không truy cập được tệp hoặc tài nguyên hệ thống. Kiểm tra quyền và dung lượng trống.'
    return 'Không thể chạy ứng dụng.\n' + str(exc)


BASIC_INSTALL = object()


def request_dependency(home, key, scratch, message, dialog, Gtk=None, before_fetch=None):
    """One explicit choice. Never turn a cache failure into permission to download."""
    import threading
    resource = runtime_fetch.profile(key)
    pin = resource.pin
    admin = os.path.lexists(MONO_CACHE / pin.name)
    download = not admin and not runtime_fetch.cached(home, key)
    source = ('Kho ngoại tuyến của quản trị viên' if admin else
              'Bản lưu cá nhân, sẽ kiểm tra lại' if not download else
              f'Chỉ Bridge tải và lưu {pin.size / 1048576:.1f} MiB từ\n{resource.url}')
    summary = (message + f'\n{pin.name} · {source}\nSHA-256 {pin.sha256}\n'
               'Thư viện được cài riêng trước ứng dụng. Wine và bộ cài không được cấp Internet. '
               'Dùng chung X11. Chỉ thử với dữ liệu giả.')
    if Gtk is not None and before_fetch is not None and key == office.ITAX.sha256:
        choice = dialog(summary, True, library=download, basic=True)
        if choice is BASIC_INSTALL:
            return BASIC_INSTALL
    else:
        choice = (dialog(summary, True, library=True) if download and Gtk is not None else
                  dialog(summary, True))
    if not choice:
        return None
    if before_fetch is not None and not before_fetch():
        return None
    check_zalo_engine()
    local = None
    if choice == 'local':
        local = choose_file(Gtk, title='Chọn bản ngoại tuyến ' + pin.name)
        if not local:
            return None
        if local.name != pin.name:
            raise ValueError('Hãy chọn đúng ' + pin.name)
    if admin or local:
        def copy():
            src = verified_cache(pin) if admin else local
            target = Path(scratch) / pin.name
            with target.open('xb') as dest:
                office.check_file(src.parent, pin, dest)
            return target
        return with_progress('Đang xác minh thư viện ngoại tuyến…', copy)
    cancelled = threading.Event()
    kwargs = {'cancel_download': cancelled} if download else {}
    result = with_progress('Đang tải và kiểm tra thư viện từ WineHQ…' if download else
                           'Đang xác minh thư viện đã lưu…', runtime_fetch.stage,
                           home, key, scratch, download, cancelled, **kwargs)
    return None if cancelled.is_set() else result


def offer_managed(key, home, uid, display, auth, path, payload, tmp, dialog, Gtk=None):
    from contextlib import nullcontext
    name, relative, digest = office.MANAGED[key]
    folder = home / '.local/share/novira/bridge' / key
    if os.path.lexists(folder):
        prefix = prepare_prefix(home, key, uid, create=False)
        with exclusive_prefix(prefix):
            if not managed_engine(prefix) or not detected_launcher(prefix):
                raise ValueError('Đã có môi trường cũ hoặc cài dở. Kiểm tra và sao lưu trước khi thử lại. '
                                 'Bridge không cài đè hoặc đổi Wine.')
            verify_htkk_mono(prefix)
        if dialog(name + ' đã có. Kiểm tra và bổ sung lối tắt bị thiếu?', True):
            with exclusive_prefix(prefix):
                main = detected_launcher(prefix)
                if not main:
                    raise ValueError('Ứng dụng đã thay đổi.')
                add_start_entry(prefix, main, home, dialog, installer=payload)
        return
    if not ZALO_ENGINE.is_dir():
        raise ValueError('Cần môi trường Wine 11.7 của NOVIRA. Chưa tải hoặc cài thư viện.')
    extra = ('Cần SQL Server. Bản DEMO có thể không đăng nhập được ngoại tuyến.'
             if key == office.CRM.sha256 else
             'Chỉ dùng HTKK.msi và Data1.cab đã đối chiếu. Không chạy trình tải.')
    source = request_dependency(home, key, tmp,
                                f'Cài {name} (x86) từ {path.name}?\n'
                                f'Tệp cục bộ, chưa xác minh chữ ký. SHA-256 {key}\n'
                                'Thử Wine Mono 11.0.0 cho .NET 3.5, Wine 11.7 và Liberation Sans. '
                                'Tạo lối tắt khi đã xác minh ứng dụng. ' + extra, dialog, Gtk)
    if source is None:
        return
    private_authority(home, auth, uid)
    stage = office.stage_pair(path, key, tmp) if key == office.MSI.sha256 else nullcontext(payload)
    with stage as msi:
        prefix = prepare_prefix(home, key, uid)
        remember_name(prefix, name)
        with_progress(PREPARING, prepare_managed, prefix, display, auth, source)
        main = with_progress('Đang chờ bộ cài hoàn tất…', managed_install, prefix, msi, display, auth,
                             background=True, delayed=True)
    with exclusive_prefix(prefix):
        if installed_file(prefix, main) != (relative, 'x86', digest):
            raise ValueError('Ứng dụng đã thay đổi. Chưa tạo lối tắt.')
        add_start_entry(prefix, main, home, dialog, installer=payload)


def ensure_html32(prefix, display, auth, *, repair=False, fresh=False):
    """Under the prefix lock only. Registration never implies a successful render."""
    if office_runtime.html32_ready(prefix):
        return
    if not (fresh or repair):
        raise ValueError('Cấu hình HTML đã thay đổi. Hãy kiểm tra trước khi mở lại iTaxViewer.')
    command = office_runtime.html32_command(prefix, runner(prefix, display, auth), ZALO_ENGINE)
    if not fresh:
        office_runtime.backup_html_registry(prefix)
    try:
        _run_locked(command + ['/usr/bin/python3', '-I', '-S', '-c', WINE117, '/usr/bin/wine',
                               r'C:\windows\syswow64\regsvr32.exe', '/s', r'C:\windows\syswow64\mshtml.dll'])
        if not office_runtime.html32_ready(prefix):
            raise ValueError('MSHTML 32-bit chưa sẵn sàng.')
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        detail = ('Giữ nguyên môi trường cài dở để kiểm tra.' if fresh else
                  'Giữ bản sao .before-html32 để kiểm tra. Chưa tự khôi phục.')
        raise ValueError('Chưa xác minh được đăng ký HTML 32-bit. ' + detail) from exc


def prepare_xml(prefix, display, auth, source, kit):
    """Fresh private iTaxViewer prefix only. No changes to legacy installations."""
    pin = runtime_fetch.GECKO.pin
    folder = office_runtime.private_xml(prefix)
    if source.name != pin.name:
        raise ValueError('Sai tệp Gecko.')
    check_zalo_engine()
    office.check_file(source.parent, pin)
    with exclusive_prefix(prefix):
        if any(prefix.iterdir()) or os.path.lexists(folder):
            raise ValueError('Đã có dữ liệu iTaxViewer. Không cài đè.')
        folder.mkdir(mode=0o700)
        office_runtime.validate_local(prefix.name, kit, folder)
    prepare_vietnamese(prefix, prefix.name, display, auth)
    with exclusive_prefix(prefix):
        if not office_runtime.xml_enabled(prefix) or not ready(prefix):
            raise ValueError('Môi trường iTaxViewer đã thay đổi. Dừng cài đặt.')
        office.check_file(source.parent, pin)
        office_runtime.check_gecko_slot(prefix, ZALO_ENGINE)
        target = '/tmp/' + pin.name
        args = runner(prefix, display, auth) + ['--ro-bind', str(source), target, '--chdir', '/tmp']
        _run_locked(args + ['/usr/bin/python3', '-I', '-S', '-c', WINE117, '/usr/bin/wine',
                            r'C:\windows\syswow64\msiexec.exe', '/i', target, '/qn', '/norestart'])
        office.check_file(prefix, runtime_fetch.XUL)
        _run_locked(runner(prefix, display, auth) + wine_command(
            'reg.exe', 'add', r'HKCU\Software\Wine\Direct3D', '/v', 'renderer', '/d', 'gdi', '/f'))
        ensure_html32(prefix, display, auth, fresh=True)


def install_xml(prefix, payload, display, auth):
    with exclusive_prefix(prefix):
        if (not office_runtime.xml_enabled(prefix) or not ready(prefix)
                or os.path.lexists(prefix / 'drive_c' / office.ITAX_MAIN)):
            raise ValueError('Không cài đè iTaxViewer.')
        office.check_file(prefix, runtime_fetch.XUL)
        office.check_file(payload.parent, office.FilePin(payload.name, office.ITAX.size, prefix.name))
        _run_locked(command('EXE', prefix, payload, display, auth))
        main = detected_launcher(prefix)
        if not main:
            raise ValueError('Chưa xác minh được iTaxViewer sau cài. Không tạo lối tắt.')
        office.check_itax_java(main.parent)
        return main


def offer_xml(Gtk, home, uid, display, auth, path, payload, tmp, dialog):
    key = office.ITAX.sha256
    prefix = home / '.local/share/novira/bridge' / key
    if os.path.lexists(prefix) or os.path.lexists(office_runtime.private_xml(prefix)):
        raise ValueError('Đã có môi trường iTaxViewer hoặc cài dở. Mở bằng lối tắt nếu đã cài. '
                         'Giữ dữ liệu và kiểm tra bản cũ trước khi thử lại.')
    kit = Path(tmp) / 'xml'
    def select():
        chooser = Gtk.FileChooserDialog(title='Chọn thư mục chứa msxml3.dll và msxml3r.dll x86',
                                        action=Gtk.FileChooserAction.SELECT_FOLDER)
        chooser.set_local_only(True)
        chooser.add_buttons('Hủy', Gtk.ResponseType.CANCEL, 'Chọn', Gtk.ResponseType.OK)
        try:
            if chooser.run() != Gtk.ResponseType.OK or not chooser.get_filename():
                return False
            folder = Path(chooser.get_filename())
        finally:
            chooser.destroy()
        kit.mkdir(mode=0o700)
        try:
            office_runtime.validate_local(key, folder, kit)
        except (ValueError, OSError) as exc:
            raise ValueError('Cần đúng msxml3.dll x86 KB976932 và msxml3r.dll x86 26100. '
                             'Chưa tải hoặc chạy tệp nào.') from exc
        return True

    source = request_dependency(home, key, tmp,
        f'Cài iTaxViewer 2.9.3 (x86) từ {path.name}?\nTệp chưa ký. SHA-256 {key}\n'
        'Thử với Wine 11.7, Gecko, Liberation Sans và Java 8u112 đi kèm. '
        'Đăng ký MSHTML 32-bit của Wine nếu cần trong môi trường mới này. '
        'Bước tiếp theo chọn thư mục có msxml3.dll và msxml3r.dll x86. '
        'Chỉ chọn khi bạn có quyền dùng hai tệp này. Bridge lưu bản sao riêng cho iTaxViewer. '
        'Không tự tải DLL Microsoft. Chưa hỗ trợ ký hoặc nộp.', dialog, Gtk, select)
    if source is BASIC_INSTALL:
        return BASIC_INSTALL
    if source is None:
        return
    private_authority(home, auth, uid)
    prefix = prepare_prefix(home, key, uid)
    remember_name(prefix, 'iTaxViewer 2.9.3')
    with_progress(PREPARING, prepare_xml, prefix, display, auth, source, kit)
    main = with_progress('Đang chờ bộ cài iTaxViewer…', install_xml, prefix, payload, display, auth,
                         background=True, delayed=True)
    with exclusive_prefix(prefix):
        if not office_runtime.xml_enabled(prefix) or detected_launcher(prefix) != main:
            raise ValueError('iTaxViewer đã thay đổi. Chưa tạo lối tắt.')
        office.check_itax_java(main.parent)
        office.check_file(prefix, runtime_fetch.XUL)
        add_start_entry(prefix, main, home, dialog, installer=payload)


def copy_draft(view, clipboard, composing, *, field=False):
    # Only a deliberate click writes the desktop clipboard. Do not read it, inject
    # keys, infer a recipient, send a message or persist a draft.
    if composing:
        return 'Hãy nhấn cách để hoàn tất chữ đang gõ rồi sao chép lại.'
    buffer = view.get_buffer()
    if buffer.get_char_count() > 8192:
        return 'Chỉ sao chép tối đa 8.192 ký tự mỗi lần.'
    draft = buffer.get_text(*buffer.get_bounds(), False)
    if field:
        # A final Space is often needed to commit the Lotus preedit. Never
        # trim other whitespace or silently paste several fields into a form.
        if not draft.isprintable():
            return 'Ô HTKK chỉ nhận một dòng. Hãy bỏ ký tự xuống dòng hoặc tab.'
        draft = draft.removesuffix(' ')
    if not draft.strip():
        return 'Chưa có nội dung để sao chép.'
    clipboard.set_text(draft, -1)
    return 'Đã sao chép. Giữ cửa sổ này mở, chọn đúng ô rồi nhấn Ctrl+V.'


def draft_window(Gtk):
    """Native input fallback. No hook, access to Wine, phone account or message store."""
    from gi.repository import Gdk
    window = Gtk.Dialog(title='Soạn tiếng Việt cho Zalo và HTKK')
    window.add_button('Đóng và bỏ bản nháp', Gtk.ResponseType.CLOSE)
    copy = window.add_button('Sao chép toàn bộ (Ctrl+Shift+C)', Gtk.ResponseType.APPLY)
    accelerators = Gtk.AccelGroup()
    window.add_accel_group(accelerators)
    key, mods = Gtk.accelerator_parse('<Control><Shift>c')
    copy.add_accelerator('clicked', accelerators, key, mods, Gtk.AccelFlags.VISIBLE)
    box = window.get_content_area()
    box.set_spacing(8)
    box.set_border_width(12)
    box.add(Gtk.Label(label='Nếu chữ bị đảo hoặc nổi ngoài ô, hãy gõ và kiểm tra ở đây.\n'
                            'Bạn tự chọn ô và dán. Tránh nhập thông tin riêng tư.\n'
                            'Ứng dụng khác có thể đọc hoặc lưu lịch sử bảng nhớ tạm.'))
    scroll = Gtk.ScrolledWindow()
    scroll.set_size_request(520, 165)
    view = Gtk.TextView()
    view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
    view.set_left_margin(8)
    view.set_right_margin(8)
    scroll.add(view)
    box.pack_start(scroll, True, True, 0)
    field = Gtk.CheckButton(label='Một ô HTKK · bỏ một dấu cách cuối khi sao chép')
    box.add(field)
    status = Gtk.Label()
    box.add(status)
    composing = False

    def preedit(_, pending):
        nonlocal composing
        composing = bool(pending)
        copy.set_sensitive(not composing)
        status.set_text('Nhấn cách để hoàn tất chữ đang gõ.' if composing else '')

    view.connect('preedit-changed', preedit)
    view.get_buffer().connect('changed', lambda _: status.set_text(''))
    field.connect('toggled', lambda _: status.set_text(''))
    try:
        window.show_all()
        view.grab_focus()
        while window.run() == Gtk.ResponseType.APPLY:
            status.set_text(copy_draft(view, Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD), composing,
                                       field=field.get_active()))
    finally:
        window.destroy()


def exchange_zalo(Gtk, dialog):
    import pwd
    import zalo_files
    uid = os.geteuid()
    home = Path(pwd.getpwuid(uid).pw_dir)
    try:
        prefix = prepare_prefix(home, office.ZALO_SETUP, uid, create=False)
    except FileNotFoundError:
        raise ValueError('Chưa tìm thấy Zalo. Hãy cài Zalo bằng Bridge trước khi trao đổi tệp.')
    require_zalo_engine(prefix)
    target = prefix / 'drive_c' / ZALO_MAIN
    if installed_file(prefix, target) != (ZALO_MAIN, 'x86', ZALO_SHA):
        raise ValueError('Bản Zalo đã thay đổi. Chưa cho phép trao đổi tệp.')
    zalo_files.manage(Gtk, prefix, home, dialog)
    return 0


def main():
    runtime = False
    manager = False
    audio = sys.argv[1:] == ['--zalo-audio']
    installed = len(sys.argv) == 5 and sys.argv[1] == '--installed'
    if os.geteuid() == 0 or (not installed and len(sys.argv) not in (1, 2)):
        return 2
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk
    import pwd
    import tempfile

    def dialog(message, confirm=False, *, library=False, basic=False, reading=False):
        window = Gtk.MessageDialog(text='NOVIRA Windows Bridge')
        window.add_button('Hủy' if confirm else 'Đóng', Gtk.ResponseType.CANCEL)
        window.format_secondary_text(message)
        if confirm:
            if basic:
                window.add_button('Cài cơ bản, có thể lỗi XML…', 92)
            if library:
                window.add_button('Chọn MSI ngoại tuyến…', 91)
            window.add_button('Mở thông thường' if reading else 'Tải và cài' if library else 'Tiếp tục',
                              Gtk.ResponseType.OK)
            if reading:
                window.add_button('Mở ở chế độ đọc', 93)
                window.add_button('Đọc XML từ HTKK…', 94)
                printing = Gtk.CheckButton(label='Với XML từ HTKK, xem trước và lưu PDF sau khi thoát')
                window.get_message_area().add(printing)
                printing.show()
                hint = Gtk.Label(label='Mở mau.xml, bấm In một lần, đợi in xong rồi đóng iTaxViewer.')
                window.get_message_area().add(hint)
                hint.show()
            window.set_default_response(Gtk.ResponseType.CANCEL)
        result = window.run()
        print_requested = reading and result == 94 and printing.get_active()
        window.destroy()
        while Gtk.events_pending():
            Gtk.main_iteration()
        if basic and result == 92:
            return BASIC_INSTALL
        if reading and result == 93:
            return 'read'
        if reading and result == 94:
            return 'print' if print_requested else 'export'
        return 'local' if library and result == 91 else result == Gtk.ResponseType.OK

    try:
        if sys.argv[1:] == ['--zalo-draft']:
            draft_window(Gtk)
            return 0
        if sys.argv[1:] == ['--zalo-files']:
            return exchange_zalo(Gtk, dialog)
        if len(sys.argv) == 1:
            start = Gtk.MessageDialog(text='NOVIRA Windows Bridge')
            start.add_button('Đóng', Gtk.ResponseType.CLOSE)
            start.format_secondary_text('Chỉ mở tệp từ nguồn bạn tin cậy.\n' + RUNTIMES)
            start.add_button('Nhấp đúp EXE/MSI', 1)
            start.add_button('Thư viện…', 3)
            start.add_button('Quản lý…', 4)
            start.add_button('Zalo…', 5)
            start.add_button('Soạn tiếng Việt…', 7)
            start.add_button('Mở tệp…', 2)
            result = start.run()
            start.destroy()
            if result == 1:
                return subprocess.call(['/usr/bin/novira-bridge-associations', '--settings'])
            if result == 7:
                draft_window(Gtk)
                return 0
            if result == 5:
                menu = Gtk.MessageDialog(text='Zalo PC 26.11.12')
                menu.add_button('Đóng', 0)
                menu.add_button('Mạng Zalo…', 5)
                menu.add_button('Tệp Zalo…', 6)
                menu.add_button('Soạn tiếng Việt…', 7)
                menu.format_secondary_text('Âm thanh chỉ áp dụng cho một lần mở. Để đổi quyền,\n'
                                           'hãy thoát Zalo bằng Ctrl+Q rồi đợi phiên kết thúc.')
                menu.add_button('Âm thanh…', 8)
                menu.add_button('Khôi phục lối tắt…', 9)
                result = menu.run()
                menu.destroy()
                if result == 7:
                    draft_window(Gtk)
                    return 0
                if result == 9:
                    uid = os.geteuid()
                    home = Path(pwd.getpwuid(uid).pw_dir)
                    if not existing_zalo(home, uid, dialog, repair=True):
                        dialog('Chưa tìm thấy Zalo PC 26.11.12 đã cài bằng Bridge.')
                    return 0
                audio = result == 8
                if result not in (5, 6, 8):
                    return 0
            if result == 6:
                return exchange_zalo(Gtk, dialog)
            if result == 5:
                uid = os.geteuid()
                folder = Path(pwd.getpwuid(uid).pw_dir) / '.local/share/novira/bridge'
                if (not folder.is_dir() or folder.resolve(strict=True) != folder
                        or folder.stat().st_uid != uid or folder.stat().st_mode & 0o022):
                    dialog('Không tìm thấy thư mục quyền Bridge hợp lệ.')
                    return 0
                previous = saved_zalo_access(folder)
                offline = previous is not True
                question = ('Cho phép Zalo 26.11.12 và tiến trình con dùng toàn bộ mạng máy tính?\nBao gồm Internet, mạng nội bộ và dịch vụ máy. Ghi nhớ đến khi tắt tại đây.'
                            if offline else 'Chuyển Zalo sang chế độ ngoại tuyến?')
                if dialog(question + '\nÁp dụng khi mở lại Zalo. Thoát bằng Ctrl+Q để đóng phiên hiện tại.', True):
                    with exclusive_prefix(folder):
                        if saved_zalo_access(folder) is not previous:
                            raise ValueError('Quyền mạng đã thay đổi. Hãy kiểm tra lại.')
                        set_zalo_access(folder, offline)
                return 0
            if result not in (2, 3, 4, 8):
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
            if not manager and not audio:
                path = choose_file(Gtk, title='Chọn tệp EXE/MSI gốc của ứng dụng cần Visual C++' if runtime else None)
                if not path:
                    return 0
        elif not installed and not audio:
            if sys.argv[1] == '--zalo-setup':
                from gi.repository import GLib
                downloads = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD)
                if not downloads or not Path(downloads).is_absolute():
                    raise ValueError('Không tìm thấy thư mục Tải xuống.')
                path = Path(downloads) / 'ZaloSetup-26.11.12.exe'
            else:
                path = Path(sys.argv[1])
        if not (installed or manager or audio) and (not path.is_file() or path.is_symlink() or not path.name.isprintable()):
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
        if audio:
            open_shortcut(home, uid, office.ZALO_SETUP, ZALO_MAIN.encode().hex(), ZALO_SHA,
                          display, auth, dialog, audio=True, options=choose_zalo_session)
            return 0
        if installed:
            key, encoded, expected = sys.argv[2:]
            open_shortcut(home, uid, key, encoded, expected, display, auth, dialog, options=choose_zalo_session)
            return 0
        with tempfile.TemporaryDirectory() as tmp:
            payload = Path(tmp) / 'payload'
            notices = []
            path, kind, arch, key, htkk = inspect_with_progress(path, payload, notices)
            if sys.argv[1:] == ['--zalo-setup'] and key != office.ZALO_SETUP:
                raise ValueError('Bộ cài Zalo PC không khớp phiên bản trong App Center.')
            if key in (office.MONO.sha256, runtime_fetch.GECKO.pin.sha256):
                dialog('Hãy mở bộ cài ứng dụng gốc để chuẩn bị đúng thư viện. Chưa chạy tệp.')
                return 0
            if key == office.ITAX.sha256:
                notices.append('Bản iTaxViewer thử nghiệm này không có chữ ký Authenticode.\n')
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
            if key == office.CRM.sha256 or htkk:
                offer_managed(key, home, uid, display, auth, path, payload, tmp, dialog, Gtk)
                return 0
            if key == office.ITAX.sha256 and ZALO_ENGINE.is_dir():
                if offer_xml(Gtk, home, uid, display, auth, path, payload, tmp, dialog) is not BASIC_INSTALL:
                    return 0
            if key == office.ZALO_SETUP:
                if existing_zalo(home, uid, dialog):
                    return 0
            if key in (office.ZALO_SETUP, office.ZALO_OLD_SETUP):
                check_zalo_sibling(home / '.local/share/novira/bridge' / key)
            if key == office.ZALO_SETUP:
                check_zalo_engine()
                local_fonts()
            action = 'Cài đặt' if kind == 'MSI' else 'Chạy'
            detail = arch if arch != '?' else 'chưa rõ kiến trúc'
            skip_links = runtime_file(path, key)
            links = ('Không tạo lối tắt cho thư viện.\n' if skip_links else
                     'Tạo lối tắt Start và màn hình cho bản portable hoặc ứng dụng nhận diện được.\n')
            mode = confirm_payload(Gtk, f'{action} {path.name} ({kind}, {detail})?\nSHA-256: {key}\n'
                          f'{links}' + ''.join(notices) +
                          'Chưa xác minh chữ ký, nhà phát hành hay tương thích.\n'
                          + ('' if key == office.ZALO_SETUP else
                           'Chỉ tiếp tục nếu bạn tin nguồn tệp. Chế độ thử ngoại tuyến, '
                           'dùng chung màn hình X11. Wine không bảo đảm an toàn.\n' +
                           bridge_policy.OFFLINE + '\n' + RUNTIMES),
                          kind == 'EXE' and not skip_links and not office.known_installer(key),
                          zalo=key == office.ZALO_SETUP,
                          vietnamese=(key in VI_SETUP and not (home / '.local/share/novira/bridge' / key).exists()
                                      and VI_DIR.is_dir() and Path('/usr/bin/fc-query').is_file()))
            if not mode:
                return 0
            use_devel = key == office.ZALO_SETUP
            if use_devel and mode != 'vietnamese':
                raise ValueError('Cần cấu hình Wine 11.7 và phông Việt để cài Zalo.')
            private_authority(home, auth, uid)
            prefix = prepare_prefix(home, key, uid)
            remember_name(prefix, path.name)
            if mode == 'vietnamese' or use_devel:
                if use_devel:
                    choose_zalo_engine(prefix)
                with_progress(PREPARING,
                              prepare_vietnamese, prefix, key, display, auth)
                if zalo_runtime(prefix):
                    settings = runner(prefix, display, auth) + wine_command(
                        'reg.exe', 'add', r'HKCU\Software\Wine\Direct3D', '/v', 'renderer', '/d', 'gdi', '/f')
                    with_progress('Đang đặt GDI riêng cho Zalo…', execute, settings)
            elif not initialize(prefix, display, auth, dialog, prepare_with_progress):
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
            wait_message = ('Đang chờ bộ cài và các ứng dụng mở kèm đóng lại.\n'
                            'Nếu đã cài xong, hãy lưu dữ liệu và thoát ứng dụng cả ở khay hệ thống.\n'
                            'Bridge sẽ kiểm tra lối tắt sau khi Wine kết thúc.')
            if key == office.ZALO_SETUP:
                # No waiting window over the native installer or the running app.
                install_zalo(prefix, payload, display, auth, home)
                return 0
            else:
                check_zalo_sibling(prefix)
                with_progress(wait_message, execute, command(kind, prefix, payload, display, auth),
                              background=True, delayed=True)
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


"""Embedded only in the R7 field launcher, after the pinned Bridge definitions."""
import os
from pathlib import Path
import stat

DRIVES = '/home/user/prefix/dosdevices'
TARGET = '/run/novira-documents'

# Compare both mounts with the directories reviewed outside bwrap. Fail before
# starting Wine if a path was swapped or unexpected submounts appear.
VERIFY = r"""
import os, sys
from pathlib import Path
base = Path('/run/novira-documents')
paths = [base, base/'Zalo']
found = [line.split()[4] for line in Path('/proc/self/mountinfo').read_text().splitlines()
         if line.split()[4].startswith(str(base))]
if sorted(found) != list(map(str, paths)):
    sys.exit(81)
for i,path in enumerate(paths):
    info = path.lstat()
    if (str(info.st_dev), str(info.st_ino)) != tuple(sys.argv[1+2*i:3+2*i]):
        sys.exit(82)
    if bool(os.statvfs(path).f_flag & os.ST_RDONLY) != (i == 0):
        sys.exit(83)
if os.readlink('/home/user/prefix/dosdevices/d:') != str(base):
    sys.exit(84)
os.execv(sys.argv[5], sys.argv[5:])
"""


def check_directory(path, mask=0o022):
    meta = path.lstat()
    if (not stat.S_ISDIR(meta.st_mode) or meta.st_uid != os.getuid()
            or meta.st_mode & mask or path.resolve(strict=True) != path):
        raise ValueError('Thư mục không an toàn. Bỏ chọn ổ D để tiếp tục.')
    return [str(meta.st_dev), str(meta.st_ino)]


def documents(home):
    # Read the XDG setting without sourcing user-dirs.dirs as shell code.
    from gi.repository import GLib
    raw = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOCUMENTS)
    if not raw:
        raise ValueError('Chưa thiết lập thư mục Tài liệu.')
    path = Path(raw)
    if path.parent != home or path.name.startswith('.') or path == home:
        raise ValueError('Cần thư mục Tài liệu riêng trong thư mục cá nhân.')
    check_directory(home)
    check_directory(path)
    return path


def mount_options(prefix, docs):
    devices = prefix/'dosdevices'
    check_directory(prefix, 0o077)
    check_directory(devices, 0o002)
    for key, expected in (('c:', '../drive_c'), ('z:', '/')):
        if os.readlink(devices/key) != expected:
            raise ValueError('Unexpected Wine drive layout')
    if any(':' in child.name and child.name not in ('c:', 'z:') for child in devices.iterdir()):
        raise ValueError('Do not shadow custom drive mappings')
    inbox = docs/'Zalo'
    ids = check_directory(docs)
    inbox.mkdir(mode=0o700, exist_ok=True)
    ids += check_directory(inbox)
    options = [
        '--ro-bind', str(docs), TARGET, '--bind', str(inbox), TARGET+'/Zalo',
        '--tmpfs', DRIVES, '--symlink', '../drive_c', DRIVES+'/c:',
        '--symlink', '/', DRIVES+'/z:', '--symlink', TARGET, DRIVES+'/d:',
        '--remount-ro', DRIVES,
    ]
    return options + ['/usr/bin/python3', '-IBS', '-c', VERIFY, *ids]



def camera_available():
    try:
        path = '/dev/video0'
        info = os.lstat(path)
        return (stat.S_ISCHR(info.st_mode) and info.st_rdev == os.makedev(81, 0)
                and os.access(path, os.R_OK | os.W_OK))
    except OSError:
        return False


def choose_zalo_session(home, audio):
    from gi.repository import Gtk
    dialog = Gtk.MessageDialog(text='Mở Zalo PC')
    try:
        dialog.format_secondary_text(
            'Chọn quyền cho lần mở này. Quyền còn hiệu lực khi thu nhỏ. '
            'Thoát hẳn bằng Ctrl+Q để kết thúc phiên.')
        def option(label, enabled=True):
            widget = Gtk.CheckButton(label=label)
            widget.set_sensitive(enabled)
            dialog.get_message_area().add(widget)
            return widget
        sound = option('Loa và micrô (có thể thu và điều khiển âm thanh hệ thống)')
        sound.set_active(audio)
        video = camera_available()
        cam = option('Camera /dev/video0' if video else 'Camera /dev/video0 chưa sẵn sàng', video)
        files = option('Ổ D · Đọc toàn bộ Tài liệu, tạo và ghi trong Tài liệu/Zalo')
        capture = option('Dùng Ctrl+Alt+S để chọn vùng bằng Flameshot trên toàn màn hình khi Zalo chạy')
        capture.set_active(True)
        dialog.add_button('Hủy', Gtk.ResponseType.CANCEL)
        dialog.add_button('Mở Zalo', Gtk.ResponseType.OK)
        dialog.set_default_response(Gtk.ResponseType.CANCEL)
        dialog.show_all()
        if dialog.run() == Gtk.ResponseType.OK:
            folder = documents(home) if files.get_active() else None
            return sound.get_active(), folder, cam.get_active(), capture.get_active()
    finally:
        dialog.destroy()


@contextmanager
def capture_shortcut(enabled):
    """Reserve one accelerator for the GTK loop. Never copy or send automatically."""
    if not enabled:
        yield
        return
    hotkey = '<Control><Alt>s'
    error = 'Không dành được Ctrl+Alt+S. Bỏ chọn phím tắt khi mở lại và dùng Win+Shift+S.'
    try:
        import gi
        gi.require_version('Keybinder', '3.0')
        from gi.repository import Keybinder
    except (ImportError, ValueError):
        raise ValueError(error) from None
    command = '/usr/bin/flameshot'
    process = None

    def select_region(*unused):
        nonlocal process
        if process is None or process.poll() is not None:
            process = subprocess.Popen([command, 'gui'], stdin=subprocess.DEVNULL,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    Keybinder.init()
    if not os.access(command, os.X_OK) or not Keybinder.bind(hotkey, select_region):
        raise ValueError(error)
    try:
        yield
    finally:
        Keybinder.unbind(hotkey)


def zalo_field_args(args, prefix, folder=None, camera=False):
    if (prefix.name != office.ZALO_SETUP or args[-2:] != [
            '/opt/wine-devel/bin/wine', '/home/user/prefix/drive_c/' + ZALO_MAIN]
            or args[args.index('--bind')+1] != str(prefix)):
        raise ValueError('Chỉ cấp quyền cho Zalo PC đã xác minh.')
    args = args.copy()
    if camera:
        if not camera_available():
            raise ValueError('Không thể mở camera. Hãy thử lại khi thiết bị sẵn sàng.')
        pos = args.index('--dev') + 2
        args[pos:pos] = ['--dev-bind', '/dev/video0', '/dev/video0']
    if folder is not None:
        if folder != documents(Path.home()):
            raise ValueError('Thư mục Tài liệu đã thay đổi.')
        pos = args.index('/usr/bin/python3')
        args[pos:pos] = mount_options(prefix, folder)
    # Let Electron consume Wine's IMM32 composition inline instead of its TSF fallback.
    return args + ['--disable-features=TSFImeSupport']


if __name__ == '__main__':
    sys.exit(main())
