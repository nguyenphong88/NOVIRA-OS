"""Refresh the reviewed ISO desktop template only. Never traverse user homes."""
import argparse
import hashlib
import os
from pathlib import Path
import tempfile

LAUNCHER = 'caramos-app-center.desktop'
OLD = '12ebd01cd5db59cd3efc551176865cc3d755ba0221a2faaa2d1a657991ee1708'
NEW = 'c8780357c20a7dc7abefba91eb55c2fabfaf177b4787faafe6b852d9bcb5a233'


def sync(root):
    root = Path(root).resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Require a staged rootfs')
    source = root / 'usr/share/applications' / LAUNCHER
    target = root / 'etc/skel/Desktop' / LAUNCHER
    for path in (source, target):
        if path.resolve(strict=True) != path or not path.is_file() or path.is_symlink():
            raise ValueError('Expected a regular staged launcher')
    current = target.read_bytes()
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != NEW:
        raise ValueError('Unknown App Center UI version')
    if current == data and (os.name == 'nt' or target.stat().st_mode & 0o7777 == 0o755):
        return False
    if current != data and hashlib.sha256(current).hexdigest() != OLD:
        raise ValueError('Preserving modified desktop template')
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
        temp = Path(f.name)
        f.write(data)
    try:
        temp.chmod(0o755)
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rootfs', required=True, type=Path)
    print('Template updated:', sync(parser.parse_args().rootfs))
