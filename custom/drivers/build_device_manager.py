"""Build the independent read-only inventory UI. No host or OS changes."""
import os
from pathlib import Path
import subprocess
import tempfile

NAME = 'novira-device-manager'


def build():
    if os.geteuid() == 0:
        raise SystemExit('Use a non-root Linux account')
    base = Path(__file__).resolve().parent
    output = Path.cwd() / (NAME + '_0.1~lab1_all.deb')
    if output.exists() or output.is_symlink():
        raise SystemExit('Refusing to replace package')
    os.umask(0o022)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        root.chmod(0o755)

        def put(rel, text, mode=0o644):
            f = root / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding='utf-8')
            f.chmod(mode)

        for file in ('device_inventory.py', 'device_manager.py'):
            put('usr/lib/' + NAME + '/' + file, (base / file).read_text(encoding='utf-8'))
        put('usr/bin/' + NAME, '''#!/usr/bin/python3 -I
import sys, runpy
sys.path.insert(0, "/usr/lib/novira-device-manager")
runpy.run_module("device_manager", run_name="__main__")
''', 0o755)
        put('usr/share/applications/' + NAME + '.desktop', '''[Desktop Entry]
Type=Application
Name=Device Manager
Name[vi]=Quản lý thiết bị
Comment=View devices and active drivers
Comment[vi]=Xem thiết bị và trình điều khiển đang sử dụng
Exec=novira-device-manager
Icon=computer
Categories=Settings;HardwareSettings;
Terminal=false
''')
        put('usr/share/doc/' + NAME + '/copyright', '''Copyright: 2026 NOVIRA contributors
License: GPL-3.0-or-later
See /usr/share/common-licenses/GPL-3 on Debian systems.
''')
        put('DEBIAN/control', '''Package: novira-device-manager
Version: 0.1~lab1
Architecture: all
Maintainer: NOVIRA <novira@localhost>
Depends: python3 (>= 3.9), python3-pyudev, python3-gi, gir1.2-gtk-3.0, kmod, mintdrivers
Description: NOVIRA local device tree with Mint Driver Manager integration
''')
        subprocess.run(['dpkg-deb', '--root-owner-group', '--build', temp, output],
                       check=True, env={**os.environ, 'SOURCE_DATE_EPOCH': '1797379200'})


if __name__ == '__main__':
    build()
