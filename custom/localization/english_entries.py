"""Correct mixed-language launchers and localize Start's Home category."""
import hashlib
import os
from pathlib import Path
import stat
import tempfile

PINS = {
    'mintwelcome.desktop': '00a799ac9eeb43930c9dd8290a79d3e433f49b6a07c86d611eec955737ec4f87',
    'mintdrivers.desktop': '939399eb678514cfb15861dad94933a264f46031938e2813305efd07aced7886',
    'caramos-app-center.desktop': 'c8780357c20a7dc7abefba91eb55c2fabfaf177b4787faafe6b852d9bcb5a233',
}
MENU = 'usr/share/cinnamon/applets/Cinnamenu@json/5.8/categoriesview.js'
ORIGINAL = b'let displayName = file.get_basename();'
HOME = """let displayName = folder === imports.gi.GLib.get_home_dir()
                        ? (/^vi(?:[_.@-]|$)/i.test(imports.gi.GLib.get_language_names()[0]) ? 'Thư mục nhà' : 'Home')
                        : file.get_basename();""".encode()


def home_label(data):
    raw = data.replace(HOME, ORIGINAL)
    if hashlib.sha256(raw).hexdigest() != '13bd96db69c4a9fb3648631827385333a018011f8005f4f0ddf228fc22aeb529':
        raise ValueError('Review changed Start folder category')
    return raw.replace(ORIGINAL, HOME)


def localize(name, data):
    lines = data.splitlines(keepends=True)
    keys = (b'Name', b'GenericName', b'Comment', b'Keywords')
    raw = b''.join(line for line in lines if not line.startswith(tuple(k+b'[en]=' for k in keys)))
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        raise ValueError('Review changed launcher: ' + name)
    output = bytearray()
    for line in raw.splitlines(keepends=True):
        output.extend(line)
        key, sep, value = line.partition(b'=')
        if sep and key in keys:
            output.extend(key+b'[en]='+value)
    if data not in (raw, bytes(output)):
        raise ValueError('Preserve existing English translation')
    return bytes(output)


def stage(root):
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline tree required')
    pending = {}
    menu = root / MENU
    if menu.resolve(strict=True) != menu or not menu.is_file():
        raise ValueError('Unexpected Start module path')
    source = menu.read_bytes()
    updated = home_label(source)
    if updated != source:
        pending[menu] = updated
    for path in [root/'usr/share/applications'/n for n in PINS] + [root/'etc/skel/Desktop/caramos-app-center.desktop']:
        if path.resolve(strict=True) != path or not path.is_file():
            raise ValueError('Invalid launcher path')
        data = path.read_bytes()
        output = localize(path.name, data)
        if output != data:
            pending[path] = output
    for path, output in pending.items():
        with tempfile.TemporaryDirectory(dir=path.parent) as d:
            tmp = Path(d)/path.name
            tmp.write_bytes(output)
            tmp.chmod(stat.S_IMODE(path.stat().st_mode))
            os.replace(tmp, path)


if __name__ == '__main__':
    import sys
    stage(Path(sys.argv[1]))
