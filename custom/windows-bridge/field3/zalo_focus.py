"""Optional X11 activation for an existing pinned Bridge session. Never launch Wine."""
import ctypes as c
import os
from pathlib import Path


def lock_owner(prefix):
    meta = prefix.stat()
    key = f'{os.major(meta.st_dev):02x}:{os.minor(meta.st_dev):02x}:{meta.st_ino}'
    owners = []
    with open('/proc/locks', 'r', encoding='ascii') as locks:
        for line in locks:
            row = line.split()
            if (len(row) == 8 and row[1:4] == ['FLOCK', 'ADVISORY', 'WRITE']
                    and row[5:] == [key, '0', 'EOF']):
                owners.append(int(row[4]))
    return owners[0] if len(owners) == 1 and owners[0] > 1 else None


def process(pid):
    base = Path('/proc') / str(pid)
    if base.stat().st_uid != os.getuid():
        raise ValueError('Different user')
    # comm may contain spaces or parentheses.
    stat = (base / 'stat').read_bytes()
    fields = stat.rsplit(b') ', 1)[1].split()
    if fields[0] == b'Z':
        raise ValueError('Exited')
    with (base / 'cmdline').open('rb') as fp:
        cmd = fp.read(65536).rstrip(b'\0').split(b'\0')
    return int(fields[1]), stat.split(b'(', 1)[1].rsplit(b') ', 1)[0], fields[19], cmd


def session(prefix, pid, owner, encoded, digest, *, setup=False):
    """Do not trust the window title or its client-supplied _NET_WM_PID."""
    if not owner or pid <= 1:
        return None
    parent, name, started, _ = process(pid)
    if name != b'CrBrowserMain':
        return None
    for _ in range(6):
        if parent <= 1 or parent == owner:
            return None
        parent, name, _, argv = process(parent)
        if parent == owner:
            if name != b'bwrap' or b'--bind' not in argv or b'--unshare-all' not in argv:
                return None
            i = argv.index(b'--bind')
            if argv[i+1:i+3] != [os.fsencode(prefix), b'/home/user/prefix']:
                return None
            _, _, birth, launch = process(owner)
            if setup:
                if (owner == os.getpid() and len(launch) >= 2
                        and b'/usr/bin/novira-windows-bridge' in launch[-2:]
                        and argv[-2:] == [b'/opt/wine-devel/bin/wine', b'/tmp/setup.exe']):
                    return owner, birth, pid, started
                return None
            # An audio session may originate from either the GTK menu or
            # desktop action. Require the pinned command, not just a title.
            if (launch[-1:] == [b'/usr/bin/novira-windows-bridge'] or
                    launch[-2:] == [b'/usr/bin/novira-windows-bridge', b'--zalo-audio']):
                import office_bundle
                import zalo_net
                if (prefix.name == office_bundle.ZALO_SETUP and digest == zalo_net.RELEASE
                        and encoded == zalo_net.MAIN.encode().hex()
                        and argv[-2:] == [b'/opt/wine-devel/bin/wine',
                                          b'/home/user/prefix/drive_c/' + zalo_net.MAIN.encode()]
                        and b'unix:/run/novira-pulse' in argv):
                    return owner, birth, pid, started
                return None
            if launch[-5:] == [b'/usr/bin/novira-windows-bridge', b'--installed',
                               prefix.name.encode(), encoded.encode(), digest.encode()]:
                return owner, birth, pid, started
            return None
    return None


class Spec(c.Structure):
    _fields_ = [('client', c.c_ulong), ('mask', c.c_uint)]


class Value(c.Structure):
    _fields_ = [('spec', Spec), ('length', c.c_long), ('value', c.c_void_p)]


def client(display, xid):
    # XRes 1.2 returns the local peer PID as seen by the X server, outside bwrap.
    xres = c.CDLL('libXRes.so.1')
    count = c.c_long()
    values = c.POINTER(Value)()
    xres.XResQueryClientIds(display, c.c_long(1), c.byref(Spec(xid, 2)),
                            c.byref(count), c.byref(values))
    if not values:
        return 0
    try:
        if count.value != 1 or values[0].spec.mask != 2 or not values[0].value:
            return 0
        return xres.XResGetClientPid(values)
    finally:
        xres.XResClientIdsDestroy(count, values)


def wm_class(display, xid):
    # XA_WM_CLASS=67, XA_STRING=31. Limit even local, untrusted window properties.
    x = c.CDLL('libX11.so.6')
    atom, count, left = c.c_ulong(), c.c_ulong(), c.c_ulong()
    fmt, data = c.c_int(), c.c_void_p()
    status = x.XGetWindowProperty(display, c.c_ulong(xid), c.c_ulong(67), c.c_long(0),
                                  c.c_long(32), 0, c.c_ulong(31), c.byref(atom), c.byref(fmt),
                                  c.byref(count), c.byref(left), c.byref(data))
    try:
        return (status == 0 and atom.value == 31 and fmt.value == 8 and left.value == 0
                and data and count.value == 18 and
                c.string_at(data, 18).lower() == b'zalo.exe\0zalo.exe\0')
    finally:
        if data:
            x.XFree(data)


def unique(stack, identify):
    matches = []
    for win in stack:
        if win.get_width() < 320 or win.get_height() < 240:
            continue
        token = identify(win)
        if token:
            matches.append((win, token))
    if len(matches) == 1 and identify(matches[0][0]) == matches[0][1]:
        return matches[0][0]


def existing(prefix, encoded, digest, *, activate=False):
    """GTK thread only. Missing XRes, races or ambiguous matches retain busy behavior."""
    try:
        from gi.repository import Gdk, GdkX11
        owner = lock_owner(prefix)
        display = Gdk.Display.get_default()
        if not owner or not isinstance(display, GdkX11.X11Display):
            return False
        gdk = c.CDLL('libgdk-3.so.0')
        gdk.gdk_display_get_default.restype = c.c_void_p
        gdk.gdk_x11_display_get_xdisplay.restype = c.c_void_p
        ptr = c.c_void_p(gdk.gdk_x11_display_get_xdisplay(c.c_void_p(gdk.gdk_display_get_default())))
        if not ptr:
            return False

        def identify(win):
            xid = win.get_xid()
            if wm_class(ptr, xid):
                return session(prefix, client(ptr, xid), owner, encoded, digest)

        display.error_trap_push()
        try:
            candidate = unique(display.get_default_screen().get_window_stack() or [], identify)
        finally:
            error = display.error_trap_pop()
        if error or not candidate or lock_owner(prefix) != owner:
            return False
        if activate:
            candidate.focus(Gdk.CURRENT_TIME)
            display.flush()
        return True
    except (ImportError, AttributeError, OSError, TypeError, ValueError, RuntimeError, IndexError):
        return False
