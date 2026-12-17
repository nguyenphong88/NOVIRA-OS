"""Offline regression tests for NOVIRA branding after Preview 9."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import apply_boot
import check_media
import stage_efi as efi
import stage_mint_ui as mint

BRAND = dict(product_name='NOVIRA', display_version='0.1 Preview')
PAIR = 'username=caram hostname=caram'
CONFIG = ''.join(f'  {cmd} boot=casper uuid=a {PAIR} {extra} --\n'
                 for cmd, extra in (('linux', 'quiet splash'), ('linux', 'nomodeset'),
                                    ('append', 'only-ubiquity')))


def digest(data):
    return hashlib.sha256(data).hexdigest()


class BrandingTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        fixture = {
            efi.GRUB: b'GRUB_DISTRIBUTOR="CaramOS"\nGRUB_TIMEOUT=0\n',
            efi.MINT: b'# default\nGRUB_DISTRIBUTOR="CaramOS"\n',
            efi.FETCH: b'#!/bin/sh\necho old\n',
            efi.ISSUE: b'CaramOS test\n',
        }
        pins = patch.object(efi, 'PINS', {k: digest(v) for k, v in fixture.items()})
        pins.start()
        self.addCleanup(pins.stop)
        for name, data in {**fixture, efi.MENU: b'GRUB_DISTRIBUTOR=NOVIRA\n',
                           'etc/hostname': b'caramos\n', 'etc/hosts': b''}.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    def test_staging_twice_and_check_only(self):
        with self.assertRaises(ValueError):
            efi.stage(self.root, BRAND, check=True, live=True)
        self.assertEqual(efi.stage(self.root, BRAND, live=True), 5)
        self.assertEqual(efi.stage(self.root, BRAND, live=True, check=True), 0)
        self.assertEqual((self.root / efi.ISSUE).read_bytes(), b'NOVIRA 0.1 Preview\n')
        self.assertEqual((self.root / 'etc/hostname').read_bytes(), b'novira\n')
        self.assertIn(b'--off "$@"', (self.root / efi.FETCH).read_bytes())
        for name in (efi.GRUB, efi.MINT):
            self.assertIn(b'GRUB_DISTRIBUTOR="NOVIRA"', (self.root / name).read_bytes())

    def test_no_partial_patch_on_drift(self):
        (self.root / efi.ISSUE).write_bytes(b'personal\n')
        with self.assertRaises(ValueError):
            efi.stage(self.root, BRAND, live=True)
        self.assertIn(b'CaramOS', (self.root / efi.GRUB).read_bytes())
        self.assertEqual((self.root / 'etc/hostname').read_bytes(), b'caramos\n')

    def test_reject_mismatched_menu_and_reserved_loader(self):
        for name in ('BOOT', 'Microsoft', 'ubuntu', '../NOVIRA', 'NOVIRA\n', 'Another'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                efi.stage(self.root, dict(BRAND, product_name=name))

    def test_preserve_installed_hostname(self):
        path = self.root / 'etc/hostname'
        path.write_bytes(b'qa-office\n')
        with self.assertRaises(ValueError):
            efi.stage(self.root, BRAND, live=True)
        self.assertEqual(efi.stage(self.root, BRAND), 4)
        self.assertEqual(path.read_bytes(), b'qa-office\n')

    def test_read_only_media_gate_requires_both_menus(self):
        efi.stage(self.root, BRAND, live=True)
        iso = self.root / 'iso'
        old = CONFIG.encode()
        new = old.replace(PAIR.encode(), b'username=novira hostname=novira')
        for name in apply_boot.LIVE_CONFIGS:
            path = iso / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(new)
        with patch.object(check_media, 'RESTORED', {efi.MINT: digest((self.root / efi.MINT).read_bytes())}):
            check_media.check(iso, self.root, BRAND)
            path.write_bytes(old)
            with self.assertRaises(ValueError):
                check_media.check(iso, self.root, BRAND)
            self.assertEqual(path.read_bytes(), old)

    def test_only_recognized_casper_pair(self):
        result = apply_boot.live_identity(CONFIG, 'NOVIRA')
        self.assertEqual(result, CONFIG.replace(PAIR, 'username=novira hostname=novira'))
        self.assertEqual(result, apply_boot.live_identity(result, 'NOVIRA'))
        for change in (CONFIG + CONFIG, CONFIG.replace(PAIR, 'username=user hostname=pc'),
                       CONFIG.replace(PAIR, PAIR + ' username=root'), CONFIG.replace(PAIR, '')):
            with self.assertRaises(ValueError):
                apply_boot.live_identity(change, 'NOVIRA')

    def test_restore_only_pinned_mint_sources(self):
        path = self.root / 'test.py'
        ui = self.root / 'test.ui'
        path.write_bytes(b'origin = "CaramOS"')
        ui.write_bytes(b'<ui>edited</ui>')
        with patch.object(mint, 'RESTORED', {'test.py': digest(b'origin = "Linux Mint"'),
                                            'test.ui': digest(b'<ui>Linux Mint</ui>')}):
            with self.assertRaises(ValueError):
                mint.stage(self.root)
            self.assertIn(b'CaramOS', path.read_bytes())
            ui.write_bytes(b'<ui>CaramOS</ui>')
            self.assertEqual(mint.stage(self.root), 2)
            self.assertEqual(mint.stage(self.root), 0)


if __name__ == '__main__':
    unittest.main()
