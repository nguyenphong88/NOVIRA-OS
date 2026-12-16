import configparser
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import greeter


SOURCE = """[Greeter]
background=/usr/share/backgrounds/caramos/default.png
draw-user-backgrounds=false
theme-name=Cinnamon-Delight
show-a11y=true
"""


class LoginAppearance(unittest.TestCase):
    def test_cached_defaults_and_photo(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            cfg = root / 'etc/lightdm/slick-greeter.conf'
            cfg.parent.mkdir(parents=True)
            original = greeter.configure(SOURCE).encode()
            cfg.write_bytes(original)
            greeter.stage(root)
            self.assertEqual(cfg.read_bytes(), original)
            photo = root / greeter.SCENERY.lstrip('/')
            photo.parent.mkdir(parents=True)
            photo.write_bytes(b'fixture')
            manifest = root / 'desktop/landscapes.sha256'
            manifest.parent.mkdir()
            manifest.write_text(hashlib.sha256(b'fixture').hexdigest() + '  Ha-Long.png\n')
            with patch.object(greeter, '__file__', str(root / 'branding/greeter.py')), \
                    patch.object(greeter, 'PREVIEW8_CONFIG', hashlib.sha256(original).hexdigest()):
                greeter.stage(root)
                greeter.stage(root)
                self.assertEqual(cfg.read_bytes(), greeter.configure(SOURCE, True).encode())
                cfg.write_bytes(original + b'# site override\n')
                with self.assertRaises(ValueError):
                    greeter.stage(root)
                cfg.write_bytes(original)
                photo.write_bytes(b'wrong')
                with self.assertRaises(ValueError):
                    greeter.stage(root)
                self.assertEqual(cfg.read_bytes(), original)

    def test_layout(self):
        for landscapes, path in [(True, greeter.SCENERY), (False, greeter.FALLBACK)]:
            cfg = configparser.ConfigParser()
            cfg.read_string(greeter.configure(SOURCE, landscapes))
            self.assertEqual(cfg.sections(), ['Greeter'])
            self.assertEqual(dict(cfg['Greeter']), {
                'background': path, 'content-align': 'center', 'show-hostname': 'false',
                'draw-grid': 'false', 'draw-user-backgrounds': 'false',
                'theme-name': 'Cinnamon-Delight', 'show-a11y': 'true'})

    def test_stop_on_drift(self):
        for source in [SOURCE.replace('/usr/share/', '/home/'), SOURCE + 'content-align=left\n',
                       SOURCE.replace('false', 'true'), SOURCE + '[Seat:*]\nautologin-user=qa\n']:
            with self.assertRaises(ValueError):
                greeter.configure(source)
