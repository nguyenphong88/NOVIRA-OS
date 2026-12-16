"""Build-time adaptations for the pinned Cinnamenu, never a user profile."""
from hashlib import sha256
import json


# With LANGUAGE=en_US:vi, gettext can pick Vietnamese before returning the
# original English string. Only short-circuit English, retaining other catalogs.
ENGLISH = r"/^en(?:[_.@-]|$)/i.test(GLib.get_language_names()[0])"


def replace_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError('Review applet localization: ' + before)
    return text.replace(before, after, 1)


def menu_translation(text):
    source = 'function _(str) {\n    let cinnamonTranslation = Gettext.gettext(str);'
    return replace_once(text, source, 'function _(str) {\n'
                        f'    if ({ENGLISH}) return str;\n'
                        '    let cinnamonTranslation = Gettext.gettext(str);')


def panel_translation(text):
    text = replace_once(text, '    return Gettext.dgettext(TEXT_DOMAIN, text);',
                        f'    if ({ENGLISH}) return text;\n'
                        '    return Gettext.dgettext(TEXT_DOMAIN, text);')
    return replace_once(text, '    return Gettext.dngettext(TEXT_DOMAIN, singular, plural, count);',
                        f'    if ({ENGLISH}) return count === 1 ? singular : plural;\n'
                        '    return Gettext.dngettext(TEXT_DOMAIN, singular, plural, count);')


def panel_metadata(text, uuid, label, product):
    data = json.loads(text)
    if data.get('uuid') != uuid or data.get('name') != 'CaramOS ' + label:
        raise ValueError('Unexpected applet metadata: ' + uuid)
    data['name'] = product + ' ' + label
    data['description'] = data['description'].replace('CaramOS', product)
    if uuid == 'caramos-help@caramos':
        data['name'] = product + ' Help'
        data['description'] = 'Open the offline ' + product + ' guide'
    return json.dumps(data, ensure_ascii=False, indent=2) + '\n'


def help_applet(text, product, uri):
    """Keep existing panel layouts but replace remote ticket polling with offline help."""
    if sha256(text.encode()).hexdigest() != '1730f617b2ef1eac7508a1b0318a97e33616b662dcd94459210f7c2d0cf06340':
        raise ValueError('Review changed help applet')
    return '''const Applet = imports.ui.applet;
const GLib = imports.gi.GLib;
const Util = imports.misc.util;

class NoviraHelp extends Applet.IconApplet {
    constructor(orientation, panelHeight, instanceId) {
        super(orientation, panelHeight, instanceId);
        this.set_applet_icon_symbolic_name('help-browser-symbolic');
        const vi = /^vi(?:[_.@-]|$)/i.test(GLib.get_language_names()[0]);
        this.set_applet_tooltip(vi ? 'Trợ giúp ' + PRODUCT : PRODUCT + ' Help');
    }
    on_applet_clicked() {
        Util.spawn(['/usr/bin/xdg-open', GUIDE]);
    }
}

function main(metadata, orientation, panelHeight, instanceId) {
    return new NoviraHelp(orientation, panelHeight, instanceId);
}
'''.replace('GUIDE', json.dumps(uri)).replace('PRODUCT', json.dumps(product))


# Each entry is (upstream default, NOVIRA default, upstream choice label).
DEFAULTS = {
    'applications-view-mode': (1, 0, 'List'),
    'sidebar-placement': (1, 2, 'Left'),
    'sidebar-favorites': (3, 1, 'Apps only'),
    'open-on-category': (0, 4, 'All applications'),
    'web-search-option': (1, 0, 'None'),
    'show-favorite-apps-category': (False, True, None),
    'show-emoji-category': (True, False, None),
    'enable-emoji-search': (True, False, None),
    'custom-menu-width': (800, 670, None),
}


def configure(menu, version):
    if version not in ('4.0', '5.8'):
        raise ValueError(f'Unsupported Cinnamenu version {version}')
    for key, (old, new, label) in DEFAULTS.items():
        item = menu.get(key, {})
        actual = item.get('default')
        if type(actual) is not type(old) or actual != old or (
                label and item.get('options', {}).get(label) != new):
            raise ValueError(f'Review Cinnamenu {version} setting {key}')
    for key, (_, new, _) in DEFAULTS.items():
        menu[key]['default'] = new


def local_search(text):
    """Keep installed-app aliases, bypass the separate unfiltered store cache."""
    signature = 'function appCenterResults(applet, query, apps = null) {'
    start = text.index(signature)
    end = text.index('\nconst exported =', start)
    digest = sha256(text[start:end].encode()).hexdigest()
    if digest != '4623cc8ddb775aeff81182b61c6bf96a89608a5cc57ffc82f56b43e6af8e4489':
        raise ValueError('Review changed Cinnamenu catalog search')
    prefix = replace_once(text[:start], "GLib.get_language_names().some(name => name === 'vi' || name.startsWith('vi_'))",
                          r"/^vi(?:[_.@-]|$)/i.test(GLib.get_language_names()[0])")
    return (prefix + signature +
            "\n    // NOVIRA: store suggestions belong in App Center.\n"
            "    return {title: '', results: []};\n}\n" + text[end:])
