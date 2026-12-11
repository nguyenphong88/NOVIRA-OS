"""Structural/decoded preview checks, not owner approval or Plymouth validation."""
import hashlib
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET
from PIL import Image, ImageChops

sys.path.insert(0,str(Path(__file__).parent))
import revision2 as v2
import revision3 as v3


class Revision3Tests(unittest.TestCase):
    def test_accepted_geometry_unchanged_except_a_bar(self):
        before=v2.word_shapes();after=v3.shapes()
        self.assertEqual(before[:5],after[:5])
        self.assertEqual(before[5][1],after[5][1][:-1])
        self.assertGreater(v3.text_mask().getpixel((562,51)),240)
        original=v2.base_raster().getpixel((638,599))
        self.assertEqual(original[:3],v2.rgb(v2.PALETTE['navy']))

    def test_svg_independent_counter_rotation_and_text_clipping(self):
        root=ET.fromstring(v3.document());ns={'s':v3.SVG}
        for name,end in [('drum-rotor','360 256 256'),('rim-1','-360 384 280'),('rim-2','-360 384 280')]:
            group=root.find(f'.//s:g[@id="{name}"]',ns)
            animation=group.find('s:animateTransform',ns)
            self.assertEqual(animation.get('to'),end)
            self.assertEqual(animation.get('calcMode'),'linear')
            self.assertEqual(animation.get('dur'),'4.8s')
        self.assertEqual(len(root.findall('.//s:animateTransform',ns)),3)
        self.assertIsNotNone(root.find('.//s:clipPath[@id="word-clip"]',ns))
        self.assertIsNone(root.find('.//s:text[@id="brand-credit"]/s:animate',ns))

    def test_actual_loop_wrap_and_a_glint(self):
        first=v3.render_frame(0)
        self.assertIsNone(ImageChops.difference(first.convert('RGB'),v3.render_frame(120).convert('RGB')).getbbox())
        peak=v3.render_frame(22)
        self.assertGreater(v3.flash_strength(22),.98)
        self.assertLess(v3.flash_strength(0),.0001)
        self.assertIsNotNone(ImageChops.difference(first.convert('RGB').crop((615,575,660,610)),peak.convert('RGB').crop((615,575,660,610))).getbbox())
        self.assertEqual(first.crop((0,630,768,768)).tobytes(),peak.crop((0,630,768,768)).tobytes())

    def test_exported_preview_frames_and_preserved_rotor(self):
        directory=Path(__file__).resolve().parents[3]/'artifacts/qa/novira-v3'
        if not directory.exists(): self.skipTest('Run revision3 export first')
        import json
        data=json.loads((directory/'manifest.json').read_text())
        self.assertEqual(data['accepted_v2_drum_sha256'],hashlib.sha256(v2.raster_rotor().tobytes()).hexdigest())
        with Image.open(directory/'novira-v3-motion.png') as movie:
            self.assertEqual(movie.n_frames,120)
            movie.seek(0);credit=movie.convert('RGB').crop((0,425,512,512)).tobytes()
            for i in range(120):
                movie.seek(i)
                self.assertEqual(movie.info['duration'],40)
                self.assertEqual(movie.convert('RGB').crop((0,425,512,512)).tobytes(),credit)
        with Image.open(directory/'novira-v3-motion.gif') as movie:
            self.assertEqual(movie.n_frames,120)
            self.assertEqual(movie.info['loop'],0)


if __name__=='__main__': unittest.main()
