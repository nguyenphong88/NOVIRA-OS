"""Narrow, reversible runtime adaptations of inspected Cinnamon applet sources.

The caller owns original-file collection, source hashes, diversions and rollback.
These functions never edit a user database, history, wallpaper or running session.
"""
import json
import os
from pathlib import Path
import re

MENU = 'usr/share/cinnamon/applets/Cinnamenu@json'
CONTROL = 'usr/share/cinnamon/applets/caramos-control-center@caramos/applet.js'
LIGHT = 'file:///usr/share/customos/branding/wallpapers/light.svg'
DARK = 'file:///usr/share/customos/branding/wallpapers/dark.svg'
if 'NOVIRA_UHD_DIR' in os.environ:
    LIGHT = 'file:///usr/share/novira/landscapes/Ha-Long.png'
    DARK = 'file:///usr/share/novira/landscapes/Hoi-An.png'


def once(text, before, after):
    if text.count(before) != 1:
        raise ValueError('Desktop adapter source context drift: ' + before[:90])
    return text.replace(before, after, 1)


def menu_source(text, version):
    owner = {'4.0': 'appThis', '5.8': 'applet'}[version]
    if "const REMEMBER_RECENT_KEY = 'remember-recent-files';" not in text:
        raise ValueError('Unknown Cinnamenu privacy schema')
    before = f'    add(appId) {{\n        const recentApps = this.{owner}.settings.recentApps.slice();'
    after = (f'    add(appId) {{\n'
             f'        // NOVIRA: history is opt-in; retain previously saved history.\n'
             f'        if (!this.{owner}.privacy_settings.get_boolean(REMEMBER_RECENT_KEY)) return;\n'
             f'        const recentApps = this.{owner}.settings.recentApps.slice();')
    text = once(text, before, after)
    before = f'    getApps(max_count) {{\n        return this.{owner}.settings.recentApps.slice(0, max_count);'
    after = (f'    getApps(max_count) {{\n'
             f'        if (!this.{owner}.privacy_settings.get_boolean(REMEMBER_RECENT_KEY)) return [];\n'
             f'        return this.{owner}.settings.recentApps.slice(0, max_count);')
    return once(text, before, after)


def search_source(text):
    return once(text,
        "    const recent = (applet.settings && applet.settings.recentApps) || [];",
        "    // NOVIRA: do not rank by stored history while history is disabled.\n"
        "    const allowRecent = applet.privacy_settings && applet.privacy_settings.get_boolean('remember-recent-files');\n"
        "    const recent = allowRecent ? ((applet.settings && applet.settings.recentApps) || []) : [];")


def control_source(text, brand):
    palette = brand['palette']
    for key in ('primary', 'accent'):
        if not re.fullmatch(r'#[0-9a-fA-F]{6}', palette[key]):
            raise ValueError('Expected a hexadecimal brand color')
    title = brand['product_name'] + ' Control Center'
    # Validate the decision guards before retaining them unchanged. A personal
    # image (including a manually picked dark default) and slideshows stay put.
    for guard in (
        'if (state.slideshow || !state.darkAvailable || LIGHT_DEFAULT_WALLPAPERS.indexOf(state.uri) === -1)',
        'if (!state.savedUri || state.slideshow || state.uri !== DARK_DEFAULT_WALLPAPER)',
    ):
        if text.count(guard) != 1:
            raise ValueError('Unknown wallpaper preservation decision')
    text = once(text,
        "const LIGHT_DEFAULT_WALLPAPERS = [\n"
        "    'file:///usr/share/backgrounds/caramos/default.png',\n"
        "    'file:///usr/share/backgrounds/caramos/03-sage-mist-2k.jpg',\n];",
        'const LIGHT_DEFAULT_WALLPAPERS = [\n    ' + json.dumps(LIGHT) + ',\n];')
    text = once(text,
        "const DARK_DEFAULT_WALLPAPER = 'file:///usr/share/backgrounds/caramos/02-indigo-night-2k.jpg';",
        'const DARK_DEFAULT_WALLPAPER = ' + json.dumps(DARK) + ';')
    text = once(text, "this.set_applet_tooltip(_('CaramOS Control Center'));",
                'this.set_applet_tooltip(_(' + json.dumps(title) + '));')
    text = once(text, "new Cvc.MixerControl({ name: 'CaramOS Control Center' })",
                'new Cvc.MixerControl({ name: ' + json.dumps(title) + ' })')
    # Reuse the upstream custom-color renderer, which calculates text contrast
    # and cleans up its cached stylesheet. No new preference or daemon is added.
    # Only the inherited theme's automatic accent changes; explicit user colors
    # and automatic colors belonging to other themes remain authoritative.
    helper = '''function noviraAccentForAppearance(styles, current) {
    const gtk = String((current && current.gtk) || '');
    const active = findActiveAppearance(styles, current || {});
    if ((active && active.style.name === 'CaramOS') || /^cinnamon-delight/i.test(gtk)) {
        return appearanceIsDark(styles, current) ? DARK_ACCENT : LIGHT_ACCENT;
    }
    return null;
}

'''.replace('DARK_ACCENT', json.dumps(palette['accent'])).replace('LIGHT_ACCENT', json.dumps(palette['primary']))
    text = once(text, 'function accentFromAppearance(styles, current) {',
                helper + 'function accentFromAppearance(styles, current) {')
    text = once(text, '    _customAccentColor() {\n        try {',
        "    _customAccentColor() {\n"
        "        if (this._accentChoice() === 'auto') {\n"
        "            const color = noviraAccentForAppearance(this._appearanceStyles, this._currentAppearance());\n"
        "            if (color) return color;\n"
        "        }\n        try {")
    text = once(text, '    _currentAccentKey() {\n',
        "    _currentAccentKey() {\n"
        "        if (this._accentChoice() === 'auto' && noviraAccentForAppearance(this._appearanceStyles, this._currentAppearance())) return 'custom';\n")
    return text


def adapt(root, source, brand, original, write, local_search=lambda text: text):
    """Stage checked files using the caller's hash collector and writer.

    Collect/validate every input before writing any output. This is not an
    install operation; runtime package diversion and lifecycle belong to caller.
    """
    if (Path(source) / MENU / '4.0/caramosSearch.js').exists():
        raise ValueError('Unexpected Cinnamenu4 search extension requires audit')
    files = {}
    for version in ('4.0', '5.8'):
        name = f'{MENU}/{version}/applet.js'
        files[name] = menu_source(original(name), version)
    name = f'{MENU}/5.8/caramosSearch.js'
    files[name] = local_search(search_source(original(name)))
    files[CONTROL] = control_source(original(CONTROL), brand)
    for name, text in files.items():
        write(root, name, text)
