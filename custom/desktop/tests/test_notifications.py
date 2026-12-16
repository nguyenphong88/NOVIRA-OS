import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import notifications as tray


class TrayTests(unittest.TestCase):
    def setUp(self):
        raw = json.dumps({key: {'default': value} for key, value in {
            'keyOpen': '<Super>n', 'showEmptyTray': False, 'showNewestFirst': False,
            'showNotificationCount': True, 'ignoreTransientNotifications': True,
        }.items()}).encode()
        self.raw = raw
        pin = patch.object(tray, 'SHA', hashlib.sha256(raw).hexdigest())
        pin.start()
        self.addCleanup(pin.stop)
        self.base = tray.defaults(raw)

    def test_user_customizations_and_undo(self):
        profile = tray.defaults(self.raw)
        profile['keyOpen']['value'] = '<Alt>n'
        profile['showNotificationCount']['value'] = False
        original = json.dumps(profile)
        tray.update(profile, self.base)
        self.assertEqual(profile['keyOpen']['value'], '<Alt>n')
        self.assertFalse(profile['showNotificationCount']['value'])
        self.assertTrue(profile['showEmptyTray']['value'])
        tray.update(profile, self.base, undo=True)
        self.assertEqual(json.dumps(profile), original)

    def test_skel(self):
        # Windows fixture only. dev24 exercises the real Linux permission call.
        if not hasattr(tray.os, 'fchmod'):
            chmod = patch.object(tray.os, 'fchmod', create=True)
            chmod.start()
            self.addCleanup(chmod.stop)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            schema = root / tray.SCHEMA
            schema.parent.mkdir(parents=True)
            schema.write_bytes(self.raw)
            tray.apply(root)
            dest = root / 'etc/skel' / tray.PROFILE
            data = dest.read_bytes()
            self.assertEqual(json.loads(data)['keyOpen']['value'], '<Super>a::<Super>n')
            self.assertTrue(json.loads(data)['ignoreTransientNotifications']['value'])
            tray.apply(root)
            self.assertEqual(dest.read_bytes(), data)
            schema.write_bytes(b'{}')
            with self.assertRaises(ValueError):
                tray.apply(root)
            self.assertEqual(dest.read_bytes(), data)

    def test_refuse_host(self):
        with self.assertRaises(ValueError):
            tray.apply(Path(Path.cwd().anchor))
