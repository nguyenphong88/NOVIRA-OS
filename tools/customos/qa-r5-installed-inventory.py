"""Disposable offline R5 guests only. Do not start Wine or change any existing prefix."""
from contextlib import ExitStack
import fcntl
import os
from pathlib import Path
import pwd
import secrets
import sys

from caramos_app_center.ui.bridge_client import inventory


def check(qa2=False):
    home = Path.home()
    if not (__debug__ and os.getuid() and pwd.getpwuid(os.getuid()).pw_name == 'qa'
            and home == Path('/home/qa') and not os.getenv('SUDO_UID')
            and Path('/sys/block/vda/serial').read_text().strip() in ('NVR36INSTALL', 'NVR37INSTALL')
            and 'boot=casper' not in Path('/proc/cmdline').read_text()
            and {p.name for p in Path('/sys/class/net').iterdir()} == {'lo'}):
        raise SystemExit('Require installed offline R5 guest and ordinary QA account')
    assert inventory() == []
    os.umask(0o077)
    with ExitStack() as cleanup:
        def new_dir(path):
            path.mkdir(mode=0o700)
            cleanup.callback(path.rmdir)  # Only directories we created and only while empty.
            return path

        base = home
        for name in ('.local', 'share', 'novira', 'bridge'):
            base /= name
            if not base.exists():
                new_dir(base)
            assert base.is_dir() and base == base.resolve() and base.stat().st_uid == os.getuid()
        assert not list(base.iterdir())
        first = new_dir(base / secrets.token_hex(32))
        drive = new_dir(first / 'drive_c')
        one, = inventory()
        if qa2:
            drive.chmod(0o775)
            assert inventory() == [one]
            drive.chmod(0o777)
            assert inventory() == []
            drive.chmod(0o775)
            first.chmod(0o755)
            assert inventory() == []
            first.chmod(0o700)
            assert inventory() == [one]
        second = new_dir(base / secrets.token_hex(32))
        new_dir(second / 'drive_c')
        rows = inventory()
        assert len(rows) == 2 and one in rows and rows[0]['name'] == rows[1]['name']
        assert len({r['install_id'] for r in rows}) == 2
        assert all(r['state'] == 'unknown' and r['target_version'] is None for r in rows)
        fd = os.open(second, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            busy = inventory()
            assert one in busy and [r['state'] for r in busy if r != one] == ['busy']
        finally:
            os.close(fd)
        assert inventory() == rows
        second.chmod(0o755)
        assert inventory() == [one]
        second.chmod(0o700)
        assert inventory() == rows
    assert inventory() == []
    print('R5_INVENTORY_OK two synthetic prefixes, stable IDs, lock, permissions, cleanup')


if __name__ == '__main__':
    if sys.argv[1:] not in ([], ['--qa2']):
        raise SystemExit('Usage: qa-r5-installed-inventory.py [--qa2]')
    check(bool(sys.argv[1:]))
    if sys.argv[1:]:
        print('QA2_OK private prefix with 0775 drive, rejected 0777 drive and 0755 prefix')
