"""Run with python -B tools/customos/test_efi_identity.py."""
from pathlib import Path
import runpy
import unittest

check = runpy.run_path(str(Path(__file__).with_name('qa-efi-identity.py')))['check']
CONFIG = dict(boot='installed', firmware='uefi', bootIsoAttached=False, directKernelDebug=False)
LOG = r'BdsDxe: starting Boot0004 "NOVIRA" from HD(1,GPT,dummy,0x800,0x100000)/\EFI\novira\shimx64.efi'


class IdentityTests(unittest.TestCase):
    def test_both_fields_required(self):
        for label, loader in ((True, True), (True, False), (False, True), (False, False)):
            serial = LOG if label else LOG.replace('NOVIRA', 'CaramOS')
            if not loader:
                serial = serial.replace('novira', 'caramos')
            result = check(CONFIG, serial, 'NOVIRA')
            self.assertEqual((result['label_matches'], result['loader_matches']), (label, loader))

    def test_missing_or_ambiguous_launch(self):
        for serial in ('', LOG + '\n' + LOG, LOG.replace('starting', 'loading')):
            with self.assertRaises(ValueError):
                check(CONFIG, serial, 'NOVIRA')

    def test_non_disk_boot_is_inconclusive(self):
        for override in (dict(boot='live'), dict(bootIsoAttached=True), dict(firmware='bios'),
                         dict(reviewMedia='qa.iso'), dict(directKernelDebug=True)):
            with self.assertRaises(ValueError):
                check({**CONFIG, **override}, LOG, 'NOVIRA')


if __name__ == '__main__':
    unittest.main()
