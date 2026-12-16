"""Offline comparison in dev25 after installed boot. No system Wine changes."""
import hashlib
import os
from pathlib import Path
import runpy
import subprocess
import sys

MEDIA = Path('/mnt')
SUMS = 'cdc03f5f25eb87a0c6683d1da8868e91e3a68ce30eccfc14602ea0c17ba5f5f6'
OFFICE_SUMS = '1b0ed83113352708ef445af22ffb6bc2bc21c24d2d82bea35c87d5e4e346140f'
FUN = Path('/usr/bin/novira-windows-bridge')
HOME = Path.home()
TEST = HOME / 'dev25-wine-devel'
PREFIX = TEST / 'prefix'
OPT = '/opt/wine-devel'


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def check():
    if (os.geteuid() == 0 or 'boot=casper' in Path('/proc/cmdline').read_text().split()
            or 'QEMU' not in Path('/proc/cpuinfo').read_text() or os.listdir('/sys/class/net') != ['lo']
            or Path('/sys/block/vda/size').read_text().strip() != '134217728'
            or subprocess.check_output(['findmnt', '-no', 'SOURCE', '/']).strip() != b'/dev/vda2'
            or subprocess.check_output(['findmnt', '-no', 'FSTYPE', '/mnt']).strip() != b'iso9660'
            or digest(MEDIA / 'SHA256SUMS') not in (SUMS, OFFICE_SUMS) or TEST.resolve() != TEST
            or digest(FUN) != 'f2b4229f0ec9fae0cffbf323b17567dd0227365fafd3606e2af148b70bfd5aac'):
        sys.exit('Require installed offline QA VM with original lab12.4 and read-only test CD')


def main(phase):
    check()
    if phase == 'prepare':
        subprocess.run(['sha256sum', '--strict', '-c', 'SHA256SUMS'], cwd=MEDIA, check=True)
        TEST.mkdir(mode=0o700)
        for pkg in sorted(MEDIA.glob('wine-devel*.deb')):
            subprocess.run(['dpkg-deb', '-x', str(pkg), str(TEST)], check=True)
        return
    root = TEST / OPT[1:]
    if root.resolve() != root or not (root / 'bin/wineserver').is_file():
        sys.exit('Prepare first')
    sys.path.insert(0, '/usr/lib/novira-windows-bridge')
    api = runpy.run_path(str(FUN))
    display, auth = ':0', HOME / '.Xauthority'
    api['private_authority'](HOME, auth, os.getuid())

    def run(command):
        pos = command.index('--ro-bind')
        command[pos:pos] = ['--ro-bind', str(root), OPT, '--setenv', 'PATH', OPT + '/bin:/usr/bin:/bin']
        # Change only the runner, preserving the product isolation and graphics settings.
        args = [s.replace('/usr/lib/wine/wineserver64', OPT + '/bin/wineserver')
                .replace('/usr/lib/wine/wine64', OPT + '/bin/wine')
                .replace('/usr/bin/wine', OPT + '/bin/wine') for s in command]
        api['execute'](args)

    if phase == 'init':
        PREFIX.mkdir(mode=0o700)
        run(api['runner'](PREFIX, display, auth) + ['/usr/bin/wine', '--version'])
        api['initialize'](PREFIX, display, auth, sys.exit, run)
        return
    if PREFIX.resolve() != PREFIX or not api['ready'](PREFIX):
        sys.exit('Missing isolated test prefix')
    if phase == '--confirm-install':
        src = MEDIA / 'ZaloSetup-26.11.12.exe'
        if (digest(src) != 'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8'
                or api['detected_launcher'](PREFIX)):
            sys.exit('Require approved setup on a clean test prefix')
        run(api['command']('EXE', PREFIX, src, display, auth))
        return
    if phase not in ('--confirm-start', '--confirm-default-graphics'):
        sys.exit('Use an explicit QA phase')
    exe = api['detected_launcher'](PREFIX)
    if not exe or exe.parent.name != 'Zalo-26.11.12':
        sys.exit('Wrong selection')
    name, arch, sha = api['installed_file'](PREFIX, exe)
    if arch != 'x86' or sha != '7d5e8900760f998ae965294ae86c434d27b254fcdba668a84c3d7ec176890641':
        sys.exit('Wrong installed version')
    args, _, _ = api['installed_command'](PREFIX, name.encode().hex(), sha, display, auth)
    if phase == '--confirm-default-graphics' and args.pop() != '--disable-gpu':
        sys.exit('Review product graphics options')
    run(args)


if __name__ == '__main__':
    action, = sys.argv[1:]
    main(action)
