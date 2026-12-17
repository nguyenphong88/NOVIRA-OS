"""Brand reviewed GRUB installer inputs and login text in an offline NOVIRA tree."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import tempfile

GRUB = 'etc/default/grub'
MINT = 'etc/default/grub.d/50_linuxmint.cfg'
MENU = 'etc/default/grub.d/90-customos-branding.cfg'
ISSUE = 'etc/issue.net'
FETCH = 'usr/local/bin/neofetch'
PINS = {
    GRUB: 'a87ff43dadd3c1de318de0155e37fc4562a39790bf5b9338ce335e7c49340da6',
    MINT: 'dfe11a6d2e7c71d57caa3cfc946cd15c20391bc3d29a88e8fcb668297438a458',
    ISSUE: '0320d10cf1669dd6933cc75a68ff80bdfdfd7fdf79aaadcb85af764f30e9e074',
    FETCH: 'c75038d6d9bc0a06de048a697c46ed085607d37dc169fef0663f8a18ee0d5ded',
}


def read(root, name):
    path = root / name
    if not path.is_file() or path.resolve(strict=True) != path:
        raise ValueError('Expected regular staged file ' + name)
    return path.read_bytes()


def stage(root, brand, check=False, live=False):
    root = root.resolve(strict=True)
    product = brand['product_name']
    version = brand['display_version']
    if root == Path(root.anchor):
        raise ValueError('Offline rootfs required')
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9-]{0,30}', product) or product.casefold() in {
            'boot', 'efi', 'microsoft', 'ubuntu', 'debian', 'linuxmint', 'caramos'}:
        raise ValueError('Review EFI name')
    if not re.fullmatch(r'[A-Za-z0-9. +_-]{1,48}', version):
        raise ValueError('Review display version')
    if [s for s in read(root, MENU).splitlines() if s.startswith(b'GRUB_DISTRIBUTOR=')] != [
            f'GRUB_DISTRIBUTOR={product}'.encode()]:
        raise ValueError('Stage matching NOVIRA runtime first')

    pending = {}
    if live:
        # Only the ISO seed, never an installed computer's hostname.
        hostname = read(root, 'etc/hostname')
        desired = product.lower().encode() + b'\n'
        if hostname == b'caramos\n' and not read(root, 'etc/hosts'):
            pending[root / 'etc/hostname'] = desired
        elif hostname != desired:
            raise ValueError('Review Live hostname and hosts file')
    for name, pin in PINS.items():
        data = read(root, name)
        if name in (GRUB, MINT):
            old = b'GRUB_DISTRIBUTOR="CaramOS"'
            new = f'GRUB_DISTRIBUTOR="{product}"'.encode()
            original = data.replace(new, old, 1)
            if original.count(old) != 1 or hashlib.sha256(original).hexdigest() != pin:
                raise ValueError('Review GRUB source ' + name)
            result = original.replace(old, new)
        else:
            # Preserve the distro-provided neofetch program and caller arguments.
            result = (f'{product} {version}\n'.encode() if name == ISSUE else
                      b'#!/bin/sh\nexec /usr/bin/neofetch --off "$@"\n')
            if data != result and hashlib.sha256(data).hexdigest() != pin:
                raise ValueError('Review terminal branding ' + name)
        if data != result:
            pending[root / name] = result
    if check and pending:
        raise ValueError('Unbranded files: ' + ', '.join(str(p.relative_to(root)) for p in pending))
    for path, content in pending.items():
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            target = Path(tmp) / path.name
            target.write_bytes(content)
            target.chmod(stat.S_IMODE(path.stat().st_mode))
            target.replace(path)
    return len(pending)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--live', action='store_true')
    args = parser.parse_args()
    brand = json.loads(Path(__file__).with_name('brand.json').read_text(encoding='utf-8'))
    print('NOVIRA installer and terminal files changed:', stage(args.root, brand, args.check, args.live))
