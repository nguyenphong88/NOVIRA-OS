import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import associations as a


class Associations(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / 'mime.json'
        self.defaults = dict.fromkeys(a.TYPES, 'old.desktop')
        self.writes = []
        self.mime = self.enterContext(patch.object(a, 'mime', side_effect=self.command))

    def command(self, op, value, key):
        if op == 'query':
            return self.defaults[key]
        self.writes.append((key, value))
        self.defaults[key] = value

    def test_repeat_and_preserve_backup(self):
        a.configure(self.file, True)
        original = self.file.read_bytes()
        self.writes.clear()
        a.configure(self.file, True)
        self.assertEqual(self.file.read_bytes(), original)
        self.assertFalse(self.writes)
        a.configure(self.file, False)
        self.writes.clear()
        a.configure(self.file, False)
        self.assertFalse(self.writes)
        self.assertFalse(self.file.exists())

    def test_preserve_changed_defaults(self):
        a.configure(self.file, True)
        self.defaults[a.TYPES[0]] = 'chosen.desktop'
        self.writes.clear()
        with self.assertRaises(RuntimeError):
            a.configure(self.file, True)
        self.assertFalse(self.writes)
        a.configure(self.file, False)
        self.assertEqual(self.defaults[a.TYPES[0]], 'chosen.desktop')
        self.assertNotIn(a.HANDLER, self.defaults.values())

    def test_no_guess_on_missing_backup(self):
        self.defaults[a.TYPES[1]] = a.HANDLER
        for enable in (True, False):
            with self.assertRaises(ValueError):
                a.configure(self.file, enable)
        self.assertFalse(self.writes)

    def test_failed_snapshot(self):
        with patch.object(a.json, 'dump', side_effect=OSError('disk full')):
            with self.assertRaises(OSError):
                a.configure(self.file, True)
        self.assertFalse(self.file.exists())
        self.assertFalse(self.writes)

    def test_timeout_during_restore_is_retryable(self):
        old = self.defaults.copy()
        a.configure(self.file, True)
        def timeout(op, value, key):
            if op == 'default' and key == a.TYPES[1]:
                raise subprocess.TimeoutExpired('xdg-mime', 20)
            return self.command(op, value, key)
        self.mime.side_effect = timeout
        with self.assertRaises(subprocess.TimeoutExpired):
            a.configure(self.file, False)
        self.assertEqual(json.loads(self.file.read_bytes()), old)
        self.mime.side_effect = self.command
        self.writes.clear()
        a.configure(self.file, False)
        self.assertNotIn((a.TYPES[0], 'old.desktop'), self.writes)
        self.assertEqual(self.defaults, old)

    def test_change_while_enabling(self):
        def race(op, value, key):
            if op == 'default' and value == a.HANDLER:
                self.defaults[a.TYPES[-1]] = 'new.desktop'
            return self.command(op, value, key)
        self.mime.side_effect = race
        with self.assertRaises(RuntimeError):
            a.configure(self.file, True)
        self.assertEqual(self.defaults[a.TYPES[-1]], 'new.desktop')
        self.assertNotIn(a.HANDLER, self.defaults.values())

    @unittest.skipUnless(os.name == 'posix', 'Linux advisory locking')
    def test_concurrent_calls(self):
        import fcntl
        fd = os.open(self.file.parent, os.O_DIRECTORY)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        with self.assertRaises(BlockingIOError):
            a.configure(self.file, True)
        self.mime.assert_not_called()
