import unittest
from unittest.mock import patch

import bridge


class LibrarySelection(unittest.TestCase):
    def test_exact_selection_does_not_execute(self):
        for item in bridge.CATALOG:
            with patch.object(bridge, 'snapshot', return_value=('EXE', 'x86', item.sha256)), \
                    patch.object(bridge, 'execute') as execute:
                self.assertEqual(bridge.verify_library(item, None, None), item.sha256)
                with self.assertRaises(ValueError):
                    other = next(r for r in bridge.CATALOG if r != item)
                    bridge.verify_library(other, None, None)
                execute.assert_not_called()

    def test_unapproved_or_wrong_format(self):
        item = bridge.CATALOG[0]
        for result in [('MSI', '?', item.sha256), ('EXE', 'x86', '0' * 64)]:
            with patch.object(bridge, 'snapshot', return_value=result):
                with self.assertRaises(ValueError):
                    bridge.verify_library(item, None, None)
