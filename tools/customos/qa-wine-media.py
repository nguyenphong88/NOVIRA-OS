"""Create a local read-only test CD. Never distribute the payloads."""
from pathlib import Path
import hashlib
import io
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'artifacts/toolchain/python'))
import pycdlib

# Ubuntu noble universe Packages on customos-builder, 64-bit only.
# 7-Zip release asset digests from https://github.com/ip7z/7zip/releases/tag/26.06
PINS = {
    'libcapi20-3t64_3.27-3.1build1_amd64.deb':'64ccf24d0db21787b4b958d17cec730474069b1bac80d5e8fdf6067411da6482',
    'libz-mingw-w64_1.3.1+dfsg-1_all.deb':'eb4ffd7e941578c58a323331b6b6953cef8a0bd61d6e0ba82f1b9b6e66650d16',
    'libwine_9.0~repack-4build3_amd64.deb':'eb421a3660bfdc090d70ce16b06aadfde1c2bce2593292023e520988f45d009e',
    'wine64_9.0~repack-4build3_amd64.deb':'7f4f912b21917f28c281c99e3244ee801be2e20f0a23cd9f6d37acc97f5041ff',
    'wine_9.0~repack-4build3_all.deb':'5606f0f5677ac0fb882e3fdc8ce03a60232cdf2930e912ed3e42db2b9e0d5f7f',
    '7z2606-x64.exe':'9b697f65ecc2d9b0152f5ee96d72dde522a7827690349d9307935dacf40f42ec',
    '7z2606-x64.msi':'6dc822569e777d9a3ecd5ffcbc22b55600af87e6c5d9810a64e8566cf5a4af9f',
}


def main():
    qa = ROOT / 'artifacts/qa'
    output = qa / 'customos-packages-wine9.iso'
    iso = pycdlib.PyCdlib()
    iso.new(interchange_level=3, rock_ridge='1.09', vol_ident='NOVIRA_WINE_QA')
    for i, (name, pin) in enumerate(PINS.items()):
        path = qa / 'windows9' / name
        if path.resolve(strict=True) != path or hashlib.sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(name)
        iso.add_file(str(path), iso_path=f'/QA{i}.BIN;1', rr_name=name)
    data = ''.join(f'{pin}  {name}\n' for name, pin in PINS.items()).encode()
    iso.add_fp(io.BytesIO(data), len(data), iso_path='/SHA256SUM;1', rr_name='SHA256SUMS')
    with output.open('xb') as f:
        iso.write_fp(f)
    iso.close()
    print(hashlib.sha256(output.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
