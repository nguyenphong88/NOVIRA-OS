"""Disposable GTK input field; records only dummy QA text on Enter."""
from pathlib import Path
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk

window = Gtk.Window(title='CustomOS Vietnamese GTK QA')
window.set_default_size(640, 160)
entry = Gtk.Entry()
entry.set_placeholder_text('QA: type Vietnamese, then Enter')
def record(field):
    Path('/tmp/customos-qa/typing-result.txt').write_text(field.get_text(), encoding='utf-8')
entry.connect('activate', record)
window.add(entry)
window.connect('destroy', Gtk.main_quit)
window.show_all()
entry.grab_focus()
Gtk.main()
