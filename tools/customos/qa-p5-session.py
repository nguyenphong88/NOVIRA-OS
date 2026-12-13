"""Compare effective P5 settings without writing the user database or logging user values."""
import configparser
import json
import os
from pathlib import Path
import shutil
import subprocess


def main():
    if os.geteuid() == 0 or os.uname().nodename != 'customos-qa':
        raise SystemExit('Run in the disposable NOVIRA guest as a desktop user')
    from gi.repository import GLib
    db = configparser.ConfigParser(interpolation=None)
    db.read_string(Path('/usr/share/customos/desktop/00-customos-desktop').read_text())
    different = []
    count = 0
    for section in db.sections():
        for key, value in db[section].items():
            name = f'/{section}/{key}'
            actual = subprocess.check_output(['dconf', 'read', name], text=True, timeout=20).strip()
            expected = GLib.Variant.parse(None, value, None, None)
            if not actual or not GLib.Variant.parse(expected.get_type(), actual, None, None).equal(expected):
                different.append(name)
            count += 1
    missing = [binary for binary in ('nemo', 'gnome-system-monitor', 'flameshot', 'cinnamon-settings',
               'novira-appearance') if not shutil.which(binary)]
    menus = []
    for folder in ('.config/cinnamon/spices', '.cinnamon/configs'):
        for file in (Path.home() / folder / 'Cinnamenu@json').glob('*.json'):
            if file.is_symlink() or file.stat().st_size > 1024**2:
                continue
            data = json.loads(file.read_text())
            menus.append({k: data.get(k, {}).get('value') == v for k, v in {
                'applications-view-mode': 0, 'sidebar-placement': 2, 'open-on-category': 4,
                'web-search-option': 0, 'enable-emoji-search': False,
                'web-suggestions': False, 'enable-web-history-search': False,
                'enable-web-bookmarks-search': False}.items()})
    print(json.dumps(dict(total=count, different=different, missing=missing, menus=menus)))
    return int(bool(different or missing or not menus or not all(all(m.values()) for m in menus)))


if __name__ == '__main__':
    raise SystemExit(main())
