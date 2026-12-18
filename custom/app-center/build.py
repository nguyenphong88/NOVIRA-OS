#!/usr/bin/env python3
"""Separate reviewed catalog package and fixed recipe; no host installation."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess

PACKAGE = 'customos-app-catalog'
VERSION = '0.1.4~dev1'
UPSTREAM_DIGEST = '833c9a73ef69042ceb5b5e4cec8371f034f7ac070ee68b2c9bab46c166ac4245'
ENTRY = '/usr/share/caramos-app-center/catalog.json'

def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()

def catalog(data):
    if digest(data) != UPSTREAM_DIGEST:
        raise ValueError('Unknown upstream catalog revision; review changes before building')
    result = copy.deepcopy(data)
    for step in result['steps']:
        step['apps'] = [item for item in step['apps'] if item not in ('caramos-business', 'chitup-office', 'ky-so-da-nang', 'libreoffice', 'obsidian', 'onlyoffice', 'teams', 'wps-office', 'zalo-full')]
        step['default'] = []
        if step['id'] == 'office':
            step['apps'].insert(0, 'artcraft-launcher')
        if step['id'] == 'extras':
            step['apps'].append('misterdownloadmanager')
    result['steps'] = [step for step in result['steps'] if step['apps']]
    result['apps'].append({
        'id': 'artcraft-launcher', 'name': 'ArtCraft Launcher', 'category': 'office',
        'install': {'recipe': 'artcraft-launcher'}, 'detect': {'deb': 'artcraft-launcher'},
        'icon_name': 'applications-office', 'size_mb': 55, 'website': 'https://getartcraft.com/',
        'summary': {'vi': 'Cài và quản lý Craft Apps bằng Launcher chính thức.', 'en': 'Install and manage Craft Apps with the official launcher.'},
        'pros': {'vi': ['Ứng dụng native Linux; quản lý các Craft Apps trong Launcher.'], 'en': ['Native Linux launcher; manages Craft Apps.']},
        'cons': {'vi': ['Bản thử nghiệm; cần mạng để tải ứng dụng. Chưa xác nhận tương thích Microsoft Office đầy đủ.'],
                 'en': ['Early release; downloads need a network. Complete Microsoft Office compatibility is unverified.']},
        'remove_note': {'vi': 'Gỡ Launcher không tự xóa tài liệu hay các Craft Apps đã cài riêng.',
                        'en': 'Removing the launcher does not automatically remove documents or separately installed Craft Apps.'},
    })
    result['apps'].append({
        'id': 'misterdownloadmanager', 'name': 'Mister Download Manager', 'category': 'internet',
        'install': {'recipe': 'misterdownloadmanager'}, 'detect': {'deb': 'misterdownloadmanager'},
        'icon_name': 'folder-download', 'size_mb': 44,
        'website': 'https://github.com/anefzaoui/misterdownloadmanager',
        'summary': {'vi': 'Quản lý và tiếp tục tải tệp.', 'en': 'Manage and resume downloads.'},
        'pros': {'vi': ['Có gói Linux cho máy 64 bit.'], 'en': ['Native Linux package for x86-64.']},
        'cons': {'vi': ['Chưa kiểm thử tích hợp trình duyệt trên NOVIRA.'],
                 'en': ['Browser integration has not been tested on NOVIRA.']},
        'remove_note': {'vi': 'Chỉ gỡ gói ứng dụng. Giữ lại các tệp đã tải.',
                        'en': 'Remove the application package and keep downloaded files.'},
    })
    return result

def write(root, name, text, mode=0o644):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8', newline='\n')
    path.chmod(mode)

def catalog_payload(source):
    data = catalog(json.loads(source.read_text(encoding='utf-8')))
    return json.dumps(data, ensure_ascii=False, indent=2) + '\n'

def stage(root, source):
    payload = catalog_payload(source)
    write(root, 'DEBIAN/control', f'''Package: {PACKAGE}
Version: {VERSION}
Architecture: all
Maintainer: CustomOS Project <customos@localhost>
Depends: caramos-app-center (= 1.2.0), python3
Section: admin
Priority: optional
Description: Separate CustomOS App Center catalog and reviewed download recipes
 Retains inherited installation/protected-package backends and installed-app data.
''')
    write(root, 'usr/share/customos/app-center/catalog.json', payload)
    link = root / ENTRY.lstrip('/')
    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to('../customos/app-center/catalog.json')
    recipe = Path(__file__).with_name('src').joinpath('artcraft_recipe.py').read_text(encoding='utf-8')
    for name in ('artcraft-launcher', 'misterdownloadmanager'):
        write(root, 'usr/share/caramos-app-center/recipes/' + name, recipe, 0o755)
    write(root, 'DEBIAN/preinst', f'''#!/bin/sh
set -eu
case "$1" in install|upgrade)
 owner=$(dpkg-divert --listpackage {ENTRY})
 case "$owner" in
  '') {{ [ ! -e {ENTRY}.customos-upstream ] && [ ! -L {ENTRY}.customos-upstream ]; }} || {{ echo 'Refusing occupied catalog backup' >&2; exit 1; }}
      dpkg-divert --package {PACKAGE} --add --rename --divert {ENTRY}.customos-upstream {ENTRY} ;;
  {PACKAGE}) : ;;
  *) echo 'Refusing foreign catalog diversion' >&2; exit 1 ;;
 esac
esac
''', 0o755)
    write(root, 'DEBIAN/postrm', f'''#!/bin/sh
set -eu
case "$1" in remove|purge|abort-install)
 if [ "$(dpkg-divert --listpackage {ENTRY})" = {PACKAGE} ]; then
  dpkg-divert --package {PACKAGE} --remove --rename --divert {ENTRY}.customos-upstream {ENTRY}
 fi
esac
''', 0o755)
    write(root, 'usr/share/doc/customos-app-catalog/README.md', Path(__file__).with_name('README.md').read_text(encoding='utf-8'))
    write(root, 'usr/share/doc/customos-app-catalog/copyright', '''CustomOS App Catalog
Copyright 2026 CustomOS contributors
Original catalog copyright 2026 Vietnam Linux Family
License: GPL-3.0-or-later
Generated catalog retains CaramOS App Center GPL-3.0 data and attribution.
Upstream: https://github.com/VN-Linux-Family/CaramOS-app-center
Full GPL text: /usr/share/common-licenses/GPL-3
''')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.output / 'package-root'
    if root.exists():
        parser.error('Use a fresh output directory; existing stage preserved')
    root.mkdir(parents=True)
    stage(root, args.catalog)
    target = args.output / f'{PACKAGE}_{VERSION}_all.deb'
    subprocess.run(['dpkg-deb', '--root-owner-group', '--build', str(root), str(target)], check=True)
    print(target)

if __name__ == '__main__':
    main()
