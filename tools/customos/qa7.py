"""Probe real Cinnamon Settings widgets in a disposable guest display."""
import builtins, gettext, os, sys, gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gio, Gtk, GLib
builtins._ = gettext.gettext
base = '/usr/share/cinnamon/cinnamon-settings/'
sys.path[:0] = [base+'bin', base+'modules']
import cs_novira
vi = os.getenv('LANGUAGE').startswith('vi')
module = cs_novira.Module(Gtk.Box())
module.loaded = False
module.on_module_selected()
assert module.vi == vi
assert module.text['title'] == ('Giao diện NOVIRA' if vi else 'NOVIRA Appearance')
assert not Gio.DesktopAppInfo.new('novira-appearance.desktop').should_show()
assert not Gio.DesktopAppInfo.new('customos-installer.desktop').should_show()
assert Gio.DesktopAppInfo.new('mintwelcome.desktop').get_name() == ('Trợ giúp NOVIRA' if vi else 'NOVIRA Help')
from caramos_app_center.customos_policy import load_packaged_catalog, browse_catalog
apps = browse_catalog(load_packaged_catalog()).apps
print('QA7', GLib.get_language_names()[0], module.text['title'],len(apps),flush=True)
assert len(apps) == 40
