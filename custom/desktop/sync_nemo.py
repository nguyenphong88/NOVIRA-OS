# SPDX-License-Identifier: GPL-3.0-or-later
"""Localize only the reviewed new-user Nemo shortcut in an offline ISO tree."""
import argparse
import hashlib
import os
from pathlib import Path
import tempfile


SHORTCUT = Path('etc/skel/Desktop/nemo.desktop')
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


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rootfs', required=True, type=Path)
    print('Nemo desktop template updated:', sync(parser.parse_args().rootfs))
