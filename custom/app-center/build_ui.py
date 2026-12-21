#!/usr/bin/env python3
"""Build a checked, version-specific UI adapter without changing helper/backend source."""
import argparse
import hashlib
from pathlib import Path
import subprocess

from build import write

PACKAGE = 'customos-app-center-ui'
VERSION = '0.1.9~dev1+zalo1'
ICON = 'usr/share/icons/hicolor/scalable/apps/customos-app-center.svg'
BASE = 'usr/lib/python3/dist-packages/caramos_app_center'
DESKTOP = 'usr/share/applications/caramos-app-center.desktop'
# Only actual unprivileged UI modules and the launcher are diverted.
# Populated from the pinned source, never from an untrusted downloaded catalog.
HASHES = {
    'problem.py': 'b50a520b9b0bccc55481310da27c818fc19e7c86942c338e77a3847aec0b05c2',
    'ui/windowspage.py': 'b4c8042b6bab7ed3228e21550a363810d492c947434239b42db9e8e8ba887965',
    'ui/app.py': '71c68b40c39fe02c9d1294ed19b98aa836959b5ed7269a5b3e74b270bd1de20e',
    'ui/common.py': '06cea4eadf006260e78a8e5cb8b3d00e7de75b2a519e49b6a5263e23c29b2d1c',
    'ui/installed.py': '3534eae957aff6d5bc661e65e8302d3b69e26c2084c43f92cd6cded4aab578cc',
    'ui/shell.py': 'bbeaaf61be06916430b492c78caabe762b8311773443fc6db4a8e7e033b8d9e7',
    'ui/window.py': 'ff14146ec9726850cbab803c6798ebe6450e44bc59077cfabcabb0aebeb6a264',
    'ui/wizard.py': '45253afa51367ca35a67a26fb07fb0eac4436d46590f931f4d62a8126a3916e3',
    'ui/search.py': 'a722010a833b199de37cdf83723a6c3603f9e474b212f289c9d7513bda7c5814',
    'desktop': '12ebd01cd5db59cd3efc551176865cc3d755ba0221a2faaa2d1a657991ee1708',
}

def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Upstream UI patch context changed: ' + old[:70])
    return text.replace(old, new, 1)

def section(text, start, end, replacement):
    """Bounded replacement in an already hash-checked upstream module."""
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError('Unexpected Windows UI boundaries')
    i = text.index(start)
    return text[:i] + replacement + text[text.index(end, i):]


