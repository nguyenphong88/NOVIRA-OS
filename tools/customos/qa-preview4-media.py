"""Make a local read-only review CD. No archive paths are extracted to disk."""
from pathlib import Path
import argparse
import hashlib
import io
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'artifacts/toolchain/python'))
import pycdlib

PIN = '94a7989a10b2ff174b6346ea4207552b8a89e9a9e57cc1f13ec535ca20072471'
GL_PIN = '8bc9509c1fef27074655aa7ccf35584e02b7daa0262148ae3739372c5fc15891'
P5_PIN = '8c05a69f616c0cf4520d3045606dbd1f444c01712eee52c880a0072384400ef3'
DELTA_PIN = 'b2fb61ac6369be53b84fe1b5f2e651f6ab2874b3c604396a72bd0c5e2cd587a5'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--gl-only', action='store_true', help='Separate Wine graphics experiment CD')
    options.add_argument('--p5-lab', action='store_true', help='Desktop and login upgrade lab CD')
    options.add_argument('--p5-delta', action='store_true', help='Only the two revised desktop packages and checks')
    args = parser.parse_args()
    gl = args.gl_only
    qa = ROOT / 'artifacts/qa'
    src = qa / ('gl-only.tar' if gl else 'preview4-0dba877/preview4-debs.tar')
    out = qa / ('customos-packages-gl32.iso' if gl else 'customos-packages-preview4.iso')
    pin = GL_PIN if gl else PIN
    if args.p5_lab:
        src, out, pin = qa / 'p5-packages.tar', qa / 'customos-packages-p5.iso', P5_PIN
    if args.p5_delta:
        src, out, pin = qa / 'p5-delta.tar', qa / 'customos-packages-p5delta.iso', DELTA_PIN
    with src.open('rb') as fp:
        if hashlib.file_digest(fp, 'sha256').hexdigest() != pin:
            raise ValueError('Unreviewed package set')
        fp.seek(0)
        with tarfile.open(fileobj=fp) as tar:
            items = {}
            for line in tar.extractfile('SHA256SUMS').read().decode().splitlines():
                digest, path = line.split()
                if not path.endswith('.deb') or Path(path).name in items:
                    raise ValueError(path)
                member = tar.getmember(path)
                data = tar.extractfile(member).read()
                if not member.isfile() or hashlib.sha256(data).hexdigest() != digest:
                    raise ValueError(path)
                items[Path(path).name] = data
    if args.p5_delta:
        if set(items) != {'customos-desktop-defaults_0.1.7~dev1_all.deb',
                          'customos-branding-runtime_0.1.10~dev1_all.deb', 'novira-windows-bridge.deb'}:
            raise ValueError('Unexpected delta package names')
        del items['novira-windows-bridge.deb']
        items['session.py'] = (ROOT / 'tools/customos/qa-p5-session.py').read_bytes()
    elif len(items) != (40 if gl else 6):
        raise ValueError('Unexpected inventory')
    if not gl:
        items['installed.py'] = (ROOT / 'tools/customos/qa-installed-branding.py').read_bytes()
        items['landscapes.sha256'] = (ROOT / 'custom/desktop/landscapes.sha256').read_bytes()
    items['SHA256SUMS'] = ''.join(f'{hashlib.sha256(b).hexdigest()}  {k}\n'
                                   for k, b in items.items()).encode()
    cd = pycdlib.PyCdlib()
    cd.new(interchange_level=3, rock_ridge='1.09', vol_ident='NOVIRA_GL32' if gl else
           ('NOVIRA_P5_DELTA' if args.p5_delta else 'NOVIRA_P5_LAB' if args.p5_lab else 'NOVIRA_P4'))
    for i, (name, data) in enumerate(items.items()):
        cd.add_fp(io.BytesIO(data), len(data), iso_path=f'/A{i}.BIN;1', rr_name=name)
    with out.open('xb') as dest:
        cd.write_fp(dest)
    cd.close()
    cd = pycdlib.PyCdlib()
    cd.open(str(out))
    for name, expected in items.items():
        check = io.BytesIO()
        cd.get_file_from_iso_fp(check, rr_path='/' + name)
        if check.getvalue() != expected:
            raise ValueError(name)
    cd.close()
    print(out.name, hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
