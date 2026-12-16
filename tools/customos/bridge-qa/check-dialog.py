"""Exercise packaged GTK responses only. Never execute either 7-Zip fixture."""
import hashlib
import os
from pathlib import Path
import runpy
import sys
import tempfile

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import GLib, Gtk

home = Path.home()
base = home / 'lab'
if (not os.getuid() or 'boot=casper' not in Path('/proc/cmdline').read_text().split()
        or os.listdir('/sys/class/net') != ['lo'] or Path('/dev/vda1').exists()
        or 'QEMU' not in Path('/proc/cpuinfo').read_text()):
    sys.exit('Require offline Live VM')
sys.path.insert(0, str(base / 'pkg/usr/lib/novira-windows-bridge'))
api = runpy.run_path(str(base / 'pkg/usr/bin/novira-windows-bridge'))
pins = {'exe': '9b697f65ecc2d9b0152f5ee96d72dde522a7827690349d9307935dacf40f42ec',
        'msi': '6dc822569e777d9a3ecd5ffcbc22b55600af87e6c5d9810a64e8566cf5a4af9f'}


def respond():
    for win in Gtk.Window.list_toplevels():
        if isinstance(win, Gtk.MessageDialog) and win.get_visible():
            states.append((win.get_widget_for_response(1) is not None,
                           win.get_response_for_widget(win.get_default_widget())))
            win.response(response)
            return False
    return True


for ext, pin in pins.items():
    src = home / ('7z2606-x64.' + ext)
    with tempfile.TemporaryDirectory() as tmp:
        kind, arch, digest = api['snapshot'](src, Path(tmp) / 'payload')
        if digest != pin or kind != ext.upper():
            sys.exit('Wrong file')
        portable = kind == 'EXE' and not api['runtime_file'](src, digest)
        print('FIXTURE', kind, arch, digest, flush=True)
        for response, expected in [(Gtk.ResponseType.CANCEL, None), (Gtk.ResponseType.OK, 'setup'),
                                   (1, 'portable' if portable else None)]:
            states = []
            GLib.timeout_add(500, respond)
            result = api['confirm_payload'](Gtk, 'QA ' + kind, portable)
            if states != [(portable, Gtk.ResponseType.CANCEL)] or result != expected:
                sys.exit(f'Unexpected response {states} {result}')
            print('DIALOG_OK', kind, result, flush=True)
