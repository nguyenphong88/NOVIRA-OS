"""dev23 only. Test real icon + entries in an empty profile, without executing Zalo."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

if os.getuid() == 0 or 'boot=casper' not in Path('/proc/cmdline').read_text().split():
    sys.exit('Requires Live user')
src = Path('/tmp/customos-qa/lab112')
sys.path.insert(0, str(src))
import bridge

key = 'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8'
prefix = Path.home() / '.local/share/novira/bridge' / key
exe = bridge.detected_launcher(prefix)
if not exe or exe.parent.name != 'Zalo-26.11.12':
    sys.exit('Wrong target')
with TemporaryDirectory() as tmp:
    home = Path(tmp)
    desktop = home / 'Desktop'
    desktop.mkdir()
    with patch.object(bridge, 'desktop_dir', return_value=desktop):
        bridge.add_start_entry(prefix, exe, home, sys.exit)
    entry, = desktop.glob('*.desktop')
    start = home / '.local/share/applications' / entry.name
    if start.read_bytes() != entry.read_bytes() or not os.access(entry, os.X_OK):
        sys.exit('Entry mismatch')
    subprocess.run(['desktop-file-validate', str(entry)], check=True)
    png, = home.glob('.local/share/icons/novira-bridge/*.png')
    if ('Name=Zalo\nIcon=' + str(png) + '\n') not in entry.read_text():
        sys.exit('Unexpected icon')
    print('ZALO_SHORTCUT_OK', png.stat().st_size, hashlib.sha256(png.read_bytes()).hexdigest())
