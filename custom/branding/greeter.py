"""Only set appearance in Slick Greeter. Leave LightDM authentication to the user."""
import configparser

SCENERY = '/usr/share/novira/landscapes/Ha-Long.png'
FALLBACK = '/usr/share/customos/branding/runtime/wallpaper.png'


def configure(source, landscapes=False):
    config = configparser.ConfigParser(interpolation=None)
    config.read_string(source)
    if config.sections() != ['Greeter'] or config.defaults():
        raise ValueError('Expected a standalone Greeter section')
    section = config['Greeter']
    if section.get('background') not in ('/usr/share/backgrounds/caramos/default.png', FALLBACK):
        raise ValueError('Unrecognized background. Preserve local login settings.')
    if section.get('draw-user-backgrounds') != 'false':
        raise ValueError('Unexpected wallpaper policy')
    new = {'content-align': 'center', 'show-hostname': 'false', 'draw-grid': 'false'}
    if any(key in section for key in new):
        raise ValueError('Review upstream layout changes first')
    old = 'background=' + section['background']
    if source.splitlines().count(old) != 1:
        raise ValueError('Unexpected background entry')
    lines = ['background=' + (SCENERY if landscapes else FALLBACK)]
    lines.extend(f'{key}={value}' for key, value in new.items())
    return source.replace(old, '\n'.join(lines), 1)
