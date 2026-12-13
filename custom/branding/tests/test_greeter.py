import configparser
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import greeter


SOURCE = """[Greeter]
background=/usr/share/backgrounds/caramos/default.png
draw-user-backgrounds=false
theme-name=Cinnamon-Delight
show-a11y=true
"""


class LoginAppearance(unittest.TestCase):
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
