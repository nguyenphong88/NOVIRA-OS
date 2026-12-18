"""Run only under the disposable smoke account, inside the offline build overlay."""
import fcntl
import os
from pathlib import Path
import pwd
import time
from unittest.mock import patch

import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Adw, GLib, Gtk
from caramos_app_center.customos_policy import load_packaged_catalog
from caramos_app_center.ui import bridge_client
from caramos_app_center.ui.window import MainWindow


def labels(widget):
    if isinstance(widget, Gtk.Label):
        yield widget.get_text()
    child = widget.get_first_child()
    while child:
        yield from labels(child)
        child = child.get_next_sibling()


def wait_for(page, expected):
    start = time.monotonic()
    loop = GLib.MainLoop()

    def completed():
        if page.loading and time.monotonic() - start < 90:
            return GLib.SOURCE_CONTINUE
        loop.quit()
        return GLib.SOURCE_REMOVE

    GLib.timeout_add(100, completed)
    loop.run()
    assert not page.loading and page.button.get_sensitive(), ('timeout', expected)
    assert any(expected in value for value in labels(page)), (expected, list(labels(page))[:12])
    print('GTK state', expected, round(time.monotonic() - start, 1), flush=True)


assert pwd.getpwuid(os.getuid()).pw_name == 'noviraqa' and Path.home() == Path('/home/noviraqa')
assert Path('/tmp/novira-r5-gtk.py').samefile(__file__)
assert not os.getenv('SUDO_UID')
Adw.init()
app = Adw.Application(application_id='org.novira.InventoryQA')
assert app.register()
assert not bridge_client.inventory()
with patch.object(MainWindow, '_detect_installed'), patch.object(MainWindow, '_on_map'):
    # This isolated account has no systemd user bus for the unrelated Linux package scan.
    window = MainWindow(app, load_packaged_catalog(), first_run=False)
window.present()
window.sidebar.listbox.select_row(window.sidebar.rows['bridge'])
page = window.section_pages['bridge']
assert window.sections.get_visible_child() == page
wait_for(page, 'Chưa có ứng dụng Windows')
prefix = Path.home() / '.local/share/novira/bridge' / ('b' * 64)
prefix.mkdir(parents=True, mode=0o700)
(prefix / 'drive_c').mkdir(mode=0o700)
assert bridge_client.inventory()[0]['state'] == 'unknown'
page.button.emit('clicked')
wait_for(page, 'Chưa xác minh được')
fd = os.open(prefix, os.O_DIRECTORY)
try:
    fcntl.flock(fd, fcntl.LOCK_EX)
    window.show_section('bridge')
    wait_for(page, 'Ứng dụng đang bận')
finally:
    os.close(fd)
os.environ['LANGUAGE'] = 'en_US'
window.show_section('bridge')
wait_for(page, 'Update status unknown')
assert window.content.get_title() == 'Windows apps'
assert 'Windows application' in list(labels(page))
with patch.object(bridge_client, 'inventory', side_effect=FileNotFoundError):
    page.refresh()
    wait_for(page, 'A compatible version of Bridge is required')
with patch.object(bridge_client, 'inventory', side_effect=ValueError):
    page.refresh()
    wait_for(page, 'Could not read the app list')
window.destroy()
print('R5_GTK_WINDOWS_OK: real CLI, sidebar, empty, unknown, locked, vi/en, simulated missing/error')
