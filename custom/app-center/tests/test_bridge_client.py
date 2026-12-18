import json
import os
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import bridge_client as client


def row(**changes):
    return dict(dict(name='Zalo PC', install_id='a' * 64, installed_version='26.11.12',
                     target_version=None, checked_at=None, state='unsupported',
                     reason='Chưa có quy trình cập nhật đã xác minh.'), **changes)


def payload(*rows):
    return json.dumps(dict(schema=1, apps=rows), ensure_ascii=False).encode()


class ClientTests(unittest.TestCase):
    def test_duplicate_names_are_different_installations(self):
        self.assertEqual(client.parse(payload()), [])
        second = row(install_id='b' * 64, state='busy', installed_version=None)
        self.assertEqual(client.parse(payload(second, row())), [row(), second])

    def test_invalid_data_is_not_an_empty_or_current_list(self):
        for body in (b'', b'{"schema":true,"apps":[]}', b'{"schema":1,"apps":[],"apps":[]}',
                     b'x' * (client.LIMIT + 1), payload(row(), row()), payload(row(state='current')),
                     payload(row(state='available', checked_at='2026-01-01T12:00:00Z')),
                     payload(row(state='current', checked_at='2999-01-01T12:00:00Z')),
                     payload(row(install_id='../tmp')), payload(row(name='wrong\u202e')),
                     payload(row(state='install')), payload(row(url='file:///tmp/x')),
                     payload(row(checked_at=[])), payload(row(reason='bad\nreason'))):
            with self.assertRaises(ValueError):
                client.parse(body)

    def test_preview_does_not_recommend_unverified_zalo_upgrade(self):
        old = row(installed_version='26.11.11', state='available',
                  target_version='26.11.12', checked_at='2026-01-01T12:00:00Z')
        other = row(install_id='b' * 64, state='current', checked_at=old['checked_at'])
        busy = row(install_id='c' * 64, state='busy')
        with patch.object(client.os, 'geteuid', return_value=1000, create=True), \
                patch.object(client.os, 'lstat', return_value=SimpleNamespace(st_uid=0, st_mode=0o100755)), \
                patch.object(client.os, 'access', return_value=True), \
                patch.object(client, '_capture', return_value=payload(old, other, busy)):
            rows = client.inventory()
        self.assertEqual(rows[2], busy)
        for actual, original in zip(rows[:2], (old, other)):
            self.assertEqual(actual, dict(original, state='unknown', target_version=None,
                                          checked_at=None, reason=None))

    def test_only_fixed_unprivileged_call(self):
        info = SimpleNamespace(st_uid=0, st_mode=0o100755)
        with patch.object(client.os, 'geteuid', return_value=1000, create=True) as uid, \
                patch.object(client.os, 'lstat', return_value=info), \
                patch.object(client.os, 'access', return_value=True), \
                patch.object(client, '_capture', return_value=payload(row())) as capture:
            self.assertEqual(client.inventory(), [row()])
            info.st_mode = 0o100775
            with self.assertRaises(PermissionError):
                client.inventory()
            info.st_mode = 0o100755
            uid.return_value = 0
            with self.assertRaises(PermissionError):
                client.inventory()
            capture.assert_called_once_with(['/usr/bin/novira-bridge-inventory', '--json-v1'], 15)

    @unittest.skipUnless(os.name == 'posix', 'POSIX pipe')
    def test_bounded_read(self):
        def run(script, timeout=10):
            return client._capture([sys.executable, '-IB', '-c', script], timeout)
        self.assertEqual(run("print('ok')"), b'ok\n')
        with self.assertRaises(ValueError):
            run("print('ok'); raise SystemExit(1)")
        with self.assertRaises(ValueError):
            run("print('a' * 1048577)")
        with self.assertRaises(TimeoutError):
            run('import time; time.sleep(30)', 0.1)
