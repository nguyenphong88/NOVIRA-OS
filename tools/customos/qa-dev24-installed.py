"""Check the isolated Preview 8 installation after reboot. No privilege required."""
from pathlib import Path
import re
import subprocess
import sys


def output(*args):
    return subprocess.check_output(args, text=True, timeout=90).strip()


if ('QEMU' not in Path('/proc/cpuinfo').read_text() or
        'boot=casper' in Path('/proc/cmdline').read_text().split() or
        output('findmnt', '-n', '-o', 'SOURCE', '/') != '/dev/vda2' or
        Path('/sys/block/vda/size').read_text().strip() != '134217728'):
    sys.exit('Not dev24 installed QEMU')

versions = {}
for row in output('dpkg-query', '-W', r'-f=${Package} ${Version} ${db:Status-Status}\n').splitlines():
    if row.endswith(' installed'):
        name, version, _ = row.split()
        versions[name] = version
required = {'customos-desktop-defaults': '0.1.9~dev2',
            'customos-branding-runtime': '0.1.11~dev1',
            'customos-app-center-ui': '0.1.6~dev1',
            'customos-update-isolation': '0.1.1~dev1',
            'novira-windows-transfer': '0.1~lab1',
            'fcitx5-lotus': '7.1.0-1'}
checks = {name: versions.get(name) == value for name, value in required.items()}
checks['UEFI'] = Path('/sys/firmware/efi').is_dir()
checks['EXT4'] = output('findmnt', '-n', '-o', 'FSTYPE', '/') == 'ext4'
checks['System'] = 'PRETTY_NAME="NOVIRA 0.1 Preview"' in Path('/etc/os-release').read_text()
checks['Bridge optional'] = 'novira-windows-bridge' not in versions
checks['Lab absent'] = not Path('/usr/bin/caramos-lab').exists()
checks['system icon'] = (Path('/usr/share/icons/hicolor/256x256/apps/novira-system.png').read_bytes()
                         == Path('/usr/share/customos/branding/runtime/logo.png').read_bytes())
checks['landscapes'] = len(list(Path('/usr/share/novira/landscapes').glob('*.png'))) == 8
for path, marker in {
    'cinnamon/cinnamon-settings/modules/cs_novira.py': 'x11-randr-fractional-scaling',
    'applications/caramos-windows-transfer.desktop': 'Hidden=true',
    'applications/novira-windows-transfer.desktop': 'Exec=novira-windows-transfer',
    'applications/mintdrivers.desktop': 'Exec=driver-manager',
    'linuxmint/mintreport/mintreport.ui': 'novira-system',
}.items():
    file = Path('/usr/share') / path
    checks[path] = file.is_file() and marker in file.read_text()
pattern = re.compile(r'^(?:Name|Comment|GenericName|Keywords)(?:\[.*?\])?=.*\b(?:CaramOS|CustomOS|Caram)\b', re.I | re.M)
for folder in ('/usr/share/applications', '/etc/xdg/autostart'):
    found = [f.name for f in Path(folder).glob('*.desktop')
             if f.is_file() and pattern.search(f.read_text(errors='replace'))]
    print('OLD_LABELS', folder, sorted(found))
    checks[folder] = not found
for key, result in checks.items():
    print(key, 'OK' if result else 'FAILED')
sys.exit(0 if all(checks.values()) else 1)
