"""Review-preview checks; these do not establish Plymouth or owner acceptance."""
import hashlib
import json
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET
from PIL import Image, ImageChops

sys.path.insert(0,str(Path(__file__).parent))
import revision2 as base
import revision4 as preview


class Revision4Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.parts=preview.components()

    def test_slower_speed_preserves_canonical_drum(self):
        self.assertEqual(preview.FRAMES/preview.FPS,7.2)
        self.assertEqual(360/preview.PERIOD,50)
        self.assertEqual(self.parts[0].tobytes(),base.raster_rotor().tobytes())
        self.assertEqual(preview.shapes()[:5],base.word_shapes()[:5])

    def test_a_middle_piece_has_gaps_to_both_legs(self):
        mask=preview.text_mask()
        def pixel(x,y):return mask.getpixel((round((289+x)*1.755),round(y*1.755)))
        self.assertGreater(pixel(31,32),240)
        self.assertLess(pixel(21,32),25)
        self.assertLess(pixel(42,32),25)
        self.assertLess(pixel(31,20),25)

    def test_a_is_silver_then_receives_shared_color_sweep(self):
        mask=self.parts[3]
        rest=preview.lettering(0,mask).getpixel((562,56))
        sweep=preview.lettering(150,mask).getpixel((562,56))
        self.assertGreater(rest[0],170)
        self.assertLess(abs(rest[2]-rest[0]),50)
        self.assertLess(sweep[0],rest[0]-60)
        self.assertGreater(sweep[2]-sweep[0],100)

    def test_silk_color_moves_and_full_loop_wraps(self):
        first=preview.render_frame(0,self.parts).convert('RGB')
        end=preview.render_frame(180,self.parts).convert('RGB')
        self.assertIsNone(ImageChops.difference(first,end).getbbox())
        a=preview.background(0,self.parts[4]).convert('RGB')
        b=preview.background(90,self.parts[4]).convert('RGB')
        self.assertIsNotNone(ImageChops.difference(a.crop((0,690,768,768)),b.crop((0,690,768,768))).getbbox())

    def test_svg_has_no_point_flash_and_keeps_directions(self):
        root=ET.fromstring(preview.document());ns={'s':preview.SVG}
        self.assertIsNone(root.find('.//s:g[@id="a-glint"]',ns))
        self.assertEqual(len(root.findall('.//s:animateTransform',ns)),3)
        for name,end in [('drum-rotor','360 256 256'),('rim-1','-360 384 280'),('rim-2','-360 384 280')]:
            anim=root.find(f'.//s:g[@id="{name}"]/s:animateTransform',ns)
            self.assertEqual(anim.get('to'),end)
            self.assertEqual(anim.get('dur'),'7.2s')
        self.assertIsNotNone(root.find('.//s:g[@id="background-silk"]',ns))
        self.assertEqual(len(root.findall('.//s:animate[@attributeName="stop-color"]',ns)),6)
        self.assertIsNone(root.find('.//s:animate[@attributeName="opacity"]',ns))

    def test_actual_export_frame_timing_and_provenance(self):
        directory=Path(__file__).resolve().parents[3]/'artifacts/qa/novira-v4'
        if not directory.exists():self.skipTest('Export revision4 preview first')
        data=json.loads((directory/'manifest.json').read_text())
        self.assertFalse(data['point_light'])
        self.assertEqual(data['drum_sha256'],hashlib.sha256(self.parts[0].tobytes()).hexdigest())
        with Image.open(directory/'novira-v4-motion.png') as movie:
            self.assertEqual(movie.n_frames,180)
            for i in range(movie.n_frames):
                movie.seek(i);self.assertEqual(movie.info['duration'],40)
        with Image.open(directory/'novira-v4-motion.gif') as movie:
            self.assertEqual(movie.n_frames,180);self.assertEqual(movie.info['loop'],0)


if __name__=='__main__':unittest.main()
