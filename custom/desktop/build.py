#!/usr/bin/env python3
"""Build native desktop defaults without installing or changing a session."""
import argparse
from pathlib import Path
import subprocess

PACKAGE = 'customos-desktop-defaults'
VERSION = '0.1.0~dev1'
PROFILE = 'user-db:user\nsystem-db:customos\nsystem-db:local\n'


def write(root, path, text, mode=0o644):
    dest = root / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding='utf-8', newline='\n')
    dest.chmod(mode)


def stage(root, dconf):
    root = Path(root)
    data = Path(__file__).parent / 'data'
    write(root, 'DEBIAN/control', f'''Package: {PACKAGE}
Version: {VERSION}
Architecture: all
Maintainer: CustomOS Project <customos@localhost>
Depends: dpkg (>= 1.19.0), dconf-service, cinnamon, nemo, customos-branding, gnome-system-monitor
Section: x11
Priority: optional
Description: Native CustomOS Cinnamon desktop defaults
 Bottom taskbar, original wallpaper, familiar shortcuts and recent-file privacy.
 User preferences retain priority; activation requires a new login.
''')
    write(root, 'etc/dconf/profile/user', PROFILE)
    database = root / 'etc/dconf/db/customos'
    database.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(dconf), 'compile', str(database), str(data)], check=True)
    database.chmod(0o644)
    write(root, 'usr/share/customos/desktop/00-customos-desktop', (data / '00-customos-desktop').read_text())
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
