"""Offline dev23 only. Explicit operator phases. No data or sign-in."""
import hashlib
import os
from pathlib import Path
import runpy
import sys

if (os.getuid() == 0 or 'boot=casper' not in Path('/proc/cmdline').read_text().split()
        or os.listdir('/sys/class/net') != ['lo'] or Path('/dev/vda1').exists()
        or 'QEMU' not in Path('/proc/cpuinfo').read_text()):
    sys.exit('Wrong VM')
root = Path.home() / 'w11-qa'
opt = '/opt/wine-stable'
sys.path.insert(0, str(root / 'usr/lib/novira-windows-bridge'))
api = runpy.run_path(str(root / 'usr/bin/novira-windows-bridge'))
prefix = Path('/tmp/novira-w11-only')
display, auth = ':0', Path.home() / '.Xauthority'
phase, = sys.argv[1:]
exe = Path('/run/NOVIRA_W11/ZaloSetup-26.11.12.exe')
key = 'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8'


def run(args):
    # Keep lab11.2 confinement, substitute the matched loader and server only.
    lib = '/usr/lib/i386-linux-gnu'
    pos = args.index('/lib') - 2
    args[pos:pos + 3] = ['--ro-bind', str(root / 'opt/wine-stable'), opt,
                     '--ro-bind', str(root / lib[1:]), '/lib/i386-linux-gnu',
                     '--symlink', 'i386-linux-gnu/ld-linux.so.2', '/lib/ld-linux.so.2',
                     '--symlink', '/usr/lib/x86_64-linux-gnu', '/lib/x86_64-linux-gnu',
                     '--setenv', 'LIBGL_ALWAYS_SOFTWARE', '1',
                     '--setenv', 'LD_LIBRARY_PATH', '/lib/i386-linux-gnu:/lib/i386-linux-gnu/pulseaudio',
                     '--setenv', 'PATH', opt + '/bin:/usr/bin:/bin']
    if phase == 'launch-gl':
        gl = Path.home() / 'gl32/usr/lib/i386-linux-gnu'
        if not (gl / 'libGL.so.1').is_file() or not (gl / 'dri/swrast_dri.so').exists():
            sys.exit('Require the verified i386 Mesa test tree')
        args[args.index('LD_LIBRARY_PATH') + 1] += ':/opt/gl32'
        args[pos:pos] = ['--ro-bind', str(gl), '/opt/gl32',
                         '--setenv', 'LIBGL_DRIVERS_PATH', '/opt/gl32/dri:/usr/lib/x86_64-linux-gnu/dri',
                         '--setenv', 'LIBGL_DEBUG', 'verbose']
    mapped = [v.replace('/usr/lib/wine/wineserver64', opt + '/bin/wineserver')
              .replace('/usr/lib/wine/wine64', opt + '/bin/wine')
              .replace('/usr/bin/wine', opt + '/bin/wine') for v in args]
    api['execute'](mapped)


if phase == 'init':
    prefix.mkdir(mode=0o700, exist_ok=True)
    if prefix.resolve() != prefix or any(prefix.iterdir()):
        sys.exit('Require a new prefix')
    run(api['runner'](prefix, display, auth) + ['/usr/bin/wine', '--version'])
    api['initialize'](prefix, display, auth, sys.exit, run)
elif phase in ('install', 'launch', 'launch-gl') and api['ready'](prefix):
    if phase == 'install':
        with exe.open('rb') as file:
            if hashlib.file_digest(file, 'sha256').hexdigest() != key:
                sys.exit('Wrong installer')
        run(api['command']('EXE', prefix, exe, display, auth))
    else:
        target = api['detected_launcher'](prefix)
        if not target or target.parent.name != 'Zalo-26.11.12':
            sys.exit('Wrong installed file')
        name, arch, digest = api['installed_file'](prefix, target)
        print(arch, digest, flush=True)
        args, _, _ = api['installed_command'](prefix, name.encode().hex(), digest, display, auth)
        run(args)
else:
    sys.exit('Check phase or prefix')
print('QA command returned', phase)
