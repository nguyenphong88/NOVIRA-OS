"""Regression checks for exported logo variants, not VM/Plymouth acceptance."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from PIL import Image

BASE = Path(__file__).resolve().parents[1]
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))
spec = importlib.util.spec_from_file_location("export_assets", BASE / "export_assets.py")
exporter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter)
NS = {"s": "http://www.w3.org/2000/svg"}


class ExportAssetsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.output = Path(cls.temporary.name)
        cls.brand = json.loads((BASE / "brand.json").read_text(encoding="utf-8"))
        original = copy.deepcopy(cls.brand)
        exporter.export_marks(cls.output, cls.brand)
        if cls.brand != original:
            raise AssertionError("Asset export mutated the central brand data")

    def test_real_png_variants_are_distinct_transparent_square_icons(self):
        pixels = []
        for variant in ("light", "dark", "monochrome"):
            path = self.output / f"logo-{variant}.png"
            with Image.open(path) as image:
                image.load()
                self.assertEqual(image.format, "PNG")
                self.assertEqual(image.size, (512, 512))
                self.assertEqual(image.mode, "RGBA")
                self.assertEqual(image.getpixel((0, 0))[3], 0)
                self.assertIsNotNone(image.getbbox())
                pixels.append(image.tobytes())
                if variant == "monochrome":
                    ink = tuple(bytes.fromhex(self.brand["palette"]["ink"][1:]))
                    data = image.load()
                    opaque = [data[x, y][:3] for y in range(image.height) for x in range(image.width)
                              if data[x, y][3] == 255]
                    self.assertGreater(len(opaque), 50)
                    self.assertIn(ink, opaque)
                    # Lanczos alpha-edge overshoot can alter brightness even
                    # where the final alpha clips to255. Preserve one ink hue,
                    # allowing two-channel rounding rather than exact RGB.
                    # This rejects residual bronze/cyan in a monochrome icon.
                    for color in set(opaque):
                        for channel in (0, 1):
                            self.assertLessEqual(abs(color[channel]*ink[2] - ink[channel]*color[2]), 2*ink[2])
        self.assertEqual(len(set(pixels)), 3,
                         "Light/Dark/Monochrome must differ in actual decoded pixels")
        for size in (16, 24, 32, 48, 64, 256, 512, 1024):
            with Image.open(self.output / f"logo-{size}.png") as image:
                self.assertEqual(image.size, (size, size))

    def test_svg_icon_contract_matches_png_and_full_mark_keeps_credit_source(self):
        import approved_mark
        source = ET.fromstring(approved_mark.drum_svg(self.brand))
        expected_paths = [node.get("d") for node in source.findall(".//s:path", NS)]
        for variant in ("light", "dark", "monochrome"):
            icon = ET.parse(self.output / f"logo-{variant}.svg").getroot()
            full = ET.parse(self.output / f"logo-complete-{variant}.svg").getroot()
            self.assertEqual(icon.attrib["viewBox"], "0 0 512 512")
            self.assertEqual(full.attrib["viewBox"], "0 0 768 768")
            for root in (icon, full):
                rotor = next(node for node in root.iter() if node.get("id") == "drum-rotor")
                self.assertEqual(rotor.get("transform"), "rotate(0 256 256)")
                self.assertTrue(set(expected_paths).issubset({path.get("d") for path in rotor.findall(".//s:path", NS)}))
                self.assertEqual(len([node for node in root.iter() if node.get("id") == "technology-halo"]), 1)
            credits = [node for node in full.iter() if node.get("id") == "brand-credit"]
            self.assertEqual(len(credits), 1)
            self.assertEqual(credits[0].text, self.brand["brand_credit"])
            self.assertTrue(any(node.get("id") == "wordmark" for node in full.iter()))
            self.assertFalse(any(node.get("id") == "brand-credit" for node in icon.iter()))

    def test_native_full_mark_renderer_when_available(self):
        try:
            import cairo  # noqa: F401
            import gi
            gi.require_version("Rsvg", "2.0")
            gi.require_foreign("cairo")
        except (ImportError, ValueError) as error:
            self.skipTest(f"Native librsvg/PyGObject-Cairo unavailable: {error}")
        source = (self.output / "logo-complete-dark.svg").read_text(encoding="utf-8")
        output = self.output / "native-full-mark.png"
        exporter.svg_to_png(source, output, 768, 768)
        with Image.open(output) as image:
            image.load()
            self.assertEqual(image.size, (768, 768))
            self.assertEqual(image.mode, "RGBA")
            self.assertEqual(image.getpixel((0, 0))[3], 0)
            self.assertIsNotNone(image.getbbox())
            # Separately test visible content in the rotor, wordmark and credit
            # regions: a successful PNG write alone could hide a layer failure.
            for box in ((128, 24, 640, 536), (76, 548, 694, 630), (0, 636, 768, 686)):
                self.assertIsNotNone(image.crop(box).getchannel("A").getbbox(), box)


if __name__ == "__main__":
    unittest.main()
