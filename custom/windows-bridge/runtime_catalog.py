"""Local identification only. No downloads or installation at import time."""
from typing import NamedTuple


class Runtime(NamedTuple):
    id: str
    title: str
    filename: str
    architecture: str
    url: str
    sha256: str
    caution: str
    executable: bool = False


def _vc(arch, digest):
    return Runtime(
        'vc14-' + arch, 'Visual C++ v14 14.52.37025 (' + arch + ')',
        f'vc_redist.{arch}.exe', arch,
        'https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist?view=msvc-170',
        digest, 'Chọn theo kiến trúc ứng dụng. Bản mới hơn cần được kiểm tra lại.', True)


# SHA-256 computed from Microsoft downloads 2026-12-16. VC Authenticode valid.
# DirectX and .NET 3.5 also match Winetricks helper_directx_Jun2010 and dotnet35sp1.
# .NET 4.8 uses Microsoft's offline ENU package (121346568 bytes, fwlink 2088631).
# Verify replacements individually before changing pins. No redistribution.
RUNTIMES = (
    _vc('x86', '067b997e8e2d444eda6f5adce816fcab23154192c4c04f8eebb24b01a757f4bf'),
    _vc('x64', '7aca0477c32519e54d888102ecf02495c8c05f83d61858a73bf75958ddc29835'),
    Runtime('directx-jun2010', 'DirectX End-User Runtimes (June 2010)',
            'directx_Jun2010_redist.exe', 'x86+x64',
            'https://www.microsoft.com/en-us/download/details.aspx?id=8109',
            '053f76dcbb28802e23341b6a787e3b0791c0fa5c8d4d011b1044172dbf89c73b',
            'Gói này chỉ giải nén. Cần kiểm thử DXSETUP.exe trước khi cho phép cài.'),
    Runtime('net35sp1', '.NET Framework 3.5 SP1 (2.0 SP2)',
            'dotnetfx35.exe', 'x86+x64',
            'https://download.microsoft.com/download/2/0/e/20e90413-712f-438c-988e-fdaa79a8ac3d/dotnetfx35.exe',
            '0582515bde321e072f8673e829e175ed2e7a53e803127c50253af76528e66bc1',
            'Bao gồm .NET 2.0 SP2. Bridge đang tắt mscoree. Chưa hỗ trợ cài đặt.'),
    Runtime('net48', '.NET Framework 4.8', 'NDP48-x86-x64-AllOS-ENU.exe', 'x86+x64',
            'https://download.microsoft.com/download/f/3/a/f3a6af84-da23-40a5-8d1c-49cc10c8e76f/NDP48-x86-x64-AllOS-ENU.exe',
            '0a3a390c47e639d0f7fc65b21195fee6b7f65b066f80f70c60fab191d14b7e40',
            'Không thay thế .NET 2.0 SP2. Bridge đang tắt mscoree. Chưa hỗ trợ cài đặt.'),
)


def identify_runtime(digest: str) -> Runtime:
    for item in RUNTIMES:
        if item.sha256 == digest:
            return item
    raise ValueError('SHA-256 không khớp với bộ cài thư viện đã duyệt.')
