# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline, reversible Spices.py fix for the reviewed Cinnamon 6.6.4 tree."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import stat
import tempfile


FILE = Path('usr/share/cinnamon/cinnamon-settings/bin/Spices.py')
PIN = 'c6a291c44697705b5c9529b569e644377843c7f02b23310749e46623ddb944cd'
EDITS = (
    ("""            totalSize = int(response.headers.get('content-length'))""",
     """            # NOVIRA: compressed or chunked responses need not give a decoded size.
            import codecs
            decoder = None if binary else codecs.getincrementaldecoder('utf-8')()
            try:
                totalSize = int(response.headers.get('content-length') or 0)
            except (ValueError, TypeError):
                totalSize = 0
            if response.headers.get('content-encoding'):
                totalSize = 0"""),
    ("""                    data = data.decode("utf-8")
                outfd.write(data)
                ui_thread_do(reporthook, count, blockSize, totalSize)""",
     """                    data = decoder.decode(data)
                outfd.write(data)
                ui_thread_do(reporthook, count, blockSize, totalSize)
            else:
                if decoder is not None:
                    outfd.write(decoder.decode(b'', final=True))"""),
    ("""        else:
            fraction = count * blockSize / float((totalSize / blockSize + 1) * blockSize)""",
     """        elif totalSize <= 0:
            for progressbar in self.progressbars:
                progressbar.pulse()
            return
        else:
            fraction = min(1.0, count * blockSize / (totalSize + blockSize))"""),
)


def substitute(data, reverse=False):
    for old, new in EDITS:
        if reverse:
            old, new = new, old
        if data.count(old.encode()) != 1:
            raise ValueError('unexpected Spices code')
        data = data.replace(old.encode(), new.encode(), 1)
    return data


def transform(data, action):
    original = data if sha256(data).hexdigest() == PIN else substitute(data, True)
    if sha256(original).hexdigest() != PIN:
        raise ValueError('unreviewed Cinnamon version')
    patched = substitute(original)
    if data not in (original, patched) or (action == 'verify' and data != patched):
        raise ValueError('unexpected Spices patch state')
    result = original if action == 'restore' else patched
    compile(result, str(FILE), 'exec')
    return result


def run(root, action):
    if action not in ('apply', 'verify', 'restore'):
        raise ValueError('unknown action')
    target = root / FILE
    if (not root.is_absolute() or root == Path(root.anchor)
            or target.resolve(strict=True) != target or target.is_mount()):
        raise ValueError('expected offline Cinnamon tree')
    if action != 'verify':
        marker = root.parent / 'INTEGRATED'
        if (root.parts[-3:] != ('build', 'customos', 'squashfs')
                or marker.is_symlink() or not marker.is_file()):
            raise ValueError('expected integrated NOVIRA stage')
    info = target.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError('expected a single regular file')
    if os.name == 'posix' and (stat.S_IMODE(info.st_mode) not in (0o644, 0o755)
            or (action != 'verify' and (info.st_uid, info.st_gid) != (os.geteuid(), os.getegid()))):
        raise ValueError('unexpected source permissions')
    data = target.read_bytes()
    result = transform(data, action)
    if result == data:
        return False
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        pending = Path(tmp) / target.name
        pending.write_bytes(result)
        pending.chmod(stat.S_IMODE(info.st_mode))
        if not os.path.samestat(target.lstat(), info) or target.read_bytes() != data:
            raise ValueError('source changed during staging')
        os.replace(pending, target)
    if target.read_bytes() != result:
        raise ValueError('failed Spices verification')
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('apply', 'verify', 'restore'))
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    try:
        changed = run(args.root, args.action)
    except (OSError, ValueError, RuntimeError, SyntaxError) as exc:
        parser.exit(2, f'NOVIRA Spices BLOCK {exc}\n')
    print('NOVIRA Spices', args.action, 'changed' if changed else 'unchanged')
