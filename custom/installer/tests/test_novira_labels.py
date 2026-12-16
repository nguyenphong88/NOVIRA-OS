import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('labels', Path(__file__).parents[1] / 'novira_labels.py')
labels = importlib.util.module_from_spec(spec)
spec.loader.exec_module(labels)


def digest(data):
    return hashlib.sha256(data).hexdigest()


class InstallerLabels(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        hooks = Path(__file__).parents[3] / 'config/hooks/live'
        source = (hooks / '0200-caramos-debrand.hook.chroot').read_text(encoding='utf8')
        misc = source[source.index('\n# CaramOS: tên hệ điều hành'):].split('\nEOF')[0]
        misc = misc.replace('${CARAMOS_VERSION}', '1.0.1').encode()
        partman = b"# CaramOS: too little free space\ntext = 'install CaramOS alongside %s' % name\n"
        self.enterContext(patch.dict(labels.PINS, {
            labels.MISC: digest(misc), labels.PARTMAN: digest(partman)}))
        self.enterContext(patch.object(labels, 'ICON_PIN', digest(b'old')))
        for name, data in [(labels.MISC, misc), (labels.PARTMAN, partman), (labels.ICON, b'old'),
                           (labels.LOGO, b'\x89PNG\r\n\x1a\nnew')]:
            self.write(name, data)
        for header, path in zip(('Template', 'Name'), labels.TEMPLATES):
            blocks = [f'{header}: {name}\n' + 'Description: Protect data on CaramOS\n' * 52
                      for name in sorted(labels.WARNINGS)]
            self.write(path, '\n'.join(blocks).encode() + b'\nName: unrelated\nValue: CaramOS\xff\n')

    def write(self, name, data):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    def test_twice(self):
        labels.stage(self.root)
        timestamp = (self.root / labels.MISC).stat().st_mtime_ns
        labels.stage(self.root)
        self.assertEqual(timestamp, (self.root / labels.MISC).stat().st_mtime_ns)
        text = (self.root / labels.MISC).read_text(encoding='utf8')
        self.assertIn("ReleaseInfo(name='NOVIRA', version='0.1')", text)
        self.assertIn("return 'NOVIRA'", text)
        self.assertIn('install NOVIRA alongside %s', (self.root / labels.PARTMAN).read_text())
        self.assertEqual((self.root / labels.ICON).read_bytes(), (self.root / labels.LOGO).read_bytes())
        for name in labels.TEMPLATES:
            data = (self.root / name).read_bytes()
            self.assertEqual(data.count(b'Protect data on NOVIRA'), 104)
            self.assertTrue(data.endswith(b'Value: CaramOS\xff\n'))

    def test_unknown_source(self):
        self.write(labels.PARTMAN, b'changed')
        with self.assertRaises(ValueError):
            labels.stage(self.root)
        self.assertIn(b"return 'CaramOS'", (self.root / labels.MISC).read_bytes())

    def test_missing_warning(self):
        self.write(labels.TEMPLATES[-1], b'Name: unrelated')
        with self.assertRaises(ValueError):
            labels.stage(self.root)
        self.assertEqual((self.root / labels.ICON).read_bytes(), b'old')
