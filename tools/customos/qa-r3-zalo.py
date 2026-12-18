"""Offline A/B test for the installed dev31 VM. No network or system Wine changes."""
import hashlib
import os
from pathlib import Path
import runpy
import subprocess as sp
import sys
from unittest.mock import patch


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


action, = sys.argv[1:]
home = Path.home()
media = Path('/media/qa/NOVIRA_QA25')
app = Path('/usr/bin/novira-windows-bridge')
key = 'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8'
work = home / 'r3-offline'
prefix = work / key
display, auth = ':0', home / '.Xauthority'
if (not __debug__ or home != Path('/home/qa') or os.getuid() != 1000
        or work.resolve() != work or prefix.resolve() != prefix
        or Path('/sys/block/vda/serial').read_text().strip() != 'NVR31INSTALL'
        or Path('/sys/class/dmi/id/sys_vendor').read_text().strip() != 'QEMU'
        or os.listdir('/sys/class/net') != ['lo'] or os.getenv('XMODIFIERS') != '@im=fcitx'
        or sp.check_output(['findmnt', '-no', 'SOURCE', '/']).strip() != b'/dev/vda3'
        or sp.check_output(['findmnt', '-nro', 'SOURCE,FSTYPE', media]).strip() != b'/dev/sr0 iso9660'
        or 'ro' not in sp.check_output(['findmnt', '-nro', 'OPTIONS', media], text=True).strip().split(',')
        or sha(media / 'SHA256SUMS') != '1b0ed83113352708ef445af22ffb6bc2bc21c24d2d82bea35c87d5e4e346140f'
        or sha(app) != '905a6e24f5f788c9c45b7a467ca0e12a1f0e6dcc4795b379ef19c83b08787995'):
    sys.exit('Require the reviewed dev31 guest, media and lab12.16')
sys.path.insert(0, '/usr/lib/novira-windows-bridge')
api = runpy.run_path(str(app))
api['private_authority'](home, auth, os.getuid())
runner = api['runner'](prefix, display, auth)
opt = '/opt/wine-devel'
wine = work / opt[1:]


def adapt(args):
    i = args.index('--proc')
    args = args[:i] + ['--ro-bind', str(wine), opt, '--setenv', 'PATH', opt + '/bin:/usr/bin:/bin',
                       '--setenv', 'LIBGL_ALWAYS_SOFTWARE', '1'] + args[i:]
    return [s.replace('/usr/lib/wine/wineserver64', opt + '/bin/wineserver')
            .replace('/usr/bin/wine', opt + '/bin/wine') for s in args]


if action == 'prepare':
    sp.run(['sha256sum', '--strict', '-c', 'SHA256SUMS'], cwd=media, check=True)
    work.mkdir(mode=0o700)
    prefix.mkdir(mode=0o700)
    for suffix, arch in [('', 'amd64'), ('-amd64', 'amd64'), ('-i386', 'i386')]:
        pkg = media / f'wine-devel{suffix}_11.7~noble-1_{arch}.deb'
        assert sp.check_output(['dpkg-deb', '-f', pkg, 'Architecture'], text=True).strip() == arch
        sp.run(['dpkg-deb', '-x', pkg, work], check=True)
    version = runner + ['/usr/bin/wine', '--version']
    api['execute'](version)
    api['execute'](adapt(version))
elif action == 'fonts':
    prepare = api['prepare_vietnamese']
    with patch.dict(prepare.__globals__, _run_locked=lambda args: api['_run_locked'](adapt(args))):
        prepare(prefix, key, display, auth)
elif action == 'gdi':
    api['execute'](adapt(runner + api['wine_command']('reg.exe', 'add', r'HKCU\Software\Wine\Direct3D',
                                                      '/v', 'renderer', '/d', 'gdi', '/f')))
    section = (prefix / 'user.reg').read_text().partition(r'[Software\\Wine\\Direct3D]')[2].split('\n[', 1)[0]
    assert '"renderer"="gdi"' in section.splitlines()
elif action == 'install':
    import gi
    gi.require_version('Gtk', '3.0')
    from gi.repository import Gtk
    src = media / 'ZaloSetup-26.11.12.exe'
    assert sha(src) == key and not api['detected_launcher'](prefix)
    msg = 'QA dev31 offline. Zalo PC 26.11.12 x86. Wine 11.7, shared X11. No sign-in.\nSHA-256 ' + key
    if api['confirm_payload'](Gtk, msg, False) != 'setup':
        sys.exit('Cancelled')
    args = api['command']('EXE', prefix, src, display, auth)
    assert args[-1] == '/tmp/setup.exe'
    args[-1:] = [r'C:\windows\explorer.exe', '/desktop=QA31,1024x700', r'Z:\tmp\setup.exe']
    api['execute'](adapt(args))
elif action in ('inspect', 'launch'):
    exe = api['detected_launcher'](prefix)
    assert exe and exe.parent.name == 'Zalo-26.11.12'
    name, arch, digest = api['installed_file'](prefix, exe)
    assert arch == 'x86' and digest == '7d5e8900760f998ae965294ae86c434d27b254fcdba668a84c3d7ec176890641'
    print(name, arch, digest, flush=True)
    if action == 'launch':
        args, _, _ = api['installed_command'](prefix, name.encode().hex(), digest, display, auth)
        assert args.pop() == '--disable-gpu'
        api['execute'](adapt(args))
else:
    sys.exit('Unexpected test phase')
print('Completed', action)
