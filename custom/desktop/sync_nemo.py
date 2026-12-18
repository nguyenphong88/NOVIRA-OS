# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepare the new-user Nemo shortcut and grid in an offline ISO tree."""
import argparse
import hashlib
import os
from pathlib import Path
import tempfile


SHORTCUT = Path('etc/skel/Desktop/nemo.desktop')
EXPLORER = Path('usr/share/nemo-python/extensions/nemo_explorer.py')
RELOAD = Path('usr/share/glib-2.0/schemas/99_novira_nemo.gschema.override')
RELOAD_DEFAULT = b'[org.nemo.preferences]\nshow-reload-icon-toolbar=true\n'
GRID = Path('etc/skel/.config/nemo/desktop-metadata')
GRID_DATA = b'[desktop-monitor-0]\ndesktop-grid-adjust=69;100;\n'
UPSTREAM_SHA256 = 'ac51300154e0ac9607ff61b6572f2c9a5ecfdf962d65f837fb29fc3b0e15391c'
LABELS = (
    (b'Name=Files\n', 'Name=File Explorer\nName[vi]=Tệp\n'.encode()),
    (b'Comment=Access and organize files\n',
     'Comment=Access and organize files\nComment[vi]=Mở và sắp xếp tệp, thư mục và ổ đĩa\n'.encode()),
    (b'Keywords=folders;filesystem;explorer;\n',
     'Keywords=folders;filesystem;explorer;\nKeywords[vi]=tệp;thư mục;ổ đĩa;Nemo;Explorer;\n'.encode()),
)


def sync(root):
    root = Path(root).resolve(strict=True)
    target = root / SHORTCUT
    if root == Path(root.anchor) or target.resolve(strict=True) != target or not target.is_file():
        raise ValueError('Expected a regular launcher in a staged rootfs')
    if os.name == 'posix' and target.stat().st_mode & 0o7777 != 0o755:
        raise ValueError('Unreviewed Nemo desktop permissions')
    data = target.read_bytes()
    if hashlib.sha256(data).hexdigest() != UPSTREAM_SHA256:
        # Reject unknown content even when it already includes the NOVIRA labels.
        original = data
        for before, after in LABELS:
            if original.count(after) != 1:
                raise ValueError('Unreviewed Nemo desktop template')
            original = original.replace(after, before, 1)
        if hashlib.sha256(original).hexdigest() != UPSTREAM_SHA256:
            raise ValueError('Unreviewed Nemo desktop template')
        return False

    for before, after in LABELS:
        data = data.replace(before, after, 1)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        replacement = Path(tmp) / target.name
        replacement.write_bytes(data)
        replacement.chmod(0o755)
        os.replace(replacement, target)
    return True


def seed_grid(root):
    root = Path(root).resolve(strict=True)
    target = root / GRID
    if root == Path(root.anchor) or not (root / SHORTCUT).is_file():
        raise ValueError('Expected the offline Nemo template')
    for part in [*reversed(target.parents), target]:
        if part.is_symlink():
            raise ValueError('Redirected desktop metadata')
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        if not target.is_file() or target.read_bytes() != GRID_DATA:
            raise ValueError('Unreviewed Nemo desktop metadata')
        return False
    with target.open('xb') as output:
        output.write(GRID_DATA)
    return True


def stage_explorer(root, verify=False):
    """Opt-in offline staging. The builder must recompile the staged schemas."""
    root = Path(root).resolve(strict=True)
    if root == Path(root.anchor) or (root / SHORTCUT).resolve(strict=True) != root / SHORTCUT:
        raise ValueError('Expected the offline Nemo template')
    extension = Path(__file__).with_name(EXPLORER.name).read_bytes()
    compile(extension, EXPLORER.name, 'exec')
    pending = []
    for rel, data in ((EXPLORER, extension), (RELOAD, RELOAD_DEFAULT)):
        target = root / rel
        if target.parent.resolve(strict=True) != target.parent or target.is_symlink():
            raise ValueError('Redirected Nemo integration path')
        if target.exists():
            if not target.is_file() or target.read_bytes() != data:
                raise ValueError('Unexpected Nemo integration file')
        elif verify:
            raise ValueError('Missing Nemo integration file')
        else:
            pending.append((target, data))
    for target, data in pending:
        with target.open('xb') as output:
            output.write(data)
        target.chmod(0o644)
    return bool(pending)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rootfs', required=True, type=Path)
    parser.add_argument('--explorer', action='store_true')
    parser.add_argument('--verify-explorer', action='store_true')
    args = parser.parse_args()
    root = args.rootfs
    if args.verify_explorer:
        stage_explorer(root, verify=True)
        raise SystemExit(0)
    if args.explorer:
        print('Nemo Explorer staged:', stage_explorer(root))
    print('Nemo desktop template updated:', sync(root))
    print('Nemo desktop grid seeded:', seed_grid(root))
