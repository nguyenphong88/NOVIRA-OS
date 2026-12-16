"""Brand the Live Ubiquity UI after the upstream 0200 and 0250 hooks."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

MISC = 'usr/lib/ubiquity/ubiquity/misc.py'
PARTMAN = 'usr/lib/ubiquity/plugins/ubi-partman.py'
PINS = {
    MISC: 'b6323cfd4316293c2802db6f7b483dd9d3770f1554c8bd6d764f3b880d8c4dd8',
    PARTMAN: '8ebc21fbfc1f7221c3c0bceb7f834dc2b5873f167ff06f2a40ee5be180cbe51c',
}
LOGO = 'usr/share/customos/branding/runtime/logo.png'
ICON = 'usr/share/pixmaps/mintubiquity.png'
ICON_PIN = '881260054c28567070a85d1daf69d8e55c38a6183d8bc88f6e514734b95be44c'
TEMPLATES = ('var/lib/dpkg/info/ubiquity.templates', 'var/cache/debconf/templates.dat')
WARNINGS = {'ubiquity/text/label_using_' + suffix for suffix in ('rst', 'bitlocker')}


def ui_source(name, data, product, version):
    text = data.decode('utf8')
    if name == MISC:
        changes = [
            ("ReleaseInfo(name='CaramOS', version='1.0.1')",
             f"ReleaseInfo(name='{product}', version='{version}')"),
            ("return 'CaramOS'", f"return '{product}'"),
        ]
    else:
        # Keep the marker comment and partitioning logic verbatim.
        changes = [('CaramOS', product)]
    lines = text.splitlines(keepends=True)
    for old, new in changes:
        lines = [line if line.lstrip().startswith('#') else line.replace(new, old)
                 for line in lines]
    if hashlib.sha256(''.join(lines).encode()).hexdigest() != PINS[name]:
        raise ValueError('Review changed Ubiquity source ' + name)
    for old, new in changes:
        lines = [line if line.lstrip().startswith('#') else line.replace(old, new)
                 for line in lines]
    result = ''.join(lines)
    compile(result, name, 'exec')
    return result.encode()


def warnings(data, product):
    blocks = data.decode('utf8', 'surrogateescape').split('\n\n')
    found = set()
    for i, block in enumerate(blocks):
        header = re.match(r'(?:Name|Template): (\S+)', block)
        if not header or header[1] not in WARNINGS:
            continue
        if header[1] in found or block.count('CaramOS') + block.count(product) < 52:
            raise ValueError('Review Ubiquity warning ' + header[1])
        found.add(header[1])
        blocks[i] = block.replace('CaramOS', product)
    if found != WARNINGS:
        raise ValueError('Missing RST or BitLocker warning')
    return '\n\n'.join(blocks).encode('utf8', 'surrogateescape')


def stage(root):
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline tree required')
    brand = json.loads((Path(__file__).parents[1] / 'branding/brand.json').read_text(encoding='utf8'))
    product = brand['product_name']
    version = brand['display_version'].split()[0]
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 .-]*', product) or not re.fullmatch(r'\d+(?:\.\d+)+', version):
        raise ValueError('Review brand for installer compatibility')
    before = {}
    for name in [*PINS, *TEMPLATES, LOGO, ICON]:
        path = root / name
        if path.resolve(strict=True) != path or not path.is_file():
            raise ValueError(name)
        before[name] = path.read_bytes()
    if not before[LOGO].startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError(LOGO)
    if before[ICON] != before[LOGO] and hashlib.sha256(before[ICON]).hexdigest() != ICON_PIN:
        raise ValueError(ICON)
    after = {name: ui_source(name, before[name], product, version) for name in PINS}
    after.update({name: warnings(before[name], product) for name in TEMPLATES})
    after[ICON] = before[LOGO]
    for name, data in after.items():
        if before[name] == data:
            continue
        path = root / name
        metadata = path.stat()
        with tempfile.TemporaryDirectory(dir=path.parent) as temp:
            replacement = Path(temp) / path.name
            replacement.write_bytes(data)
            if hasattr(os, 'chown'):
                os.chown(replacement, metadata.st_uid, metadata.st_gid)
            replacement.chmod(stat.S_IMODE(metadata.st_mode))
            replacement.replace(path)
        print('Updated', name)


if __name__ == '__main__':
    stage(Path(sys.argv[1]))
