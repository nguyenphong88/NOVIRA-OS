"""Local QA only. No network access, no ISO builder or release stage."""
from pathlib import Path
import hashlib
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / 'artifacts/toolchain/python'))
import pycdlib

files = {
    'p10/novira-windows-bridge_0.1~lab12.18_amd64.deb': '200d1da8da1020024a6973523cb59d0b4f61bf53975f971a9f534badd1b9f87e',
    'p9/wine-devel_11.7~noble-1_amd64.deb': 'a10f5a44f8bc5470310dad60b78f785d6320c25e17911efde52b5712ee1a9259',
    'p9/wine-devel-amd64_11.7~noble-1_amd64.deb': 'a0c11ff581efeb832ce23f00fc134cf805cf492adfebda1c500e1b24221301c4',
    'p9/wine-devel-i386_11.7~noble-1_i386.deb': '3a42b05e32ec41a1674911a07c63c40eb7dbf1c46f173a800d46e22be0870b56',
    'ZaloSetup-26.11.12.exe': 'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8',
}
qa = root / 'artifacts/qa'
dest = qa / 'customos-packages-dev31-lab1218.iso'
if dest.resolve() != dest or dest.exists():
    sys.exit('Expected a fresh local QA disk')
iso = pycdlib.PyCdlib()
iso.new(interchange_level=3, joliet=3, rock_ridge='1.09', vol_ident='NV31LAB')
for index, (name, digest) in enumerate(files.items()):
    src = qa / name
    if src.resolve(strict=True) != src or not src.is_file():
        sys.exit('Expected a local QA file')
    with src.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != digest:
            sys.exit('Wrong QA file')
    iso.add_file(str(src), iso_path=f'/TEST{index}{src.suffix.upper()};1',
                 rr_name=src.name, joliet_path='/' + src.name)
with dest.open('xb') as stream:
    iso.write_fp(stream)
iso.close()
with dest.open('rb') as stream:
    print(hashlib.file_digest(stream, 'sha256').hexdigest())
