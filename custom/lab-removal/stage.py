"""Remove only the Phòng Máy payload in a disposable NOVIRA ISO staging tree."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import tempfile
from xml.etree import ElementTree

FILES = json.loads(Path(__file__).with_name('preview6.json').read_text(encoding='utf8'))
LAB = 'usr/share/caramos-ota/lab'
ENTRY = 'usr/share/applications/caramos-lab.desktop'
POLICY = 'usr/share/polkit-1/actions/net.vietnamlinuxfamily.caramos-ota.policy'
ORIGINAL = '6f1bc82c7fb5645b07e07ae2fefd82cbe59b1f106d50fff2a084ca0eea716c62'
ACTION = 'net.vietnamlinuxfamily.caramos-ota.lab'
CLEAN = 'bb61096fda62699cb770245667423c3fe0b3f419976d0bcf4182ca0c86b42d4f'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def strip_action(data):
    if digest(data) != ORIGINAL:
        raise ValueError('Unreviewed shared PolicyKit XML')
    start = data.index('  <!-- Phòng máy (computer lab)'.encode())
    end = data.index(b'  </action>\n', start) + len(b'  </action>\n')
    result = data[:start] + data[end:]
    xml = ElementTree.fromstring(data)
    target = xml.find(f"action[@id='{ACTION}']")
    xml[-2].tail = target.tail
    xml.remove(target)
    if ElementTree.tostring(xml) != ElementTree.tostring(ElementTree.fromstring(result)):
        raise ValueError('Unexpected change to another action')
    return result


def stage(root):
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline ISO tree required')

    def checked(name):
        path = root / name
        if path.is_symlink() or path.resolve() != path or not path.is_relative_to(root):
            raise ValueError('Unexpected path: ' + name)
        return path

    for name in ('var/lib/caramos-ota/lab', 'etc/systemd/system/timers.target.wants/caramos-lab-veyon-check.timer'):
        if checked(name).exists():
            raise ValueError('Existing lab configuration, refusing to modify')
    policy = checked(POLICY)
    old = policy.read_bytes()
    updated = old if digest(old) == CLEAN else strip_action(old)
    remove = []
    for name, expected in FILES.items():
        for candidate in ([name, name + '.novira-hidden'] if name == ENTRY else [name]):
            path = checked(candidate)
            if path.exists():
                if not path.is_file() or digest(path.read_bytes()) != expected:
                    raise ValueError('Modified lab input: ' + candidate)
                remove.append(path)
    dirs = [checked(LAB + '/caramos_lab'), checked(LAB)]
    for directory in dirs:
        if directory.exists() and set(directory.iterdir()).difference(remove, dirs):
            raise ValueError('Unexpected lab files, inspect before continuing')
    if updated != old:
        with tempfile.TemporaryDirectory(dir=policy.parent) as folder:
            tmp = Path(folder) / policy.name
            tmp.write_bytes(updated)
            tmp.chmod(stat.S_IMODE(policy.stat().st_mode))
            tmp.replace(policy)
    for path in remove:
        path.unlink()
    for directory in dirs:
        if directory.exists():
            directory.rmdir()
    return len(remove)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rootfs', required=True, type=Path)
    print('Phòng Máy files removed:', stage(parser.parse_args().rootfs))
