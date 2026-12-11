"""Source integrity, geometric layers and real raster checks; not VM acceptance."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("novira_mark", BASE / "novira_mark.py")
mark = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mark)
BRAND = {"product_name": "NOVIRA", "brand_credit": "A project by Dong Duong Tech",
         "palette": {"ink": "#0b1c32", "primary": "#0b1c32", "accent": "#35c4d8",
                     "paper": "#f3f8fc", "bronze": "#c99b52"}}
NS = {"s": "http://www.w3.org/2000/svg"}


class NoviraMarkTests(unittest.TestCase):
    def test_preserved_source_and_exact_trace_provenance(self):
        metadata = json.loads((mark.SOURCES / "ngoc-lu-provenance.json").read_text(encoding="utf-8"))
        self.assertEqual(hashlib.sha256((mark.SOURCES / metadata["source_file"]).read_bytes()).hexdigest(), mark.SOURCE_HASH)
        self.assertEqual(hashlib.sha256((mark.SOURCES / metadata["trace_file"]).read_bytes()).hexdigest(), mark.TRACE_HASH)
        self.assertEqual(metadata["source_dimensions"], [486, 487])
        self.assertEqual(metadata["source_center"], list(mark.SOURCE_CENTER))
        # Signed polygon areas must equal the exact foreground-pixel area. This
        # detects contour hole loss/overlap rather than merely checking a tag.
        area_twice = 0
        for contour in mark._trace_path().split("Z"):
            if not contour:
                continue
            points = [tuple(map(int, pair.split(","))) for pair in re.split("[ML]", contour) if pair]
            area_twice += sum(x*points[(i+1) % len(points)][1] - y*points[(i+1) % len(points)][0]
                              for i, (x, y) in enumerate(points))
        self.assertEqual(area_twice // 2, metadata["foreground_pixels"])
        self.assertEqual(metadata["contours"], 4007)

    def test_all_svg_layers_are_standalone_offline_and_deterministic(self):
        for function in (mark.logo_svg, mark.drum_svg, mark.halo_svg,
                         mark.wordmark_svg, mark.credit_svg, mark.complete_mark_svg):
            text = function(BRAND)
            self.assertEqual(text, function(BRAND))
            root = ET.fromstring(text)
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
            for node in root.iter():
                self.assertNotIn(node.tag.rsplit("}", 1)[-1], ("script", "image", "foreignObject", "animate"))
                self.assertTrue(all("href" not in key for key in node.attrib))
                for value in node.attrib.values():
                    self.assertNotIn("https:", value)
                    self.assertNotIn("data:", value)

    def test_clockwise_linear_loop_has_no_duplicate_terminal_frame(self):
        angles = [mark.angle_for_frame(i) for i in range(120)]
        self.assertEqual(angles, list(range(0, 360, 3)))
        self.assertEqual((angles[0]-angles[-1]) % 360, 3)
        self.assertEqual(mark.angle_for_frame(120), 0)
        self.assertEqual(mark.LOOP_SECONDS, 4.8)
        self.assertEqual(mark.rotation_transform(1), "rotate(3 64 64)")
        # SVG's positive clockwise screen-coordinate rotation maps right to down.
        self.assertEqual(mark.rotation_transform(30), "rotate(90 64 64)")
        for invalid in (-1, .5, True):
            with self.assertRaises(ValueError):
                mark.angle_for_frame(invalid)

    def test_only_drum_rotates_in_complete_lockup(self):
        first, next_frame = [ET.fromstring(mark.complete_mark_svg(BRAND, frame)) for frame in (0, 1)]
        def layer(root, name):
            return next(node for node in root.iter() if node.get("id") == name)
        for name in ("technology-halo", "wordmark", "brand-credit"):
            self.assertEqual(ET.tostring(layer(first, name)), ET.tostring(layer(next_frame, name)))
        self.assertEqual(layer(first, "drum-rotor").get("transform"), "rotate(0 64 64)")
        self.assertEqual(layer(next_frame, "drum-rotor").get("transform"), "rotate(3 64 64)")
        self.assertIn("A project by Dong Duong Tech", mark.credit_svg(BRAND))

    def test_small_icon_is_explicitly_simplified_fourteen_ray_geometry(self):
        root = ET.fromstring(mark.logo_svg(BRAND, simplified=True))
        polygon = root.find(".//s:polygon", NS)
        self.assertIsNotNone(polygon)
        self.assertEqual(len(polygon.attrib["points"].split()), 28)
        self.assertEqual(len(root.findall(".//s:circle", NS)), 4)
        self.assertNotIn(mark._trace_path()[:40], mark.logo_svg(BRAND, simplified=True))

    def test_real_transparent_pngs_and_loop_reproducibility(self):
        for size in (16, 24, 32, 48, 64, 256, 512, 1024):
            image = mark.render_png(BRAND, size)
            self.assertEqual(image.size, (size, size))
            self.assertEqual(image.mode, "RGBA")
            self.assertEqual(image.getpixel((0, 0))[3], 0)
            self.assertIsNotNone(image.getbbox())
        self.assertEqual(mark.render_png(BRAND, 128, 0).tobytes(), mark.render_png(BRAND, 128, 120).tobytes())
        self.assertNotEqual(mark.render_png(BRAND, 128, 0).tobytes(), mark.render_png(BRAND, 128, 1).tobytes())
        with self.assertRaises(ValueError):
            mark.render_png(BRAND, 0)

    def test_color_xml_injection_rejected(self):
        with self.assertRaises(ValueError):
            mark.logo_svg({"palette": {"bronze": '"><script/>'}})


if __name__ == "__main__":
    unittest.main()
