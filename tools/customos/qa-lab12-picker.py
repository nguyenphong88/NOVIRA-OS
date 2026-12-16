"""Display the packaged GTK picker and verify that all library choices update."""
import os
from pathlib import Path
import runpy
import sys
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import GLib, Gtk

if os.getuid() == 0 or 'boot=casper' not in Path('/proc/cmdline').read_text().split():
    sys.exit('Live account only')
root = Path('/tmp/customos-qa/lab121/check/usr')
sys.path.insert(0, str(root / 'lib/novira-windows-bridge'))
api = runpy.run_path(str(root / 'bin/novira-windows-bridge'))
seen = []


def test():
    win, = [w for w in Gtk.Window.list_toplevels() if w.get_title() == 'Thư viện Windows']
    try:
        widgets = win.get_content_area().get_children()
        combo, = [w for w in widgets if isinstance(w, Gtk.ComboBoxText)]
        link, = [w for w in widgets if isinstance(w, Gtk.LinkButton)]
        label, = [w for w in widgets if isinstance(w, Gtk.Label)]
        for index, r in enumerate(api['CATALOG']):
            combo.set_active(index)
            if (combo.get_active_text() != r.title or link.get_uri() != r.url
                    or r.filename not in label.get_text()):
                raise ValueError(r.id)
            seen.append(r.id)
    finally:
        win.response(Gtk.ResponseType.CANCEL)
    return False


GLib.timeout_add(800, test)
if api['runtime_picker'](Gtk) is not None or len(seen) != 5:
    sys.exit('Picker check failed')
print('GTK_PICKER_OK', seen)
