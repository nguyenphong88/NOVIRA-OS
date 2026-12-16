"""Read-only first-session checks for the isolated Preview 7 Live VM."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

if os.geteuid() == 0 or 'boot=casper' not in Path('/proc/cmdline').read_text().split():
    raise SystemExit('Require unprivileged Live session')
from gi.repository import Gio, GLib
from caramos_app_center.customos_policy import load_packaged_catalog, browse_catalog

checks = {}
def proc(name):
    return subprocess.run(['pgrep', '-u', str(os.getuid()), '-x', name],
                          stdout=subprocess.DEVNULL).returncode == 0

for name in ('nemo-desktop', 'cinnamon', 'fcitx5'):
    checks[name] = proc(name)
for schema, pairs in {
    'org.nemo.preferences': {'enable-delete': False, 'confirm-trash': True,
                             'swap-trash-delete': False, 'click-policy': 'double'},
    'org.nemo.window-state': {'side-pane-view': 'places'},
    'org.nemo.preferences.menu-config': {'selection-menu-rename': True,
        'selection-menu-move-to-trash': True, 'selection-menu-open-as-root': False},
}.items():
    settings = Gio.Settings.new(schema)
    for key, expected in pairs.items():
        checks[key] = settings.get_value(key).unpack() == expected
checks['extension-enabled'] = 'panel-menu@novira' in Gio.Settings.new('org.cinnamon').get_strv('enabled-extensions')
grid = GLib.KeyFile()
try:
    grid.load_from_file(str(Path.home() / '.config/nemo/desktop-metadata'), GLib.KeyFileFlags.NONE)
    checks['grid'] = grid.get_string('desktop-monitor-0', 'desktop-grid-adjust').rstrip(';') == '69;100'
except GLib.Error:
    checks['grid'] = False
directory = Path('/usr/share/cinnamon-background-properties')
items = ET.parse(directory / 'novira.xml').getroot()
checks['wallpapers'] = len(items) == 8 and all(Path(i.findtext('filename')).is_file() for i in items)
checks['old-collection-hidden'] = not (directory / 'caramos.xml').exists()
apps = browse_catalog(load_packaged_catalog()).apps
checks['catalog'] = len(apps) == 40 and not {'zalo-full', 'teams'}.intersection(apps)
checks['download'] = bool(Gio.DesktopAppInfo.new('novira-get-zalo.desktop'))
checks['mint-update'] = bool(Gio.DesktopAppInfo.new('mintupdate.desktop'))
for name in ('lab', 'audit', 'help', 'update-center', 'restore-look'):
    checks['hidden-' + name] = not (Path('/usr/share/applications') / ('caramos-' + name + '.desktop')).exists()
checks['removal-list'] = hashlib.sha256(Path('/cdrom/casper/filesystem.manifest-remove').read_bytes()).hexdigest() == '0aa6db2b8b47d9c64f752397f7684d0079ac5e2dc632154760f0b311851a161b'
checks['lab-removed'] = not any(Path(p).exists() for p in ('/usr/bin/caramos-lab','/usr/share/caramos-ota/lab','/etc/xdg/autostart/caramos-lab-session.desktop'))
checks['driver-manager'] = Gio.DesktopAppInfo.new('mintdrivers.desktop').get_executable() == 'driver-manager'
checks['driver-ticket-off'] = 'urlopen' not in Path('/usr/share/caramos-ota/driver-check/caramos_driver_check/helpdesk.py').read_text()
checks['help'] = 'file:///usr/share/doc/novira/help.html' in Gio.DesktopAppInfo.new('mintwelcome.desktop').get_commandline()
checks['appearance'] = Path('/usr/share/cinnamon/cinnamon-settings/modules/cs_novira.py').is_file()
for name in ('customos-installer','novira-appearance'):
    checks['hidden-'+name] = Gio.DesktopAppInfo.new(name+'.desktop').get_nodisplay()
checks['manifest'] = hashlib.sha256(Path('/cdrom/casper/filesystem.manifest').read_bytes()).hexdigest() == '4392543df7c2e771b648c537f62178e20d8f059ffa64aeb243a06040471ef7df'
print('P7_LIVE', json.dumps(checks))
raise SystemExit(0 if all(checks.values()) else 1)
