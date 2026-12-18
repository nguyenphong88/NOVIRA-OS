# SPDX-License-Identifier: GPL-3.0-or-later
"""Quarantine four PPA indexes in offline staging."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
from urllib.parse import unquote

import stage


LISTS = Path('var/lib/apt/lists')
BACKUP = 'novira-apt-dev35-backup'
RECEIPT = 'SHA256SUMS'
PREFIX = 'ppa.launchpadcontent.net_vietnamlinuxfamily_caram-os_ubuntu_dists_noble_'
NAMES = tuple(PREFIX + suffix for suffix in (
    'InRelease', 'main_binary-amd64_Packages', 'main_binary-i386_Packages',
    'main_i18n_Translation-en'))


def guard(condition):
    if not condition:
        raise ValueError('unexpected NOV-001 cache state')


def mountpoints():
    if os.name != 'posix':
        return set()
    # Include same-device binds.
    return parse_mountinfo(Path('/proc/self/mountinfo').read_bytes())


def parse_mountinfo(data):
    lines = data.splitlines()
    guard(lines)
    return {Path(os.fsdecode(re.sub(rb'\\([0-7]{3})', lambda m: bytes([int(m[1], 8)]),
                                  line.split()[4]))) for line in lines}


def inspect(path, mounts):
    info = path.lstat()
    guard(path not in mounts and not path.is_symlink() and not path.is_mount()
          and path.resolve(strict=True) == path)
    if stat.S_ISDIR(info.st_mode):
        return True
    guard(stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
    return False


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def inventory(root, mounts):
    base = root / LISTS
    for path in (root / 'var', root / 'var/lib', base.parent, base):
        guard(inspect(path, mounts))
    pending = [base]
    found = {}
    while pending:
        for path in pending.pop().iterdir():
            directory = inspect(path, mounts)
            if path.parent == base and path.name in NAMES:
                guard(not directory and path.stat().st_size > 0)
                found[path.name] = digest(path)
            else:
                normalized = unquote(path.name).casefold()
                guard('vietnamlinuxfamily' not in normalized and 'caram-os' not in normalized)
                if directory:
                    pending.append(path)
    return found


def receipt(hashes):
    return ''.join(f'{hashes[name]}  {name}\n' for name in NAMES).encode('ascii')


def saved(folder, mounts):
    guard(inspect(folder, mounts))
    guard({p.name for p in folder.iterdir()} == {*NAMES, RECEIPT})
    for name in (*NAMES, RECEIPT):
        guard(not inspect(folder / name, mounts) and (folder / name).stat().st_size > 0)
    hashes = {name: digest(folder / name) for name in NAMES}
    guard((folder / RECEIPT).read_bytes() == receipt(hashes))
    return hashes


def copy_checked(source, dest, expected):
    # Cross-device, exclusive copy.
    with source.open('rb') as src, dest.open('xb') as out:
        created = os.fstat(out.fileno())
        try:
            info = os.fstat(src.fileno())
            guard(not info.st_mode & (stat.S_ISUID | stat.S_ISGID))
            shutil.copyfileobj(src, out)
            out.flush()
            if os.name == 'posix' and (info.st_uid, info.st_gid) != (created.st_uid, created.st_gid):
                os.fchown(out.fileno(), info.st_uid, info.st_gid)
            shutil.copystat(source, dest, follow_symlinks=False)
            os.fsync(out.fileno())
            guard(digest(dest) == expected)
        except Exception:
            out.close()
            if os.path.samestat(created, dest.lstat()):
                dest.unlink()
            raise


def archive(base, folder, hashes):
    guard(set(hashes) == set(NAMES))
    with tempfile.TemporaryDirectory(dir=folder.parent, prefix='.novira-apt-') as tmp:
        pending = Path(tmp)
        for name in NAMES:
            copy_checked(base / name, pending / name, hashes[name])
        with (pending / RECEIPT).open('xb') as out:
            out.write(receipt(hashes))
            out.flush()
            os.fsync(out.fileno())
        guard(saved(pending, mountpoints()) == hashes and not os.path.lexists(folder))
        pending.rename(folder)


def recover(base, folder, hashes, present):
    guard(all(hashes[name] == value for name, value in present.items()))
    for name in NAMES:
        if name not in present:
            copy_checked(folder / name, base / name, hashes[name])


def run(root, action):
    guard(action in ('apply', 'verify', 'restore'))
    source = stage.offline(root, action != 'verify')
    base, folder = root / LISTS, root.parent / BACKUP
    mounts = mountpoints()
    # Allow the overlay root.
    guard(not any(root in p.parents or p == folder or folder in p.parents for p in mounts))
    guard(not inspect(source, mounts))
    stage.run(root, 'verify')
    current = inventory(root, mounts)
    if action == 'verify':
        # No backup on ISO.
        guard(not current)
        if os.path.lexists(folder):
            saved(folder, mounts)
        return False
    if not os.path.lexists(folder):
        guard(action == 'apply')
        archive(base, folder, current)
    hashes = saved(folder, mounts)
    guard(all(hashes[name] == value for name, value in current.items()))
    if action == 'restore':
        # Keep the backup.
        recover(base, folder, hashes, current)
        guard(inventory(root, mountpoints()) == hashes)
        stage.run(root, 'verify')
        return current != hashes
    if not current:
        return False
    guard(current == hashes)
    removed = []
    try:
        for name in NAMES:
            path = base / name
            guard(not inspect(path, mounts) and digest(path) == hashes[name])
            path.unlink()
            removed.append(name)
        run(root, 'verify')
        guard(saved(folder, mountpoints()) == hashes)
    except Exception:
        for name in removed:
            copy_checked(folder / name, base / name, hashes[name])
        raise
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('apply', 'verify', 'restore'))
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    try:
        changed = run(args.root, args.action)
    except (OSError, ValueError, RuntimeError, IndexError):
        parser.exit(2, 'NOV-001 BLOCK check disabled source, paths, four indexes and backup\n')
    print('NOV-001 cache', args.action, 'changed' if changed else 'unchanged')
