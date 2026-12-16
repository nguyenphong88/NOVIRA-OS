"""dev23 local samples. Keep process roles and mapping status only."""
import os
from pathlib import Path
import re
import subprocess
import sys
import time


def roles():
    for proc in Path('/proc').iterdir():
        if not proc.name.isdecimal():
            continue
        try:
            if proc.stat().st_uid != os.getuid():
                continue
            name = (proc / 'comm').read_text().strip()
            if name not in {'Zalo.exe', 'CrBrowserMain', 'CrGpuMain', 'CrRendererMain', 'CrUtilityMain'}:
                continue
            with (proc / 'cmdline').open('rb') as cmd:
                args = cmd.read(8192)
            typ = re.search(rb'--type=(renderer|gpu-process|utility|crashpad-handler)\b', args)
            role = typ[1].decode() if typ else 'other'
            if b'network.mojom.NetworkService' in args:
                role = 'network-service'
            state = (proc / 'stat').read_text().split(') ')[1].split()[0]
            yield f'{proc.name}/{name}/{role}/{state}'
        except (OSError, IndexError, UnicodeError):
            continue


def windows():
    def info(*args):
        return subprocess.check_output(['xwininfo', *args], env=dict(os.environ, LANG='C', LC_ALL='C'),
                                       text=True, errors='replace', timeout=10)

    for line in info('-root', '-tree').splitlines():
        match = re.match(r'\s*(0x[0-9a-f]+) "Zalo": \("zalo\.exe" "zalo\.exe"\)\s+(\d+x\d+)', line, re.I)
        if match:
            result = info('-id', match[1])
            state = re.search(r'Map State:\s+(\w+)', result)
            if state:
                yield f'{match[2]}/{state[1]}'


if __name__ == '__main__':
    if (os.getuid() == 0 or 'boot=casper' not in Path('/proc/cmdline').read_text().split()
            or os.listdir('/sys/class/net') != ['lo'] or Path('/dev/vda1').exists()
            or 'QEMU' not in Path('/proc/cpuinfo').read_text()):
        sys.exit('Offline dev23 only')
    start = time.monotonic()
    while time.monotonic() - start < 900:
        try:
            print(int(time.monotonic() - start), *roles(), *windows(), flush=True)
        except (OSError, subprocess.SubprocessError):
            print('Sample unavailable', flush=True)
        time.sleep(12)
