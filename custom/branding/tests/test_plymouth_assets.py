import configparser
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from PIL import Image

BASE = Path(__file__).parents[1]
sys.path.insert(0, str(BASE))
spec = importlib.util.spec_from_file_location('plymouth_assets', BASE / 'plymouth_assets.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
BRAND = {'product_name': 'NOVIRA', 'brand_credit': 'A project by Dong Duong Tech',
         'palette': {'primary': '#102b4e', 'accent': '#35c4d8', 'paper': '#f3f8fc', 'bronze': '#c99b52'}}


class PlymouthAssetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.calls = []

    def renderer(self, svg, path, width, height):
        # Export-contract double only. Actual SVG rasterization/UI needs VM QA.
        self.calls.append((ET.fromstring(svg), width, height))
        Image.new('RGBA', (width, height), (0, 0, 0, 0)).save(path)

    def test_finite_source_layer_export_and_static_descriptor(self):
        manifest = m.export(self.root, BRAND, self.renderer)
        self.assertEqual(len(self.calls), 4)
        destination = self.root / m.THEME
        self.assertEqual(len(list(destination.glob('*.png'))), 4)
        self.assertEqual(len(list(destination.glob('*.svg'))), 4)
        expected = [('drum-rotor', 'technology-halo'), ('technology-halo', 'drum-rotor'),
                    ('wordmark', 'drum-rotor'), ('brand-credit', 'drum-rotor')]
        for (tree, width, height), (present, absent) in zip(self.calls, expected):
            ids = {node.get('id') for node in tree.iter()}
            self.assertIn(present, ids)
            self.assertNotIn(absent, ids)
            self.assertFalse(any(node.get('href') or node.get('{http://www.w3.org/1999/xlink}href')
                                 for node in tree.iter()))
        self.assertEqual(manifest['status'], 'VM_VALIDATION_REQUIRED')
        self.assertFalse(manifest['animation']['wall_clock_timing_measured'])
        self.assertEqual(manifest['animation']['modes'], ['boot', 'shutdown'])
        self.assertLess(manifest['estimated_source_rgba_bytes'], 1024*1024)
        config = configparser.ConfigParser()
        config.read(self.root / m.STATIC_THEME / 'novira-static.plymouth')
        self.assertEqual(config['script']['ImageDir'], '/' + m.THEME.as_posix())
        self.assertEqual(config['Plymouth Theme']['ModuleName'], 'script')
        self.assertEqual(json.loads((destination/'validation.json').read_text()), manifest)

    def test_only_canonical_drum_rotates_without_resampling_accumulation(self):
        script = m.script(BRAND)
        self.assertEqual(script.count('.Rotate('), 1)
        self.assertIn('global.drum_base.Rotate(local.angle)', script)
        self.assertNotIn('GetTime(', script)
        self.assertNotIn('SetQuitFunction', script)
        self.assertNotIn('ShowEndAnimation', script)
        self.assertIn('Plymouth.SetRefreshRate(25)', script)
        self.assertIn('(global.frame+1)%120', script)
        self.assertIn('global.frame*2*Math.Pi/120', script)
        # Every transition is the same clockwise step, including the seam.
        angles = [i*360/m.FRAMES for i in range(m.FRAMES)]
        deltas = [(angles[(i+1)%m.FRAMES]-angles[i])%360 for i in range(m.FRAMES)]
        self.assertEqual(set(deltas), {3})
        self.assertEqual(m.LOOP_SECONDS, 4.8)
        self.assertIn('(Window.GetWidth()-image.GetWidth())/2', script)
        self.assertIn('Window.GetHeight()*0.38-image.GetHeight()/2', script)
        static = m.script(BRAND, animated=False)
        self.assertNotIn('.Rotate(', static)
        self.assertNotIn('SetRefreshFunction', static)

    def test_prompt_and_message_callbacks_remain_in_both_variants(self):
        for animated in (False, True):
            with self.subTest(animated=animated):
                script = m.script(BRAND, animated)
                for callback in ('SetDisplayPasswordFunction', 'SetDisplayQuestionFunction',
                                 'SetDisplayNormalFunction', 'SetDisplayMessageFunction'):
                    self.assertIn('Plymouth.' + callback + '(', script)
                self.assertIn('local.mask += "*"', script)
                self.assertIn('local.i<24', script)
                self.assertNotIn('SetKeyboardInputFunction', script)
                self.assertNotIn('System(', script)

    def test_existing_export_and_invalid_raster_refused(self):
        m.export(self.root, BRAND, self.renderer)
        with self.assertRaisesRegex(ValueError, 'overwrite'):
            m.export(self.root, BRAND, self.renderer)
        with tempfile.TemporaryDirectory() as temp:
            def opaque(svg, path, width, height):
                Image.new('RGB', (width, height)).save(path)
            with self.assertRaisesRegex(ValueError, 'transparent PNG'):
                m.export(Path(temp), BRAND, opaque)

    def test_invalid_brand_rejected_before_rendering(self):
        invalid = {**BRAND, 'palette': {**BRAND['palette'], 'primary': 'bad color'}}
        with self.assertRaises(ValueError):
            m.export(self.root, invalid, self.renderer)
        self.assertFalse(list(self.root.iterdir()))
        self.assertFalse(self.calls)


if __name__ == '__main__':
    unittest.main()
