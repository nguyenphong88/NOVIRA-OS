# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

import provenance as p


class Provenance(unittest.TestCase):
    def test_multiarch_and_version_drift(self):
        result = p.compare(b'libfcitx5core7:amd64 5.1+caramos1\nlibfcitx5core7:i386 5.1\n',
                           b'libfcitx5core7:amd64 5.2\r\nfastfetch 2.71\r\n')
        self.assertEqual(result['changed'], {'libfcitx5core7:amd64': ['5.1+caramos1', '5.2']})
        self.assertEqual(result['live_only'], ['libfcitx5core7:i386'])
        self.assertEqual(result['installed_only'], ['fastfetch'])
        self.assertEqual(len(result['review']), 3)
        self.assertFalse(result['exact_r4_inputs'])

    def test_markers_not_origins(self):
        live = b'boot-sav 4ppa2075\nprinter-driver-pnm2ppa 1.13\napparmor 4.0\n'
        installed = b'fcitx5-lotus 7.1.0-1\ncaramos-ota 1.5-0caramos1\nnewpkg 1:2~ppa1\n'
        result = p.compare(live + installed, installed)
        review = result['review']
        self.assertEqual(len(review), 4)
        self.assertIsNone(review['boot-sav']['installed'])
        self.assertEqual(review['newpkg']['reason'], 'version-marker')
        self.assertEqual(review['fcitx5-lotus']['reason'], 'separate-lotus-hook')
        self.assertEqual(review['caramos-ota']['reason'], 'local-bootstrap-recipe')
        self.assertEqual(result['archive_origin'], 'UNVERIFIED')
        self.assertEqual(result['upgrade_candidates'], 'UNVERIFIED')

    def test_reject_incomplete_or_duplicate(self):
        for data in (b'', b'pkg', b'pkg 1 2', b'pkg 1\npkg 2', b'pkg \xff'):
            with self.assertRaises(ValueError):
                p.inventory(data)


if __name__ == '__main__':
    unittest.main()
