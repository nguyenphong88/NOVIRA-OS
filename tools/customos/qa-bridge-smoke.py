"""Run in dev23 as Live user. Exercise real GIO handlers without executing installers."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys

from gi.repository import Gio

BASE = Path('/run/NOVIRA_LAB10')
PINS = {
    '7z2606-x64.exe': '9b697f65ecc2d9b0152f5ee96d72dde522a7827690349d9307935dacf40f42ec',
    '7z2606-x64.msi': '6dc822569e777d9a3ecd5ffcbc22b55600af87e6c5d9810a64e8566cf5a4af9f',
}


def handlers():
    ids = []
    for name, digest in PINS.items():
        path = BASE / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            sys.exit('Unexpected fixture')
        item = Gio.File.new_for_path(str(path))
        app = item.query_default_handler(None).get_id()
        ids.append(app)
        print(name, item.query_info('standard::content-type', 0, None).get_content_type(), app)
    return ids


if __name__ == '__main__':
    if (os.getuid() == 0 or Path.home() != Path('/home/caram')
            or 'boot=casper' not in Path('/proc/cmdline').read_text().split()
            or os.listdir('/sys/class/net') != ['lo']):
        sys.exit('Requires offline Live user')
    if sys.argv[1:] not in (['enable'], ['restore']):
        sys.exit('Specify enable or restore')
    backup = Path.home() / '.dev23-defaults'
    if sys.argv[1] == 'enable':
        with backup.open('x') as out:
            print(*handlers(), file=out)
        expected = ['novira-windows-bridge.desktop'] * 2
    else:
        expected = backup.read_text().split()
    for i in range(2):
        subprocess.run(['/usr/bin/novira-bridge-associations', sys.argv[1]], check=True)
        if handlers() != expected:
            sys.exit('Unexpected GIO association')
    print('Verified', sys.argv[1])
    if sys.argv[1] == 'restore':
        backup.unlink()
