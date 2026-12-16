"""Preserve Linux Mint update provenance and use NOVIRA's own system icon."""
import hashlib
from pathlib import Path
import stat
import sys
import tempfile
import xml.etree.ElementTree as ET

UI = 'usr/share/linuxmint/mintreport/mintreport.ui'
ROOT = 'usr/share/linuxmint/mintreport/reports/'
ICON = 'usr/share/icons/hicolor/256x256/apps/novira-system.png'
SOURCE = 'usr/share/customos/branding/runtime/logo.png'
PINS = {
    '060_timeshift-no-setup': '74ec08fe22956842fd5d974c1c9698032a89ffb33125387899fe551ff7c220c6',
    '070_new-release': '4658f649788787ad6fa97cd6c86b01f35fd67d81bb45dd480423e8f823fb91bf',
    '071_new_major_release': 'b3763bc73a8553540dabb75fd4c0df4c0e27911f1bbd05a5608cc5d3eeb908ad',
    '080_release-eol': 'ef5130fdd177f103cbe50c3cc833c452cbaa63a7afff2f1e90c1222112b31d5e',
    '100_usrmerge-not-done': '937feb7624ea3b2043ae42b166ac026be67b49d106317bec103f4c0ad29db3c2',
}


def stage(root):
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline tree required')
    pending = {}

    def read(name):
        path = root / name
        if path.resolve(strict=True) != path or not path.is_file():
            raise ValueError(name)
        return path.read_bytes()

    def patch(name, pin, before, after):
        data = read(name)
        if hashlib.sha256(data).hexdigest() == pin:
            result = data.replace(before, after)
            if result == data:
                raise ValueError(name)
            pending[root / name] = result
        elif after in data and hashlib.sha256(data.replace(after, before)).hexdigest() == pin:
            result = data
        else:
            raise ValueError('Unreviewed file ' + name)
        if name == UI:
            ET.fromstring(result)
        else:
            compile(result, name, 'exec')

    patch(UI, '0fd2dfac51926480012caf9cd05e38d3d2aab01ff580be33945b5cf63ce564a3',
          b'<property name="icon-name">caramos</property>',
          b'<property name="icon-name">novira-system</property>')
    for folder, digest in PINS.items():
        # Restore the exact translated gettext keys. Mint upgrades are not NOVIRA updates.
        patch(ROOT + folder + '/MintReportInfo.py', digest, b'CaramOS', b'Linux Mint')
    logo = read(SOURCE)
    icon = root / ICON
    if not logo.startswith(b'\x89PNG\r\n\x1a\n') or icon.resolve() != icon or icon.is_symlink():
        raise ValueError(ICON)
    if icon.exists():
        if read(ICON) != logo:
            raise ValueError('Unreviewed icon')
    else:
        pending[icon] = logo
    for path, data in pending.items():
        with tempfile.TemporaryDirectory(dir=path.parent) as temp:
            new = Path(temp) / path.name
            new.write_bytes(data)
            new.chmod(stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o644)
            new.replace(path)
    print('System Information files changed', len(pending))


if __name__ == '__main__':
    stage(Path(sys.argv[1]))
