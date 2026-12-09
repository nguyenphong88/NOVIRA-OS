import os
import traceback
print('GDK_PROBE_BEGIN', flush=True)
print('uid/euid', os.getuid(), os.geteuid(), flush=True)
for name in ('DISPLAY', 'XAUTHORITY', 'HOME', 'DBUS_SESSION_BUS_ADDRESS', 'XDG_RUNTIME_DIR', 'GDK_BACKEND', 'GTK_THEME'):
    print(name, repr(os.environ.get(name)), flush=True)
try:
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk, Gdk
    print('init_check', Gtk.init_check([]), flush=True)
    print('default_display', Gdk.Display.get_default(), flush=True)
    print('watch_cursor', Gdk.Cursor.new(Gdk.CursorType.WATCH), flush=True)
except Exception:
    traceback.print_exc()
print('GDK_PROBE_END', flush=True)
