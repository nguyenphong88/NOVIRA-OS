"""Only set appearance in Slick Greeter. Leave LightDM authentication to the user."""
import configparser
import hashlib
from pathlib import Path

SCENERY = '/usr/share/novira/landscapes/Ha-Long.png'
FALLBACK = '/usr/share/customos/branding/runtime/wallpaper.png'
PREVIEW8_CONFIG = '735a88104a63338d0457d4c4177d85bc75f30fa2879a98e4a5b84de7b39070c1'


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


def stage(root):
    """Reconcile a cached branding DEB with the final offline desktop package."""
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline image required')
    photo = root / SCENERY.lstrip('/')
    config = root / 'etc/lightdm/slick-greeter.conf'
    if not photo.parent.exists() and not photo.parent.is_symlink():
        return
    for path in (photo, config):
        if path.resolve() != path or not path.is_file() or path.stat().st_nlink != 1:
            raise ValueError('Unexpected image path ' + str(path))
    manifest = Path(__file__).resolve().parents[1] / 'desktop/landscapes.sha256'
    pins = [line.split()[0] for line in manifest.read_text().splitlines()
            if line.endswith('  ' + photo.name)]
    if pins != [hashlib.sha256(photo.read_bytes()).hexdigest()]:
        raise ValueError('Unexpected greeter landscape')
    raw = config.read_bytes()
    parsed = configparser.ConfigParser(interpolation=None)
    parsed.read_string(raw.decode('utf-8'))
    if parsed.get('Greeter', 'background') == SCENERY:
        return
    if hashlib.sha256(raw).hexdigest() != PREVIEW8_CONFIG or raw.count(FALLBACK.encode()) != 1:
        raise ValueError('Unrecognized greeter defaults')
    config.write_bytes(raw.replace(FALLBACK.encode(), SCENERY.encode()))


if __name__ == '__main__':
    import sys
    stage(Path(sys.argv[1]))
