"""Disposable QA data CD. Only run manually on the diskless dev28 Live guest."""
import os
from pathlib import Path
import subprocess

def get(*args):
    return subprocess.check_output(args, text=True).strip()

if (os.geteuid() or 'boot=casper' not in Path('/proc/cmdline').read_text().split()
        or 'QEMU' not in Path('/proc/cpuinfo').read_text()
        or get('findmnt','-no','FSTYPE','/') != 'overlay'
        or get('findmnt','-no','SOURCE','/cdrom') != '/dev/sr0'
        or get('findmnt','-no','SOURCE','/mnt') != '/dev/sr1'
        or get('blkid','-s','LABEL','-o','value','/dev/sr1') != 'NOVIRA_QA28'
        or set(os.listdir('/sys/class/net')) != {'lo'}
        or any(d.name.startswith(('sd','vd','nvme','hd','mmc')) for d in Path('/sys/block').iterdir())):
    raise SystemExit('Require dev28 with no disk and no network')
subprocess.run(['sha256sum','-c','SHA256SUMS'], cwd='/mnt', check=True)
import live_poweroff
import stage_search
live_poweroff.apply(Path('/'))
stage_search.apply(Path('/'))
subprocess.run(['systemctl','daemon-reload'], check=True)
print(get('systemctl','is-enabled','novira-live-poweroff.service'))
print('DEV28 READY')
