"""Bind only unmodified Page Up/Down on one verified iTaxViewer.
No root-window binding, key logs, pointer warping, system settings or JAR changes.
"""
import ctypes as c
import os
from pathlib import Path
import re
import select
import subprocess
import sys


class DocumentEventError(ValueError):
    pass


def dom_failure(stream):
    """Drain without logging or retaining Java output, including overlong lines."""
    pending = detected = truncated = False
    while chunk := stream.readline(4096):
        tail = truncated
        truncated = not chunk.endswith(b'\n')
        line = chunk.strip()
        if tail or truncated:
            pending = False
            continue
        if pending and line.startswith(b'at org.eclipse.swt.browser.IE.handleDOMEvent('):
            detected = True
        pending = bool(re.search(rb'(?:^|\s)java\.lang\.NullPointerException(?:$|:)', line))
    return detected


def run_viewer(command, fd):
    """The caller retains the prefix lock and the seccomp file through Wine exit."""
    with subprocess.Popen(command, pass_fds=(fd,), stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as child:
        failed = dom_failure(child.stdout)
        code = child.wait()
    if failed:
        raise DocumentEventError(
            'iTaxViewer gặp lỗi khi xử lý thao tác trên tài liệu. '
            'Hãy mở lại tệp, dùng PageUp hoặc PageDown để cuộn mà không nhấp vào nội dung. '
            'Nếu đã bấm In, hãy kiểm tra bản in trước khi thử lại.')
    if code:
        raise subprocess.CalledProcessError(code, ['iTaxViewer'])


class Button(c.Structure):
    _fields_ = [('kind', c.c_int), ('serial', c.c_ulong), ('sent', c.c_int),
                ('display', c.c_void_p), ('window', c.c_ulong), ('root', c.c_ulong),
                ('sub', c.c_ulong), ('time', c.c_ulong), ('x', c.c_int), ('y', c.c_int),
                ('rx', c.c_int), ('ry', c.c_int), ('state', c.c_uint),
                ('code', c.c_uint), ('same', c.c_int)]


class Event(c.Union):
    _fields_ = [('button', Button), ('pad', c.c_long * 24)]


def own(pid, owner, prefix, process):
    if pid <= 1 or owner <= 1:
        return False
    parent, name, _, cmd = process(pid)
    if name.lower() != b'java.exe' or cmd[-2:] != [b'-jar', b'itaxviewer.jar']:
        return False
    for _ in range(12):
        if parent <= 1 or parent == owner:
            return False
        parent, name, _, cmd = process(parent)
        if parent == owner:
            if name != b'bwrap' or b'--unshare-all' not in cmd or cmd.count(b'--bind') != 1:
                return False
            i = cmd.index(b'--bind')
            return cmd[i+1:i+3] == [os.fsencode(prefix), b'/home/user/prefix']
    return False


def candidate(win, display, prefix, owner, focus):
    if win.get_width() < 650 or win.get_height() < 430:
        return False
    pid = focus.client(display, win.get_xid())
    if pid <= 1 or (Path('/proc') / str(pid) / 'comm').read_bytes().strip().lower() != b'java.exe':
        return False
    return focus.lock_owner(prefix) == owner and own(pid, owner, prefix, focus.process)


def reading_area(title, width, height, scale):
    """Only the verified viewer's document, excluding menus and scrollbar."""
    if (title not in (b'iTax Viewer', b'iTaxViewer') or scale != 1
            or not 650 <= width <= 8192 or not 430 <= height <= 8192):
        return None
    return 0, 56, width - 22, height - 56


def title_ok_area(lib, d, win):
    # Restrict to the main Java frame, never modal dialogs or the desktop.
    atom, count, left = c.c_ulong(), c.c_ulong(), c.c_ulong()
    fmt, data = c.c_int(), c.c_void_p()
    status = lib.XGetWindowProperty(d, c.c_ulong(win.get_xid()), c.c_ulong(39), c.c_long(0),
                                    c.c_long(8), 0, c.c_ulong(31), c.byref(atom), c.byref(fmt),
                                    c.byref(count), c.byref(left), c.byref(data))
    try:
        if (status == 0 and data and atom.value == 31 and fmt.value == 8 and left.value == 0
                and count.value <= 32):
            return reading_area(c.string_at(data, count.value), win.get_width(), win.get_height(),
                                win.get_scale_factor())
    finally:
        if data:
            lib.XFree(data)


def watch(prefix, owner, *, reading=False):
    import gi
    gi.require_version('Gdk', '3.0')
    gi.require_version('GdkX11', '3.0')
    from gi.repository import Gdk, GdkX11
    import zalo_focus as focus
    gd = Gdk.Display.get_default()
    if not isinstance(gd, GdkX11.X11Display):
        raise ValueError('Need X11')
    lib = c.CDLL('libX11.so.6')
    lib.XOpenDisplay.restype = c.c_void_p
    d = c.c_void_p(lib.XOpenDisplay(None))
    if not d:
        raise ValueError('No display')
    errors = []

    @c.CFUNCTYPE(c.c_int, c.c_void_p, c.c_void_p)
    def error(*_):
        errors.append(True)
        return 0

    # Private helper process. Race with window destruction must not terminate Wine.
    lib.XSetErrorHandler(error)
    keys = {lib.XKeysymToKeycode(d, key): button for key, button in ((0xff55, 4), (0xff56, 5))}
    if len(keys) != 2 or 0 in keys:
        raise ValueError('No page keys')
    root = gd.get_default_screen().get_root_window().get_xid()
    bound = 0
    child = 0
    area = None
    lib.XCreateWindow.restype = c.c_ulong
    seen = set()

    def signal(label):
        if label not in seen:
            print(label, flush=True)
            seen.add(label)

    def active():
        while Gdk.events_pending():
            Gdk.event_get()
        win = gd.get_default_screen().get_active_window()
        if win is None:
            return None
        try:
            if candidate(win, d, prefix, owner, focus):
                return win
        except (ValueError, OSError, IndexError):
            pass
        return None

    signal('PAGER_READY')
    try:
        while os.getppid() == owner:
            if 0 in select.select([0, lib.XConnectionNumber(d)], [], [], .2)[0]:
                break
            win = active()
            target = win.get_xid() if win else 0
            rect = title_ok_area(lib, d, win) if reading and target else None
            if child and (target != bound or area != rect):
                lib.XDestroyWindow(d, c.c_ulong(child))
                lib.XSync(d, 0)
                child = 0
            if target != bound:
                if bound:
                    for key in keys:
                        for locks in (0, 2, 16, 18):
                            lib.XUngrabKey(d, key, locks, bound)
                    lib.XSync(d, 0)
                bound = target
                if bound:
                    errors.clear()
                    for key in keys:
                        for locks in (0, 2, 16, 18):
                            lib.XGrabKey(d, key, locks, bound, 0, 1, 1)
                    lib.XSync(d, 0)
                    if errors:
                        signal('PAGER_BIND_FAILED')
                        break
                    signal('PAGER_BOUND')
            if bound and rect and not child:
                errors.clear()
                # InputOnly child, no keyboard selection or global pointer grab.
                # Leave Open, Print, the scroll bar and window controls available.
                child = lib.XCreateWindow(d, c.c_ulong(bound), *rect, 0, 0, 2, None, c.c_ulong(0), None)
                lib.XSelectInput(d, c.c_ulong(child), c.c_long(4 | 8))
                lib.XMapRaised(d, c.c_ulong(child))
                lib.XSync(d, 0)
                if errors or not child:
                    signal('READ_MODE_FAILED')
                    break
                area = rect
                signal('READ_MODE_ACTIVE')
            event = Event()
            while lib.XPending(d):
                lib.XNextEvent(d, c.byref(event))
                b = event.button
                if not bound or b.sent or b.state & ~18:
                    continue
                if b.kind == 2 and b.window == bound and b.code in keys:
                    button, steps = keys[b.code], 4
                elif child and b.window == child and b.kind == 4 and b.code in (4, 5):
                    button, steps = b.code, 1
                else:
                    continue
                win = active()
                if not win or win.get_xid() != bound:
                    continue
                point = win.get_width() // 2, win.get_height() // 2
                _, x, y = win.get_origin()
                wheel = Event()
                for _ in range(steps):
                    for kind, mask in ((4, 4), (5, 8)):
                        wheel.button = Button(kind, 0, 1, d, bound, root, 0, 0,
                                              *point, x + point[0], y + point[1], 0, button, 1)
                        lib.XSendEvent(d, bound, 0, mask, c.byref(wheel))
                lib.XFlush(d)
                signal('PAGER_WHEEL_REQUESTED')
    finally:
        lib.XCloseDisplay(d)


if __name__ == '__main__':
    import pwd
    lib = Path('/usr/lib/novira-windows-bridge')
    if not sys.flags.isolated or os.getuid() == 0 or Path(__file__).resolve() != lib / 'itax_pager.py':
        sys.exit(2)
    sys.path.insert(0, str(lib))
    import office_bundle as office
    import zalo_focus as focus
    owner = os.getppid()
    key = office.ITAX.sha256
    expected = [b'/usr/bin/novira-windows-bridge', b'--installed', key.encode(),
                office.ITAX_MAIN.encode().hex().encode(), office.ITAX_MAIN_SHA256.encode()]
    prefix = Path(pwd.getpwuid(os.getuid()).pw_dir) / '.local/share/novira/bridge' / key
    if (owner <= 1 or focus.process(owner)[3][-5:] != expected or focus.lock_owner(prefix) != owner):
        sys.exit(2)
    if sys.argv[1:] not in ([], ['--read']):
        sys.exit(2)
    watch(prefix, owner, reading=sys.argv[1:] == ['--read'])
