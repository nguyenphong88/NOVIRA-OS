"""Create a local read-only test CD. Never distribute the payloads."""
from pathlib import Path
import argparse
import hashlib
import io
import tarfile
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
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    for revision in ('lab6', 'lab7', 'lab8', 'lab9', 'lab10', 'lab11'):
        group.add_argument('--' + revision, action='store_const', const=revision, dest='lab',
                           help='Local-only Bridge and VC14 validation disc')
    lab = parser.parse_args().lab
    qa = ROOT / 'artifacts/qa'
    output = qa / f'customos-packages-{lab or "wine9"}.iso'
    iso = pycdlib.PyCdlib()
    iso.new(interchange_level=3, rock_ridge='1.09', vol_ident='NOVIRA_' + lab.upper() if lab else 'NOVIRA_WINE_QA')
    pins = PINS.copy()
    if lab:
        pins = {k: v for k, v in pins.items() if k.endswith(('.exe', '.msi'))}
        pins.update({
            'vc_redist.x86.exe': '067b997e8e2d444eda6f5adce816fcab23154192c4c04f8eebb24b01a757f4bf',
            'vc_redist.x64.exe': '7aca0477c32519e54d888102ecf02495c8c05f83d61858a73bf75958ddc29835',
        })
    if lab in ('lab10', 'lab11'):
        pins = {k:v for k,v in pins.items() if k.startswith('7z')}
    if lab == 'lab11':
        pins['ZaloSetup-26.11.12.exe'] = 'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8'
    if lab in ('lab7', 'lab8', 'lab9', 'lab10', 'lab11'):
        deb = (qa / lab / 'novira-windows-bridge.deb').read_bytes()
        builds = {'lab11': '43dfc52a29f4457e00ebc9879f41d2cc3c4336e9f4a55df690d9a3946c1c9223',
                  'lab10': 'dca11f4e251ec6550035f92600a4cba524aead3dbd401f341d074f2dd4de92cf',
                  'lab7': '54d81eeca4c03c647b4caed7ca189492e2bf21b159aca7ed376cc3ca06af4f28',
                  'lab8': 'ebdaf746eab2da56add7e7a64486b5d751f8d3f564d45116434270ecf6fa80f3',
                  'lab9': 'dd0276786ba2af26bce1069461d6aaa09403b680120fbdb90e5b7857c17c525f'}
        if hashlib.sha256(deb).hexdigest() != builds[lab]:
            raise ValueError('Unverified Bridge build')
    if lab == 'lab6':
        with (qa / 'p5-delta.tar').open('rb') as fp:
            if hashlib.file_digest(fp, 'sha256').hexdigest() != 'b2fb61ac6369be53b84fe1b5f2e651f6ab2874b3c604396a72bd0c5e2cd587a5':
                raise ValueError('Unknown build')
            fp.seek(0)
            with tarfile.open(fileobj=fp) as archive:
                deb = archive.extractfile('novira-windows-bridge.deb').read()
    if lab:
        iso.add_fp(io.BytesIO(deb), len(deb), iso_path='/BRIDGE.DEB;1', rr_name='novira-windows-bridge.deb')
    for i, (name, pin) in enumerate(pins.items()):
        path = (qa if name.startswith(('vc_redist.', 'ZaloSetup-')) else qa / 'windows9') / name
        if path.resolve(strict=True) != path or hashlib.sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(name)
        iso.add_file(str(path), iso_path=f'/QA{i}.BIN;1', rr_name=name)
    if lab:
        pins['novira-windows-bridge.deb'] = hashlib.sha256(deb).hexdigest()
    data = ''.join(f'{pin}  {name}\n' for name, pin in pins.items()).encode()
    iso.add_fp(io.BytesIO(data), len(data), iso_path='/SHA256SUM;1', rr_name='SHA256SUMS')
    with output.open('xb') as f:
        iso.write_fp(f)
    iso.close()
    check = pycdlib.PyCdlib()
    check.open(str(output))
    for name, expected in pins.items():
        buf = io.BytesIO()
        check.get_file_from_iso_fp(buf, rr_path='/' + name)
        if hashlib.sha256(buf.getvalue()).hexdigest() != expected:
            raise ValueError(name)
    check.close()
    print(hashlib.sha256(output.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
