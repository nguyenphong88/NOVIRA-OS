# SPDX-License-Identifier: GPL-3.0-only
from hashlib import sha256
from pathlib import Path
import runpy
import tarfile
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[3]
LOGIN = ROOT / 'custom/branding/login'
ARCHIVE = ROOT / 'artifacts/upstream-audit/slick-2.2.6/source.tar.gz'
src = runpy.run_path(str(LOGIN / 'prepare.py'))
package = runpy.run_path(str(LOGIN / 'package.py'))['package']


class LoginBuild(unittest.TestCase):
    def test_wrong_source_never_extracted(self):
        with TemporaryDirectory() as tmp:
            archive = Path(tmp) / 'invalid'
            archive.write_bytes(b'not reviewed')
            with self.assertRaisesRegex(ValueError, 'unexpected'):
                src['prepare'](archive, Path(tmp) / 'out')
            self.assertFalse((Path(tmp) / 'out').exists())

    def test_stale_output_and_modified_binary_rejected(self):
        with TemporaryDirectory() as tmp:
            binary = Path(tmp) / 'binary'
            binary.write_bytes(b'\x7fELF\x02\x01')
            digest = sha256(binary.read_bytes()).hexdigest()
            dest = Path(tmp) / 'test.deb'
            with self.assertRaises(ValueError):
                package(binary, '0' * 64, dest)
            dest.write_bytes(b'keep')
            with self.assertRaises(ValueError):
                package(binary, digest, dest)
            self.assertEqual(dest.read_bytes(), b'keep')

    @unittest.skipUnless(ARCHIVE.is_file(), 'requires audited Slick Greeter 2.2.6 archive')
    def test_scoped_patch_retains_authentication_sources(self):
        with TemporaryDirectory() as tmp, tarfile.open(ARCHIVE) as tar:
            out = Path(tmp) / 'src'
            src['prepare'](ARCHIVE, out)
            with self.assertRaises(FileExistsError):
                src['prepare'](ARCHIVE, out)
            prefix = 'slick-greeter-' + src['COMMIT'] + '/src/'
            for file in ('slick-greeter.vala', 'user-list.vala'):
                self.assertEqual((out / file).read_bytes(), tar.extractfile(prefix + file).read())
            main = (out / 'main-window.vala').read_text(encoding='utf8')
            self.assertIn('users.set_active_entry (account.id)', main)
            self.assertIn('count > 1 && stack.top () == users', main)
