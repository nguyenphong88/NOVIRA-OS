"""Render the staged dialog as the unprivileged Live user. No install backend."""
from pathlib import Path
import os
from types import SimpleNamespace
import gi
gi.require_version('Adw', '1')
gi.require_version('Gtk', '4.0')
from gi.repository import Adw, GLib
import stage_fonts as policy


def blocked(*args):
    raise RuntimeError('No installation in this test')


def cancel():
    print('CANCELLED')
    app.quit()


def show(app):
    window = Adw.ApplicationWindow(application=app)
    font = SimpleNamespace(id='ms-fonts', name='Microsoft Core Fonts', icon_name='font-x-generic',
                           icon_path=lambda folder: None)
    view = unit['InstallView']([font],
                               action='install', on_done=blocked, on_cancelled=cancel)
    window.set_content(view)
    window.set_default_size(740, 420)
    window.present()
    GLib.idle_add(view.start)


if not os.getuid():
    raise SystemExit('Run as Live user only')
unit = dict(__package__='caramos_app_center.ui', __name__='caramos_app_center.ui.install')
exec(policy.transform(policy.UI, (Path('/') / policy.UI).read_bytes()), unit)
unit['HelperRun'] = blocked
app = Adw.Application(application_id='org.novira.QaFontDialog')
app.connect('activate', show)
app.run([])
