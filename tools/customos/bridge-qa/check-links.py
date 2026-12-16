"""Check extracted lab12.4 portable paths and icons without launching applications."""
import hashlib
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from unittest.mock import patch


def check():
    lab = Path.home() / 'lab124'
    if (not os.getuid() or 'boot=casper' not in Path('/proc/cmdline').read_text().split()
            or os.listdir('/sys/class/net') != ['lo'] or Path('/dev/vda1').exists()
            or 'QEMU' not in Path('/proc/cpuinfo').read_text()
            or hashlib.sha256((lab / 'novira-windows-bridge.deb').read_bytes()).hexdigest()
            != '6900114d8b624f9a33ae99beb892d3f630ebb1124df76818ca5b1599f5061c46'):
        sys.exit('Require approved Live fixture')
    lib = lab / 'pkg/usr/lib/novira-windows-bridge'
    sys.path.insert(0, str(lib))
    api = runpy.run_path(str(lab / 'pkg/usr/bin/novira-windows-bridge'))
    src = Path.home() / 'w11-qa/opt/wine-stable/lib/wine/i386-windows/notepad.exe'
    run = subprocess.run

    def local_decoder(cmd, **kwargs):
        # The production decoder path only exists after installing the DEB.
        if cmd[0] != '/usr/bin/bwrap' or cmd[-1] != '/usr/lib/novira-windows-bridge/native_icon.py':
            sys.exit('Unexpected command')
        i = cmd.index('/usr/bin/python3')
        return run([*cmd[:i], '--ro-bind', str(lib / 'native_icon.py'), '/tmp/icon.py',
                    *cmd[i:-1], '/tmp/icon.py'], **kwargs)

    with tempfile.TemporaryDirectory() as temp:
        home = Path(temp)
        payload = home / 'payload'
        kind, arch, key = api['snapshot'](src, payload)
        if key != '9d29b425e1079fe7d11b1bea81ef9d2e13b46ced468242469d933fef94a8006b':
            sys.exit('Wrong fixture')
        prefix = api['prepare_prefix'](home, key, os.getuid())
        (prefix / 'drive_c').mkdir()
        target = api['portable_copy'](prefix, payload, src.name, key)
        with patch.object(subprocess, 'run', local_decoder):
            icon = api['extract_icon'](target, home, key)
        if not icon.endswith('.png'):
            sys.exit('Native icon unavailable')
        start = api['shortcut'](prefix, target, home / '.local/share/applications', icon, key)
        desktop = api['shortcut'](prefix, target, home / 'Desktop', icon, key, desktop=True)
        run(['desktop-file-validate', start, desktop], check=True)
        if start.read_bytes() != desktop.read_bytes() or 'Name=notepad\n' not in start.read_text():
            sys.exit('Shortcut mismatch')
        print('PAIR_OK', kind, arch, 'PNG', Path(icon).stat().st_size)
        data = target.with_suffix('.txt')
        data.write_bytes('QA tiếng Việt'.encode())
        target.write_bytes(target.read_bytes() + b'changed')
        if not api['stale_entry'](prefix, desktop):
            sys.exit('Changed EXE missed')
        target.unlink()
        if not api['stale_entry'](prefix, start) or data.read_bytes() != 'QA tiếng Việt'.encode():
            sys.exit('Missing file or data error')
        print('SYNTHETIC_CHANGE_AND_REMOVAL_OK')


if __name__ == '__main__':
    check()
