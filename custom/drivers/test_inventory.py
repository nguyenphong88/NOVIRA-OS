import subprocess
import unittest
from unittest.mock import patch

import device_inventory as d


class Inventory(unittest.TestCase):
    def test_bound(self):
        self.assertEqual(d.status('virtio', '', self.fail), ('bound', 'virtio'))

    def test_missing_requires_lookup(self):
        self.assertEqual(d.status('', ''), ('unknown', ''))
        self.assertEqual(d.status('', 'pci:v1', lambda _: ()), ('missing', ''))
        self.assertEqual(d.status('', 'pci:v1', lambda _: ('virtio',)), ('available', 'virtio'))

    def test_alias_query(self):
        with patch.object(subprocess, 'run') as run:
            for value in ('', '--help', 'usb:v1 foo', 'pci:v1;id', 'pci:../bar'):
                self.assertIsNone(d.resolve(value))
            run.assert_not_called()
            run.return_value = subprocess.CompletedProcess([], 0, 'virtio\n', '')
            self.assertEqual(d.resolve('pci:v00001AF4'), ('virtio',))
            self.assertEqual(run.call_args.args[0], ['/usr/sbin/modprobe', '--resolve-alias', 'pci:v00001AF4'])
            run.side_effect = subprocess.TimeoutExpired([], 2)
            self.assertIsNone(d.resolve('usb:v15'))

    def test_group(self):
        self.assertEqual(d.group('pci', '0c0330'), 'usb')
        self.assertEqual(d.group('pci', '0300'), 'video')
        self.assertEqual(d.group('pci', '02'), 'net')
        self.assertEqual(d.group('usb', '03'), 'input')
        self.assertEqual(d.group('pci', 'ff'), 'other')
