"""Reject a Bridge preview that loses the runtime during installation."""
import sys
from pathlib import Path

BRIDGE = 'novira-windows-bridge'
REQUIRED = {BRIDGE, 'wine', 'wine64', 'wine32:i386', 'bubblewrap', 'libseccomp2',
            'python3', 'python3-gi', 'python3-pil', 'gir1.2-gtk-3.0', 'xdg-utils', 'xdg-user-dirs'}


def verify(manifest, removal, enabled):
    packages = {}
    for line in manifest.splitlines():
        name, version = line.split()
        packages[name.removesuffix(':amd64')] = version
    if not enabled:
        if BRIDGE in packages:
            raise ValueError('Unexpected Bridge in standard build. Restage clean rootfs.')
        return
    missing = REQUIRED - packages.keys()
    if missing:
        raise ValueError(f'Missing Bridge dependencies {sorted(missing)}')
    if packages[BRIDGE] != '0.1~lab11.2':
        raise ValueError('Wrong Bridge version')
    removed = {line.split()[0] for line in removal.splitlines() if line.strip()}
    for name in REQUIRED:
        if {name, name.split(':')[0], name + ':amd64'} & removed:
            raise ValueError(f'Installer would remove {name}')


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    verify((folder / 'filesystem.manifest').read_text(),
           (folder / 'filesystem.manifest-remove').read_text(), sys.argv[2] == 'bridge')
