"""Offline inspection of the pinned P5 QA archive with Python 3.14 and bsdtar."""
import configparser
import hashlib
import io
import json
from pathlib import Path
import runpy
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[2]
PIN = runpy.run_path(str(Path(__file__).with_name('qa-preview4-media.py')))['P5_PIN']


def read_deb(raw):
    def bsdtar(*args):
        return subprocess.check_output(['tar', *args], input=raw)

    parts = bsdtar('-tf', '-').decode().splitlines()
    data, = [key for key in parts if key.startswith('data.tar.')]
    with tarfile.open(fileobj=io.BytesIO(bsdtar('-xOf', '-', data))) as tree:
        return {m.name.removeprefix('./'): tree.extractfile(m).read()
                for m in tree if m.isfile() and m.name.endswith(
                    ('settings-schema.json', 'caramosSearch.js', 'slick-greeter.conf',
                     '00-customos-desktop', 'Ha-Long.png', 'Hoi-An.png', 'novira-appearance.desktop'))}


def inspect(path):
    with path.open('rb') as source:
        if hashlib.file_digest(source, 'sha256').hexdigest() != PIN:
            raise ValueError('Unexpected P5 archive')
        source.seek(0)
        files = {}
        with tarfile.open(fileobj=source) as archive:
            for m in archive:
                if m.name.startswith(('runtime/', 'desktop/')) and m.name.endswith('.deb'):
                    files.update(read_deb(archive.extractfile(m).read()))
    config = configparser.ConfigParser(interpolation=None)
    config.read_string(files['etc/lightdm/slick-greeter.conf'].decode())
    greeter = config['Greeter']
    bg = 'usr/share/novira/landscapes/Ha-Long.png'
    if (greeter['background'] != '/' + bg or greeter['content-align'] != 'center'
            or greeter.getboolean('show-hostname') or not files[bg].startswith(b'\x89PNG\r\n\x1a\n')):
        raise ValueError('Login defaults')
    defaults = '00-customos-desktop'
    expected_db = (ROOT / 'custom/desktop/data' / defaults).read_text(encoding='utf-8')
    for style, landscape in [('light', 'Ha-Long'), ('dark', 'Hoi-An')]:
        target = f'usr/share/novira/landscapes/{landscape}.png'
        if not files[target].startswith(b'\x89PNG\r\n\x1a\n'):
            raise ValueError(landscape)
        expected_db = expected_db.replace(f'usr/share/customos/branding/wallpapers/{style}.svg', target)
    if files['usr/share/customos/desktop/' + defaults] != expected_db.encode():
        raise ValueError('Desktop defaults differ from source')
    base = 'usr/share/cinnamon/applets/Cinnamenu@json/'
    for version in ('4.0', '5.8'):
        menu = json.loads(files[base + version + '/settings-schema.json'])
        for key, expected in {'applications-view-mode': 0, 'sidebar-placement': 2,
                              'open-on-category': 4, 'web-search-option': 0}.items():
            if menu[key]['default'] != expected:
                raise ValueError((version, key))
    script = files[base + '5.8/caramosSearch.js']
    if b"return {title: '', results: []};" not in script.split(b'function appCenterResults(')[1].split(b'const exported')[0]:
        raise ValueError('Local search')
    print('P5 package contents verified. Guest behavior not measured.')


if __name__ == '__main__':
    inspect(ROOT / 'artifacts/qa/p5-packages.tar')
