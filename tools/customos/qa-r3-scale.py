"""Temporary single-monitor test on the disposable installed R3 guest only."""
import os
from pathlib import Path
import subprocess
import sys
import time

from gi.repository import Gio, GLib


def state():
    serial, monitors, logical, props = proxy.call_sync(
        'GetCurrentState', None, Gio.DBusCallFlags.NONE, 5000, None).unpack()
    (spec, modes, _), = monitors
    (x, y, scale, rotation, primary, specs, _), = logical
    if (spec[2] != 'QEMU Monitor' or x or y or rotation or not primary or specs != [spec]):
        sys.exit('Require one unrotated QEMU monitor')
    current, = [m for m in modes if m[-1].get('is-current')]
    print(spec[0], current[0], 'scale', scale, 'choices', current[5],
          'layout', props.get('layout-mode'), flush=True)
    return serial, spec[0], current, scale


if (Path.home() != Path('/home/qa') or os.getuid() != 1000
        or Path('/sys/block/vda/serial').read_text().strip() != 'NVR31INSTALL'
        or subprocess.check_output(['findmnt', '-nro', 'SOURCE', '/']).strip() != b'/dev/vda3'
        or os.listdir('/sys/class/net') != ['lo']):
    sys.exit('Require installed dev31')
name = 'org.cinnamon.Muffin.DisplayConfig'
proxy = Gio.DBusProxy.new_for_bus_sync(Gio.BusType.SESSION, Gio.DBusProxyFlags.NONE,
                                       None, name, '/' + name.replace('.', '/'), name, None)
settings = Gio.Settings.new('org.cinnamon.muffin')
key = 'experimental-features'
features = ['scale-monitor-framebuffer', 'x11-randr-fractional-scaling']
action, = sys.argv[1:]
if action == 'enable':
    if settings.get_strv(key) or settings.get_user_value(key) is not None:
        sys.exit('Keep existing settings')
    settings.set_strv(key, features)
    Gio.Settings.sync()
    time.sleep(2)
elif action == 'reset':
    if settings.get_strv(key) != features or state()[3] != 1.0:
        sys.exit('Restore 100 percent first')
    settings.reset(key)
    Gio.Settings.sync()
    time.sleep(2)
elif action in ('100', '125'):
    serial, connector, mode, _ = state()
    target = int(action) / 100
    if settings.get_strv(key) != features or target not in mode[5]:
        sys.exit('Scale not offered')
    # Temporary, no monitors.xml persistence. Keep connector, mode and orientation.
    args = GLib.Variant('(uua(iiduba(ssa{sv}))a{sv})',
                        (serial, 1, [(0, 0, target, 0, True, [(connector, mode[0], {})])], {}))
    proxy.call_sync('ApplyMonitorsConfig', args, Gio.DBusCallFlags.NONE, 8000, None)
    time.sleep(3)
    if state()[3] != target:
        sys.exit('Muffin did not apply the requested scale')
elif action != 'status':
    sys.exit('Choose status, enable, 100, 125 or reset')
state()
