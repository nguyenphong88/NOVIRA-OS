"""Offline asset checks, not desktop/Plymouth/installed-system acceptance."""
import copy
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import os
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("offline_wallpapers", BASE / "offline_wallpapers.py")
wallpapers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wallpapers)

BRAND = {"product_name": "NOVIRA", "palette": {
    "primary": "#0b1c32", "ink": "#0b1c32", "accent": "#35c4d8",
    "paper": "#f3f8fc", "bronze": "#c99b52"}}


class OfflineWallpaperTests(unittest.TestCase):
    def test_uhd_keeps_only_legacy_fallbacks_out_of_picker(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, NOVIRA_UHD_DIR=folder):
            paths = wallpapers.export(Path(folder), BRAND)
            self.assertEqual([p.name for p in paths], ['light.svg', 'dark.svg'])
            self.assertFalse((Path(folder) / wallpapers.COLLECTION_PATH).exists())

    def test_xml_collection_uses_only_expected_local_assets(self):
        root = ET.fromstring(wallpapers.collection_xml())
        self.assertEqual(root.tag, "wallpapers")
        filenames = [item.findtext("filename") for item in root]
        self.assertEqual(filenames, [f"/usr/share/customos/branding/wallpapers/{name}.svg"
                                     for name in wallpapers.VARIANTS])
        self.assertTrue(all("://" not in filename for filename in filenames))

    def test_svg_is_deterministic_has_no_external_resources_or_text_art(self):
        snapshots = []
        for variant in wallpapers.VARIANTS:
            svg = wallpapers.render_svg(BRAND, variant)
            self.assertEqual(svg, wallpapers.render_svg(copy.deepcopy(BRAND), variant))
            root = ET.fromstring(svg)
            self.assertEqual(root.attrib["viewBox"], "0 0 1920 1080")
            for node in root.iter():
                self.assertNotIn(node.tag.rsplit("}", 1)[-1], ("image", "script", "text", "foreignObject"))
                self.assertTrue(all("href" not in name for name in node.attrib))
                for value in node.attrib.values():
                    self.assertNotIn("https:", value)
                    self.assertNotIn("data:", value)
            snapshots.append(svg)
        self.assertEqual(len(set(snapshots)), 3)

    def test_png_is_real_deterministic_and_sized(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            outputs = [Path(folder) / name for name in ("one.png", "two.png")]
            for path in outputs:
                wallpapers.render_png(BRAND, "dark", path, size=(640, 360))
            self.assertEqual(outputs[0].read_bytes(), outputs[1].read_bytes())
            with Image.open(outputs[0]) as image:
                image.load()
                self.assertEqual(image.format, "PNG")
                self.assertEqual(image.size, (640, 360))
                self.assertEqual(image.mode, "RGB")
                self.assertNotEqual(image.getpixel((0, 0)), image.getpixel((639, 359)))

    @patch.dict(os.environ)
    def test_export_stays_in_package_stage_and_preserves_unrelated_files(self):
        os.environ.pop('NOVIRA_UHD_DIR', None)
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "package"
            personal = root / "home/test/background.jpg"
            personal.parent.mkdir(parents=True)
            personal.write_bytes(b"personal selection is not a generated asset")
            before = personal.read_bytes()
            outputs = wallpapers.export(root, BRAND)
            self.assertEqual(len(outputs), 7)
            self.assertEqual(personal.read_bytes(), before)
            self.assertEqual({str(path.relative_to(root)) for path in outputs}, {
                str(wallpapers.ASSET_PATH / f"{variant}.{suffix}")
                for variant in wallpapers.VARIANTS for suffix in ("svg", "png")
            } | {str(wallpapers.COLLECTION_PATH)})
            for path in outputs:
                self.assertTrue(path.is_relative_to(root))
                if path.suffix == ".png":
                    with Image.open(path) as image:
                        image.load()
                        self.assertEqual(image.size, (1920, 1080))
            hashes = {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in outputs}
            wallpapers.export(root, BRAND)
            self.assertEqual(hashes, {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in outputs})

    def test_bad_variant_color_and_dimensions_rejected(self):
        with self.assertRaises(ValueError):
            wallpapers.render_svg(BRAND, "../outside")
        bad = copy.deepcopy(BRAND)
        bad["palette"]["bronze"] = '"/><script/>'
        with self.assertRaises(ValueError):
            wallpapers.render_svg(bad, "light")
        with tempfile.TemporaryDirectory() as folder:
            for size in ((0, 20), (20, -1), (100000, 20), (True, 20)):
                with self.assertRaises(ValueError):
                    wallpapers.render_png(BRAND, "dark", Path(folder) / "bad.png", size=size)
            self.assertFalse(list(Path(folder).iterdir()))


if __name__ == "__main__":
    unittest.main()
