"""Prune obsolete XDG entries from a fresh Cinnamon image only."""
import hashlib
from pathlib import Path
import sys
import tempfile

AUTOSTART = 'etc/xdg/autostart/'
RETIRED = {
    'caramos-ota-notifier.desktop': '01f05d1b03a948239c0877c1780ed6d8a72fc5d869a70b8f38e642a6d7aaa111',
    'caramos-xfce-super-key.desktop': '43f171ebefb7d18c6a65613d5432f386f442f6cbe54b3f23876324758bb28f49',
    'caramos-xfce-trusted-launchers.desktop': 'a07a96d9bd03ca7a0ab25a98ce64f86b0479410508f51136be22b82a28b82891',
}
THEME = AUTOSTART + 'caramos-theme.desktop'
BACKGROUND = 'usr/share/cinnamon/cinnamon-settings/modules/cs_backgrounds.py'
OLD = b"""                    # CaramOS OTA 20260804223346: branded wallpaper collection
                    if display_name == "Caramos":
                        display_name = "CaramOS"
                        icon = "caramos-logo-symbolic"
                        order = 0
"""
NEW = b'                    # Use Cinnamon collection metadata.\n'


def stage(root):
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline tree required')
    updates = {}
    removals = []
    for name, digest in RETIRED.items():
        p = root / AUTOSTART / name
        if p.is_symlink() or p.resolve() != p:
            raise ValueError(name)
        if p.exists():
            if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
                raise ValueError('Unexpected autostart ' + name)
            removals.append(p)
    for name, pin, old, new in (
            (THEME, '2102ac7147a49093b9a9ce377b6bde5481dd78ecff771b8a3ba1fa5cd6058a4e',
             b'Name=CaramOS Theme Applier', 'Name=Desktop appearance\nName[vi]=Diện mạo màn hình'.encode()),
            (BACKGROUND, '556020217a19cad14b6c2bb8fdd035958d34a66641bb77ef546e71f85d0db98a', OLD, NEW)):
        p = root / name
        if p.resolve(strict=True) != p or not p.is_file():
            raise ValueError(name)
        data = p.read_bytes()
        original = data.replace(new, old)
        if hashlib.sha256(original).hexdigest() != pin or original.count(old) != 1:
            raise ValueError('Review changes to ' + name)
        result = original.replace(old, new)
        if name == BACKGROUND:
            compile(result, name, 'exec')
        if result != data:
            updates[p] = result
    for path, content in updates.items():
        with tempfile.TemporaryDirectory(dir=path.parent) as temp:
            target = Path(temp) / path.name
            target.write_bytes(content)
            target.chmod(path.stat().st_mode & 0o777)
            target.replace(path)
    for path in removals:
        path.unlink()
    print('Session updated', len(updates), 'retired', len(removals))


if __name__ == '__main__':
    from stage_login import stage as stage_login
    image = Path(sys.argv[1])
    stage(image)
    stage_login(image)
