"""Offline trial. Fixed installer fingerprints, no remote profiles or execution."""
from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import stat
from tempfile import TemporaryDirectory

from runtime_catalog import identify_runtime


def file_identity(st):
    """Compare one descriptor and its path. Python 3.14 on Windows reports
    creation time vs metadata change differently for lstat/fstat. Linux checks ctime.
    """
    stamp = getattr(st, 'st_birthtime_ns', None) if os.name == 'nt' else st.st_ctime_ns
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, stamp


@dataclass(frozen=True)
class FilePin:
    name: str
    size: int
    sha256: str


MSI = FilePin('HTKK.msi', 1426432, '1c16df104b8e55358960e727e29b0c69a65ee613a57c631f35d774c990a8fc21')
HTKK_MAIN = 'Program Files (x86)/HTKK/Project/HTKK.exe'
HTKK_MAIN_SHA256 = '78a074c62b0b674d1aac962bdfb882872b85611199f5804112b34ad1f595d3a5'
MONO = FilePin('wine-mono-11.0.0-x86.msi', 86029824,
               'd7efede0b9bdcf52134f8cd6ced59d9fece976f70b11a400bdb47b864569cd27')
MONO_CORE = FilePin('drive_c/windows/mono/mono-2.0/lib/mono/4.5/mscorlib.dll', 4677632,
                    'ea40cb9dcad1bd96221ab9a826dd0cce298e57d75f06087b8c7b69319c0e6137')
CAB = FilePin('Data1.cab', 86372473, 'e471432fc2d60825924420ad24d73fde025fec38893cf5eeef95f313d1b959f1')
SETUP = FilePin('setup.exe', 1585184, 'b7249b648770f0d8a3841ebbd95f0ee9c8f73fddea40da0a4dde1dbd65e23788')
PREREQ = 'ISSetupPrerequisites/{74B208DA-5058-4651-98C8-33CEB941E7EC}/'
WRAPPER = (
    SETUP,
    FilePin('Setup.ini', 5256, 'ca93260bc0d2d09323c0df82158780d7d1b91eedf8ddb2fb533f00196de4cb5e'),
    FilePin('0x0409.ini', 22490, '089d3068e42958dd2c0aec668e5b7e57b7584aca5c77132b1bcbe3a1da33ef54'),
    FilePin(PREREQ + 'dotNetFx35setup.exe', 2869264, 'c05a019ce69c2e6973e464f381c2b0b618ad9b135ca5275b052febf64c9f9257'),
    FilePin(PREREQ + 'Helper.exe', 128472, '2812ce780e6c3bd583d863e2520ac008bec0da3ca4fa8243296f9a00655b2e02'),
)
ITAX = FilePin('iTaxViewer2.9.3.exe', 67214906, 'fa6aeb62809a4a0bbf8c844a459ead9fbfaad1d81505c33b24a86d2509b977c1')
ITAX_MAIN = 'Program Files (x86)/iTax Viewer/iTaxViewer.exe'
ITAX_MAIN_SHA256 = 'b579e63b0d598f1228408fca36e20f51c3d0cad6451691f58ff553458d386b5f'
ITAX_JAVA = {
    'jre/bin/java.exe': 'b36a25af2d0ae18c1e891d63910c77dad0f0d1361a21644897ddd0a1fa9fa44c',
    'itaxviewer.jar': '5ac31cba3990221004376883d9b90d5a55339f49bf6bc97c56542ed27bfa9f4e',
    'itaxviewer_lib/swt.jar': 'be0cdc13c30dccf963644ab6a60de77adbe5a87b8863416032d7184f94604b73',
}
ULTRA = FilePin('UltraViewer_setup_6.6.133_vi.exe', 3708712, 'f11024f029b9cdf398b799aaf0c8b436d185ed4432c0a8f6e3086920beccb93b')
ZALO_SETUP = 'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8'
# Recognition for data protection only. No runtime approval for this older EXE.
ZALO_OLD_SETUP = '65ccc7667d2da32a8eaea8cb26b793573455bed9e61e893cf699a52236831c9f'
CRM = FilePin('TCSOFTCRMv5.0.8.msi', 28620288,
              '0644b57948727b2c14d81e769eda1881871e0f332e7cbb96b1a29678f317ef1a')
CRM_MAIN = 'Program Files (x86)/TCSOFT/TCSOFTCRMv5.0.8/Accounts.exe'
CRM_MAIN_SHA256 = 'f792ebd500aedf2e5ffae4f613a5c4e699a3f308174903862d6712fb7c0288e4'
# Shortcut.Icon_ _55D209D13D438754F59775.exe, index 0, is an ICO stream.
# Only this pinned MSI has the verified contiguous copy at this offset.
CRM_ICON_OFFSET = 322560
CRM_ICON = FilePin('Icon._55D209D13D438754F59775.exe', 22486,
                   'f8698f1d01947966bb1c472ce8d5330c02d6f850b633c9bee949e44d62bff837')
