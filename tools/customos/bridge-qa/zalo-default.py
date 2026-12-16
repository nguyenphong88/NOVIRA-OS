"""Offline dev23 only."""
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


def control(api, prefix, auth):
    base = api['runner'](prefix, ':0', auth)
    if sys.argv[1] == '--confirm-gl32':
        probe = Path.home() / 'graphics32'
        if probe.resolve(strict=True) != probe or not probe.is_file():
            sys.exit('Compile dev23 probe first')
        return base + ['--ro-bind', str(probe), '/opt/graphics32', '/opt/graphics32'], 'ELF32', 'readback'
    arch = 'x86' if sys.argv[1] in ('--confirm-x86', '--confirm-x86-xim') else 'x64'
    folder = 'syswow64' if arch == 'x86' else 'system32'
    target = prefix / 'drive_c/windows' / folder / 'notepad.exe'
    name, machine, digest = api['installed_file'](prefix, target)
    original = Path.home() / 'w11-qa/opt/wine-stable'
    exe = ('i386' if arch == 'x86' else 'x86_64') + '-windows/notepad.exe'
    matches = [original / lib / 'wine' / exe for lib in ('lib', 'lib64')]
    if machine != arch or not any(p.is_file() and target.read_bytes() == p.read_bytes() for p in matches):
        sys.exit('Require unmodified WineHQ built-in')
    args, _, _ = api['installed_command'](prefix, name.encode().hex(), digest, ':0', auth)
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
            or sys.argv[1:] not in (['--confirm-local-test'], ['--confirm-install-gl'],
                                    ['--confirm-gl32'], ['--confirm-x86'], ['--confirm-x64'],
                                    ['--confirm-x86-xim'], ['--confirm-install-xim'])):
        sys.exit('Require explicit confirmation and offline dev23 Live')

    lib = 'usr/lib/i386-linux-gnu'
    gl = home / 'gl32' / lib
    for file in ('libGL.so.1', 'libEGL.so.1', 'libvulkan.so.1', 'dri/swrast_dri.so'):
        if not (gl / file).is_file():
            sys.exit('Missing ' + file)
    graphics = sys.argv[1] == '--confirm-gl32'
    bridge = home / 'lab/pkg' if graphics else root
    if sys.argv[1] == '--confirm-install-xim':
        bridge = home / 'lab124/pkg'
        if (os.getenv('XMODIFIERS') != '@im=fcitx'
                or hashlib.sha256((bridge.parent / 'novira-windows-bridge.deb').read_bytes()).hexdigest()
                != '6900114d8b624f9a33ae99beb892d3f630ebb1124df76818ca5b1599f5061c46'):
            sys.exit('Require reviewed lab12.4 and Fcitx XIM')
    if graphics:
        prefix = home / 'graphics-only'
        prefix.mkdir(mode=0o700, exist_ok=True)
        if prefix.resolve(strict=True) != prefix or any(prefix.iterdir()):
            sys.exit('Require empty graphics probe directory')
    sys.path.insert(0, str(bridge / 'usr/lib/novira-windows-bridge'))
    api = runpy.run_path(str(bridge / 'usr/bin/novira-windows-bridge'))
    auth = home / '.Xauthority'
    api['private_authority'](home, auth, os.getuid())
    if sys.argv[1] != '--confirm-gl32' and not api['ready'](prefix):
        sys.exit('Require initialized dev23 fixture')
    api['execute'](api['runner'](prefix, ':0', auth) + ['/usr/bin/xwininfo', '-root'])
    mode = {'--confirm-install-gl': setup, '--confirm-install-xim': setup,
            '--confirm-local-test': installed}.get(sys.argv[1], control)
    args, arch, digest = mode(api, prefix, auth)
    opt = '/opt/wine-stable'
    pos = args.index('/lib') - 2
    if args[pos:pos + 3] != ['--symlink', 'usr/lib', '/lib']:
        sys.exit('Unexpected base runner')
    args[pos:pos + 3] = [
        '--ro-bind', str(gl), '/opt/gl32',
        '--setenv', 'LIBGL_DRIVERS_PATH', '/opt/gl32/dri:/usr/lib/x86_64-linux-gnu/dri',
        '--setenv', 'LIBGL_DEBUG', 'verbose',
        '--ro-bind', str(root / lib), '/lib/i386-linux-gnu',
        '--symlink', 'i386-linux-gnu/ld-linux.so.2', '/lib/ld-linux.so.2',
        '--symlink', '/usr/lib/x86_64-linux-gnu', '/lib/x86_64-linux-gnu',
        '--setenv', 'LIBGL_ALWAYS_SOFTWARE', '1',
        '--setenv', 'LD_LIBRARY_PATH', '/lib/i386-linux-gnu:/lib/i386-linux-gnu/pulseaudio:/opt/gl32',
        '--setenv', 'PATH', opt + '/bin:/usr/bin:/bin']
    if not graphics:
        args[pos:pos] = ['--ro-bind', str(root / 'opt/wine-stable'), opt]
    if sys.argv[1] in ('--confirm-x64', '--confirm-x86-xim'):
        args[pos:pos] = ['--setenv', 'XMODIFIERS', '@im=fcitx']
        print('XIM control @im=fcitx', flush=True)
    mapped = [v.replace('/usr/lib/wine/wineserver64', opt + '/bin/wineserver')
              .replace('/usr/bin/wine', opt + '/bin/wine') for v in args]
    print(arch, digest, 'default GPU, software Mesa, offline', flush=True)
    api['execute'](mapped)


if __name__ == '__main__':
    launch()
