"""Only for dev28-usb, booted from the read-only QEMU USB image."""
import os
from pathlib import Path
import subprocess


def get(*args):
    return subprocess.check_output(args, text=True).strip()


disks = {d.name for d in Path('/sys/block').iterdir()
         if d.name.startswith(('sd', 'vd', 'nvme', 'hd', 'mmc', 'xvd'))}
if (os.geteuid() or 'boot=casper' not in Path('/proc/cmdline').read_text().split()
        or 'QEMU' not in Path('/proc/cpuinfo').read_text()
        or get('findmnt', '-no', 'FSTYPE', '/') != 'overlay'
        or get('findmnt', '-no', 'SOURCE', '/cdrom') not in ('/dev/sda', '/dev/sda1')
        or get('findmnt', '-no', 'SOURCE', '/mnt') != '/dev/sr0'
        or get('blkid', '-s', 'LABEL', '-o', 'value', '/dev/sr0') != 'NOVIRA_QA28'
        or disks != {'sda'} or get('blockdev', '--getro', '/dev/sda') != '1'
        or get('lsblk', '-ndo', 'TRAN', '/dev/sda') != 'usb'
        or get('lsblk', '-ndo', 'SERIAL', '/dev/sda') != 'NVR28USB'
        or set(os.listdir('/sys/class/net')) != {'lo'}):
    raise SystemExit('Require offline dev28 with the read-only USB image only')
subprocess.run(['sha256sum', '-c', 'SHA256SUMS'], cwd='/mnt', check=True)
import live_poweroff
import stage_search
live_poweroff.apply(Path('/'))
stage_search.apply(Path('/'))
subprocess.run(['systemctl', 'daemon-reload'], check=True)
print('DEV28 USB READY')
