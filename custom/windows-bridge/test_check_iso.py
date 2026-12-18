import unittest
from check_iso import BRIDGE, REQUIRED, P9_GRAPHICS, verify


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.full = ''.join(f'{pkg} 1\n' for pkg in sorted(REQUIRED - {BRIDGE})) + BRIDGE + ' 0.1~lab12.1\n'

    def test_installed(self):
        verify(self.full.replace('wine64 ', 'wine64:amd64 '), 'ubiquity\n', True)
        verify('wine 1\n', '', False)

    def test_wrong_runtime(self):
        for bad in ('wine32:amd64', 'wine32'):
            with self.assertRaises(ValueError):
                verify(self.full.replace('wine32:i386', bad), '', True)

    def test_installer(self):
        for bad in ('wine32', 'wine32:i386', 'wine64:amd64 1', BRIDGE):
            with self.assertRaises(ValueError):
                verify(self.full, bad, True)

    def test_lab_mismatch(self):
        with self.assertRaises(ValueError):
            verify(self.full.replace('lab12.1', 'lab9'), '', True)
        with self.assertRaises(ValueError):
            verify(self.full, '', False)

    def test_preview10(self):
        pkgs = dict(line.split() for line in self.full.splitlines())
        pkgs.update({key: '1' for key in P9_GRAPHICS})
        pkgs.update({key: '9.0~repack-4build3' for key in ('wine', 'wine64', 'wine32:i386')})
        pkgs.update({BRIDGE: '0.1~lab12.13', 'novira-device-manager': '0.1~lab1'})
        manifest = ''.join(f'{key} {value}\n' for key, value in pkgs.items())
        verify(manifest, '', True, preview10=True)
        for key in pkgs:
            with self.assertRaises(ValueError):
                verify(manifest, key, True, preview10=True)
        for wrong in ('lab12.4', 'lab12.11'):
            with self.assertRaises(ValueError):
                verify(manifest.replace('lab12.13', wrong), '', True, preview10=True)

        with self.assertRaises(ValueError):
            verify(manifest, '', True, preview9=True)

    def test_r3(self):
        from check_iso import R3_PINS
        pkgs = dict(line.split() for line in self.full.splitlines())
        pkgs.update({key: '1' for key in P9_GRAPHICS})
        pkgs.update({key: '9.0~repack-4build3' for key in ('wine', 'wine64', 'wine32:i386')})
        pkgs.update(R3_PINS)
        pkgs['novira-device-manager'] = '0.1~lab1'
        pkgs['mesa-vulkan-drivers:amd64'] = pkgs.pop('mesa-vulkan-drivers')
        manifest = ''.join(f'{key} {value}\n' for key, value in pkgs.items())
        verify(manifest, '', True, r3=True)
        from check_iso import R3B_PINS
        lab = manifest.replace('lab12.16', 'lab12.20') + 'novira-wine-zalo-lab ' + R3B_PINS['novira-wine-zalo-lab'] + '\n'
        verify(lab, '', True, r3b=True)
        from check_iso import R4_PINS
        current = dict(line.split() for line in lab.splitlines())
        current.update({k: v for k, v in R4_PINS.items() if k != 'mesa-vulkan-drivers'})
        r4 = ''.join(f'{name} {version}\n' for name, version in current.items())
        verify(r4, '', True, r4=True)
        r5 = r4.replace('0.1.8~dev1', '0.1.9~dev1') + 'novira-bridge-inventory 0.1~qa1\n'
        verify(r5, '', True, r5=True)
        for other, removal in ((r4, ''), (r5, 'novira-bridge-inventory'), (r5, 'customos-app-center-ui'),
                               (r5.replace('0.1.9~dev1', '0.1.8~dev1'), '')):
            with self.assertRaises(ValueError):
                verify(other, removal, True, r5=True)
        for key in R4_PINS:
            with self.assertRaises(ValueError):
                verify(r4, key, True, r4=True)
        for wrong in ('lab12.20', 'lab12.24'):
            with self.assertRaises(ValueError):
                verify(r4.replace('lab12.21', wrong), '', True, r4=True)
        with self.assertRaises(ValueError):
            verify(lab, '', True, r4=True)
        with self.assertRaises(ValueError):
            verify(lab, '', True, r3=True)
        with self.assertRaises(ValueError):
            verify(lab, 'novira-wine-zalo-lab', True, r3b=True)
        with self.assertRaises(ValueError):
            verify(manifest, '', True, r3b=True)
        for key in R3_PINS:
            with self.assertRaises(ValueError):
                verify(manifest, key, True, r3=True)
        for wrong in ('lab12.16', 'mesa-vulkan-drivers:i386', '0.1.11~dev1', '0.1.7~dev1'):
            with self.assertRaises(ValueError):
                verify(manifest.replace(wrong, 'other'), '', True, r3=True)
        with self.assertRaises(ValueError):
            verify(manifest, '', True, preview10=True)
        with self.assertRaises(ValueError):
            verify(manifest, '', True, preview9=True)
