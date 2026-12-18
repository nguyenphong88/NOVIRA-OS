"""Check dev24 Preview 8 or dev25 --preview9 or dev30 --preview10 after installed boot."""
from pathlib import Path
import re
import subprocess
import sys

r5 = sys.argv[1:] in (['--dev36'], ['--dev37'])
if not r5 and sys.argv[1:] not in ([], ['--preview9'], ['--preview10'], ['--dev31'], ['--dev32'], ['--dev33'], ['--dev34'], ['--dev35']):
    sys.exit('Use --preview9 for dev25')
preview10 = sys.argv[1:] == ['--preview10']
r3 = r5 or sys.argv[1:] in (['--dev31'], ['--dev32'], ['--dev33'], ['--dev34'], ['--dev35'])
preview9 = bool(sys.argv[1:])


def output(*args):
    return subprocess.check_output(args, text=True, timeout=90).strip()


if (('QEMU' not in Path('/proc/cpuinfo').read_text() and
        not ((r5 or sys.argv[1:] in (['--dev31'], ['--dev33'], ['--dev34'], ['--dev35'])) and Path('/sys/class/dmi/id/sys_vendor').read_text().strip() == 'QEMU')) or
        'boot=casper' in Path('/proc/cmdline').read_text().split() or
        not re.fullmatch('/dev/vda[123]' if r3 else '/dev/vda2', output('findmnt', '-n', '-o', 'SOURCE', '/')) or
        Path('/sys/block/vda/size').read_text().strip() != '134217728'):
    sys.exit('Require installed QEMU')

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
if preview9:
    required.update({'novira-windows-bridge': '0.1~lab12.4',
                     'customos-desktop-defaults': '0.1.10~dev1',
                     'wine': '9.0~repack-4build3', 'wine64': '9.0~repack-4build3',
                     'wine32': '9.0~repack-4build3'})
if preview10:
    required.update({'novira-windows-bridge': '0.1~lab12.13', 'novira-device-manager': '0.1~lab1'})
    if Path('/sys/block/vda/serial').read_text().strip() != 'NVR30INSTALL':
        sys.exit('Unexpected disk')
if r3:
    if Path('/sys/block/vda/serial').read_text().strip() != 'NVR' + sys.argv[1][-2:] + 'INSTALL':
        sys.exit('Unexpected R3 disk')
    required.update({'novira-windows-bridge': '0.1~lab12.16', 'novira-device-manager': '0.1~lab1',
                     'customos-app-center-ui': '0.1.7~dev1', 'customos-desktop-defaults': '0.1.11~dev1'})
if sys.argv[1:] == ['--dev33']:
    required.update({'novira-windows-bridge': '0.1~lab12.20', 'novira-wine-zalo-lab': '11.7~noble-1+novira1'})
r4 = r5 or sys.argv[1:] in (['--dev34'], ['--dev35'])
if r4:
    required.update({'novira-windows-bridge': '0.1~lab12.21', 'novira-wine-zalo-lab': '11.7~noble-1+novira1',
                     'novira-login': '0.1~qa2', 'customos-desktop-defaults': '0.1.12~dev1',
                     'customos-app-center-ui': '0.1.8~dev1', 'customos-app-catalog': '0.1.4~dev1',
                     'customos-update-isolation': '0.1.2~dev1'})
if r5:
    required.update({'customos-app-center-ui': '0.1.9~dev1', 'novira-bridge-inventory': '0.1~qa1'})
checks = {name: versions.get(name) == value for name, value in required.items()}
bios = sys.argv[1:] in (['--dev31'], ['--dev33'], ['--dev34'], ['--dev36'])
checks['BIOS' if bios else 'UEFI'] = Path('/sys/firmware/efi').is_dir() != bios
if r5:
    from caramos_app_center.ui.bridge_client import inventory
    checks['Bridge inventory'] = isinstance(inventory(), list)
    checks['PPA indexes removed'] = not any('vietnamlinuxfamily_caram-os' in p.name.lower()
                                            for p in Path('/var/lib/apt/lists').iterdir())
if r3:
    for arch in ('amd64', 'i386'):
        name = 'mesa-vulkan-drivers:' + arch
        checks[name] = output('dpkg-query', '-W', '-f=${Status} ${Version}', name) == 'install ok installed 25.2.8-0ubuntu0.24.04.5'
    checks['XIM'] = 'UseOnTheSpot=True' in (Path.home()/'.config/fcitx5/conf/xim.conf').read_text().splitlines()
if r4:
    checks['PPA'] = 'Enabled: no' in Path('/etc/apt/sources.list.d/caramos-ppa.sources').read_text().splitlines()
    checks['Login'] = 'greeter-session=novira' in Path('/etc/lightdm/lightdm.conf.d/98-novira-login.conf').read_text().splitlines()
    checks['Explorer'] = Path('/usr/share/nemo-python/extensions/nemo_explorer.py').is_file()
checks['EXT4'] = output('findmnt', '-n', '-o', 'FSTYPE', '/') == 'ext4'
checks['System'] = 'PRETTY_NAME="NOVIRA 0.1 Preview"' in Path('/etc/os-release').read_text()
if preview9:
    from gi.repository import Gio
    checks['Offline'] = {p.name for p in Path('/sys/class/net').iterdir()} == {'lo'}
    checks['i386'] = 'i386' in output('dpkg', '--print-foreign-architectures').splitlines()
    for package in ('wine32', 'libgl1', 'libegl1', 'libgl1-mesa-dri', 'libvulkan1'):
        checks[package + ':i386'] = output('dpkg-query', '-W', '-f=${Status}', package + ':i386') == 'install ok installed'
    checks['Nemo extension'] = Path('/usr/share/nemo-python/extensions/novira_drives.py').is_file()
    extensions = Gio.Settings.new('org.cinnamon').get_strv('enabled-extensions')
    checks['Panel'] = {'panel-menu@novira', 'notification-center@novira'} <= set(extensions)
    for mime in ('application/vnd.microsoft.portable-executable', 'application/x-msi'):
        app = Gio.AppInfo.get_default_for_type(mime, False)
        checks[mime] = bool(app and app.get_id() == 'novira-windows-bridge.desktop')
else:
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
