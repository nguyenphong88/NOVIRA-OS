"""Live-only Notepad shortcuts for testing Cinnamon with extracted Wine 11.

No installed Bridge or Wine required. The QA Exec is deliberately distinct
from production and is never installed into /usr. No association changes.
"""
import hashlib
import os
from pathlib import Path
import runpy
import subprocess
import sys


def main():
    home = Path.home()
    lab = home / 'lab'
    if (not os.getuid() or 'boot=casper' not in Path('/proc/cmdline').read_text().split()
            or os.listdir('/sys/class/net') != ['lo'] or Path('/dev/vda1').exists()
            or 'QEMU' not in Path('/proc/cpuinfo').read_text() or home != Path('/home/caram')
            or hashlib.sha256((lab / 'novira-windows-bridge.deb').read_bytes()).hexdigest()
            != 'eb147e6f1fd8c44edb8803680af1caf482979347ea06936ca94efd26c65db9a7' or sys.argv[1:] not in (['--create'], ['x86'], ['x64'])):
        sys.exit('Require isolated Live dev23 and lab12.3')
    prefix = Path('/tmp/novira-w11-only')
    if prefix.resolve(strict=True) != prefix or prefix.stat().st_uid != os.getuid():
        sys.exit('Bad prefix')
    sys.path.insert(0, str(lab / 'pkg/usr/lib/novira-windows-bridge'))
    api = runpy.run_path(str(lab / 'pkg/usr/bin/novira-windows-bridge'))
    if not api['ready'](prefix):
        sys.exit('Wait for wineboot')
    script = Path('/tmp/customos-qa/menu-control.py')
    for arch, folder in [('x86', 'syswow64'), ('x64', 'system32')]:
        if sys.argv[1] not in ('--create', arch):
            continue
        path = prefix / 'drive_c/windows' / folder / 'notepad.exe'
        relative, machine, digest = api['installed_file'](prefix, path)
        if arch != machine:
            sys.exit('Wrong machine')
        if sys.argv[1] == '--create':
            icon = api['extract_icon'](path, home, digest)
            print('Fixture', arch, digest, 'native_icon', icon.endswith('.png'), flush=True)
            dest = home / '.local/share/applications' if arch == 'x86' else api['desktop_dir'](home)
            dest.mkdir(exist_ok=True, parents=True)
            if dest.resolve() != dest:
                sys.exit('Wrong folder')
            entry = dest / ('novira-qa-notepad-' + arch + '.desktop')
            with entry.open('x') as out:
                out.write('[Desktop Entry]\nType=Application\nTerminal=false\nCategories=Utility;\n'
                          f'Name=Notepad QA {arch}\nIcon={icon}\n'
                          f'Exec=/usr/bin/python3 -IB {script} {arch}\n')
                os.fchmod(out.fileno(), 0o700)
            continue
        import gi
        gi.require_version('Gtk', '3.0')
        from gi.repository import Gtk

        def dialog(message, confirm):
            return api['confirm_payload'](Gtk, message, False) == 'setup'

        with (home / ('notepad-' + arch + '.log')).open('a') as log:
            print('QA_ENTRY', arch, flush=True, file=log)
            if not api['confirm_installed'](dialog, relative, arch, digest, []):
                print('CANCEL', file=log)
                return
            if api['installed_file'](prefix, path)[2] != digest:
                sys.exit('Changed file')
            proc = subprocess.run(['/usr/bin/python3', '-IB', str(script.with_name('zalo-default.py')),
                                   '--confirm-' + arch], stdout=log, stderr=log, timeout=720)
            print('EXIT', proc.returncode, file=log)


if __name__ == '__main__':
    main()
