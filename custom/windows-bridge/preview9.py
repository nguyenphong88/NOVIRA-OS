#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Initialize file associations for new Preview 9 users in an offline image."""
import configparser
import json
from pathlib import Path
import sys

from associations import HANDLER, TYPES

FALLBACK = 'caramos-app-center-windows.desktop'


def regular(path):
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError('Invalid staged file ' + str(path))
    return path.read_text(encoding='utf-8')


def configure(root):
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline image only')
    for name, command in ((HANDLER, '/usr/bin/novira-windows-bridge %f'),
                          (FALLBACK, '/usr/bin/caramos-app-center --windows-file %f')):
        desktop = regular(root / 'usr/share/applications' / name).splitlines()
        if 'Exec=' + command not in desktop:
            raise ValueError('Unexpected desktop command')
        types, = [line[9:].split(';') for line in desktop if line.startswith('MimeType=')]
        if not set(TYPES).issubset(types):
            raise ValueError('Missing MIME types')
    skel = root / 'etc/skel'
    dest = skel / '.config/mimeapps.list'
    previous = skel / '.local/state/novira/mime.json'
    if previous.resolve() != previous or previous.is_symlink():
        raise ValueError('Unexpected link')
    text = regular(dest)
    reader = configparser.ConfigParser(interpolation=None, strict=True)
    reader.read_string(text)
    defaults = reader['Default Applications']
    restore = dict.fromkeys(TYPES, FALLBACK)
    if previous.exists():
        if json.loads(regular(previous)) != restore or not all(defaults.get(t) == HANDLER for t in TYPES):
            raise ValueError('Unexpected prior profile')
        return
    if any(t in defaults for t in TYPES):
        raise ValueError('Existing associations must be reviewed')
    header = '[Default Applications]\n'
    if text.count(header) != 1:
        raise ValueError('Missing defaults')
    content = text.replace(header, header + ''.join(t + '=' + HANDLER + '\n' for t in TYPES))
    previous.parent.mkdir(parents=True, exist_ok=True)
    with previous.open('x', encoding='utf-8') as out:
        previous.chmod(0o600)
        json.dump(restore, out)
    dest.write_text(content, encoding='utf-8')


if __name__ == '__main__':
    configure(Path(sys.argv[1]))
