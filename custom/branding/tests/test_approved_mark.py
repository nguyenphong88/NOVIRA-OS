"""Production approved identity checks, distinct from VM/Plymouth acceptance."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from PIL import ImageChops

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE))
import approved_mark as mark


class ApprovedMarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.brand=json.loads((BASE/'brand.json').read_text(encoding='utf-8'))

    def test_exact_approved_preview_pixels_at_reviewed_phases(self):
        # The frozen review module is only a test oracle, never production input.
        sys.path.insert(0,str(BASE/'previews'))
        import revision4
        for phase in (0,60,150,180):
            with self.subTest(phase=phase):
                expected=revision4.render_frame(phase).convert('RGB')
                actual=mark.render_scene_png(self.brand,phase).convert('RGB')
                self.assertIsNone(ImageChops.difference(expected,actual).getbbox())

    def test_production_has_no_preview_or_historical_trace_dependency(self):
        source=(BASE/'approved_mark.py').read_text(encoding='utf-8')
        self.assertNotIn('import revision',source)
        self.assertNotIn('NgocLu.gif',source)
        self.assertNotIn('ngoc-lu-trace.svg',source)
        self.assertEqual((mark.FPS,mark.FRAMES,mark.PERIOD),(25,180,7.2))

    def test_editable_independent_layers_and_directions(self):
        ns={'s':mark.SVG}
        root=ET.fromstring(mark.complete_mark_svg(self.brand,30,background=True))
        for identifier in ('drum-rotor','technology-halo','wordmark','brand-credit','background-silk'):
            self.assertTrue(any(node.get('id')==identifier for node in root.iter()),identifier)
        drum=ET.fromstring(mark.drum_svg(self.brand,30)).find('.//s:g[@id="drum-rotor"]',ns)
        rim=ET.fromstring(mark.rim_svg(self.brand,0,30)).find('.//s:g[@id="rim-1"]',ns)
        self.assertEqual(drum.get('transform'),'rotate(60 256 256)')
        self.assertEqual(rim.get('transform'),'rotate(-60 256 256)')
        silk=ET.fromstring(mark.background_svg(self.brand))
        paths=silk.findall('.//s:path',ns)
        self.assertEqual(len(paths),36) # Only two lower sheets,18strips each.
        self.assertNotIn('a-glint',ET.tostring(root,encoding='unicode'))

    def test_color_and_text_changes_are_central_and_escaped(self):
        changed=copy.deepcopy(self.brand)
        changed['product_name']='Bến Tre & Bạn <test>'
        changed['brand_credit']='A project & <safe>'
        changed['palette'].update(primary='#120924',accent='#ff3366',paper='#fef8ec',bronze='#c0d060')
        svg=mark.complete_mark_svg(changed,background=True)
        root=ET.fromstring(svg)
        self.assertNotIn('<safe>',svg)
        self.assertIn('A project &amp; &lt;safe&gt;',svg)
        self.assertNotIn('>NOVIRA<',svg)
        self.assertNotIn('#010e39',svg)
        self.assertNotEqual(mark.render_png(self.brand).tobytes(),mark.render_png(changed).tobytes())
        for key in mark.REFERENCE:
            bad=copy.deepcopy(self.brand);bad['palette'][key]='red;url(https://invalid.example)'
            with self.subTest(key=key),self.assertRaises(ValueError):mark.render_png(bad)

    def test_real_transparent_icon_and_full_static_exports(self):
        for size in (16,24,32,48,64,256,512,1024):
            image=mark.render_png(self.brand,size)
            self.assertEqual(image.size,(size,size))
            self.assertEqual(image.mode,'RGBA')
            self.assertEqual(image.getpixel((0,0))[3],0)
            self.assertIsNotNone(image.getbbox())
        full=mark.render_scene_png(self.brand,background=False)
        self.assertEqual(full.getpixel((0,0))[3],0)
        self.assertIsNotNone(full.getbbox())


if __name__=='__main__':unittest.main()
