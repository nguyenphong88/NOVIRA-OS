"""Read-only acceptance checks for the named 64GiB installed QEMU fixture."""
import argparse
import configparser
import json
import os
from pathlib import Path
import re
import subprocess

assert os.geteuid() == 0
assert 'QEMU' in Path('/proc/cpuinfo').read_text()
assert Path('/sys/block/vda/size').read_text().strip() == '134217728'

def run(*args):
    return subprocess.run(args, capture_output=True, text=True, timeout=30)

parser=argparse.ArgumentParser()
parser.add_argument('--novira',action='store_true',help='Require the NOVIRA preview1 versions and identity')
parser.add_argument('--preview2',action='store_true',help='Require NOVIRA Preview 2 package pins')
parser.add_argument('--preview3',action='store_true',help='Check Preview 3 input and Live cleanup too')
parser.add_argument('--preview4',action='store_true',help='Require reviewed catalog, local-only Windows UI and UHD desktop')
parser.add_argument('--p5-lab',action='store_true',help='Verify the desktop and login package upgrade on a Preview 4 child disk')
parser.add_argument('--p5-delta',action='store_true',help='Require corrected first-login and Start layout packages')
args=parser.parse_args()
args.p5_lab = args.p5_lab or args.p5_delta
args.preview4 = args.preview4 or args.p5_lab
args.preview3 = args.preview3 or args.preview4
args.preview2 = args.preview2 or args.preview3
novira=args.novira or args.preview2
brand="NOVIRA" if novira else "CustomOS"
checks = {}
if args.preview3:
    import hashlib
    for path, digest in [
        ('/usr/local/bin/novira-input-session','757acc8e01026c5748923b72422ae7dc5e62fa5d56c1d065692f71a011bcdc28'),
        ('/etc/xdg/autostart/caramos-fcitx5-lotus-enable.desktop','724b3d00b7021748d601a9997c68ce4eebeb01c665d85e724bd044536f13f855')]:
        checks[path]=hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest
    checks['no_live_preload']=not Path('/usr/lib/customos/preload-live-shutdown').exists()
details = {}
checks['root_disk'] = run('findmnt', '-n', '-o', 'SOURCE,FSTYPE', '/').stdout.strip() == '/dev/vda2 ext4'
cmdline = Path('/proc/cmdline').read_text().strip()
checks['installed_cmdline'] = 'boot=casper' not in cmdline.split() and 'root=UUID=' in cmdline
checks['default_console_args'] = not any(value.startswith('console=') for value in cmdline.split())
checks['hostname'] = Path('/etc/hostname').read_text().strip() == 'customos-qa'
checks['root_label'] = run('blkid', '-p', '-s', 'LABEL', '-o', 'value', '/dev/vda2').stdout.strip() == brand
checks['partition_label'] = run('lsblk', '-dn', '-o', 'PARTLABEL', '/dev/vda2').stdout.strip() == brand
checks['tty_brand'] = Path('/etc/issue').read_text().startswith(brand+' 0.1 Preview')
grub = Path('/boot/grub/grub.cfg').read_text()
titles = re.findall(r"^\s*menuentry '([^']+)'[^\n]*gnulinux-", grub, re.M)
details['grub_titles'] = titles
checks['grub_titles'] = bool(titles) and all(title.startswith(brand) for title in titles)
checks['grub_theme_selected'] = '/themes/customos/theme.txt' in grub
checks['grub_theme_assets'] = (Path('/boot/grub/themes/customos/background.png').read_bytes()
                               == Path('/usr/share/customos/branding/runtime/boot-background.png').read_bytes())
release = dict(line.split('=', 1) for line in Path('/etc/os-release').read_text().splitlines() if '=' in line)
checks['compatibility_id'] = release.get('ID') == 'caramos' and release.get('VERSION_ID', '').strip('"') == '1.5.4.5'
checks['os_display'] = release.get('PRETTY_NAME', '').strip('"') == brand+' 0.1 Preview'
runtime = '0.1.8~dev1' if args.preview4 else ('0.1.7~dev1' if novira else '0.1.4~dev1')
if args.p5_lab:
    runtime = '0.1.10~dev1' if args.p5_delta else '0.1.9~dev1'
    if args.p5_delta:
        first = Path('/usr/bin/caramos-theme-apply').read_text()
        checks['no_nemo_hide'] = all('gsettings set org.nemo.desktop ' + key not in first for key in
                                    ('computer-icon-visible', 'network-icon-visible', 'volumes-visible'))
        checks['start_migration'] = 'def change_menu(' in Path('/usr/bin/novira-appearance').read_text()
    config = configparser.ConfigParser(interpolation=None)
    config.read('/etc/lightdm/slick-greeter.conf')
    checks['greeter_defaults'] = all(config.get('Greeter', key, fallback=None) == value for key, value in {
        'content-align': 'center', 'show-hostname': 'false', 'draw-grid': 'false',
        'background': '/usr/share/novira/landscapes/Ha-Long.png',
        'draw-user-backgrounds': 'false',
    }.items())
checks['runtime_version'] = run('dpkg-query', '-W', '-f=${Version}', 'customos-branding-runtime').stdout == runtime
if args.preview4:
    ui = Path('/usr/lib/python3/dist-packages/caramos_app_center/ui/window.py').read_text()
    checks['windows_local_only'] = 'windows_files.parse_export' in ui and not any(
        word in ui for word in ('windows_files.send_report', 'windows_files.load_alternatives'))
    checks['appearance'] = os.access('/usr/bin/novira-appearance', os.X_OK)
    checks['landscapes'] = len(list(Path('/usr/share/novira/landscapes').glob('*.png'))) == 8
    checks['shop_icon'] = Path('/usr/share/icons/hicolor/scalable/apps/customos-app-center.svg').is_file()
if novira:
    themes=Path('/usr/share/plymouth/themes')
    checks['theme_version']=run('dpkg-query','-W','-f=${Version}','customos-branding-plymouth').stdout==('0.1.0~dev3' if args.preview2 else '0.1.0~dev2')
    if args.preview2:
        pins = [('app-catalog','0.1.1~dev1'),('app-center-ui','0.1.3~dev1')]
        if args.preview4:
            pins = [('app-catalog','0.1.2~dev1'),('app-center-ui','0.1.4~dev2'),
                    ('desktop-defaults','0.1.7~dev1' if args.p5_delta else '0.1.6~dev1' if args.p5_lab else '0.1.5~dev1')]
        for name,version in pins:
            checks[name]=run('dpkg-query','-W','-f=${Version}','customos-'+name).stdout==version
    checks['theme_active']=(themes/'default.plymouth').resolve()==themes/'novira/novira.plymouth'
    checks['theme_pngs']=len(list((themes/'novira').glob('*.png')))==365
    checks['lotus_service']=run('systemctl','is-active','fcitx5-lotus-server@qa.service').stdout.strip()=='active'
for name in ('customos-installer', 'customos-branding-live', 'customos-branding-ubiquity'):
    value = run('dpkg-query', '-W', '-f=${db:Status-Status}', name)
    checks['removed_' + name] = value.stdout.strip() != 'installed'
audit = run('dpkg', '--audit')
checks['dpkg_audit'] = audit.returncode == 0 and not audit.stdout.strip()
checks['live_integrity_skipped'] = run('systemctl', 'show', 'casper-md5check.service', '-p', 'ConditionResult', '--value').stdout.strip() == 'no'
details['cmdline'] = cmdline
print(json.dumps({'checks': checks, 'details': details}, ensure_ascii=False))
raise SystemExit(0 if all(checks.values()) else 1)
