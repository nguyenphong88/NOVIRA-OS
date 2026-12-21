#!/usr/bin/env python3
"""Build native desktop defaults without installing or changing a session."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import tempfile
import xml.etree.ElementTree as ET

PACKAGE = 'customos-desktop-defaults'
VERSION = '0.1.13~dev1'
PROFILE = 'user-db:user\nsystem-db:customos\nsystem-db:local\n'


def appearance_source():
    folder = Path(__file__).resolve().parent
    source = (folder / 'appearance.py').read_text(encoding='utf-8')
    defaults = runpy.run_path(str(folder / 'start_menu.py'))['DEFAULTS']
    pairs = {key: (old, new) for key, (old, new, _) in defaults.items()}
    if source.count('MENU = {}') != 1:
        raise ValueError('Review appearance menu integration')
    return source.replace('MENU = {}', 'MENU = ' + repr(pairs))


def theme_css(palette, dark=False):
    """Original overrides atop inspected upstream CSS; never copy its assets."""
    for key in ('primary', 'accent', 'ink', 'paper'):
        if not re.fullmatch(r'#[0-9a-fA-F]{6}', palette[key]):
            raise ValueError('Invalid desktop theme palette: ' + key)
    parent = 'Cinnamon-Delight-Dark' if dark else 'Cinnamon-Delight'
    panel = palette['primary'] if dark else palette['paper']
    text = palette['paper'] if dark else palette['ink']
    accent = palette['accent']
    primary_rgb = ','.join(str(int(palette['primary'][i:i+2], 16)) for i in (1, 3, 5))
    hover = 'rgba(255,255,255,0.12)' if dark else f'rgba({primary_rgb},0.10)'
    return f'''/* NOVIRA original shell overrides; upstream assets/notices remain in place. */
@import url("../../{parent}/cinnamon/cinnamon.css");

/* One joined rectangular bottom taskbar instead of three floating islands. */
#panel {{
  background-color: {panel};
  background-image: none;
  color: {text};
  border-radius: 0;
  border: none;
  border-top: 1px solid {accent};
  box-shadow: none;
  margin: 0;
  padding: 0;
}}
#panel .panelLeft, #panel .panelCenter, #panel .panelRight,
#panel .panelLeft .applet-box, #panel .grouped-window-list-box {{
  background-color: transparent;
  border-radius: 0;
  box-shadow: none;
  margin: 0;
  padding-top: 0;
  padding-bottom: 0;
}}
#panel .panelLeft, #panel .panelCenter, #panel .panelRight {{
  padding-left: 0;
  padding-right: 0;
  spacing: 0;
}}
#panel .applet-box, #panel .applet-label, #panel .grouped-window-list-item-box {{
  color: {text};
  border-radius: 0;
  transition-duration: 0;
}}
#panel .applet-box {{ padding-left: 8px; padding-right: 8px; }}
#panel .grouped-window-list-item-box.bottom {{
  margin-left: 0;
  padding-left: 11px;
  padding-right: 11px;
  border-bottom: 3px solid transparent;
}}
#panel .applet-box:hover, #panel .applet-box:checked,
#panel .panelRight > .applet-box:hover, #panel .panelRight > .applet-box:checked,
#panel .panelRight > .systray .applet-box:hover, #panel .panelRight > .systray .applet-box:checked,
#panel .grouped-window-list-item-box:hover, #panel .grouped-window-list-item-box:focus {{
  color: {text};
  background-color: {hover};
  border-radius: 0;
}}
#panel .grouped-window-list-item-box.bottom:checked,
#panel .grouped-window-list-item-box.bottom:active {{
  border-bottom: 3px solid {accent};
  background-color: {hover};
  color: {text};
}}
#panel .grouped-window-list-item-box .progress {{ background-color: {accent}; }}

/* Keep native menu contents and keyboard behavior; use familiar square edges. */
.menu, .menu.top, .menu.bottom, .menu.left, .menu.right,
.menu.menu-background, .menu.menu-background.top, .menu.menu-background.bottom,
.menu.menu-background.left, .menu.menu-background.right {{ border-radius: 0; }}
.popup-menu-boxpointer {{ -arrow-border-radius: 0; }}
.menu-background .menu-category-button, .menu-background .menu-category-button-selected,
.menu-background .menu-category-button-hover, .menu-background .menu-category-button-greyed,
.menu-background .menu-application-button, .menu-background .menu-application-button-selected,
.menu-background .menu-favorites-button, .menu-background #menu-search-entry {{ border-radius: 2px; }}
.popup-menu-item, .popup-menu .popup-menu-item {{ border-radius: 2px; }}
.menu-background.gridmenu, .menu.menu-background.gridmenu.bottom {{
  background-color: {panel};
  background-image: none;
  color: {text};
  border-radius: 0;
}}
.gridmenu .menu-categories-box {{ background-color: {hover}; }}
.menu-background #menu-search-entry {{
  padding: 8px 12px;
  border-radius: 0;
  background-color: {panel};
  color: {text};
  border: 1px solid {text};
}}
.menu-background #menu-search-entry:focus {{ border-color: {accent}; }}
.menu-background .menu-application-button-selected,
.menu-background .menu-category-button-selected {{
  background-color: {hover};
  color: {text};
  border-radius: 0;
}}
'''


def install_themes(root):
    brand = json.loads((Path(__file__).parents[1] / 'branding/brand.json').read_text(encoding='utf-8'))
    palette = brand['palette']
    for dark, name in ((False, 'NOVIRA'), (True, 'NOVIRA-Dark')):
        write(root, f'usr/share/themes/{name}/cinnamon/cinnamon.css', theme_css(palette, dark))
    variants = {}
    for dark, mode in ((False, 'light'), (True, 'dark')):
        variants[mode] = [{'name': 'aqua', 'color': palette['accent'],
            'gtk': 'Cinnamon-Delight-Dark' if dark else 'Cinnamon-Delight',
            'icons': 'Tela-circle-dark' if dark else 'Tela-circle-light',
            'cinnamon': 'NOVIRA-Dark' if dark else 'NOVIRA',
            'cursor': 'Bibata-Modern-Classic', 'default': 'true'}]
    styles = {'styles': [{'name': 'NOVIRA', 'default': 'light', **variants}]}
    write(root, 'usr/share/cinnamon/styles.d/40_novira.styles', json.dumps(styles, indent=2)+'\n')


def write(root, path, text, mode=0o644):
    dest = root / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding='utf-8', newline='\n')
    dest.chmod(mode)


LANDSCAPES = {'Ha-Long': 'Vịnh Hạ Long', 'Hoi-An': 'Phố cổ Hội An',
              'Mu-Cang-Chai': 'Mù Cang Chải', 'Ho-Guom': 'Hồ Gươm',
              'Trang-An': 'Tràng An', 'Hue': 'Sông Hương · Huế',
              'Da-Lat': 'Trại Mát · Đà Lạt', 'Phu-Quoc': 'Bãi Sao · Phú Quốc'}


def install_landscapes(root, source, defaults):
    folder = Path('usr/share/novira/landscapes')
    pins = {name: digest for digest, name in (line.split() for line in
            Path(__file__).with_name('landscapes.sha256').read_text().splitlines())}
    collection = ET.Element('wallpapers')
    (root / folder).mkdir(parents=True)
    for key, title in LANDSCAPES.items():
        name = key + '.png'
        src = Path(source) / name
        if src.is_symlink() or not src.is_file() or src.stat().st_size > 10_000_000:
            raise ValueError('Missing or invalid landscape: ' + name)
        data = src.read_bytes()
        if hashlib.sha256(data).hexdigest() != pins[name]:
            raise ValueError('Unapproved landscape: ' + name)
        dest = root / folder / name
        dest.write_bytes(data)
        dest.chmod(0o644)
        item = ET.SubElement(collection, 'wallpaper', deleted='false')
        ET.SubElement(item, 'name').text = title
        ET.SubElement(item, 'filename').text = '/' + (folder / name).as_posix()
        ET.SubElement(item, 'options').text = 'zoom'
    xml = ET.tostring(collection, encoding='unicode') + '\n'
    write(root, 'usr/share/gnome-background-properties/novira-vietnam.xml', xml)
    # Cinnamon labels a collection from the last word of its filename.
    write(root, 'usr/share/cinnamon-background-properties/novira.xml', xml)
    for mode, key in [('light', 'Ha-Long'), ('dark', 'Hoi-An')]:
        defaults = defaults.replace('/usr/share/customos/branding/wallpapers/' + mode + '.svg',
                                    '/' + (folder / (key + '.png')).as_posix())
    return defaults


# Exact Preview 5 files. Keep the underlying programs, Mint updates and personal
# settings untouched. An upstream replacement follows the diversion on upgrade.
LEGACY_UI = {
    '/usr/share/applications/caramos-audit.desktop': 'dbfee59444d571a949ef55819780979dc7fdae5676c908e9b26c23d081168ccd',
    '/usr/share/applications/caramos-lab.desktop': '68503ba2115d7af28992b40b87c691f905493e88e2a45e25a466bccbf4fdf9c5',
    '/usr/share/applications/caramos-restore-look.desktop': '1f9464a57cf469f376ea8f30026bc4c68393d13af95260da16f1ac7eaf17d4a7',
    '/usr/share/applications/caramos-help.desktop': '25976601d991f31c2641bbb5f6380f4c92ba147c78623c39594bc5930336e8f7',
    '/usr/share/applications/caramos-update-center.desktop': 'b310c000ca04c7eeb64dd716dc7ff10e4242cb164112d7bb0a343dd5793596d1',
    '/usr/share/cinnamon-background-properties/caramos.xml': '11c8080f5387bbc4bd7f380ae22f09eca63c35525e16f685aa6d70fbdba3be83',
}


def ui_scripts(root):
    # Preflight every candidate before moving any. Never replace a local edit.
    manifest = '\n'.join(f'{digest} {path}' for path, digest in LEGACY_UI.items())
    write(root, 'DEBIAN/postinst', f'''#!/bin/sh
set -eu
[ "$1" = configure ] || exit 0
for phase in check divert; do
 while read -r digest path; do
  file="${{DPKG_ROOT:-}}$path"
  owner=$(dpkg-divert --listpackage "$path")
  [ "$owner" != {PACKAGE} ] || continue
  if [ -n "$owner" ] || [ -L "$file" ] || [ -L "$file.novira-hidden" ] || [ -e "$file.novira-hidden" ]; then
   echo "Conflicting NOVIRA UI path: $path" >&2; exit 1
  fi
  [ -e "$file" ] || continue
  if [ ! -f "$file" ] || [ "$(sha256sum < "$file")" != "$digest  -" ]; then
   echo "Unreviewed NOVIRA UI source: $path" >&2; exit 1
  fi
  if [ "$phase" = divert ]; then
   dpkg-divert --package {PACKAGE} --add --rename --divert "$path.novira-hidden" "$path"
  fi
 done <<'EOF'
{manifest}
EOF
done
''', 0o755)


def stage(root, dconf):
    root = Path(root)
    data = Path(__file__).parent / 'data'
    write(root, 'DEBIAN/control', f'''Package: {PACKAGE}
Version: {VERSION}
Architecture: all
Maintainer: Dong Duong Tech <novira@localhost>
Depends: dpkg (>= 1.19.0), dconf-service, cinnamon, nemo, python-nemo, customos-branding, gnome-system-monitor, flameshot, python3-gi, gir1.2-gtk-3.0, libnotify-bin, zenity, ca-certificates
Section: x11
Priority: optional
Description: NOVIRA Windows-inspired Cinnamon desktop defaults
 Bottom taskbar, original wallpaper, familiar shortcuts and recent-file privacy.
 User preferences retain priority; activation requires a new login.
''')
    write(root, 'etc/dconf/profile/user', PROFILE)
    database = root / 'etc/dconf/db/customos'
    database.parent.mkdir(parents=True, exist_ok=True)
    defaults = (data / '00-customos-desktop').read_text(encoding='utf-8')
    if 'NOVIRA_UHD_DIR' in os.environ:
        defaults = install_landscapes(root, os.environ['NOVIRA_UHD_DIR'], defaults)
    with tempfile.TemporaryDirectory() as tmp:
        write(Path(tmp), '00-customos-desktop', defaults)
        subprocess.run([str(dconf), 'compile', str(database), tmp], check=True)
    database.chmod(0o644)
    write(root, 'usr/share/customos/desktop/00-customos-desktop', defaults)
    write(root, 'usr/bin/novira-screenshot',
          Path(__file__).with_name('screenshot.py').read_text(encoding='utf-8'), 0o755)
    # Register a native page without changing Cinnamon's own modules. Keep the
    # command and desktop ID available for users with existing launchers.
    write(root, 'usr/share/cinnamon/cinnamon-settings/modules/cs_novira.py', appearance_source())
    write(root, 'usr/lib/novira/display-policy',
          Path(__file__).with_name('display_policy.py').read_text(encoding='utf-8'), 0o755)
    write(root, 'usr/share/glib-2.0/schemas/org.novira.desktop.gschema.xml',
          (data / 'org.novira.desktop.gschema.xml').read_text(encoding='utf-8'))
    write(root, 'usr/bin/novira-appearance', '#!/bin/sh\nexec /usr/bin/cinnamon-settings novira\n', 0o755)
    extension = 'usr/share/cinnamon/extensions/panel-menu@novira/'
    for name in ('metadata.json', 'extension.js'):
        write(root, extension + name, (data / 'panel-menu' / name).read_text(encoding='utf-8'))
    center = 'notification-center@novira'
    for name in ('metadata.json', 'extension.js', 'stylesheet.css'):
        write(root, f'usr/share/cinnamon/extensions/{center}/{name}',
              (data / center / name).read_text(encoding='utf-8'))
    write(root, 'usr/share/nemo-python/extensions/novira_drives.py',
          Path(__file__).with_name('novira_drives.py').read_text(encoding='utf-8'))
    nemo = runpy.run_path(str(Path(__file__).with_name('sync_nemo.py')))
    write(root, nemo['EXPLORER'], Path(__file__).with_name('nemo_explorer.py').read_text(encoding='utf-8'))
    write(root, nemo['RELOAD'], nemo['RELOAD_DEFAULT'].decode('utf-8'))
    write(root, 'usr/bin/novira-get-zalo', Path(__file__).with_name('zalo_download.py').read_text(encoding='utf-8'), 0o755)
    write(root, 'usr/share/applications/novira-get-zalo.desktop', '''[Desktop Entry]
Type=Application
Name=Download Zalo PC for Windows
Name[en]=Download Zalo PC for Windows
Name[vi]=Tải Zalo PC cho Windows
Comment=Download the verified installer only
Comment[en]=Download the verified installer only
Comment[vi]=Chỉ tải và kiểm tra bộ cài từ máy chủ chính thức
Icon=folder-download
Exec=/usr/bin/novira-get-zalo
Terminal=false
Categories=Utility;
''')
    write(root, 'usr/share/applications/novira-appearance.desktop', '''[Desktop Entry]
Type=Application
Name=NOVIRA Appearance
Name[en]=NOVIRA Appearance
Name[vi]=Giao diện NOVIRA
Comment=Choose light or dark mode
Comment[en]=Choose light or dark mode
Comment[vi]=Chọn chế độ sáng hoặc tối
Exec=novira-appearance
NoDisplay=true
Icon=preferences-desktop-theme
Categories=Settings;DesktopSettings;
OnlyShowIn=X-Cinnamon;
''')
    install_themes(root)
    ui_scripts(root)
    write(root, 'DEBIAN/preinst', f'''#!/bin/sh
set -eu
case "$1" in install|upgrade)
 path=/etc/dconf/profile/user
 owner=$(dpkg-divert --listpackage "$path")
 if [ -n "$owner" ] && [ "$owner" != {PACKAGE} ]; then
  echo 'Refusing foreign dconf profile diversion' >&2; exit 1
 fi
 if [ -z "$owner" ]; then
  check_path="${{DPKG_ROOT:-}}$path"
  if [ -L "$check_path" ] || [ ! -f "$check_path" ] || [ -e "$check_path.customos-upstream" ] || [ -L "$check_path.customos-upstream" ]; then
   echo 'Refusing missing/symlink/occupied dconf profile' >&2; exit 1
  fi
  expected=$(printf 'user-db:user\\nsystem-db:local')
  if [ "$(cat "$check_path")" != "$expected" ]; then
   echo 'Custom dconf profile requires explicit integration review' >&2; exit 1
  fi
  database="${{DPKG_ROOT:-}}/etc/dconf/db/customos"
  if [ -e "$database" ] || [ -L "$database" ]; then
   echo 'Refusing existing CustomOS dconf database' >&2; exit 1
  fi
 else
  check_path="${{DPKG_ROOT:-}}$path"
  expected=$(printf 'user-db:user\\nsystem-db:customos\\nsystem-db:local')
  if [ -L "$check_path" ] || [ ! -f "$check_path" ] || [ "$(cat "$check_path")" != "$expected" ]; then
   echo 'Modified CustomOS dconf profile requires integration review' >&2; exit 1
  fi
 fi
 dpkg-divert --package {PACKAGE} --add --rename --divert "$path.customos-upstream" "$path"
esac
''', 0o755)
    write(root, 'DEBIAN/postrm', f'''#!/bin/sh
set -eu
case "$1" in remove|abort-install)
 for path in {' '.join(LEGACY_UI)}; do
  if [ "$(dpkg-divert --listpackage "$path")" = {PACKAGE} ]; then
   dpkg-divert --package {PACKAGE} --remove --rename --divert "$path.novira-hidden" "$path"
  fi
 done
 path=/etc/dconf/profile/user
 if [ "$(dpkg-divert --listpackage "$path")" = {PACKAGE} ]; then
  dpkg-divert --package {PACKAGE} --remove --rename --divert "$path.customos-upstream" "$path"
 fi
esac
''', 0o755)
    write(root, 'usr/share/doc/customos-desktop-defaults/README.md', Path(__file__).with_name('README.md').read_text())
    write(root, 'usr/share/doc/customos-desktop-defaults/copyright', '''Copyright: 2026 CustomOS contributors
License: GPL-3.0-or-later
On Debian systems the complete license is /usr/share/common-licenses/GPL-3.
Inherited applet identifiers/settings are retained from CaramOS/Cinnamon.
No upstream files or copyright notices are removed.
''')
    root.chmod(0o755)
    for directory in root.rglob('*'):
        if directory.is_dir():
            directory.chmod(0o755)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--dconf', type=Path, default=Path('/usr/bin/dconf'))
    a = p.parse_args()
    root = a.output / 'package-root'
    if root.exists():
        p.error('Use a fresh output directory; existing stage is preserved')
    root.mkdir(parents=True)
    stage(root, a.dconf)
    artifact = a.output / f'{PACKAGE}_{VERSION}_all.deb'
    subprocess.run(['dpkg-deb', '--root-owner-group', '--build', str(root), str(artifact)], check=True)
    print(artifact)


if __name__ == '__main__':
    main()
