"""Verify development ISO identity and package metadata without executing payloads."""
import hashlib
import io
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / 'artifacts/toolchain/python'))
import pycdlib
path = root / 'artifacts/customos/CustomOS-0.1-dev-cinnamon-amd64.iso'
expected = '00618167376d530266e9a7cdd9d0356d4ea69d1641d3995c340c4b3f4351306a'
with path.open('rb') as stream:
    assert hashlib.file_digest(stream, 'sha256').hexdigest() == expected
iso = pycdlib.PyCdlib()
iso.open(str(path))
def read(name):
    buffer = io.BytesIO()
    iso.get_file_from_iso_fp(buffer, rr_path=name)
    return buffer.getvalue()
manifest = read('/casper/filesystem.manifest')
removal = read('/casper/filesystem.manifest-remove')
sums = read('/md5sum.txt').decode()
assert len(manifest.splitlines()) == 2074
assert hashlib.sha256(manifest).hexdigest() == '93f9593f128a1f692ddfee793cb6e3aa97d34d04917bff9b2d4eb8f15f0d444a'
assert hashlib.sha256(removal).hexdigest() == 'd1d9aa213049623ac70168e0fc02f9572300413bea306a0267e19e0da3c70714'
assert b'customos-app-center-ui 0.1.1~dev1\n' in manifest
assert b'customos-live-integrity-policy 0.1.1\n' in manifest
assert not any(line.startswith(b'libreoffice') for line in manifest.splitlines())
for name, payload in (('filesystem.manifest', manifest), ('filesystem.manifest-remove', removal)):
    assert f'{hashlib.md5(payload).hexdigest()}  ./casper/{name}' in sums
iso.close()
record = {'iso_sha256': expected, 'bytes': path.stat().st_size, 'packages': 2074,
          'manifest_exact': True, 'removal_policy_exact': True, 'metadata_md5_covered': True,
          'installed_boot_test': 'NOT RUN', 'physical_hardware': 'NOT RUN'}
(path.parent / 'metadata-verification.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
print(json.dumps(record))
