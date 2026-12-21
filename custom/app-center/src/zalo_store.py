"""Local Zalo card. Only fixed non-root launchers, no network checks on page load."""
import hashlib
import os
from pathlib import Path
import stat
import subprocess

VERSION = '26.11.12'
NAME = f'ZaloSetup-{VERSION}.exe'
SIZE = 213516168
SHA = 'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8'
OLD = '65ccc7667d2da32a8eaea8cb26b793573455bed9e61e893cf699a52236831c9f'
COMMANDS = {
    'download': ('/usr/bin/novira-get-zalo',),
    'install': ('/usr/bin/novira-windows-bridge', '--zalo-setup'),
}


def identities(uid):
    result = {}
    for pin, version in ((SHA, VERSION), (OLD, '26.11.11')):
        app = hashlib.sha256(('novira:windows-bridge:app:1:' + pin).encode()).hexdigest()
        result[hashlib.sha256(f'novira:inventory:1:{uid}:{app}'.encode()).hexdigest()] = version
    return result


def installer(folder):
    if not folder or not Path(folder).is_absolute() or not Path(folder).is_dir():
        return 'missing'
    path = Path(folder)/NAME
    try:
        info = path.lstat()
    except FileNotFoundError:
        return 'download'
    if not stat.S_ISREG(info.st_mode) or info.st_size != SIZE:
        return 'invalid'
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        if not os.path.samestat(info, os.fstat(fd)):
            return 'invalid'
        return 'install' if hashlib.file_digest(stream, 'sha256').hexdigest() == SHA else 'invalid'


def status(rows, uid, folder):
    ids = identities(uid)
    apps = [row for row in rows if row['install_id'] in ids]
    if len(apps) > 1:
        return 'multiple'
    if not apps:
        try:
            return installer(folder)
        except OSError:
            return 'invalid'
    item = apps[0]
    if item['state'] == 'busy':
        return 'busy'
    if item['name'] != 'Zalo PC' or item['installed_version'] != ids[item['install_id']]:
        return 'unknown'
    return 'installed' if item['installed_version'] == VERSION else 'upgrade'


def launch(action):
    cmd = COMMANDS[action]
    info = os.lstat(cmd[0])
    if os.geteuid() == 0 or not stat.S_ISREG(info.st_mode) or info.st_uid or info.st_mode & 0o6022:
        raise PermissionError
    subprocess.run(cmd, cwd='/', check=True, stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
