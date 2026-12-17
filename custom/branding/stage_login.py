"""Install a single LightDM session and the MintReport presentation offline."""
import argparse
import configparser
from pathlib import Path
import tempfile


SESSION = 'usr/share/xsessions/cinnamon.desktop'
VISIBLE = 'usr/share/novira/xsessions'
CONF = 'etc/lightdm/lightdm.conf.d/90-novira-session.conf'
TARGET = '../../xsessions/cinnamon.desktop'
LAUNCHER = 'usr/local/bin/mintreport'
CONFIG = f"""[LightDM]
sessions-directory=/{VISIBLE}

[Seat:*]
user-session=cinnamon
""".encode()


def stage(root, check=False):
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline rootfs required')

    def local(name):
        path = root / name
        if path.is_symlink() or path.resolve() != path:
            raise ValueError('Unexpected path ' + name)
        return path

    session = configparser.ConfigParser(interpolation=None)
    session.optionxform = str
    session.read_string(local(SESSION).read_text(encoding='utf8'))
    entry = session['Desktop Entry']
    if (entry.get('Exec') != 'cinnamon-session-cinnamon'
            or entry.get('Type') != 'Application'
            or any(entry.getboolean(key, fallback=False) for key in ('Hidden', 'NoDisplay'))):
        raise ValueError('Review default Cinnamon session')
    directory = local(VISIBLE)
    link = directory / 'cinnamon.desktop'
    if directory.exists() and set(directory.iterdir()) - {link}:
        raise ValueError('Review other sessions in NOVIRA session directory')
    if link.is_symlink():
        if link.readlink() != Path(TARGET) or link.resolve(strict=True) != root / SESSION:
            raise ValueError('Review NOVIRA session link')
    elif link.exists():
        raise ValueError('Unexpected NOVIRA session file')
    script = Path(__file__).with_name('system_info.py').read_bytes().replace(b'\r\n', b'\n')
    compile(script, LAUNCHER, 'exec')
    changes = []
    for name, data, mode in ((LAUNCHER, script, 0o755), (CONF, CONFIG, 0o644)):
        path = local(name)
        if not path.exists():
            changes.append((path, data, mode))
        elif (not path.is_file() or path.read_bytes() != data
              or (path.stat().st_mode & 0o777) != mode):
            raise ValueError('Unexpected local customization ' + name)
    if check and (changes or not link.is_symlink()):
        raise ValueError('Missing NOVIRA login or System Information files')
    # Point to the original desktop file so session package updates are used.
    # Install the LightDM override last, after the session link is in place.
    if not link.is_symlink():
        directory.mkdir(parents=True, exist_ok=True)
        link.symlink_to(TARGET)
    for path, data, mode in changes:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            target = Path(tmp) / path.name
            target.write_bytes(data)
            target.chmod(mode)
            target.replace(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    stage(args.root, args.check)
