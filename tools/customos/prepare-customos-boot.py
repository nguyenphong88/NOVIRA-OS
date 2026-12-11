"""Extract diagnostic boot inputs only from a hash-verified project ISO."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / 'artifacts/toolchain/python'))
import pycdlib
p = argparse.ArgumentParser()
p.add_argument('--iso-name', default='CustomOS-0.1-dev-cinnamon-amd64.iso')
a = p.parse_args()
if Path(a.iso_name).name != a.iso_name or not a.iso_name.startswith(('CustomOS-', 'NOVIRA-')) or not a.iso_name.endswith('.iso'):
    p.error('Require a CustomOS ISO basename')
iso_path = root / 'artifacts/customos' / a.iso_name
matches = [line.split()[0] for line in (iso_path.parent / 'SHA256SUMS').read_text().splitlines() if line.endswith('  ' + a.iso_name)]
if len(matches) != 1:
    raise SystemExit('Require one checksum entry')
with iso_path.open('rb') as stream:
    digest = hashlib.file_digest(stream, 'sha256').hexdigest()
if digest != matches[0]:
    raise SystemExit('ISO checksum mismatch')
destination = root / 'artifacts/qa/customos-boot-inputs' / digest[:16]
destination.mkdir(parents=True, exist_ok=True)
iso = pycdlib.PyCdlib()
iso.open(str(iso_path))
for relative in ('casper/vmlinuz', 'casper/initrd.lz', '.disk/casper-uuid-generic'):
    output = io.BytesIO()
    iso.get_file_from_iso_fp(output, rr_path='/' + relative)
    (destination / Path(relative).name).write_bytes(output.getvalue())
iso.close()
(destination / 'provenance.json').write_text(json.dumps({'iso': a.iso_name, 'sha256': digest}), encoding='utf-8')
print(destination)
