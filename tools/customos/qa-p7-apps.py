"""Read only public system software files. No home directories or document contents."""
from collections import Counter
from pathlib import Path
import re
from urllib.parse import urlsplit

VENDOR = re.compile(r'caram(?:os)?|vietnamlinuxfamily|vn-linux-family', re.I)
fields = re.compile(r'^(?:Name|Comment|GenericName|Keywords|Icon)(?:\[.*?\])?=')
roots = ['usr/share/applications', 'etc/xdg/autostart', 'usr/share/nemo/actions',
         'usr/share/cinnamon/desklets', 'usr/share/cinnamon/applets',
         'usr/lib/systemd/system', 'usr/lib/systemd/user', 'etc/systemd',
         'usr/share/dbus-1/services', 'usr/share/dbus-1/system-services',
         'usr/share/caramos-ota', 'usr/lib/python3/dist-packages/caramos_ota',
         'usr/share/caramos-app-center', 'usr/lib/linuxmint', 'usr/share/linuxmint',
         'usr/share/glib-2.0/schemas', 'etc/apt/sources.list.d', 'etc/xdg/menus',
         'usr/local/bin', 'usr/share/polkit-1/actions', 'usr/share/ubiquity',
         'usr/lib/ubiquity', 'usr/share/cinnamon/cinnamon-settings']
types = {'.desktop', '.service', '.timer', '.nemo_action', '.sh', '.py', '.js',
         '.ui', '.override', '.xml', '.policy', '.list', '.sources', '.menu', ''}
stats = Counter()
for name in roots:
    base = Path('/') / name
    if not base.is_dir():
        continue
    for path in sorted(base.rglob('*')):
        if (path.suffix not in types or path.is_symlink() or not path.is_file()
                or path.stat().st_size > 2000000):
            continue
        data = path.read_bytes()
        if b'\0' in data:
            continue
        text = data.decode(errors='replace')
        stats['read'] += 1
        if path.suffix == '.desktop':
            stats['desktop'] += 1
        if not VENDOR.search(text + path.name):
            continue
        if path.suffix in {'.desktop', '.nemo_action'}:
            visible = sorted(set(line.split('=')[0] for line in text.splitlines()
                                 if fields.search(line) and VENDOR.search(line)))
            print('entry', path, ','.join(visible) or 'internal',
                  'hidden' if 'Hidden=true' in text else '')
        elif path.suffix in {'.timer', '.service', '.list', '.sources'}:
            print('service', path)
        if re.search(r'caramos(?:-logo|-icon)|/caramos\.(?:svg|png)|>caramos<', text, re.I):
            print('icon', path)
        for host in sorted({urlsplit(url).hostname for url in
                            re.findall(r'https?://[A-Za-z0-9.-]+', text) if VENDOR.search(url)}):
            print('host', host, path)
print('total', dict(stats))
