"""Exercise package selection without running installers or using the network."""
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / 'src/artcraft_recipe.py'


class DownloadPins(unittest.TestCase):
    def load(self, name):
        with tempfile.TemporaryDirectory() as temp:
            recipe = Path(temp) / name
            recipe.write_bytes(SOURCE.read_bytes())
            return runpy.run_path(str(recipe))

    def test_fixed_recipes(self):
        for name, version in [('artcraft-launcher','0.20.9-1'), ('misterdownloadmanager','0.5.2')]:
            pin = self.load(name)
            self.assertEqual((pin['PACKAGE'],pin['VERSION'],pin['ARCH']), (name,version,'amd64'))
            self.assertTrue(pin['URL'].startswith('https://github.com/'))
            self.assertTrue(pin['URL'].endswith('linux-x86_64.deb'))
            with tempfile.TemporaryDirectory() as temp:
                deb = Path(temp)/'invalid.deb'
                deb.write_bytes(b'broken')
                with patch.object(pin['subprocess'], 'run') as run:
                    with self.assertRaisesRegex(RuntimeError, 'checksum'):
                        pin['verify'](deb)
                    run.assert_not_called()

    def test_unrecognized_recipe_is_rejected(self):
        with self.assertRaisesRegex(RuntimeError,'Unreviewed'):
            self.load('other-app')

    def test_reject_other_architecture_after_integrity_check(self):
        pin = self.load('misterdownloadmanager')
        with tempfile.TemporaryDirectory() as temp:
            deb = Path(temp)/'fixture.deb'
            deb.write_bytes(b'fixture')
            with patch.dict(pin['verify'].__globals__, SIZE=7, SHA256=pin['hashlib'].sha256(b'fixture').hexdigest(),
                            run=lambda args: {'Package':'misterdownloadmanager','Version':'0.5.2','Architecture':'arm64'}[args[-1]]):
                with self.assertRaisesRegex(RuntimeError, 'Architecture'):
                    pin['verify'](deb)
