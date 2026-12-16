import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import bridge


class LibrarySelection(unittest.TestCase):
    def test_retained_prefix_requires_consent_ready_and_executable_pin(self):
        prefix = Path('app') / ('a' * 64)
        for item in bridge.CATALOG:
            for accepted in (False, True):
                dialog = Mock(return_value=accepted)
                with patch.object(bridge, 'runtime_picker', return_value=item), \
                        patch.object(bridge, 'choose_file', return_value=Path('local.exe')), \
                        patch.object(bridge, 'snapshot', return_value=('EXE', 'x86', item.sha256)), \
                        patch.object(bridge, 'private_authority'), \
                        patch.object(bridge, 'prepare_prefix', return_value=prefix) as prepare, \
                        patch.object(bridge, 'ready', return_value=True) as ready, \
                        patch.object(bridge, 'execute') as run:
                    args = (None, prefix, 'Test', Path('home'), 1, ':0', 'auth', dialog)
                    bridge.library_for_prefix(*args)
                    if not accepted or not item.executable:
                        prepare.assert_not_called()
                        run.assert_not_called()
                        continue
                    prepare.assert_called_once_with(Path('home'), prefix.name, 1, create=False)
                    command = run.call_args.args[0]
                    self.assertEqual(command[command.index('--bind') + 1], str(prefix))
                    self.assertIn('--unshare-all', command)
                    self.assertIn(item.sha256, dialog.call_args.args[0])
                    ready.return_value = False
                    with self.assertRaises(ValueError):
                        bridge.library_for_prefix(*args)
                    run.assert_called_once()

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
