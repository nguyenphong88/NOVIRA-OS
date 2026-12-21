#!/usr/bin/python3 -IBS
"""Local, read-only inventory for the calling NOVIRA account. No update entry point."""
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

if __name__ == '__main__':
    sys.path.insert(0, '/usr/lib/novira-windows-bridge')

import office_bundle as pins
from bridge_updates import stable_id

# Match both the prefix key and reviewed main executable. Do not trust .name,
# registry strings, shortcut commands, or user-controlled filenames as metadata.
KNOWN = {
    # Older Bridge packages have no ZALO_OLD_SETUP constant. This is a
    # read-only identity, never an instruction to run an older installer.
    '65ccc7667d2da32a8eaea8cb26b793573455bed9e61e893cf699a52236831c9f':
        ('Zalo PC', '26.11.11', 'users/wine/AppData/Local/Programs/Zalo/Zalo-26.11.11/Zalo.exe',
         '5418ecca846d74eb66ced594a2f90e89effa6c841caa82ca42c8492d0482aa54'),
    pins.ZALO_SETUP: ('Zalo PC', '26.11.12',
                      'users/wine/AppData/Local/Programs/Zalo/Zalo-26.11.12/Zalo.exe',
                      '7d5e8900760f998ae965294ae86c434d27b254fcdba668a84c3d7ec176890641'),
    pins.MSI.sha256: ('HTKK', '5.8.6', pins.HTKK_MAIN, pins.HTKK_MAIN_SHA256),
    pins.ITAX.sha256: ('iTaxViewer', '2.9.3', pins.ITAX_MAIN, pins.ITAX_MAIN_SHA256),
    pins.ULTRA.sha256: ('UltraViewer', '6.6.133',
                        'Program Files (x86)/UltraViewer/UltraViewer_Desktop.exe',
                        '6b5e3ae17ee99629c842e6bd17ade280a513bb5f78280114c68835449caedfe0'),
}
if hasattr(pins, 'CRM'):  # Added after lab12.21
    KNOWN[pins.CRM.sha256] = ('TCSOFT CRM', '5.0.8', pins.CRM_MAIN, pins.CRM_MAIN_SHA256)


def public_id(uid, app):
    return hashlib.sha256(f'novira:inventory:1:{uid}:{app}'.encode('ascii')).hexdigest()


def row(uid, legacy, *, busy=False, verified=False):
    known = KNOWN.get(legacy)
    name, version = (known[:2] if known and verified else ('Ứng dụng Windows', None))
    state, reason = 'unknown', 'Chưa xác minh được phiên bản đã cài.'
    if version:
        state, reason = 'unsupported', 'Chưa có quy trình cập nhật đã xác minh.'
    if busy:
        state, reason = 'busy', 'Bridge đang giữ khóa của bản cài.'
    return dict(install_id=public_id(uid, stable_id(legacy)), name=name, installed_version=version,
                target_version=None, state=state, checked_at=None, reason=reason)


def directory(stack, parent, name, uid, mask=0o022):
    fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    stack.callback(os.close, fd)
    info = os.fstat(fd)
    if info.st_uid != uid or info.st_mode & mask:
        raise PermissionError
    return fd


def matches(drive, uid, profile):
    _, _, relative, expected = profile
    with ExitStack() as stack:
        *folders, name = relative.split('/')
        for part in folders:
            drive = directory(stack, drive, part, uid, 0o002)
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=drive)
        stack.callback(os.close, fd)
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != uid
                or info.st_mode & 0o002 or not 64 <= info.st_size <= 512 * 1024 * 1024):
            return False
        sha = hashlib.sha256()
        left = info.st_size
        while left:
            block = os.read(fd, min(left, 1048576))
            if not block:
                return False
            sha.update(block)
            left -= len(block)
        return sha.hexdigest() == expected and info.st_ctime_ns == os.fstat(fd).st_ctime_ns


def inspect(base, legacy, uid):
    import fcntl
    with ExitStack() as stack:
        prefix = directory(stack, base, legacy, uid, 0o077)
        try:
            fcntl.flock(prefix, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return row(uid, legacy, busy=True)
        drive = directory(stack, prefix, 'drive_c', uid, 0o002)
        try:
            verified = legacy in KNOWN and matches(drive, uid, KNOWN[legacy])
        except OSError:
            verified = False
        return row(uid, legacy, verified=verified)


def inventory(home, uid):
    if not home.is_absolute() or home.resolve(strict=True) != home:
        raise PermissionError
    with ExitStack() as stack:
        fd = directory(stack, None, home, uid)
        try:
            for part in ('.local', 'share', 'novira', 'bridge'):
                fd = directory(stack, fd, part, uid)
        except FileNotFoundError:
            return []
        apps = []
        for key in os.listdir(fd):
            if re.fullmatch('[0-9a-f]{64}', key):
                try:
                    apps.append(inspect(fd, key, uid))
                except (FileNotFoundError, PermissionError, NotADirectoryError):
                    continue
        return sorted(apps, key=lambda app: app['install_id'])


def current_account():
    import pwd
    uid = os.getuid()
    if not uid or uid != os.geteuid() or os.getgid() != os.getegid() or 'SUDO_UID' in os.environ:
        raise PermissionError
    return inventory(Path(pwd.getpwuid(uid).pw_dir), uid)


def main(argv, output):
    if argv != ['--json-v1']:
        return 2
    try:
        result = {'schema': 1, 'apps': current_account()}
        output.write((json.dumps(result, ensure_ascii=False) + '\n').encode('utf-8'))
    except (OSError, KeyError, RuntimeError, ValueError):
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:], sys.stdout.buffer))
