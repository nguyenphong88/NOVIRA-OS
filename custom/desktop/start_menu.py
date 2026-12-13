"""Build-time adaptations for the pinned Cinnamenu, never a user profile."""
from hashlib import sha256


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
    return (text[:start] + signature +
            "\n    // NOVIRA: store suggestions belong in App Center.\n"
            "    return {title: '', results: []};\n}\n" + text[end:])
