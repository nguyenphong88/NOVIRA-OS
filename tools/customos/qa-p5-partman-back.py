"""Offline branch probes against the pinned Preview 5 installer, without disk access.

Supply copies of ubi-partman.py and gtk_ui.py in artifacts/qa as below.
These probes do not exercise actual GTK signals, debconf, or the partitioner.
"""
import ast
import hashlib
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, call


def methods(filename, digest, cls):
    data = (Path(__file__).resolve().parents[2] / 'artifacts/qa' / filename).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Unreviewed installer source: {filename}')
    node = next(n for n in ast.parse(data).body if isinstance(n, ast.ClassDef) and n.name == cls)
    return {n.name: n for n in node.body if isinstance(n, ast.FunctionDef)}


def probe(node, **fixtures):
    namespace = {'__builtins__': {'hasattr': hasattr, 'len': len}, **fixtures}
    exec(compile(ast.Module([node], []), '<pinned-installer>', 'exec'), namespace)
    return namespace[node.name]


PARTMAN = ('p5-ubi-partman.py', '8ebc21fbfc1f7221c3c0bceb7f834dc2b5873f167ff06f2a40ee5be180cbe51c')
GTK = ('p5-gtk-ui.py', '569f652f042fd212989be7858fcfaa7b202afbf04e2fbbe5a67d0d22a28b48bc')


class BackTests(unittest.TestCase):
    def setUp(self):
        self.page = methods(*PARTMAN, 'PageGtk')
        self.ui = Mock(current_page='ask', page_ask='ask', page_auto='auto',
                       page_crypto='crypto', page_bitlocker='bitlocker',
                       extra_options={'use_device': ('erase', {'disk1': (), 'disk2': ()}),
                                      'manual': 'manual', 'biggest_free': ('free',)})
        self.select('use_device')
        self.ui.recovery_key_location.get_text.return_value = ''
        self.ui.should_show_bitlocker_page.return_value = False

    def select(self, option):
        for name in ('use_device', 'resize_use_free', 'custom_partitioning', 'use_crypto',
                     'use_zfs', 'use_lvm', 'reuse_partition', 'replace_partition'):
            getattr(self.ui, name).get_active.return_value = name == option

    def test_drive_page_back_and_change_method(self):
        wizard = methods(*GTK, 'Wizard')
        ui = self.ui
        w = Mock(allowed_change_step=True, allowed_go_backward=True, allowed_go_forward=True,
                 pages=[SimpleNamespace(ui=ui)], pagesindex=0)
        for name in ('allow_change_step', 'allow_go_forward'):
            setattr(w, name, probe(wizard[name]).__get__(w))
        ui.controller.allow_go_forward = w.allow_go_forward
        for name in ('plugin_on_next_clicked', 'plugin_on_back_clicked'):
            setattr(ui, name, probe(self.page[name]).__get__(ui))
        probe(wizard['on_next_clicked'])(w, None)
        self.assertEqual(ui.current_page, 'auto')
        w.allow_go_forward(False)
        probe(wizard['on_back_clicked'])(w, None)
        self.assertEqual(ui.current_page, 'ask')
        self.assertFalse(ui.plugin_is_install)
        self.assertTrue(w.allowed_go_forward and w.allowed_change_step)
        w.next.set_sensitive.assert_called_with(True)
        for option, expected in [('custom_partitioning', 'manual'), ('resize_use_free', 'free')]:
            self.select(option)
            self.assertEqual(probe(self.page['get_autopartition_choice'])(ui)[0], expected)
        ui.controller.switch_to_install_interface.assert_not_called()

    def test_one_disk_skips_second_page(self):
        del self.ui.extra_options['use_device'][1]['disk2']
        self.assertFalse(probe(self.page['plugin_on_next_clicked'])(self.ui))
        self.ui.controller.switch_to_install_interface.assert_called_once()

    def test_confirmation_back_requests_undo_on_fake_disks(self):
        # Run only the named question branch. No backend imports or real devices.
        run = methods(*PARTMAN, 'Page')['run']
        branch = next(n for n in ast.walk(run) if isinstance(n, ast.If)
                      and ast.unparse(n.test) == "question.startswith('partman/confirm')")
        run.body = branch.body
        backend = Mock(ui=SimpleNamespace(), succeeded=False, done=False)
        backend.frontend.question_dialog.return_value = 'ubiquity/text/go_back'
        server = Mock()
        server.disks.return_value = ['disk1', 'disk2']
        files = Mock()
        handler = probe(run, misc=SimpleNamespace(raised_privileges=nullcontext),
                        parted_server=SimpleNamespace(PartedServer=lambda: server), osextras=files)
        self.assertTrue(handler(backend, 'high', 'partman/confirm'))
        backend.preseed.assert_called_once_with('partman/confirm', 'false', seen=False)
        self.assertFalse(backend.succeeded or backend.done)
        self.assertEqual(server.select_disk.call_args_list, [call('disk1'), call('disk2')])
        self.assertEqual(server.open_dialog.call_args_list, [call('UNDO'), call('UNDO')])
        files.unlink_force.assert_called_once_with('/var/lib/partman/initial_auto')


if __name__ == '__main__':
    unittest.main()
