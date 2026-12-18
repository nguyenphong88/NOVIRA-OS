import os
from pathlib import Path
import runpy
import unittest

ns = runpy.run_path(str(Path(__file__).parents[1] / 'display_policy.py'))
recommend = ns['recommended']


class Displays(unittest.TestCase):
    def test_logical_density(self):
        self.assertEqual(recommend(1920,1080,310,174,1), 1.25)
        self.assertEqual(recommend(1920,1080,530,298,1), 1)
        self.assertEqual(recommend(1366,768,260,146,1), 1)
        self.assertEqual(recommend(3840,2160,520,293,1), 1.5)
        self.assertIsNone(recommend(1920,1080,0,0,1))
        self.assertIsNone(recommend(1920,1080,310,174,2))
        self.assertIsNone(recommend(1920,1080,110,510,1))


@unittest.skipUnless(os.environ.get('GSETTINGS_BACKEND') == 'memory' and
                     os.environ.get('GSETTINGS_SCHEMA_DIR'), 'isolated GSettings required')
class ProfileTests(unittest.TestCase):
    def setUp(self):
        from gi.repository import Gio, GLib
        self.s = Gio.Settings.new
        self.v = GLib.Variant
        self.interface = self.s(ns['INTERFACE'])
        self.prefs = self.s(ns['PREFS'])
        self.shell = self.s(ns['SHELL'])
        self.nemo = self.s(ns['NEMO'])
        for obj in (self.interface,self.prefs,self.shell,self.nemo,self.s('org.cinnamon.muffin')):
            for key in obj.props.settings_schema.list_keys():
                obj.reset(key)
        self.shell.set_strv('panels-enabled',['1:0:bottom'])
        self.s('org.cinnamon.muffin').set_strv('experimental-features', [])

    def test_existing_override(self):
        self.interface.set_double('text-scaling-factor',1.4)
        self.assertEqual(ns['scale_display'](self.s,self.v,detected=1.25),'manual')
        self.assertAlmostEqual(self.interface.get_double('text-scaling-factor'),1.4)

    def test_manual_and_auto(self):
        self.shell.set_strv('panels-height',['1:40'])
        # Installed Cinnamon explicitly writes 1:40 before NOVIRA's first run.
        ns['scale_display'](self.s,self.v,detected=1.25)
        self.assertEqual(self.shell.get_strv('panels-height'),['1:50'])
        ns['scale_display'](self.s,self.v,'100')
        ns['scale_display'](self.s,self.v,detected=1.5)
        self.assertEqual(self.interface.get_double('text-scaling-factor'),1)
        self.assertEqual(self.shell.get_strv('panels-height'),['1:40'])
        self.shell.set_strv('panels-height',['1:47'])
        ns['scale_display'](self.s,self.v,'auto',1.25)
        self.assertEqual(self.shell.get_strv('panels-height'),['1:47'])

    def test_avoid_double_scale(self):
        self.s('org.cinnamon.muffin').set_strv('experimental-features',['x11-randr-fractional-scaling'])
        ns['scale_display'](self.s,self.v,detected=1.5)
        self.assertIsNone(self.interface.get_user_value('text-scaling-factor'))

    def test_lite_preserves_edits(self):
        self.nemo.set_string('show-image-thumbnails','never')
        self.nemo.set_int('thumbnail-threads',4)
        ns['lite_mode'](self.s,self.v,True)
        self.assertFalse(self.shell.get_boolean('desktop-effects'))
        self.assertEqual(self.nemo.get_int('thumbnail-threads'),1)
        self.assertEqual(self.nemo.get_string('show-image-thumbnails'),'never')
        self.nemo.set_uint64('thumbnail-limit',1000000)
        ns['lite_mode'](self.s,self.v,False)
        self.assertEqual(self.nemo.get_uint64('thumbnail-limit'),1000000)
        self.assertEqual(self.nemo.get_int('thumbnail-threads'),4)
        self.assertIsNone(self.shell.get_user_value('desktop-effects'))


if __name__ == '__main__':
    unittest.main()