CRM_SETUP = '1336790c14276081ede71d8119102ae4b8f6db3e6fb43968f9c9865a9c12206c'
MISA_SETUP = 'd848dba6a405e823b868cf26bdb4aa65b6a44bf34bb65510dc47ff68e6e0f1f9'
MANAGED = {MSI.sha256: ('HTKK 5.8.6', HTKK_MAIN, HTKK_MAIN_SHA256),
           CRM.sha256: ('TCSOFT CRM 5.0.8', CRM_MAIN, CRM_MAIN_SHA256)}


def known_installer(key):
    return key in (SETUP.sha256, MSI.sha256, ULTRA.sha256, ITAX.sha256, ZALO_SETUP, ZALO_OLD_SETUP,
                   CRM.sha256, CRM_SETUP, MISA_SETUP)


def check_file(root, pin, destination=None):
    """Read only fixed relative names. Verify the exact bytes staged, if any."""
    path = root / pin.name
    info = path.lstat()
    if (not root.is_absolute() or not path.is_relative_to(root) or path.resolve(strict=True) != path
            or not stat.S_ISREG(info.st_mode) or info.st_size != pin.size):
        raise ValueError('Tệp không đúng: ' + pin.name)
    digest = hashlib.sha256()
    flags = getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0)
    with open(path, 'rb', opener=lambda name, mode: os.open(name, mode | flags)) as src:
        opened = os.fstat(src.fileno())
        if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(info, opened):
            raise ValueError('Tệp đã đổi: ' + pin.name)
        left = pin.size
        while left:
            block = src.read(min(left, 1024 * 1024))
            if not block:
                raise ValueError('Tệp thiếu dữ liệu: ' + pin.name)
            digest.update(block)
            left -= len(block)
            if destination is not None:
                destination.write(block)
        if src.read(1) or digest.hexdigest() != pin.sha256:
            raise ValueError('Sai SHA-256: ' + pin.name)


def crm_icon(msi, executable_digest):
    if executable_digest != CRM_MAIN_SHA256:
        raise ValueError('Sai ứng dụng CRM.')
    # Use the staged copy only. Reuse the streaming hash and retain just the icon.
    class Capture:
        position = 0

        def write(self, block):
            start = CRM_ICON_OFFSET - self.position
            end = start + CRM_ICON.size
            if start < len(block) and end > 0:
                data.extend(block[max(0, start):end])
            self.position += len(block)

    data = bytearray()
    check_file(msi.parent, FilePin(msi.name, CRM.size, CRM.sha256), Capture())
    if len(data) != CRM_ICON.size or hashlib.sha256(data).hexdigest() != CRM_ICON.sha256:
        raise ValueError('Sai biểu tượng CRM.')
    return bytes(data)


def check_itax_java(root):
    """Local QA pins for the observed entry points, not a trust decision on all DLLs."""
    for name, digest in ITAX_JAVA.items():
        path = root / name
        if path.resolve(strict=True) != path:
            raise ValueError('Không dùng liên kết cho Java của iTax Viewer.')
        size = path.lstat().st_size
        if not 0 < size <= 64 * 1024 * 1024:
            raise ValueError('Kích thước tệp Java không hợp lệ.')
        check_file(root, FilePin(name, size, digest))


def htkk_key(entry):
    """Both entry points describe the same application. Never run the web bootstrapper."""
    if entry.name == SETUP.name:
        for pin in WRAPPER:
            check_file(entry.parent, pin)
    elif entry.name != MSI.name:
        raise ValueError('Cần mở HTKK.msi hoặc setup.exe gốc.')
    for pin in (MSI, CAB):
        check_file(entry.parent, pin)
    return MSI.sha256


@contextmanager
def stage_pair(entry, confirmed_key, scratch):
    """Expose only the two verified siblings to the test, never the download directory."""
    if confirmed_key != MSI.sha256 or entry.name not in (MSI.name, SETUP.name):
        raise ValueError('Chưa xác nhận MSI.')
    # A caller starting from the wrapper must also recognize its entire kit.
    # For the MSI itself, check_file hashes the bytes as they are copied.
    if entry.name == SETUP.name:
        for pin in WRAPPER:
            check_file(entry.parent, pin)
    with TemporaryDirectory(dir=scratch) as tmp:
        folder = Path(tmp)
        for pin in (MSI, CAB):
            with (folder / pin.name).open('xb') as target:
                check_file(entry.parent, pin, target)
        yield folder / MSI.name


def dotnet_review(application_key, selected_prefix, runtime_sha256):
    """Check only the local catalog. MSI requires v3.5, not a v4-only installation."""
    if application_key != MSI.sha256 or selected_prefix != application_key:
        raise ValueError('No reviewed .NET choice for this application and prefix')
    candidate = identify_runtime(runtime_sha256)
    if candidate.id != 'net35sp1' or candidate.executable:
        raise ValueError('Only the offline 3.5 SP1 candidate is in scope for review')
    return {'prefix': selected_prefix, 'runtime': candidate.id, 'status': 'BLOCKED',
            'reason': 'mscoree disabled, installation untested'}
