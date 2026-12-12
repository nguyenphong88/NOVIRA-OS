#!/usr/bin/python3 -I
"""Explicit per-user lab opt-in with rollback. Never run as a postinst."""
import json
import os
from pathlib import Path
import subprocess
import sys

HANDLER = 'novira-windows-bridge.desktop'
TYPES = ('application/vnd.microsoft.portable-executable', 'application/x-msi',
         'application/x-msdownload', 'application/x-ms-dos-executable',
         'application/x-dosexec', 'application/x-ms-installer')


def mime(*args):
    return subprocess.check_output(['/usr/bin/xdg-mime', *args], text=True).strip()


def configure(file, enable):
    current = {t: mime('query', 'default', t) for t in TYPES}
    if enable:
        if not all(current.values()) or HANDLER in current.values():
            raise ValueError('Need existing handlers for safe rollback')
        file.parent.mkdir(parents=True, exist_ok=True)
        with file.open('x') as out:
            json.dump(current, out)
        try:
            for t in TYPES:
                mime('default', HANDLER, t)
            if any(mime('query', 'default', t) != HANDLER for t in TYPES):
                raise RuntimeError('Handler change failed')
        except Exception:
            configure(file, False)
            raise
    else:
        previous = json.loads(file.read_text())
        for t in TYPES:
            if current[t] == HANDLER:
                mime('default', previous[t], t)
                if mime('query', 'default', t) != previous[t]:
                    raise RuntimeError('Restore failed')
        file.unlink()


if __name__ == '__main__':
    if os.geteuid() == 0 or sys.argv[1:] not in (['enable'], ['restore']):
        sys.exit('Use enable or restore as a desktop user')
    configure(Path.home() / '.local/state/novira/mime.json', sys.argv[1] == 'enable')
