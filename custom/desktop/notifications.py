#!/usr/bin/python3 -I
"""NOVIRA Cinnamon notification tray. User opt-in or offline image defaults."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

UUID = 'notifications@cinnamon.org'
SCHEMA = Path('usr/share/cinnamon/applets') / UUID / 'settings-schema.json'
PROFILE = Path('.config/cinnamon/spices') / UUID / (UUID + '.json')
SHA = '99b2b855a25e573b97fc8ca1801fd63a036bc8afd6121c8e13aacb8a7d98e4d5'
CHANGES = {'showEmptyTray': True, 'showNotificationCount': True, 'showNewestFirst': True,
           'keyOpen': '<Super>a::<Super>n'}


def defaults(raw):
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError('Cinnamon schema changed. Review notification settings first.')
    obj = json.loads(raw)
    for item in obj.values():
        if 'default' in item:
            item['value'] = item['default']
    obj['__md5__'] = hashlib.md5(raw, usedforsecurity=False).hexdigest()
    return obj


def update(profile, base, undo=False, keys=CHANGES):
    if profile.get('__md5__') != base['__md5__']:
        raise ValueError('Unsupported Cinnamon profile')
    for key, value in CHANGES.items():
        old = base[key]['value']
        current = profile[key]['value']
        if key in keys and current == (value if undo else old):
            profile[key]['value'] = old if undo else value
    return profile


def apply(root=None, undo=False):
    image = root is not None
    if image:
        root = root.resolve(strict=True)
        if root == Path(root.anchor) or undo:
            raise ValueError('Offline tree required')
        home = root / 'etc/skel'
    else:
        if not os.getuid():
            raise ValueError('Run as the desktop user')
        root, home = Path('/'), Path.home().resolve()
    schema, dest = root / SCHEMA, home / PROFILE
    if schema.resolve() != schema or dest.resolve() != dest:
        raise ValueError('Unexpected symlink')
    base = defaults(schema.read_bytes())
    if not image and not dest.is_file():
        raise ValueError('Add the Cinnamon notifications applet first')
    before = dest.read_bytes() if dest.exists() else None
    original = json.loads(before) if before is not None else defaults(schema.read_bytes())
    keys = CHANGES
    if not image:
        from gi.repository import Gio
        prefs = Gio.Settings.new('org.cinnamon.desktop.notifications')
        bottom = 'bottom-notifications'
        saved = dest.with_name('.novira-tray-v1.backup')
        if saved.is_symlink():
            raise ValueError('Unexpected backup path')
        if saved.exists():
            state = json.loads(saved.read_bytes())
        elif undo:
            return
        else:
            state = {'keys': [k for k in CHANGES if original[k]['value'] == base[k]['value']],
                     'move': prefs.get_user_value(bottom) is None and not prefs.get_boolean(bottom)}
        keys = state['keys']
    profile = update(original, base, undo, keys)
    if not image and not saved.exists():
        with saved.open('x') as handle:
            json.dump(state, handle)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
        tmp.write((json.dumps(profile, ensure_ascii=False, indent=4) + '\n').encode())
        if image:
            os.fchmod(tmp.fileno(), 0o644)
    path = Path(tmp.name)
    try:
        if (dest.read_bytes() if dest.exists() else None) != before:
            raise ValueError('Settings changed during update')
        path.replace(dest)
    finally:
        path.unlink(missing_ok=True)
    if not image:
        if state['move']:
            if undo and prefs.get_boolean(bottom):
                prefs.reset(bottom)
            elif not undo and prefs.get_user_value(bottom) is None:
                prefs.set_boolean(bottom, True)
            Gio.Settings.sync()
        if undo:
            saved.unlink()
        try:
            subprocess.run(['/usr/bin/gdbus', 'call', '--session', '--dest', 'org.Cinnamon',
                            '--object-path', '/org/Cinnamon', '--method', 'org.Cinnamon.updateSetting',
                            UUID, UUID, 'showEmptyTray', json.dumps(profile['showEmptyTray']['value'])],
                           timeout=15, check=True, stdout=subprocess.DEVNULL)
        except (OSError, subprocess.SubprocessError):
            print('Đăng xuất rồi đăng nhập lại. / Sign out and back in.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--rootfs', type=Path)
    action.add_argument('--enable', action='store_true')
    action.add_argument('--undo', action='store_true')
    args = parser.parse_args()
    apply(args.rootfs, args.undo)
    print('OK. Đăng xuất rồi đăng nhập lại nếu cần. / Sign out and back in if needed.')
