"""Refresh reviewed launchers in the offline ISO tree. Never traverse user homes."""
import argparse
import hashlib
import os
from pathlib import Path
import tempfile

LAUNCHER = 'caramos-app-center.desktop'
OLD = '12ebd01cd5db59cd3efc551176865cc3d755ba0221a2faaa2d1a657991ee1708'
NEW = 'c8780357c20a7dc7abefba91eb55c2fabfaf177b4787faafe6b852d9bcb5a233'
LOCALIZED = '37a23e11869ebd5cb914fd5656f13499dc6ff2a781e319d195a45d579b06fb95'
EXTRA = {
    'etc/xdg/autostart/caramos-app-center-first-run.desktop':
        '01567ff0e3ab5317482d3e93d344388c4a1a07eb0a22b5210b78355bb48da016',
    'usr/share/applications/caramos-app-center-app-list.desktop':
        'b7315311f4d1f2a48a5ae1873296dca24329309b311dcc7732ae295c31fa35c1',
    'usr/share/applications/caramos-app-center-link.desktop':
        '9304122a79044150c1f0471be159e6d8df419d2ff8229d7350dcd804c478b9bb',
    'usr/share/applications/caramos-app-center-windows.desktop':
        '3937f65d3836caa875f64d15d77790720430d4e4d73a097cfe4331482bb1052f',
}


def sync_extra(root, upstream):
    root = Path(root).resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Require a staged rootfs')
    pending = {}
    for name, digest in EXTRA.items():
        target = root / name
        if target.resolve(strict=True) != target or not target.is_file():
            raise ValueError('Expected a regular staged entry: ' + name)
        original = (upstream / name).read_text(encoding='utf8').encode()
        if hashlib.sha256(original).hexdigest() != digest:
            raise ValueError('Unknown upstream launcher: ' + name)
        updated = (original.replace(b'Name=CaramOS App Center\n', b'Name=App Center\n')
                   .replace(b'Name[vi]=App Center CaramOS\n', 'Name[vi]=Kho ứng dụng\n'.encode())
                   .replace(b'Icon=caramos-logo\n', b'Icon=customos-app-center\n'))
        previous = updated
        if name.endswith('-link.desktop'):
            # Retire the vendor site's URI handler. Do not accept a URL by argument.
            updated = b''.join(line for line in previous.splitlines(keepends=True)
                               if not line.startswith((b'Comment', b'Exec=', b'MimeType=')))
            updated += b'Hidden=true\nExec=/usr/bin/caramos-app-center\n'
        if name.endswith('-windows.desktop'):
            updated = previous.replace(b' on CaramOS\n', b'\n').replace(' trên CaramOS\n'.encode(), b'\n')
        current = target.read_bytes()
        if current == updated:
            continue
        if current not in (original, previous):
            raise ValueError('Preserving modified launcher: ' + name)
        pending[target] = updated
    for target, data in pending.items():
        with tempfile.TemporaryDirectory(dir=target.parent) as folder:
            replacement = Path(folder) / target.name
            replacement.write_bytes(data)
            replacement.chmod(target.stat().st_mode & 0o777)
            replacement.replace(target)
    return len(pending)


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
    if hashlib.sha256(data).hexdigest() not in (NEW, LOCALIZED):
        raise ValueError('Unknown App Center UI version')
    if current == data and (os.name == 'nt' or target.stat().st_mode & 0o7777 == 0o755):
        return False
    if current != data and hashlib.sha256(current).hexdigest() not in (OLD, NEW, LOCALIZED):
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
    rootfs = parser.parse_args().rootfs
    upstream = Path(__file__).resolve().parents[2] / 'packages/caramos-app-center'
    print('Secondary launchers updated:', sync_extra(rootfs, upstream))
    print('Template updated:', sync(rootfs))
