# SPDX-License-Identifier: GPL-3.0-or-later
"""Remove the reviewed disabled Deb822 file after stage.py and cache.py."""
import argparse
import os
from pathlib import Path

import cache
from cache import guard
import stage

BACKUP = 'novira-apt-disabled-source.backup'


def disabled(path):
    data = stage.pinned(path)
    guard(data.startswith(stage.DISABLE))
    return data


def install(path, data):
    # Exclusive creation on the destination filesystem. Never replace local edits.
    with path.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(0o644)
    guard(disabled(path) == data)


def state(root, writing):
    target = stage.offline(root, writing, allow_absent=True)
    mounts = cache.mountpoints()
    guard(not any(root in p.parents for p in mounts))
    guard(not cache.inventory(root, mounts))
    others = stage.other_sources(root, target)
    for path in others:
        # Software Sources can display disabled stanzas too. Refuse duplicates,
        # including commented declarations, without modifying their owners.
        guard(b'vietnamlinuxfamily/caram-os' not in path.read_bytes().lower())
    guard(stage.check(root) == 0)
    if os.path.lexists(target):
        disabled(target)
        cache.run(root, 'verify')
    return target, others


def run(root, action):
    guard(action in ('apply', 'verify', 'restore'))
    target, before = state(root, action != 'verify')
    present = os.path.lexists(target)
    if action == 'verify':
        guard(not present)
        return False
    backup = root.parent / BACKUP
    if not os.path.lexists(backup):
        guard(action == 'apply' and present)
        install(backup, disabled(target))
    guard(not cache.inspect(backup, cache.mountpoints()))
    data = disabled(backup)
    if action == 'restore':
        if not present:
            install(target, data)
        guard(disabled(target) == data)
        cache.run(root, 'verify')
        return not present
    if not present:
        return False
    guard(disabled(target) == data)
    target.unlink()
    try:
        guard(state(root, True)[1] == before and not os.path.lexists(target))
        guard(disabled(backup) == data)
    except (OSError, ValueError, RuntimeError):
        if not os.path.lexists(target):
            install(target, data)
        raise
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('apply', 'verify', 'restore'))
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    try:
        changed = run(args.root, args.action)
    except (OSError, ValueError, RuntimeError):
        parser.exit(2, 'NOV-001 BLOCK check disabled source, cache, other sources and backup\n')
    print('NOV-001 retire', args.action, 'changed' if changed else 'unchanged')
