"""Poweroff-only policy, testable without mounting Casper or writing to /run."""
from hashlib import sha256
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import live_poweroff as live


class TestShutdown(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(live.WANT, live.SYSTEM + 'poweroff.target.wants/' + live.UNIT)
        self.assertIn(b'Before=casper.service\n', live.MARK)
        self.assertIn(b'ConditionPathExists=/run/.casper-boot\n', live.MARK)
        self.assertIn(b'ConditionKernelCommandLine=boot=casper\n', live.MARK)
        self.assertIn(b'ExecStart=/usr/bin/touch /run/novira-live-poweroff\n', live.MARK)
        with self.assertRaises(ValueError):
            live.stage(Path(Path.cwd().anchor))

    def test_refuse_unreviewed_release(self):
        with self.assertRaises(ValueError):
            live.patch(b'new version\n' + live.ANCHOR)

    def test_snapshot_preserved_reboot_unchanged(self):
        before = b'    snapshot\n'
        after = live.ANCHOR + b'    eject "$device"\n'
        fake = before + after
        with patch.object(live, 'STOP_HASH', sha256(fake).hexdigest()):
            once = live.patch(fake)
            self.assertEqual(once, before + live.GUARD + after)
            self.assertEqual(live.patch(once), once)
            self.assertIn(b'if [ -f /run/novira-live-poweroff ]; then\n        return 0', once)
            for invalid in (live.GUARD + fake, once + live.GUARD, fake + b'new'):
                with self.assertRaises(ValueError):
                    live.patch(invalid)

    def test_preview_casper_if_available(self):
        path = Path(__file__).resolve().parents[3] / 'artifacts/upstream-audit/dev5-shutdown/casper-stop'
        if not path.exists():
            self.skipTest('Casper audit input is not distributed')
        original = path.read_bytes()
        result = live.patch(original)
        self.assertLess(result.index(b'$DO_SNAPSHOT --resync'), result.index(live.GUARD))
        self.assertLess(result.index(live.GUARD), result.index(b'eject -p -m'))
        self.assertEqual(live.patch(result), result)


if __name__ == '__main__':
    unittest.main()