def patched(name, text):
    if name == 'problem.py':
        # All job entry points use this shared gate. No diagnostic
        # file or external feedback process even on a direct call.
        text = section(text, 'def help_available()', 'def failure_log_path(',
                       'def help_available() -> bool:\n    return False\n\n\n')
        return section(text, 'def ask_for_help(', 'def failure_text(',
                       'def ask_for_help(*args, **kwargs) -> bool:\n    return False\n\n\n')
    if name == 'ui/windowspage.py':
        text = section(text, 'TYPING_HELP = ', 'ICON_SIZE = ',
                       'from ..customos_policy import product_name\n'
                       'from ..i18n import _ as translate, ngettext as plural\n'
                       'def _(msg):\n    return translate(msg).replace("CaramOS", product_name())\n'
                       'def ngettext(one, many, count):\n    return plural(one, many, count).replace("CaramOS", product_name())\n')
        text = section(text, '        column.append(_link_row(_("How to type Vietnamese on CaramOS")',
                       '    elif choices:\n        column.append(paragraph(label(intro(', '')
        return section(text, '    if look.installer and not look.vietnamese_input and look.software is not None:',
                       '    view = Adw.ToolbarView()\n    view.add_top_bar(_header(on_back))\n    view.set_content(scrolled(clamp(column)))', '')
    if name == 'ui/wizard.py':
        text = once(text, 'from .. import firstrun\n',
                    'from .. import firstrun\nfrom ..customos_policy import live_session_notice\n'
                    'from .novira_craft import picker_rows\n')
        text = once(text, '        self._sync_group(step)\n        return group',
                    '        for row in picker_rows(self, step.id):\n'
                    '            group.add_row(row)\n'
                    '        self._sync_group(step)\n        return group')
        return once(text, '''_("You are trying CaramOS from the USB: apps installed now are lost when the "
                                     "computer turns off. Install CaramOS to keep them.")''', 'live_session_notice()')
    if name == 'ui/search.py':
        text = once(text, 'from ..i18n import _\n',
                    'from ..i18n import _\nfrom .novira_craft import search_group\n')
        return once(text, '''        if not catalog_apps and not site_apps:
            return None
        box = page_box()''', '''        craft = search_group(self, self.query, self.category)
        if not catalog_apps and not site_apps and craft is None:
            return None
        box = page_box()
        if craft is not None:
            box.append(section("ArtCraft Launcher", craft))''')
    if name == 'ui/app.py':
        text = once(text, 'from ..catalog import CatalogError, data_dir, load_catalog',
                    'from ..catalog import CatalogError\nfrom ..customos_policy import app_name, load_packaged_catalog')
        text = once(text, 'catalog = load_catalog(data_dir() / "catalog.json", recipe_dir=None)',
                    'catalog = load_packaged_catalog()')
        return once(text, 'GLib.set_application_name(_("CaramOS App Center"))', 'GLib.set_application_name(app_name())')
    if name == 'ui/common.py':
        text = once(text, 'SYSTEM_LOGO = Path("/usr/share/pixmaps/caramos-logo.png")',
                    f'SYSTEM_LOGO = Path("/{ICON}")')
        return once(text, '''    """The CaramOS logo; next to the data directory when running from the source tree."""

    if SYSTEM_LOGO.is_file():
        return SYSTEM_LOGO
    return data_dir().parent / "pixmaps" / "caramos-logo.png"''', '    return SYSTEM_LOGO')
    if name == 'ui/installed.py':
        return once(text, 'Kind.COMPONENT: "caramos-logo"', 'Kind.COMPONENT: "customos-app-center"')
    if name == 'ui/shell.py':
        text = once(text, 'SECTIONS = ("suggest", "search", "installed", "updates")',
                    'SECTIONS = ("suggest", "search", "installed", "bridge", "updates")')
        text = once(text, 'def section_title(section: str) -> str:', '''def section_title(section: str) -> str:
    if section == "bridge":
        from ..i18n import prefers_vietnamese
        return "Ứng dụng Windows" if prefers_vietnamese() else "Windows apps"''')
        text = once(text, 'from ..i18n import _\n', 'from ..i18n import _\nfrom ..customos_policy import app_name, developer_credit\n')
        text = once(text, 'application_name=_("CaramOS App Center"), application_icon="caramos-logo",',
                    'application_name=app_name(), application_icon="customos-app-center",')
        return once(text, 'developer_name="Vietnam Linux Family",', 'developer_name=developer_credit(),')
    if name == 'ui/window.py':
        text = once(text, '        self.sections.set_visible_child(page)', '''        if name == "bridge":
            page.refresh()
        self.sections.set_visible_child(page)''')
        text = once(text, '            return self.stack\n', '''            return self.stack
        if name == "bridge":
            from .novira_windows import WindowsApps
            return WindowsApps()
''')
        # Neither a previous opt-in nor a remote mapping may transmit installer metadata.
        text = section(text, '    def _look_at_windows_file(', '    @staticmethod\n    def _flathub_choice(', '''    def _look_at_windows_file(self, token: int, path: str) -> None:
        import json
        windows_file = windows_files.inspect_file(path)
        try:
            payload = (data_dir() / "alternatives.json").read_bytes()
            alternatives = windows_files.parse_export(json.loads(payload))
        except (OSError, ValueError):
            alternatives = None
        local = browse_catalog(self.catalog)
        look = windows_files.look_at(windows_file, alternatives, windows_files.catalog_flatpak_ids(local),
                                     local.apps)
        choices = []
        if not look.vietnamese_input:
            for item in look.suggestions:
                if item.catalog_id and item.catalog_id in local.apps:
                    app = local.app(item.catalog_id)
                    choices.append(Choice(item, app, installed=app.preinstalled or app.id in self.installed))
        GLib.idle_add(self._show_windows_page, token, look, choices, False, Asking())

''')
        text = section(text, '    def _windows_ask(', '    # App lists ', '')
        text = once(text, 'on_ask=self._windows_ask, on_always_send=self._set_always_send,',
                    'on_ask=None, on_always_send=None,')
        text = text.replace('windows_files.always_send()', 'False')
        text = once(text, 'from ..catalog import App, Catalog, data_dir, flathub_app',
                    'from ..catalog import App, Catalog, data_dir, flathub_app\nfrom ..customos_policy import app_name, browse_catalog, LocalCatalog')
        text = once(text, 'title=_("CaramOS App Center")', 'title=app_name()')
        text = once(text, 'default_height=height)',
                    'default_height=height)\n        self.set_icon_name("customos-app-center")')
        if text.count('Gio.ThemedIcon.new("caramos-logo")') != 2:
            raise ValueError('Notification icon context changed')
        text = text.replace('Gio.ThemedIcon.new("caramos-logo")', 'Gio.ThemedIcon.new("customos-app-center")')
        text = once(text, 'SearchView(self.catalog, api,', 'SearchView(browse_catalog(self.catalog), api,')
        old = '''        from .. import updates
        from ..apps_api import ApiCache, AppsApi
        from ..i18n import ui_language

        # The version is asked (dpkg-query) by the first request, in the API's pool: this runs in the main loop.
        return AppsApi(ApiCache(updates.cache_dir(Path.home(), os.environ) / "api"), lang=ui_language(),
                       version=problem._version)'''
        text = once(text, old, '        return LocalCatalog(self.catalog)')
        text = once(text, '''        if not self._online():
            self._show_offline()
            return
        if keep_choices''', '''        # Local packaged recommendations can be browsed without a network.
        # Actual downloads retain the inherited installation error/retry behavior.
        if keep_choices''')
        text = once(text, 'self.wizard = WizardView(self.catalog, self.installed,',
                    'self.wizard = WizardView(browse_catalog(self.catalog), self.installed,')
        old = '''        if self._prefetched:
            return
        if self._online():
            self._prefetched, self._prefetch_waiting = True, False
            self.apps_api.prefetch()
        else:
            self._prefetch_waiting = True
            self._watch_network()'''
        text = once(text, old, '''        # No external catalog metadata is fetched by CustomOS browsing.
        self._prefetched, self._prefetch_waiting = True, False''')
        return text
    raise ValueError('Unknown UI patch: ' + name)

