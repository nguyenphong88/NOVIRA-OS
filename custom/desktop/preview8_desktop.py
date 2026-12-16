#!/usr/bin/python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Install the Preview 8 desktop experiment for the active user only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess

UUID = 'notification-center@novira'
KEY = 'enabled-extensions'
PARTS = ('metadata.json', 'extension.js', 'stylesheet.css')
BASE = Path(__file__).resolve().parent


def checked(path):
    if path.is_symlink() or path.resolve() != path:
        raise ValueError(f'Unexpected link at {path.name}')
    return path


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def deploy(home, settings, sync, tray, undo):
    share = home / '.local/share'
    ext = share / 'cinnamon/extensions' / UUID
    files = {checked(ext / f): BASE / UUID / f for f in PARTS}
    files[checked(share / 'nemo-python/extensions/novira_drives.py')] = BASE / 'novira_drives.py'
    ledger = checked(home / '.local/state/novira-desktop-preview8.json')
    old_tray = checked((home / tray['PROFILE']).with_name('.novira-tray-v1.backup'))
    enabled = settings.get_strv(KEY)
    if ledger.exists():
        state = json.loads(ledger.read_bytes())
        for path in files:
            if path.exists() and digest(path.read_bytes()) != state['hashes'][path.name]:
                raise ValueError(f'Locally modified file {path.name}')
        if not undo:
            if any(not f.exists() or f.read_bytes() != src.read_bytes() for f, src in files.items()):
                raise ValueError('Undo earlier preview first')
            if UUID not in enabled:
                raise ValueError('Extension disabled. Undo first.')
            return
    elif undo:
        return
    else:
        if ext.exists() or any(f.exists() for f in files) or UUID in enabled:
            raise ValueError('Existing installation, leaving it untouched')
        payload = {p: src.read_bytes() for p, src in files.items()}
        state = {'hashes': {p.name: digest(b) for p, b in payload.items()},
                 'tray': not old_tray.exists(), 'default': settings.get_user_value(KEY) is None}
        ledger.parent.mkdir(parents=True, exist_ok=True)
        with ledger.open('x') as out:
            json.dump(state, out)
        try:
            ext.mkdir(parents=True)
            for path, data in payload.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open('xb') as out:
                    out.write(data)
            if state['tray']:
                tray['apply']()
            if not settings.set_strv(KEY, enabled + [UUID]):
                raise ValueError('Cannot enable extension')
            sync()
            return
        except Exception:
            deploy(home, settings, sync, tray, True)
            raise

    if UUID in enabled:
        keep = [value for value in enabled if value != UUID]
        if state['default'] and keep == list(settings.get_default_value(KEY).unpack()):
            settings.reset(KEY)
        elif not settings.set_strv(KEY, keep):
            raise ValueError('Cannot disable extension')
        sync()
        if UUID in settings.get_strv(KEY):
            raise ValueError('Extension still enabled')
    if state['tray'] and old_tray.exists():
        tray['apply'](undo=True)
    for path in files:
        if checked(path).exists() and digest(path.read_bytes()) == state['hashes'][path.name]:
            path.unlink()
    if ext.is_dir() and not any(ext.iterdir()):
        ext.rmdir()
    ledger.unlink()


if __name__ == '__main__':
    from gi.repository import Gio
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--enable', action='store_true')
    mode.add_argument('--undo', action='store_true')
    args = parser.parse_args()
    if not os.getuid():
        parser.error('Run as the desktop user')
    if not args.undo:
        version = subprocess.check_output(['/usr/bin/dpkg-query', '-W', '-f=${Version}',
                                           'customos-desktop-defaults'], text=True)
        if version != '0.1.9~dev2':
            parser.error('Requires NOVIRA Preview 8')
    deploy(Path.home().resolve(), Gio.Settings.new('org.cinnamon'), Gio.Settings.sync,
           runpy.run_path(str(BASE / 'notifications.py')), args.undo)
    print('OK')
