"""Read-only per-locale probes using the installed Live session's Gio databases."""
import os
import subprocess
import sys
from pathlib import Path

if os.geteuid() == 0 or 'boot=casper' not in Path('/proc/cmdline').read_text().split():
    sys.exit('Run as a Live desktop user')
if len(sys.argv) == 1:
    for language, fallback in [('en_US','vi'), ('vi_VN','en'), ('en_US','vi')]:
        env = dict(os.environ, LANGUAGE=language + ':' + fallback, LANG=language + '.UTF-8',
                   LC_ALL=language + '.UTF-8', XDG_CURRENT_DESKTOP='X-Cinnamon')
        subprocess.run([sys.executable, '-I', __file__, language], env=env, check=True)
    sys.exit()
from gi.repository import Gio, GLib
from caramos_app_center.customos_policy import app_name, live_session_notice
sys.path.insert(0, '/usr/share/cinnamon/cinnamon-settings/modules')
from cs_novira import labels, vietnamese
lang = GLib.get_language_names()[0]
vi = vietnamese(GLib.get_language_names())
title = labels(vi)['title']
help_name = Gio.DesktopAppInfo.new('mintwelcome.desktop').get_name()
print(lang, title, help_name, app_name(), live_session_notice()[:18], flush=True)
assert vi == (sys.argv[1] == 'vi_VN')
assert title == ('Giao diện NOVIRA' if vi else 'NOVIRA Appearance')
assert app_name() == ('Kho ứng dụng NOVIRA' if vi else 'NOVIRA App Center')
assert live_session_notice().startswith('Bạn' if vi else 'You')
# For a mixed language list Gio can fall back to the Vietnamese desktop key
# if a launcher provides only an unlocalized English name. Record that leak.
if not vi and help_name != 'NOVIRA Help':
    print('GIO_FALLBACK', help_name)
elif vi:
    assert help_name == 'Trợ giúp NOVIRA'
for identifier in ('mintdrivers', 'caramos-app-center', 'ubiquity', 'novira-get-zalo'):
    entry = Gio.DesktopAppInfo.new(identifier+'.desktop')
    if entry:
        print(identifier,entry.get_name())
