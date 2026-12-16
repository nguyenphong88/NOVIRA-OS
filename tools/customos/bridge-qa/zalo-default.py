"""Only for offline Live dev23, after qa-wine11-stage.sh and stage-gl.sh."""
import hashlib
import os
from pathlib import Path
import runpy
import sys


def setup(api, prefix, auth):
    installer = Path('/run/NOVIRA_W11/ZaloSetup-26.11.12.exe')
    if api['detected_launcher'](prefix) or installer.resolve(strict=True) != installer:
        sys.exit('Require original media and no existing app')
    with installer.open('rb') as fp:
        digest = hashlib.file_digest(fp, 'sha256').hexdigest()
    if digest != 'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8':
        sys.exit('Wrong installer')
    args = api['command']('EXE', prefix, installer, ':0', auth)
    return args, 'setup', digest


def installed(api, prefix, auth):
    target = api['detected_launcher'](prefix)
    if not target or target.parent.name != 'Zalo-26.11.12':
        sys.exit('Require the installed Zalo fixture')
    name, arch, digest = api['installed_file'](prefix, target)
    if arch != 'x86' or digest != '7d5e8900760f998ae965294ae86c434d27b254fcdba668a84c3d7ec176890641':
        sys.exit('Wrong build')
    args, _, _ = api['installed_command'](prefix, name.encode().hex(), digest, ':0', auth)
    if args.pop() != '--disable-gpu' or not args[-1].endswith('/Zalo-26.11.12/Zalo.exe'):
        sys.exit('Expected the lab11.2 command')
    return args, arch, digest


def launch():
    home = Path.home()
    prefix = Path('/tmp/novira-w11-only')
    root = home / 'w11-qa'
    manifest = Path('/cdrom/casper/filesystem.manifest')
    if (os.getuid() == 0 or 'boot=casper' not in Path('/proc/cmdline').read_text().split()
            or os.listdir('/sys/class/net') != ['lo'] or Path('/dev/vda1').exists()
            or 'QEMU' not in Path('/proc/cpuinfo').read_text()
            or hashlib.sha256(manifest.read_bytes()).hexdigest()
            != '4392543df7c2e771b648c537f62178e20d8f059ffa64aeb243a06040471ef7df'
            or sys.argv[1:] not in (['--confirm-local-test'], ['--confirm-install-gl'])):
        sys.exit('Require explicit confirmation and offline dev23 Live')

    lib = 'usr/lib/i386-linux-gnu'
    gl = home / 'gl32' / lib
    for file in ('libGL.so.1', 'libEGL.so.1', 'libvulkan.so.1', 'dri/swrast_dri.so'):
        if not (gl / file).is_file():
            sys.exit('Missing ' + file)
    sys.path.insert(0, str(root / 'usr/lib/novira-windows-bridge'))
    api = runpy.run_path(str(root / 'usr/bin/novira-windows-bridge'))
    auth = home / '.Xauthority'
    api['private_authority'](home, auth, os.getuid())
    if not api['ready'](prefix):
        sys.exit('Require initialized dev23 fixture')
    api['execute'](api['runner'](prefix, ':0', auth) + ['/usr/bin/xwininfo', '-root'])
    mode = setup if sys.argv[1] == '--confirm-install-gl' else installed
    args, arch, digest = mode(api, prefix, auth)
    opt = '/opt/wine-stable'
    pos = args.index('/lib') - 2
    if args[pos:pos + 3] != ['--symlink', 'usr/lib', '/lib']:
        sys.exit('Unexpected base runner')
    args[pos:pos + 3] = [
        '--ro-bind', str(gl), '/opt/gl32',
        '--setenv', 'LIBGL_DRIVERS_PATH', '/opt/gl32/dri:/usr/lib/x86_64-linux-gnu/dri',
        '--setenv', 'LIBGL_DEBUG', 'verbose',
        '--ro-bind', str(root / 'opt/wine-stable'), opt,
        '--ro-bind', str(root / lib), '/lib/i386-linux-gnu',
        '--symlink', 'i386-linux-gnu/ld-linux.so.2', '/lib/ld-linux.so.2',
        '--symlink', '/usr/lib/x86_64-linux-gnu', '/lib/x86_64-linux-gnu',
        '--setenv', 'LIBGL_ALWAYS_SOFTWARE', '1',
        '--setenv', 'LD_LIBRARY_PATH', '/lib/i386-linux-gnu:/lib/i386-linux-gnu/pulseaudio:/opt/gl32',
        '--setenv', 'PATH', opt + '/bin:/usr/bin:/bin']
    mapped = [v.replace('/usr/lib/wine/wineserver64', opt + '/bin/wineserver')
              .replace('/usr/bin/wine', opt + '/bin/wine') for v in args]
    print(arch, digest, 'default GPU, software Mesa, offline', flush=True)
    api['execute'](mapped)


if __name__ == '__main__':
    launch()
