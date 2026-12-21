# SPDX-License-Identifier: GPL-3.0-or-later
"""NOV-001. Change only the pinned Deb822 stanza in an offline NOVIRA build."""

import argparse
from hashlib import sha256
import os
from pathlib import Path
import stat
import tempfile

from check import check, entries, inherited, source_files


SOURCE = Path('etc/apt/sources.list.d/caramos-ppa.sources')
PIN = '6e1fb316ac4129dbc55da4cdb2397f05dca00481d8eae95e4ec8cd3eed7e7af3'
DISABLE = b'Enabled: no\n'


def pinned(target):
    info = target.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError('expected a single regular source')
    if os.name == 'posix' and (stat.S_IMODE(info.st_mode) != 0o644
                               or (info.st_uid, info.st_gid) != (os.geteuid(), os.getegid())):
        raise ValueError('unexpected source permissions or owner')
    data = target.read_bytes()
    if sha256(data.removeprefix(DISABLE)).hexdigest() != PIN:
        raise ValueError('unreviewed source bytes')
    return data


def offline(root, writing, *, allow_absent=False):
    if not root.is_absolute() or root == Path(root.anchor) or root.resolve(strict=True) != root:
        raise ValueError('expected canonical absolute offline path')
    target = root / SOURCE
    if allow_absent and not os.path.lexists(target):
        if target.parent.resolve(strict=True) != target.parent or not target.parent.is_dir():
            raise ValueError('redirected sources directory')
    elif target.resolve(strict=True) != target:
        raise ValueError('redirected source')
    if writing:
        marker = root.parent / 'INTEGRATED'
        if (root.parts[-3:] != ('build', 'customos', 'squashfs')
                or marker.is_symlink() or not marker.is_file()):
            raise ValueError('expected integrated NOVIRA staging tree')
        if os.name == 'posix':
            for part in (Path('etc'), SOURCE.parent.parent, SOURCE.parent, SOURCE):
                live = Path('/') / part
                if (root / part).is_mount() or (live.exists() and (root / part).exists()
                                                and live.samefile(root / part)):
                    raise ValueError('mounted or live APT path')
    return target


def other_sources(root, target):
    snapshot = {}
    active = False
    for path in source_files(root):
        if path == target:
            continue
        snapshot[path] = sha256(path.read_bytes()).digest()
        for uri in entries(path):
            if inherited(uri):
                raise ValueError('another active PPA declaration')
            active = True
    if not active:
        raise ValueError('missing other active sources')
    return snapshot


def replace(target, before, after):
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        pending = Path(tmp) / 'pending'
        with pending.open('xb') as stream:
            stream.write(after)
            stream.flush()
            os.fsync(stream.fileno())
        pending.chmod(0o644)
        if pinned(pending) != after or pinned(target) != before:
            raise ValueError('source changed during staging')
        os.replace(pending, target)


def run(root, action):
    if action not in ('apply', 'verify', 'restore'):
        raise ValueError('unknown action')
    target = offline(root, action != 'verify')
    before = pinned(target)
    original = before.removeprefix(DISABLE)
    after = original if action == 'restore' else DISABLE + original
    changed = before != after
    if changed and action == 'verify':
        raise ValueError('PPA still enabled')
    others = other_sources(root, target) if action != 'restore' else None
    if changed:
        replace(target, before, after)
    try:
        if pinned(target) != after:
            raise ValueError('unexpected final bytes')
        if others is not None and (other_sources(root, target) != others or check(root) != 0):
            raise ValueError('APT source verification failed')
    except (OSError, ValueError):
        if changed:
            replace(target, after, before)
        raise
    return changed


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('apply', 'verify', 'restore'))
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    try:
        changed = run(args.root, args.action)
    except ValueError as exc:
        reason = 'unsupported source data' if isinstance(exc, UnicodeError) else str(exc)
        parser.exit(2, f'NOV-001 BLOCK {reason}\n')
    except (OSError, RuntimeError):
        parser.exit(2, 'NOV-001 BLOCK filesystem error, inspect stage before continuing\n')
    print('NOV-001', args.action, 'changed' if changed else 'unchanged')
