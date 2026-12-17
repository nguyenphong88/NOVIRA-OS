# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise both menu layouts from Preview 10 R2 without opening an ISO."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import apply_boot as boot


PAIR = 'username=caram hostname=caram'
LIVE = f'boot=casper uuid=abc {PAIR}'
FLAGS = 'oem-config/enable=true only-ubiquity'
GRUB, BIOS = boot.LIVE_CONFIGS
KERNEL = 'linux\t/casper/vmlinuz'
INITRD = 'initrd\t/casper/initrd.lz'
TITLE = 'OEM install (for manufacturers)'
ENTRY = {
    GRUB: (f'menuentry "{TITLE}" {{\n\tset gfxpayload=keep\n'
           "\techo -e '\\n  Loading...'\n"
           f'\t{KERNEL}  {FLAGS} {LIVE} iso-scan/filename=${{iso_path}} quiet splash --\n'
           f'\t{INITRD}\n}}\n'),
    BIOS: (f'label oem\n\tmenu label {TITLE}\n\tlinux /casper/vmlinuz\n'
           f' append {FLAGS} {LIVE} initrd=/casper/initrd.lz quiet splash --\n'),
}
CONFIG = {
    GRUB: ('menuentry "Start NOVIRA" {\n'
           f'\t{KERNEL}  {LIVE} iso-scan/filename=${{iso_path}} quiet splash --\n\t{INITRD}\n}}\n'
           'menuentry "NOVIRA (compatibility mode)" {\n'
           f'\t{KERNEL}  {LIVE} iso-scan/filename=${{iso_path}} nomodeset --\n\t{INITRD}\n}}\n'
           + ENTRY[GRUB] + "grub_platform\nmenuentry 'UEFI Firmware Settings' {\n fwsetup\n}\n"),
    BIOS: ('label live\n menu default\n kernel /casper/vmlinuz\n'
           f' append {LIVE} initrd=/casper/initrd.lz quiet splash --\n\n'
           'label compat\n linux /casper/vmlinuz\n'
           f' append {LIVE} initrd=/casper/initrd.lz nomodeset --\n\n'
           + ENTRY[BIOS] + '\nlabel hdt\n kernel hdt.c32\nlabel local\n APPEND hd0\n'),
}


class MenuTests(unittest.TestCase):
    def test_only_oem_omitted_and_identity_check_idempotent(self):
        for name, original in CONFIG.items():
            with self.subTest(name=name):
                result = boot.hide_oem_entry(original, name)
                self.assertEqual(result, original.replace(ENTRY[name], boot.PUBLIC_MENU + '\n'))
                self.assertEqual(result, boot.hide_oem_entry(result, name))
                self.assertEqual(2, result.count('boot=casper'))
                self.assertNotIn('oem', result.lower())
                new = boot.live_identity(result, 'NOVIRA')
                self.assertEqual(new, result.replace(PAIR, 'username=novira hostname=novira'))
                self.assertEqual(boot.live_identity(new, 'NOVIRA'), new)

    def test_review_layout_changes_instead_of_discarding_commands(self):
        for name, original in CONFIG.items():
            for drift in (
                original.replace(FLAGS, 'only-ubiquity'),
                original.replace(TITLE, 'Special setup'),
                original.replace('nomodeset', 'quiet'),
                original.replace(ENTRY[name], ''),
                original + ENTRY[name],
                original.replace(FLAGS, FLAGS + ' extra-option'),
                original.replace(TITLE, TITLE + '\nnew_command'),
                original + 'label oem\n',
            ):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    boot.hide_oem_entry(drift, name)
            with self.assertRaises(ValueError):
                boot.live_identity(original.replace(ENTRY[name], ''), 'NOVIRA')

    def test_both_menus_opt_in_and_check_extra_configs_before_writing(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            tree, assets = base / 'iso', base / 'assets'
            assets.mkdir()
            for name, content in {
                **CONFIG,
                'boot/grub/loopback.cfg': 'source /boot/grub/grub.cfg\n',
                'boot/grub/live-theme/theme.txt': 'NOVIRA',
                'boot/grub/live-theme/background.png': 'png',
                'boot/grub/splash.png': 'png',
                'isolinux/splash.png': 'png',
            }.items():
                path = tree / name
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_bytes(content.encode())
            for name in ('boot-background.png', 'boot-bios.png'):
                (assets / name).write_bytes(b'png')
            brand = {'product_name': 'NOVIRA', 'display_version': '0.1 Preview'}
            prior = boot.plan(tree, assets, brand, novira_live=True)
            new = boot.plan(tree, assets, brand, novira_live=True, hide_oem=True)
            for name in CONFIG:
                self.assertIn(FLAGS.encode(), prior[name])
                self.assertEqual(2, new[name].count(b'username=novira hostname=novira'))
                boot.check_public_menu(new[name].decode())
                self.assertEqual((tree / name).read_bytes(), CONFIG[name].encode())
            self.assertNotIn('boot/grub/loopback.cfg', new)
            another = tree / 'boot/grub/x86_64-efi/grub.cfg'
            another.parent.mkdir()
            another.write_text(CONFIG[GRUB])
            with self.assertRaisesRegex(ValueError, 'unexpected installer'):
                boot.plan(tree, assets, brand, novira_live=True, hide_oem=True)


if __name__ == '__main__':
    unittest.main()
