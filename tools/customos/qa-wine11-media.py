"""Make a private, read-only QA disc from verified WineHQ Noble and Zalo packages."""
import hashlib
import io
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
qa = root / 'artifacts/qa'
sys.path.insert(0, str(root / 'artifacts/toolchain/python'))
import pycdlib

pins = {
    'wine-stable_11.0.0.0~noble-1_amd64.deb': '04e7b4b995262c734019099d93277d8f219f7d180ebb65b5ccb3df7f97be1078',
    'wine-stable-amd64_11.0.0.0~noble-1_amd64.deb': '6cb835e2171b5572b17f1c06729735c2c7e40178239d7fa6c29ef14bd9b40d16',
    'wine-stable-i386_11.0.0.0~noble-1_i386.deb': 'b322b50f9e8bd59687840d9a7bad10d70b12ef9bdb873298e858ff93a6205e56',
    'ZaloSetup-26.11.12.exe': 'dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8',
    'novira-windows-bridge.deb': '644e7872b710c23b596befb6aa3a5a252fe37b94e8f5715dd5313b10cd5c3c1a',
}
iso = pycdlib.PyCdlib()
iso.new(interchange_level=3, rock_ridge='1.09', vol_ident='NOVIRA_W11')
for i, (name, digest) in enumerate(pins.items()):
    folder = 'wine11' if name.startswith('wine-') else 'lab11.2' if name.startswith('novira-') else ''
    path = qa / folder / name
    with path.open('rb') as file:
        if path.resolve() != path or hashlib.file_digest(file, 'sha256').hexdigest() != digest:
            raise ValueError(name)
    iso.add_file(str(path), iso_path=f'/QA{i}.BIN;1', rr_name=name)
checks = ''.join(f'{digest}  {name}\n' for name, digest in pins.items()).encode()
iso.add_fp(io.BytesIO(checks), len(checks), iso_path='/SHA256SUM;1', rr_name='SHA256SUMS')
with (qa / 'customos-packages-wine11.iso').open('xb') as out:
    iso.write_fp(out)
iso.close()
print('SHA256SUMS', hashlib.sha256(checks).hexdigest())
