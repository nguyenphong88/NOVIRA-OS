#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Recreate the optional user add-on without the ISO, VM or any user settings."""
import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'custom/desktop'
FILES = ('notifications.py', 'NOVIRA-Desktop.sh', 'preview8_desktop.py', 'novira_drives.py',
         'data/notification-center@novira/extension.js',
         'data/notification-center@novira/metadata.json',
         'data/notification-center@novira/stylesheet.css')


def build(output):
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'w') as archive:
        for name in FILES:
            path = 'NOVIRA-Desktop/' + name.removeprefix('data/')
            entry = zipfile.ZipInfo(path, (2026, 12, 16, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = (0o100755 if name.endswith('.sh') else 0o100644) << 16
            data = (SOURCE / name).read_bytes().replace(b'\r\n', b'\n')
            archive.writestr(entry, data, zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise ValueError('Bad ZIP')
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    Path(str(output) + '.sha256').write_bytes(f'{digest}  {output.name}\n'.encode())
    print(output, digest)


if __name__ == '__main__':
    build(ROOT / 'artifacts/customos/NOVIRA-Desktop-Preview8.zip')
