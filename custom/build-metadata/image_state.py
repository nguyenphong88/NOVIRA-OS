"""Finalize the disposable squashfs only. Never follow an image symlink onto the build host."""
import argparse
from pathlib import Path
import re
import stat
import subprocess

ID = 'etc/machine-id'
BUS = 'var/lib/dbus/machine-id'
HSTS = 'root/.wget-hsts'
LOGS = ('alternatives.log', 'apt/history.log', 'apt/term.log', 'dpkg.log',
        'fontconfig.log', 'mintsystem.log')
REMOVE = (HSTS, 'var/log/apt/eipp.log.xz', 'var/lib/systemd/random-seed')


def checked(root, name):
    p = root / name
    if p.resolve() != p or p.is_symlink():
        raise ValueError('Unexpected image link ' + name)
    if p.exists():
        st = p.lstat()
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            raise ValueError('Unexpected file type ' + name)
    return p


def finalize(root, verify=False):
    if not root.is_absolute() or root.resolve(strict=True) != root or root == Path('/'):
        raise ValueError('Offline image required')
    bus = root / BUS
    if bus.parent.resolve(strict=True) != bus.parent or not bus.is_symlink() or str(bus.readlink()) != '/etc/machine-id':
        raise ValueError('Review D-Bus machine ID')
    identity = checked(root, ID)
    if identity.read_bytes() and not re.fullmatch(rb'[0-9a-f]{32}\n', identity.read_bytes()):
        raise ValueError('Unexpected image identifier')
    for name in ('root/.ssh', 'home', 'etc/NetworkManager/system-connections'):
        folder = root / name
        if folder.is_symlink() or folder.resolve() != folder or (folder.exists() and any(folder.iterdir())):
            raise ValueError('Review non-empty directory ' + name)
    if list((root / 'etc/ssh').glob('ssh_host_*')) or any((root / f).exists() for f in
             ('root/.bash_history', 'var/lib/NetworkManager/secret_key', 'var/lib/NetworkManager/seen-bssids')):
        raise ValueError('Review persistent state')
    logs = [checked(root, 'var/log/' + name) for name in LOGS]
    for path in (root / 'var/log/caramos-ota').glob('*.log'):
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}\.log', path.name):
            raise ValueError('Unknown build log')
        logs.append(checked(root, str(path.relative_to(root))))
    remove = [checked(root, name) for name in REMOVE]
    for p in [identity, *logs]:
        if p.exists() and p.stat().st_size:
            if verify:
                raise ValueError('Non-empty ' + str(p))
            p.write_bytes(b'')
    for p in remove:
        if p.exists():
            if verify:
                raise ValueError('Unexpected state ' + str(p))
            p.unlink()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    parser.add_argument('--verify', action='store_true')
    a = parser.parse_args()
    if not a.verify:
        if a.root != Path('/home/builder/src/CustomOS/build/customos/squashfs') or (
                subprocess.check_output(['findmnt', '-no', 'FSTYPE', '-M', str(a.root)], text=True).strip() != 'overlay'
                or Path('/sys/block/vda/serial').read_text().strip() != 'NVR29BUILD'):
            raise SystemExit('Expected disposable builder stage')
        finalize(a.root)
    finalize(a.root, verify=True)
    print('IMAGE_STATE_OK')
