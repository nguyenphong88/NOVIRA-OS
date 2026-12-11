import copy
import hashlib
import base64
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import sys
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
spec = importlib.util.spec_from_file_location('branding_generator', BASE / 'generate.py')
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.external = []
        self.policy = ''
        self.blocks = {'style': '', 'script': ''}
        self.current = None
        self.slides = 0

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag in ('script', 'style'):
            self.current = tag
        if tag == 'meta' and attributes.get('http-equiv') == 'Content-Security-Policy':
            self.policy = attributes['content']
        if tag == 'article' and 'data-slide' in attributes:
            self.slides += 1
        for name, value in attrs:
            if name in ('src', 'href', 'srcset') or name.startswith('on'):
                self.external.append((tag, name, value))

    def handle_endtag(self, tag):
        if tag == self.current:
            self.current = None

    def handle_data(self, data):
        if self.current:
            self.blocks[self.current] += data


class BrandingTests(unittest.TestCase):
    def setUp(self):
        self.brand = generator.read_brand(BASE / 'brand.json')

    def test_generated_outputs_are_offline_and_not_promotional(self):
        with tempfile.TemporaryDirectory() as temporary:
            result = generator.render(self.brand, temporary)
            page = (result / 'slideshow/slides/index.html').read_text(encoding='utf-8')
            parsed = Document()
            parsed.feed(page)
            self.assertEqual(parsed.external, [])
            self.assertEqual(parsed.slides, 6)
            for forbidden in ('facebook', 'vietnamlinuxfamily.net', 'miễn nhiễm', 'yên tâm tuyệt đối', 'tương thích hoàn toàn'):
                self.assertNotIn(forbidden, page.casefold())
            self.assertIn('CaramOS', (result / 'NOTICE.txt').read_text(encoding='utf-8'))
            for svg in ('logo.svg', 'wallpaper.svg'):
                self.assertEqual(ET.parse(result / svg).getroot().tag, '{http://www.w3.org/2000/svg}svg')

    def test_inline_code_matches_csp_hashes(self):
        parsed = Document()
        parsed.feed(generator.slideshow(self.brand))
        self.assertIn("default-src 'none'", parsed.policy)
        self.assertNotIn('unsafe-inline', parsed.policy)
        for text in parsed.blocks.values():
            encoded = base64.b64encode(hashlib.sha256(text.encode()).digest()).decode()
            self.assertIn("'sha256-" + encoded + "'", parsed.policy)

    def test_rebrand_is_central_and_escaped(self):
        self.brand['product_name'] = 'Bến Tre & Bạn <test>'
        self.brand['display_version'] = '0.2 Demo'
        with tempfile.TemporaryDirectory() as temporary:
            result = generator.render(self.brand, temporary)
            page = (result / 'slideshow/slides/index.html').read_text(encoding='utf-8')
            self.assertIn('Bến Tre &amp; Bạn &lt;test&gt;', page)
            self.assertNotIn('CustomOS', page)
            self.assertIn('0.2 Demo', page)
            self.assertIn('Bến Tre & Bạn <test> Contributors', (result / 'NOTICE.txt').read_text(encoding='utf-8'))
            ET.parse(result / 'logo.svg')

    def test_generation_is_deterministic(self):
        self.assertEqual(generator.slideshow(self.brand), generator.slideshow(copy.deepcopy(self.brand)))
        self.assertEqual(generator.logo(self.brand), generator.logo(copy.deepcopy(self.brand)))

    def test_invalid_schema_palette_and_text_are_rejected(self):
        changes = [{'schema_version': 3}, {'unknown': 'field'}, {'product_name': 'bad\nname'}, {'copyright_owner': '{unknown}'}, {'palette': dict(self.brand['palette'], primary='red;url(https://example.invalid)')}]
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'brand.json'
            for change in changes:
                invalid = dict(self.brand, **change)
                path.write_text(json.dumps(invalid), encoding='utf-8')
                with self.subTest(change=change), self.assertRaises(ValueError):
                    generator.read_brand(path)


if __name__ == '__main__':
    unittest.main()
