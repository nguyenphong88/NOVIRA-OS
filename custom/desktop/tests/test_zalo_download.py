import hashlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import zalo_download as z


class DownloadTests(unittest.TestCase):
    url = 'https://res-download-pc.zadn.vn/win/' + z.NAME

    def test_redirect_scope(self):
        z.validate(self.url)
        z.validate(self.url.replace('-pc.', '-pc-te-vnno-pt-17.'))
        for url in (self.url.replace('https:', 'http:'), self.url + '?next=x',
                    self.url.replace('zadn.vn', 'zadn.vn.invalid'), self.url + '.old',
                    self.url.replace('://', '://user@'), 'https://chat.zalo.me/'):
            with self.assertRaises(ValueError):
                z.Redirects().redirect_request(z.Request(z.ENDPOINT), None, 302, '', {}, url)

    def fetch(self, path, data, callback=lambda _: None):
        response = io.BytesIO(data)
        response.geturl = lambda: self.url
        response.headers = {'Content-Length': '4'}
        response.status = 200
        client = Mock()
        client.open.return_value = response
        with patch.object(z, 'SIZE', 4), patch.object(z, 'SHA256', hashlib.sha256(b'good').hexdigest()):
            result = z.download(path, callback, client)
        request = client.open.call_args.args[0]
        self.assertEqual(request.full_url, z.ENDPOINT)
        self.assertIn('Windows NT', request.get_header('User-agent'))
        return result

    def test_verified_bytes_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            for payload in (b'bad!', b'abc', b'larger'):
                with self.assertRaises(ValueError):
                    self.fetch(path, payload)
                self.assertEqual(list(path.iterdir()), [])
            dest = self.fetch(path, b'good')
            self.assertEqual(dest.read_bytes(), b'good')
            with self.assertRaises(FileExistsError):
                self.fetch(path, b'good')

    def test_cancellation_and_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            with self.assertRaises(InterruptedError):
                self.fetch(path, b'good', Mock(side_effect=InterruptedError))
            self.assertEqual(list(path.iterdir()), [])
            dest = path / z.NAME
            with self.assertRaises(FileExistsError):
                self.fetch(path, b'good', lambda _: dest.write_bytes(b'existing'))
            self.assertEqual(dest.read_bytes(), b'existing')
