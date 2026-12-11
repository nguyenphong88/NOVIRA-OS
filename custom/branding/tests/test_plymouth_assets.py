"""Plymouth export contracts; actual SVG/Plymouth rendering belongs to VM QA."""
import configparser
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from PIL import Image

BASE=Path(__file__).parents[1]
sys.path.insert(0,str(BASE))
spec=importlib.util.spec_from_file_location('plymouth_assets',BASE/'plymouth_assets.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
BRAND=json.loads((BASE/'brand.json').read_text(encoding='utf-8'))


class PlymouthAssetTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.calls=[]

    def renderer(self,svg,path,width,height):
        self.calls.append((path.name,ET.fromstring(svg),width,height))
        # Deliberately an export double; this is not a graphics acceptance test.
        Image.new('RGBA',(width,height)).save(path)

    def test_finite_export_and_independent_static_theme(self):
        manifest=m.export(self.root,BRAND,self.renderer)
        destination=self.root/m.THEME
        self.assertEqual(len(self.calls),366)
        self.assertEqual(len(list(destination.glob('*.png'))),365)
        self.assertEqual(len(list((self.root/m.STATIC_THEME).glob('*.png'))),1)
        self.assertEqual(len(list(destination.glob('*.svg'))),7)
        for name,tree,w,h in self.calls:
            self.assertFalse(any(node.get('href') or node.get('{http://www.w3.org/1999/xlink}href') for node in tree.iter()))
        self.assertEqual(manifest['status'],'VM_VALIDATION_REQUIRED')
        self.assertFalse(manifest['animation']['wall_clock_timing_measured'])
        self.assertEqual(manifest['animation']['modes'],['boot','shutdown'])
        self.assertLess(manifest['estimated_source_rgba_bytes'],85*1024*1024)
        config=configparser.ConfigParser()
        config.read(self.root/m.STATIC_THEME/'novira-static.plymouth')
        self.assertEqual(config['Plymouth Theme']['ModuleName'],'two-step')
        self.assertEqual(config['two-step']['ImageDir'],'/'+m.STATIC_THEME.as_posix())
        self.assertNotIn('script',config)
        self.assertEqual(json.loads((destination/'validation.json').read_text()),manifest)

    def test_canonical_rotation_and_bounded_color_caches(self):
        code=m.script(BRAND)
        self.assertEqual(code.count('.Rotate('),3)
        for expected in ('global.drum_base.Rotate(local.angle)',
                         'global.rim_0_base.Rotate(-local.angle)',
                         'global.rim_1_base.Rotate(-local.angle)'):
            self.assertIn(expected,code)
        self.assertNotIn('GetTime(',code)
        self.assertNotIn('SetQuitFunction',code)
        self.assertNotIn('ShowEndAnimation',code)
        self.assertIn('Plymouth.SetRefreshRate(25)',code)
        self.assertIn('(global.frame+1)%180',code)
        self.assertEqual(m.LOOP_SECONDS,7.2)
        self.assertEqual(360/m.FRAMES,2)
        static=m.script(BRAND,False)
        self.assertNotIn('.Rotate(',static)
        self.assertNotIn('SetRefreshFunction',static)
        self.assertNotIn('local.i<180',static)

    def test_password_question_and_message_callbacks(self):
        for animated in (False,True):
            code=m.script(BRAND,animated)
            for callback in ('SetDisplayPasswordFunction','SetDisplayQuestionFunction',
                             'SetDisplayNormalFunction','SetDisplayMessageFunction'):
                self.assertIn('Plymouth.'+callback+'(',code)
            self.assertIn('local.mask += "*"',code)
            self.assertIn('local.i<24',code)
            self.assertNotIn('SetKeyboardInputFunction',code)
            self.assertNotIn('System(',code)

    def test_existing_export_and_invalid_raster_refused(self):
        m.export(self.root,BRAND,self.renderer)
        with self.assertRaisesRegex(ValueError,'overwrite'):m.export(self.root,BRAND,self.renderer)
        with tempfile.TemporaryDirectory() as temp:
            def opaque(svg,path,width,height):Image.new('RGB',(width,height)).save(path)
            with self.assertRaisesRegex(ValueError,'transparent PNG'):
                m.export(Path(temp),BRAND,opaque)

    def test_invalid_brand_rejected_before_creating_output(self):
        invalid={**BRAND,'palette':{**BRAND['palette'],'primary':'bad color'}}
        with self.assertRaises(ValueError):m.export(self.root,invalid,self.renderer)
        self.assertFalse(list(self.root.iterdir()))
        self.assertFalse(self.calls)
        with self.assertRaises(ValueError):m.theme_file({**BRAND,'product_name':'bad\nname'})


if __name__=='__main__':unittest.main()
