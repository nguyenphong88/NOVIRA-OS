#!/usr/bin/python3 -I
"""User-requested Windows download only. Never execute or overwrite a file."""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ENDPOINT = 'https://zalo.me/download/zalo-pc'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36'
NAME = 'ZaloSetup-26.11.12.exe'
SIZE = 213516168
SHA256 = 'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8'


def validate(url):
    u = urlsplit(url)
    if (u.scheme != 'https' or u.path != '/win/' + NAME or u.query or u.fragment
            or not re.fullmatch(r'res-download-pc(?:-[a-z0-9-]+)?\.zadn\.vn', u.netloc)):
        raise ValueError('Unreviewed download')


class Redirects(HTTPRedirectHandler):
    max_redirections = 4

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(folder, progress, opener=None):
    dest = folder / NAME
    if os.path.lexists(dest):
        raise FileExistsError
    request = Request(ENDPOINT, headers={'User-Agent': UA})
    opener = opener or build_opener(Redirects())
    with opener.open(request, timeout=30) as response:
        validate(response.geturl())
        if response.status != 200 or response.headers.get('Content-Length') != str(SIZE):
            raise ValueError('Unexpected size or status')
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            part = Path(tmp) / 'download.part'
            digest, count = hashlib.sha256(), 0
            with part.open('xb') as out:
                while chunk := response.read(262144):
                    count += len(chunk)
                    if count > SIZE:
                        raise ValueError('Too large')
                    out.write(chunk)
                    digest.update(chunk)
                    progress(count * 99 // SIZE)
            if count != SIZE or digest.hexdigest() != SHA256:
                raise ValueError('Unverified installer')
            os.link(part, dest)
    return dest


def main():
    if os.geteuid() == 0:
        return 1
    from gi.repository import GLib
    vi = GLib.get_language_names()[0].startswith('vi')
    def tr(v, en):
        return v if vi else en
    ui = ['/usr/bin/zenity', '--title=NOVIRA · Zalo PC', '--no-markup']
    prompt = tr('Tải bản Windows từ zalo.me vào thư mục Tải xuống (214 MB)? '
                'Chỉ yêu cầu tải này khai báo Windows. Không tự cài hoặc chạy. '
                'Chưa xác nhận Zalo tương thích với NOVIRA.',
                'Download the Windows installer from zalo.me to Downloads (214 MB)? '
                'Only this request identifies as Windows. No automatic execution. Compatibility unconfirmed.')
    if subprocess.call(ui + ['--question', '--default-cancel', '--text', prompt]):
        return 0
    folder = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD)
    if not folder or not Path(folder).is_dir():
        return subprocess.call(ui + ['--error', '--text', tr('Thiếu thư mục Tải xuống.', 'Downloads folder unavailable.')])
    with subprocess.Popen(ui + ['--progress', '--auto-close', '--text', NAME],
                          stdin=subprocess.PIPE, text=True) as bar:
        def update(percent):
            if bar.poll() is not None:
                raise InterruptedError
            print(percent, file=bar.stdin, flush=True)
        try:
            download(Path(folder), update)
        except (InterruptedError, BrokenPipeError):
            return 0
        except FileExistsError:
            message = tr('Tệp đã tồn tại. Không ghi đè.', 'File already exists. Nothing overwritten.')
        except (ValueError, OSError, EOFError):
            message = tr('Không thể tải hoặc xác minh bản đã duyệt. Kiểm tra mạng hoặc phiên bản mới.',
                         'Download or verification failed. Check the connection or a version change.')
        else:
            message = tr('Đã tải và kiểm tra SHA-256 trong Tải xuống.', 'SHA-256 verified. Saved in Downloads.')
        finally:
            if bar.poll() is None:
                bar.terminate()
    return subprocess.call(ui + ['--info', '--text', message + '\n' + NAME])


if __name__ == '__main__':
    raise SystemExit(main())
