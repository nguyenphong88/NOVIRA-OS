import unittest
from urllib.parse import urlsplit

import runtime_catalog as catalog


class RuntimeCatalogTests(unittest.TestCase):
    def test_pinned_identity(self):
        self.assertEqual({item.id for item in catalog.RUNTIMES},
                         {'vc14-x86', 'vc14-x64', 'directx-jun2010', 'net48', 'net35sp1'})
        self.assertEqual(len(catalog.RUNTIMES), 5)
        for item in catalog.RUNTIMES:
            with self.subTest(runtime=item.id):
                self.assertRegex(item.sha256, r'^[a-f0-9]{64}$')
                self.assertIs(catalog.identify_runtime(item.sha256), item)
                self.assertRegex(item.filename, r'^[A-Za-z0-9_.-]+\.exe$')
                url = urlsplit(item.url)
                self.assertEqual(url.scheme, 'https')
                self.assertIn(url.netloc, ('www.microsoft.com', 'learn.microsoft.com',
                                            'dotnet.microsoft.com', 'aka.ms', 'go.microsoft.com',
                                            'download.microsoft.com', 'download.visualstudio.microsoft.com'))
                self.assertTrue(item.caution)

    def test_execution_policy(self):
        approved = {item.sha256: item.architecture for item in catalog.RUNTIMES if item.executable}
        self.assertEqual(approved, {
            '067b997e8e2d444eda6f5adce816fcab23154192c4c04f8eebb24b01a757f4bf': 'x86',
            '7aca0477c32519e54d888102ecf02495c8c05f83d61858a73bf75958ddc29835': 'x64',
        })

    def test_reject_unknown_or_filename_only(self):
        first = catalog.RUNTIMES[0]
        for value in ('', '0' * 64, first.filename, first.sha256[:-1], first.sha256 + '\n'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                catalog.identify_runtime(value)
