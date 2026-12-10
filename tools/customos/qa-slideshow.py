"""Render the packaged offline slideshow with the installer's WebKitGTK engine."""
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('WebKit2', '4.1')
from gi.repository import Gtk, WebKit2

window = Gtk.Window(title='CustomOS Slideshow QA')
window.set_default_size(752, 442)
view = WebKit2.WebView()
window.add(view)
window.connect('destroy', Gtk.main_quit)
view.load_uri('file:///usr/share/ubiquity-slideshow/slides/index.html')
window.show_all()
Gtk.main()
