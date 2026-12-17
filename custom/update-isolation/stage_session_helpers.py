"""Stage the two reviewed offline desktop workers without invoking OTA code.

The original helpers are from CaramOS, copyright 2026 Vietnam Linux Family,
GPL-3.0-or-later. Keep their exact bytes and the installed package's notices.
"""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import stat
import tempfile


SOUND = 'usr/share/caramos-ota/sound/caramos-sound-level'
ALARM = 'usr/local/libexec/caramos-evolution-alarm-notify'
UNIT = 'usr/lib/systemd/user/caramos-sound-level.service'
DESKTOP = 'etc/xdg/xdg-cinnamon/autostart/org.gnome.Evolution-alarm-notify.desktop'
PINS = {
    SOUND: '834ad77b97cbee43321e90da298dd3bb8e2546690b12eed297c68d75ea37b9a5',
    ALARM: '7a5cfa1fac0b510be8791be1afe322ce89d07890cc80da4456cd97248fa35e07',
    UNIT: '30ccc3ba4ae50d422e5b05596757c46c06731d2c943d960fdfb541267a0d5a29',
    DESKTOP: '0fd587fd07d2c33b93e657a4d0f810bacd019833242008b62cb0f7aa22aaeb6d',
}
LEVEL = 'usr/libexec/novira/sound-level'
REMINDER = 'usr/libexec/novira/evolution-alarm-notify'
DROP_IN = 'etc/systemd/user/caramos-sound-level.service.d/90-novira.conf'
OVERRIDE = f"""[Unit]
Description=NOVIRA audio output level synchronization

[Service]
ExecStart=
ExecStart=/{LEVEL}
""".encode()


def stage(root, check=False):
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline rootfs required')

    def local(name):
        path = root / name
        if (path.is_symlink() or path.resolve() != path
                or path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
            raise ValueError('Unexpected image path ' + name)
        return path

    # Normalize only our own Exec line, never rewrite comments or translations.
    old = f'Exec=/{ALARM}\n'.encode()
    new = f'Exec=/{REMINDER}\n'.encode()
    sources = {}
    for name, pin in PINS.items():
        data = local(name).read_bytes()
        if name == DESKTOP:
            data = data.replace(new, old, 1)
            if data.count(old) != 1:
                raise ValueError('Review calendar autostart entry')
        if sha256(data).hexdigest() != pin:
            raise ValueError('Review updated helper or launcher ' + name)
        sources[name] = data

    # Retain one service and one XDG ID. Keep the existing PipeWire lifecycle,
    # ConditionUser and restart policy. No extra autostart or enablement link.
    pending = []
    for name, content, mode in (
            (LEVEL, sources[SOUND], 0o755),
            (REMINDER, sources[ALARM], 0o755),
            (DROP_IN, OVERRIDE, 0o644),
            (DESKTOP, sources[DESKTOP].replace(old, new, 1), None)):
        path = local(name)
        if path.exists():
            current = path.read_bytes()
            if name == DESKTOP:
                mode = stat.S_IMODE(path.stat().st_mode)
            elif current != content or (os.name == 'posix' and stat.S_IMODE(path.stat().st_mode) != mode):
                raise ValueError('Preserve foreign or modified file ' + name)
            if current == content:
                continue
        pending.append((path, content, mode))

    if check and pending:
        raise ValueError('Missing or incomplete NOVIRA session helper staging')
    for path, content, mode in pending:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as folder:
            output = Path(folder) / path.name
            output.write_bytes(content)
            output.chmod(mode)
            output.replace(path)
    return len(pending)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--check', action='store_true')
    options = parser.parse_args()
    print('NOVIRA session helper files changed:', stage(options.root, options.check))