def stage(root, upstream):
    contents = {}
    for name, digest in HASHES.items():
        source = upstream / (DESKTOP if name == 'desktop' else f'{BASE}/{name}')
        data = source.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError('Unknown upstream UI source bytes: ' + name)
        text = data.decode('utf-8')
        if name == 'desktop':
            text = once(text, 'Name=CaramOS App Center', 'Name=App Center')
            text = once(text, 'Name[vi]=App Center CaramOS', 'Name[vi]=Kho ứng dụng')
            text = once(text, 'Icon=caramos-logo', 'Icon=customos-app-center')
        else:
            text = patched(name, text)
            compile(text, name, 'exec')
        contents[name] = text
    write(root, 'DEBIAN/control', f'''Package: {PACKAGE}
Version: {VERSION}
Architecture: all
Maintainer: CustomOS Project <customos@localhost>
Depends: novira-bridge-inventory (>= 0.1~qa3), novira-windows-bridge (>= 0.1~lab12.32+r7.2+novira.font1.tz1.cpu1.field2), customos-desktop-defaults (>= 0.1.13~dev1), caramos-app-center (= 1.2.0), customos-app-catalog (= 0.1.4~dev1), customos-branding, python3
Section: admin
Priority: optional
Description: Checked CustomOS branding and local catalog UI adapter
 Keeps the inherited privileged helper, protected policy and installation backends.
''')
    for name, text in contents.items():
        write(root, DESKTOP if name == 'desktop' else f'{BASE}/{name}', text)
    src = Path(__file__).with_name('src')
    write(root, f'{BASE}/customos_policy.py', (src / 'customos_policy.py').read_text(encoding='utf-8'))
    write(root, f'{BASE}/ui/novira_craft.py', (src / 'novira_craft.py').read_text(encoding='utf-8'))
    for name in ('novira_windows.py', 'bridge_client.py', 'zalo_store.py'):
        write(root, f'{BASE}/ui/{name}', (src / name).read_text(encoding='utf-8'))
    write(root, ICON, (src / 'app-center.svg').read_text(encoding='utf-8'))
    paths = [('/' + DESKTOP) if name == 'desktop' else f'/{BASE}/{name}' for name in HASHES]
    # R7's desktop package owns the old menu entry. Restore it on removal.
    paths.append('/usr/share/applications/novira-get-zalo.desktop')
    path_list = ' '.join(paths)
    write(root, 'DEBIAN/preinst', f'''#!/bin/sh
set -eu
case "$1" in install|upgrade)
 for path in {path_list}; do
  owner=$(dpkg-divert --listpackage "$path")
  if [ -n "$owner" ] && [ "$owner" != {PACKAGE} ]; then
   echo "Refusing foreign UI diversion: $path" >&2; exit 1
  fi
  if [ -z "$owner" ] && {{ [ -e "$path.customos-upstream" ] || [ -L "$path.customos-upstream" ]; }}; then
   echo "Refusing occupied UI backup: $path" >&2; exit 1
  fi
 done
 for path in {path_list}; do
  dpkg-divert --package {PACKAGE} --add --rename --divert "$path.customos-upstream" "$path"
 done
esac
''', 0o755)
    write(root, 'DEBIAN/postrm', f'''#!/bin/sh
set -eu
case "$1" in remove|purge|abort-install)
 for path in {path_list}; do
  if [ "$(dpkg-divert --listpackage "$path")" = {PACKAGE} ]; then
   dpkg-divert --package {PACKAGE} --remove --rename --divert "$path.customos-upstream" "$path"
  fi
 done
esac
''', 0o755)
    write(root, 'usr/share/doc/customos-app-center-ui/copyright', '''CustomOS UI policy/adapter, copyright 2026 CustomOS contributors
Patched App Center UI copyright 2026 Vietnam Linux Family
App Center bag icon copyright 2026 NOVIRA contributors
License: GPL-3.0-or-later
Upstream source: https://github.com/VN-Linux-Family/CaramOS-app-center
Full GPL text: /usr/share/common-licenses/GPL-3
''')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--upstream', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.output / 'package-root'
    if root.exists():
        parser.error('Use a fresh output directory; existing stage preserved')
    # Validate complete inputs before touching the staging destination.
    root.mkdir(parents=True)
    stage(root, args.upstream)
    target = args.output / f'{PACKAGE}_{VERSION}_all.deb'
    subprocess.run(['dpkg-deb', '--root-owner-group', '--build', str(root), str(target)], check=True)
    print(target)

if __name__ == '__main__':
    main()
