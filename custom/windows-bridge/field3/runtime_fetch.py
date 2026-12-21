"""Bridge-side dependency transport. No payload or Wine process selects a URL."""
from contextlib import closing
from dataclasses import dataclass
import http.client
import os
from pathlib import Path
import socket
import ssl
import stat
import tempfile
import time

from bridge_policy import Target
import office_bundle as office


@dataclass(frozen=True)
class Resource:
    host: str
    path: str
    pin: office.FilePin

    @property
    def url(self):
        return 'https://' + self.host + self.path


# Reviewed with Wine 11.7. No remote recipes, mutable "latest" URLs or PE-name rules.
MONO = Resource('dl.winehq.org', '/wine/wine-mono/11.0.0/' + office.MONO.name, office.MONO)
GECKO = Resource('dl.winehq.org', '/wine/wine-gecko/2.47.4/wine-gecko-2.47.4-x86.msi',
                 office.FilePin('wine-gecko-2.47.4-x86.msi', 55187968,
                                '26cecc47706b091908f7f814bddb074c61beb8063318e9efc5a7f789857793d6'))
XUL = office.FilePin('drive_c/windows/syswow64/gecko/2.47.4/wine_gecko/xul.dll', 71766016,
                     'db2542df83e44540f44ef219e45fe463cd2621911cff5e1bd6ac453cabd600b0')
PROFILES = {office.MSI.sha256: MONO, office.CRM.sha256: MONO, office.ITAX.sha256: GECKO}


def profile(app):
    if app not in PROFILES:
        raise ValueError('Ứng dụng chưa có thư viện được duyệt để tải.')
    return PROFILES[app]


def _connect(item):
    # Resolve once. Connect to the reviewed numeric address, verify TLS against
    # the original host. Do not inherit proxies, cookies, .netrc or key logs.
    answers = socket.getaddrinfo(item.host, 443, socket.AF_INET, socket.SOCK_STREAM)
    targets = [Target(item.host, row[4][0]) for row in answers]
    if not targets:
        raise OSError('DNS')
    target = targets[0]
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.load_default_certs()
    channel = http.client.HTTPSConnection(item.host, timeout=15, context=ctx)
    channel.auto_open = False
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as raw:
        raw.settimeout(15)
        raw.connect((target.address, 443))
        channel.sock = ctx.wrap_socket(raw, server_hostname=item.host)
    return channel


def _receive(response, dest, pin, cancelled, deadline):
    if (response.status != 200 or response.getheader('Content-Encoding', 'identity') != 'identity'
            or response.getheader('Content-Range') is not None):
        raise ValueError('Nguồn tải trả về sai định dạng hoặc chuyển hướng. Đã dừng.')
    length = response.getheader('Content-Length')
    transfer = response.getheader('Transfer-Encoding')
    if not ((transfer is None and length == str(pin.size))
            or (transfer == 'chunked' and length is None)):
        raise ValueError('Kích thước tải không đúng. Chưa chạy bộ cài.')
    left = pin.size
    while True:
        if cancelled.is_set():
            raise ValueError('Đã hủy tải. Chưa chạy bộ cài.')
        if time.monotonic() >= deadline:
            raise TimeoutError
        chunk = response.read1(min(left + 1, 256 * 1024))
        if not chunk:
            if left:
                raise ValueError('Tải chưa đủ dữ liệu. Kiểm tra mạng rồi thử lại.')
            return
        if len(chunk) > left:
            raise ValueError('Tệp vượt kích thước đã duyệt.')
        dest.write(chunk)
        left -= len(chunk)


def _download(item, dest, cancelled):
    deadline = time.monotonic() + 300
    try:
        with closing(_connect(item)) as conn:
            conn.request('GET', item.path, headers={'Connection': 'close', 'Accept-Encoding': 'identity'})
            with conn.getresponse() as response:
                _receive(response, dest, item.pin, cancelled, deadline)
    except (OSError, http.client.HTTPException) as exc:
        raise ValueError('Không tải được thư viện từ WineHQ. Kiểm tra mạng, thời gian hệ thống '
                         'và dung lượng hoặc dùng gói ngoại tuyến. Chưa chạy bộ cài.') from exc


def _cache(home, pin, create):
    # The user cache is always untrusted. Wine receives only a verified private copy.
    current = home
    for part in ('', '.cache', 'novira-bridge-runtimes'):
        if part:
            current = current / part
            if create:
                current.mkdir(mode=0o700, exist_ok=True)
        if not os.path.lexists(current) and not create:
            return None
        info = current.lstat()
        mask = 0o077 if part == 'novira-bridge-runtimes' else 0o022
        if (not stat.S_ISDIR(info.st_mode) or current.resolve(strict=True) != current
                or (os.name == 'posix' and (info.st_uid != os.getuid() or info.st_mode & mask))):
            raise ValueError('Thư mục lưu thư viện không an toàn. Kiểm tra quyền và liên kết.')
    path = current / pin.sha256
    if os.path.lexists(path):
        info = path.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or path.resolve(strict=True) != path
                or (os.name == 'posix' and (info.st_uid != os.getuid() or info.st_mode & 0o077))):
            raise ValueError('Không thể tin cậy tệp trong kho thư viện cá nhân.')
        return path
    return path if create else None


def cached(home, app):
    return _cache(home, profile(app).pin, False) is not None


def stage(home, app, scratch, allow_download, cancelled):
    """Copy or fetch before creating the prefix. Never use a cache path as the MSI operand."""
    item = profile(app)
    pin = item.pin
    if cancelled.is_set():
        raise ValueError('Đã hủy tải.')
    path = _cache(home, pin, allow_download)
    if path is None:
        raise ValueError('Không còn bản lưu. Hãy xác nhận lại trước khi tải.')
    if not os.path.lexists(path):
        if not allow_download:
            raise ValueError('Thiếu quyền tải thư viện.')
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            partial = Path(tmp) / pin.name
            with open(partial, 'xb', opener=lambda p, f: os.open(p, f, 0o600)) as dest:
                _download(item, dest, cancelled)
                dest.flush()
                os.fsync(dest.fileno())
            office.check_file(partial.parent, pin)
            if cancelled.is_set():
                raise ValueError('Đã hủy tải.')
            try:
                os.link(partial, path)  # Atomic publish, never replace an existing file.
            except FileExistsError:
                pass
    if _cache(home, pin, False) != path:
        raise ValueError('Kho thư viện đã thay đổi.')
    target = Path(scratch) / pin.name
    with target.open('xb') as dest:
        office.check_file(path.parent, office.FilePin(path.name, pin.size, pin.sha256), dest)
    return target
