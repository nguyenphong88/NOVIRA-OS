"""Make a read-only QA ISO from an explicit project-local path/hash manifest."""
import hashlib
import io
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / 'artifacts/toolchain/python'))
import pycdlib

manifest = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
output = (root / manifest['output']).resolve()
if not output.is_relative_to(root / 'artifacts/qa') or not output.name.startswith('customos-packages-') or output.suffix != '.iso' or output.exists():
    raise SystemExit('Require a new named QA package ISO')
packages = []
for item in manifest['packages']:
    path = (root / item['path']).resolve(strict=True)
    if not path.is_relative_to(root) or path.suffix != '.deb' or hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
        raise SystemExit('Package path/hash mismatch')
    packages.append((path, item['sha256']))
iso = pycdlib.PyCdlib()
iso.new(interchange_level=3, joliet=3, rock_ridge='1.09', vol_ident='CUSTOMOS_QA')
for index, (path, _) in enumerate(packages):
    iso.add_file(str(path), iso_path=f'/PKG{index}.DEB;1', rr_name=path.name, joliet_path='/' + path.name)
sums = ''.join(f'{digest}  {path.name}\n' for path, digest in packages).encode()
iso.add_fp(io.BytesIO(sums), len(sums), iso_path='/SHA256SUM;1', rr_name='SHA256SUMS', joliet_path='/SHA256SUMS')
iso.write(str(output))
iso.close()
print(output)
