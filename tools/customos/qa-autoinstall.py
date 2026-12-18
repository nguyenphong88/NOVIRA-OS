"""QA only on a blank, named 64 GiB VM disk. Never pass passwords in argv."""
import crypt
import getpass
import os
import re
from pathlib import Path
import subprocess

if not __debug__:
    raise SystemExit('QA requires assertions')
assert 'boot=casper' in Path('/proc/cmdline').read_text().split()
live_users = [field.split('=', 1)[1] for field in Path('/proc/cmdline').read_text().split()
              if field.startswith('username=')]
if live_users not in (['caram'], ['novira']):
    raise SystemExit('Require a known Live QA account')
if live_users == ['novira']:
    serial = Path('/sys/block/vda/serial').read_text().strip()
    efi = Path('/sys/firmware/efi').is_dir()
    if (serial, efi) not in {('NVR30INSTALL', True), ('NVR31INSTALL', False), ('NVR32INSTALL', True), ('NVR33INSTALL', False), ('NVR34INSTALL', False), ('NVR35INSTALL', True), ('NVR36INSTALL', False), ('NVR37INSTALL', True)}:
        raise SystemExit('Require the named Preview 10 QA disk with matching firmware')
    if serial != 'NVR30INSTALL':
        assert list(Path('/sys/class/net').iterdir()) == [Path('/sys/class/net/lo')]
        manifest = Path('/cdrom/casper/filesystem.manifest').read_text().splitlines()
        if serial in ('NVR36INSTALL', 'NVR37INSTALL'):
            assert 'customos-app-center-ui 0.1.9~dev1' in manifest
            assert 'novira-bridge-inventory 0.1~qa1' in manifest
            assert not list(Path('/var/lib/apt/lists').glob('*vietnamlinuxfamily_caram-os*'))
        if serial in ('NVR34INSTALL', 'NVR35INSTALL', 'NVR36INSTALL', 'NVR37INSTALL'):
            assert 'novira-login 0.1~qa2' in manifest
            assert 'novira-windows-bridge 0.1~lab12.21' in manifest
            assert 'novira-wine-zalo-lab 11.7~noble-1+novira1' in manifest
            assert 'Enabled: no' in Path('/etc/apt/sources.list.d/caramos-ppa.sources').read_text().splitlines()
        elif serial == 'NVR33INSTALL':
            assert 'novira-windows-bridge 0.1~lab12.20' in manifest
            assert 'novira-wine-zalo-lab 11.7~noble-1+novira1' in manifest
        else:
            assert 'novira-windows-bridge 0.1~lab12.16' in manifest
authority = '/home/' + live_users[0] + '/.Xauthority'
assert subprocess.check_output(['findmnt', '-n', '-o', 'FSTYPE', '/'], text=True).strip() == 'overlay'
assert subprocess.check_output(['findmnt', '-n', '-o', 'FSTYPE', '/rofs'], text=True).strip() == 'squashfs'
assert Path('/sys/block/vda/size').read_text().strip() == '134217728'
assert [p.name for p in Path('/sys/block').glob('vd*')] == ['vda']
assert not list(Path('/sys/block/vda').glob('vda[0-9]*')), 'Refuse a partitioned disk; inspect its state first'
if live_users == ['novira'] and serial in ('NVR31INSTALL', 'NVR33INSTALL', 'NVR34INSTALL', 'NVR35INSTALL', 'NVR36INSTALL', 'NVR37INSTALL'):
    # WHPX reports the physical CPU model instead of QEMU.
    assert Path('/sys/class/dmi/id/sys_vendor').read_text().strip() == 'QEMU'
    assert Path('/sys/class/dmi/id/product_name').read_text().strip() == 'Standard PC (Q35 + ICH9, 2009)'
else:
    assert 'QEMU' in Path('/proc/cpuinfo').read_text()
status = Path('/tmp/customos-qa/installer-exit-code')
assert not status.exists(), 'Preserve the previous installer result'
password = os.environ.pop('QA_PASSWORD', None)
if password is None:
    if not os.isatty(0) or os.ttyname(0) != '/dev/ttyS0':
        raise SystemExit('Require the isolated QA serial terminal')
    password = getpass.getpass('QA serial credential (echo off)> ')
# qa-credential.py uses token_urlsafe(18). Never seed a diagnostic command.
if not re.fullmatch(r'[A-Za-z0-9_-]{24}', password):
    raise SystemExit('Invalid QA credential format. No installer started.')
hashed = crypt.crypt(password, crypt.mksalt(crypt.METHOD_SHA512))
del password
values = {
 # Actual Mint localechooser accepted vi_VN and rejected vi_VN.UTF-8.
 'debian-installer/locale': ('string','vi_VN'),
 'keyboard-configuration/layoutcode': ('string','us'),
 'time/zone': ('string','Asia/Ho_Chi_Minh'), 'clock-setup/utc': ('boolean','true'),
 'clock-setup/ntp': ('boolean','false'),
 'netcfg/get_hostname': ('string','customos-qa'),
 'passwd/user-fullname': ('string','NOVIRA QA' if live_users == ['novira'] else 'CustomOS QA'), 'passwd/username': ('string','qa'),
 'passwd/user-password-crypted': ('password',hashed), 'passwd/root-login': ('boolean','false'),
 'passwd/auto-login': ('boolean','false'), 'user-setup/encrypt-home': ('boolean','false'),
 'partman-auto/disk': ('string','/dev/vda'), 'partman-auto/method': ('string','regular'),
 'partman-auto/choose_recipe': ('select','atomic'),
 'partman-partitioning/confirm_write_new_label': ('boolean','true'),
 'partman/choose_partition': ('select','finish'), 'partman/confirm': ('boolean','true'),
 'partman/confirm_nooverwrite': ('boolean','true'),
 'grub-installer/only_debian': ('boolean','true'), 'grub-installer/bootdev': ('string','/dev/vda'),
}
seed = ''.join(f'd-i {name} {kind} {value}\n' for name,(kind,value) in values.items())
seed += 'ubiquity ubiquity/reboot boolean false\nubiquity ubiquity/download_updates boolean false\n'
subprocess.run(['sudo','-n','debconf-set-selections'], input=seed, text=True, check=True)
del seed, hashed, values
log = Path('/tmp/customos-qa/autoinstall.log').open('w')
command = ['sudo','-n','env','DISPLAY=:0','XAUTHORITY=' + authority,
 'LANG=vi_VN.UTF-8','LANGUAGE=vi:en','WEBKIT_DISABLE_COMPOSITING_MODE=1',
 '/usr/bin/ubiquity','--automatic','gtk_ui']
# A detached, unprivileged waiter records the real backend exit code. No shell,
# password, debug flag, automatic retry or reboot is introduced.
runner = ('import subprocess; from pathlib import Path; '
          'code=subprocess.run(' + repr(command) + ').returncode; '
          'Path(' + repr(str(status)) + ').write_text(str(code)+"\\n")')
process = subprocess.Popen(['/usr/bin/python3','-c',runner], stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
print('QA_AUTOINSTALL_STARTED', process.pid, 'ONLY /dev/vda 64GiB; hashed credential; no debug mode')
