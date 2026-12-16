"""Switch Preview 6 driver entry points to Mint Driver Manager in an offline ISO."""
import argparse
import hashlib
from pathlib import Path
import stat
import tempfile

CHECK = 'usr/bin/caramos-driver-check'
HELP = 'usr/bin/caramos-help'
AUTO = 'etc/xdg/autostart/caramos-driver-check.desktop'
MENU = 'usr/share/applications/caramos-driver-check.desktop'
DESK = 'usr/share/caramos-ota/driver-check/caramos_driver_check/helpdesk.py'
MANAGER = 'usr/bin/driver-manager'
NATIVE = 'usr/share/applications/mintdrivers.desktop'
PINS = {
    CHECK: 'd149f856c1a54a6f24aa0ed8cdeb0e8d451c441d3ffe17e0dbe2edb8fc3e634c',
    HELP: '1f33f7572eca4c8f694d840745de22634a635f8cc292b356cf4a705c076149e4',
    AUTO: 'f6737344de826e8198bbdadbc89ef13fe24b23ad592027aad1e266c8d0107940',
    MENU: '9503ac5bbbdf46aab87b3b6ddc4011575125aaa95e1b85889fd8afd15df6914e',
    DESK: '9300cf35f28c83194b33fad8c158869d04362c9d122ef083d8a3030a9ef9873d',
}

REDIRECT = b"""#!/bin/sh
# Only explicit interactive requests open a window. Ignore background hooks.
case "${1-}" in --autostart|--hotplug) exit 0 ;; esac
exec /usr/bin/driver-manager
"""
GUIDE = b"""#!/bin/sh
exec /usr/bin/xdg-open file:///usr/share/doc/novira/help.html
"""
HIDDEN = """[Desktop Entry]
Type=Application
Name=Driver Manager
Name[vi]=Quản lý trình điều khiển
Exec=/usr/bin/driver-manager
Icon=mintdrivers
Hidden=true
NoDisplay=true
""".encode()
MANAGER_PIN = '6cb1492a660121d1d3a0800f891e5d71d83bbab3eeadb8235441c2a7b39f00b5'
OFFLINE_PIN = '0b9207e49515b150fd47d4801e757990448e176b72a4086f66a71b373575faeb'
# Preserve importable result types and report parsing, with no HTTP transport.
OFFLINE = {
    'send': 'return SendResult(False, "unavailable")',
    'upload': 'return UploadResult(False, "unavailable")',
    'fetch_status': 'return Status(False, "unavailable")',
    'help_url': 'return ""',
    '_put': 'raise RuntimeError("Offline support")',
    '_post': 'raise RuntimeError("Offline support")',
}


def offline_module(data):
    import ast
    lines = data.decode().splitlines(keepends=True)
    found = set()
    for node in reversed(ast.parse(data).body):
        if isinstance(node, ast.FunctionDef) and node.name in OFFLINE:
            lines[node.body[0].lineno-1:node.end_lineno] = ['    ' + OFFLINE[node.name] + '\n']
            found.add(node.name)
    text = ''.join(lines).replace('https://vietnamlinuxfamily.net/api/caramos/help/v1', '')
    if found != OFFLINE.keys() or 'urlopen' in text or 'vietnamlinuxfamily.net' in text:
        raise ValueError('Unknown ticket API')
    compile(text, DESK, 'exec')
    return text.encode()


def stage(root):
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline staging tree required')

    def read(name):
        path = root/name
        if path.is_symlink() or path.resolve(strict=True) != path or not path.is_file():
            raise ValueError('Expected a regular staged file: ' + name)
        return path.read_bytes()

    if b'Exec=driver-manager\n' not in read(NATIVE) or not read('usr/share/doc/novira/help.html'):
        raise ValueError('Native manager or local help missing')
    # Mint may use a usr/bin symlink to its packaged launcher.
    launcher = root/MANAGER
    if launcher.is_symlink():
        target = launcher.readlink()
        launcher = root/target.relative_to('/') if target.is_absolute() else launcher.parent/target
    if not launcher.resolve(strict=True).is_relative_to(root) or not launcher.is_file():
        raise ValueError('Native driver manager missing')
    if hashlib.sha256(launcher.read_bytes()).hexdigest() != MANAGER_PIN:
        raise ValueError('Review changed driver-manager')
    pending = {}
    for name, output in ((AUTO, HIDDEN), (MENU, HIDDEN), (CHECK, REDIRECT), (HELP, GUIDE), (DESK, None)):
        data = read(name)
        if name == DESK:
            output = offline_module(data)
            if hashlib.sha256(output).hexdigest() != OFFLINE_PIN:
                raise ValueError('Review offline ticket module')
        if data == output:
            continue
        original = data.replace(b'Keywords=NOVIRA;', b'Keywords=CaramOS;') if name == MENU else data
        if hashlib.sha256(original).hexdigest() != PINS[name]:
            raise ValueError('Unknown driver component: ' + name)
        pending[root/name] = output
    for path, output in pending.items():
        with tempfile.TemporaryDirectory(dir=path.parent) as folder:
            new = Path(folder)/path.name
            new.write_bytes(output)
            new.chmod(stat.S_IMODE(path.stat().st_mode))
            new.replace(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rootfs', type=Path, required=True)
    stage(parser.parse_args().rootfs)
