"""Make an offline QA-only test CD. Never include in a NOVIRA image."""
import hashlib
import io
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT / 'artifacts/qa'
sys.path.insert(0, str(ROOT / 'artifacts/toolchain/python'))
import pycdlib

# WineHQ Noble InRelease, signed 2026-12-12. See docs/compatibility/novira-preview9.md.
FILES = {
    'p9/wine-devel_11.7~noble-1_amd64.deb': 'a10f5a44f8bc5470310dad60b78f785d6320c25e17911efde52b5712ee1a9259',
    'p9/wine-devel-amd64_11.7~noble-1_amd64.deb': 'a0c11ff581efeb832ce23f00fc134cf805cf492adfebda1c500e1b24221301c4',
    'p9/wine-devel-i386_11.7~noble-1_i386.deb': '3a42b05e32ec41a1674911a07c63c40eb7dbf1c46f173a800d46e22be0870b56',
    'windows9/7z2606-x64.exe': '9b697f65ecc2d9b0152f5ee96d72dde522a7827690349d9307935dacf40f42ec',
    'windows9/7z2606-x64.msi': '6dc822569e777d9a3ecd5ffcbc22b55600af87e6c5d9810a64e8566cf5a4af9f',
    'ZaloSetup-26.11.12.exe': 'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8',
}


OFFICE = {
    'p9/UltraViewer_setup_6.6.133_vi.exe': 'f11024f029b9cdf398b799aaf0c8b436d185ed4432c0a8f6e3086920beccb93b',
    'p9/tax/iTaxViewer2.9.3.exe': 'fa6aeb62809a4a0bbf8c844a459ead9fbfaad1d81505c33b24a86d2509b977c1',
    'p9/tax/HTKK_v5.8.6_signed/HTKK.msi': '1c16df104b8e55358960e727e29b0c69a65ee613a57c631f35d774c990a8fc21',
    'p9/tax/HTKK_v5.8.6_signed/Data1.cab': 'e471432fc2d60825924420ad24d73fde025fec38893cf5eeef95f313d1b959f1',
}


def main():
    if sys.argv[1:] not in ([], ['--office']):
        sys.exit('Use --office to include isolated office fixtures')
    office = bool(sys.argv[1:])
    output = QA / ('customos-packages-dev25-office.iso' if office else 'customos-packages-dev25.iso')
    iso = pycdlib.PyCdlib()
    iso.new(interchange_level=3, rock_ridge='1.09', vol_ident='NOVIRA_QA25')
    sums = ''
    for i, (relative, digest) in enumerate((FILES | (OFFICE if office else {})).items()):
        f = QA / relative
        if f.resolve(strict=True) != f:
            raise ValueError('Link')
        with f.open('rb') as src:
            if hashlib.file_digest(src, 'sha256').hexdigest() != digest:
                raise ValueError(f.name)
        iso.add_file(str(f), iso_path=f'/QA{i}.BIN;1', rr_name=f.name)
        sums += digest + '  ' + f.name + '\n'
    iso.add_fp(io.BytesIO(sums.encode()), len(sums), iso_path='/SUMS.TXT;1', rr_name='SHA256SUMS')
    with output.open('xb') as dest:
        iso.write_fp(dest)
    iso.close()
    with output.open('rb') as src:
        print('CD', hashlib.file_digest(src, 'sha256').hexdigest())
    print('SHA256SUMS', hashlib.sha256(sums.encode()).hexdigest())


if __name__ == '__main__':
    main()
