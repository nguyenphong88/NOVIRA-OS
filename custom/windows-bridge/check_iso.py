"""Reject a Bridge preview that loses the runtime during installation."""
import sys
from pathlib import Path

BRIDGE = 'novira-windows-bridge'
REQUIRED = {BRIDGE, 'wine', 'wine64', 'wine32:i386', 'bubblewrap', 'libseccomp2',
            'python3', 'python3-gi', 'python3-pil', 'gir1.2-gtk-3.0', 'xdg-utils', 'xdg-user-dirs'}


P9_GRAPHICS = {'libgl1:i386', 'libegl1:i386', 'libgl1-mesa-dri:i386', 'libvulkan1:i386'}


R3_PINS = {
    BRIDGE: '0.1~lab12.16',
    'customos-desktop-defaults': '0.1.11~dev1',
    'customos-app-center-ui': '0.1.7~dev1',
    'mesa-vulkan-drivers': '25.2.8-0ubuntu0.24.04.5',
    'mesa-vulkan-drivers:i386': '25.2.8-0ubuntu0.24.04.5',
}


R3B_PINS = {**R3_PINS, BRIDGE: '0.1~lab12.20', 'novira-wine-zalo-lab': '11.7~noble-1+novira1'}
R4_PINS = {**R3B_PINS, BRIDGE: '0.1~lab12.21', 'novira-login': '0.1~qa2',
           'customos-desktop-defaults': '0.1.12~dev1', 'customos-app-center-ui': '0.1.8~dev1',
           'customos-app-catalog': '0.1.4~dev1', 'customos-update-isolation': '0.1.2~dev1',
           'slick-greeter': '2.2.6+zena'}
R5_PINS = {**R4_PINS, 'customos-app-center-ui': '0.1.9~dev1', 'novira-bridge-inventory': '0.1~qa1'}


def verify(manifest, removal, enabled, preview9=False, *, preview10=False, r3=False, r3b=False, r4=False, r5=False):
    r4 = r4 or r5
    r3b = r3b or r4
    r3 = r3 or r3b
    preview10 = preview10 or r3
    preview9 = preview9 or preview10
    if preview9 and not enabled:
        raise ValueError('Preview 9 must include Bridge')
    packages = {}
    for line in manifest.splitlines():
        name, version = line.split()
        key = name.removesuffix(':amd64')
        if key in packages:
            raise ValueError('Duplicate package ' + key)
        packages[key] = version
    if not r3b and 'novira-wine-zalo-lab' in packages:
        raise ValueError('Unexpected private Wine runtime')
    if not enabled:
        if BRIDGE in packages:
            raise ValueError('Unexpected Bridge in standard build. Restage clean rootfs.')
        return
    required = REQUIRED | P9_GRAPHICS if preview9 else REQUIRED
    if preview10:
        required |= {'novira-device-manager'}
        if packages.get('novira-device-manager') != '0.1~lab1':
            raise ValueError('Unexpected Device Manager version')
    missing = required - packages.keys()
    if missing:
        raise ValueError(f'Missing Bridge dependencies {sorted(missing)}')
    if r3:
        pins = R5_PINS if r5 else R4_PINS if r4 else R3B_PINS if r3b else R3_PINS
        required.update(pins)
        for pkg, version in pins.items():
            if packages.get(pkg) != version:
                raise ValueError('Unexpected preview package: ' + pkg)
    elif packages[BRIDGE] != ('0.1~lab12.13' if preview10 else '0.1~lab12.4' if preview9 else '0.1~lab12.1'):
        raise ValueError('Wrong Bridge version')
    if preview9 and any(packages[p] != '9.0~repack-4build3'
                        for p in ('wine', 'wine64', 'wine32:i386')):
        raise ValueError('Unexpected Wine version')
    removed = {line.split()[0] for line in removal.splitlines() if line.strip()}
    for name in required:
        if {name, name.split(':')[0], name + ':amd64'} & removed:
            raise ValueError(f'Installer would remove {name}')


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    verify((folder / 'filesystem.manifest').read_text(),
           (folder / 'filesystem.manifest-remove').read_text(),
           sys.argv[2] in ('bridge', 'preview9', 'preview10', 'preview10r3', 'preview10r3b', 'preview10r4', 'preview10r5'), sys.argv[2] == 'preview9',
           r4=sys.argv[2] == 'preview10r4', r5=sys.argv[2] == 'preview10r5',
           preview10=sys.argv[2] == 'preview10', r3=sys.argv[2] == 'preview10r3', r3b=sys.argv[2] == 'preview10r3b')
