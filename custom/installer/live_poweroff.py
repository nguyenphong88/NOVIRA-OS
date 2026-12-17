"""Stage the power-off policy only for the reviewed Casper 1.498 image."""
import argparse
import hashlib
from pathlib import Path
import tempfile

STOP = 'usr/sbin/casper-stop'
SYSTEM = 'usr/lib/systemd/system/'
UNIT = 'novira-live-poweroff.service'
GENERATOR = 'usr/lib/systemd/system-generators/novira-live-medium'
GENERATOR_HASH = '1d6456b46553c66abaddf17756308a123393fce7300e6a5771048a6cf51e36b2'
WANT = SYSTEM + 'poweroff.target.wants/' + UNIT
SERVICE_HASH = '9b0f18c4897aabbc2df8f8efd09512a6f86529ec9e22189ec1aca3a10a8676d0'
STOP_HASH = '25bd214ffef20ad7a2569073df3a2385cbb5bb5547adbf5f3cf1526e15a8206f'
MARK = b"""[Unit]
Description=Keep NOVIRA Live media available until power is off
DefaultDependencies=no
ConditionPathExists=/run/.casper-boot
ConditionKernelCommandLine=boot=casper
Before=casper.service

[Service]
Type=oneshot
ExecStart=/usr/bin/touch /run/novira-live-poweroff
"""
ANCHOR = b'    prompt=1\n'
# After Casper snapshot handling and network exceptions.
SWITCH = b'            chvt 63\n'
# Reuse Plymouth's active terminal for the removal prompt if possible.
# Keep Casper's fallback for older Plymouth and inactive terminals.
REUSE_VT = b'            plymouth --has-active-vt || chvt 63\n'
GUARD = b"""    # NOVIRA: poweroff does not need the boot medium removed in advance.
    # Let finalrd and the kernel finish without pulling the squashfs backing.
    if [ -f /run/novira-live-poweroff ]; then
        return 0
    fi

"""


def patch(data):
    original = data.replace(GUARD, b'', 1).replace(REUSE_VT, SWITCH, 1)
    if (hashlib.sha256(original).hexdigest() != STOP_HASH or original.count(ANCHOR) != 1
            or original.count(SWITCH) != 1):
        raise ValueError('Review casper-stop before changing its shutdown behavior')
    previous = original.replace(ANCHOR, GUARD + ANCHOR)
    result = previous.replace(SWITCH, REUSE_VT)
    if data not in (original, previous, result):
        raise ValueError('Unexpected poweroff guard placement')
    return result


def apply(root):
    """Internal staging function. Caller must select and isolate the filesystem."""
    for name in (STOP, SYSTEM + 'casper.service', SYSTEM + UNIT, WANT, GENERATOR):
        path = root / name
        if path.parent.resolve(strict=True) != path.parent:
            raise ValueError(name)
        if name != WANT and (path.is_symlink() or (path.exists() and not path.is_file())):
            raise ValueError(name)
    if hashlib.sha256((root / SYSTEM / 'casper.service').read_bytes()).hexdigest() != SERVICE_HASH:
        raise ValueError('Review Casper unit ordering')
    script = root / STOP
    current = script.read_bytes()
    updated = patch(current)
    generator = root / GENERATOR
    contents = Path(__file__).with_name(generator.name).read_bytes()
    if hashlib.sha256(contents).hexdigest() != GENERATOR_HASH:
        raise ValueError('Review the Live mount generator')
    if generator.exists() and (generator.read_bytes() != contents or generator.stat().st_mode & 0o7777 != 0o755):
        raise ValueError('Unexpected existing Live generator')
    unit = root / SYSTEM / UNIT
    link = root / WANT
    if unit.exists() and unit.read_bytes() != MARK:
        raise ValueError('Foreign poweroff unit')
    if link.is_symlink():
        if link.readlink().as_posix() != '../' + UNIT:
            raise ValueError('Foreign poweroff link')
    elif link.exists():
        raise ValueError('Occupied poweroff link')
    if not generator.exists():
        with tempfile.TemporaryDirectory(dir=generator.parent) as tmp:
            out = Path(tmp) / generator.name
            out.write_bytes(contents)
            out.chmod(0o755)
            out.replace(generator)
    if not unit.exists():
        unit.write_bytes(MARK)
        unit.chmod(0o644)
    if not link.is_symlink():
        link.symlink_to('../' + UNIT)
    if current != updated:
        with tempfile.TemporaryDirectory(dir=script.parent) as tmp:
            out = Path(tmp) / 'casper-stop'
            out.write_bytes(updated)
            out.chmod(script.stat().st_mode & 0o777)
            out.replace(script)


def stage(path):
    root = path.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Use an offline image')
    apply(root)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    stage(parser.parse_args().root)
