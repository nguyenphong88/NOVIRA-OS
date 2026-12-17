"""Prepare local test downloads and confirm .001 reassembly. Does not contact GitHub."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / 'artifacts/customos'
OUTPUT = ROOT / 'artifacts/releases/preview10-r2'
NAME = 'NOVIRA-0.1-preview10-r2-cinnamon-amd64'
BRIDGE = '327eb5b2867f210bb5da6f6b390f61b6125ae6f8'
CHUNK = 1800 * 1024 * 1024


def digest(path):
    with path.open('rb') as src:
        return hashlib.file_digest(src, 'sha256').hexdigest()


def prepare(seven):
    src = INPUT / (NAME + '.iso')
    check = json.loads((INPUT / (NAME + '-metadata-verification.json')).read_text())
    if not all(check[k] for k in ('manifest_exact', 'removal_policy_exact', 'metadata_md5_covered')):
        raise ValueError('Finish metadata checks first')
    if src.resolve() != src or digest(src) != check['iso_sha256'] or src.stat().st_size != check['bytes']:
        raise ValueError('Unexpected ISO or digest')
    if OUTPUT.resolve() != OUTPUT or OUTPUT.exists():
        raise ValueError('Use an empty, new release directory')
    OUTPUT.mkdir(parents=True)
    if shutil.disk_usage(OUTPUT).free < 3 * check['bytes']:
        raise ValueError('Insufficient space')
    parts = []
    with src.open('rb') as stream:
        while stream.tell() < check['bytes']:
            part = OUTPUT / f'{src.name}.{len(parts)+1:03}'
            with part.open('xb') as out:
                for _ in range(CHUNK // (4 << 20)):
                    block = stream.read(4 << 20)
                    if not block:
                        break
                    out.write(block)
            parts.append(part)
    if len(parts) != 3 or any(p.stat().st_size >= 2**31 for p in parts):
        raise ValueError('Review GitHub download sizes')
    reconstructed = OUTPUT / 'verify'
    subprocess.run([seven, 'x', str(parts[0]), '-o' + str(reconstructed), '-y'], check=True)
    if digest(reconstructed / src.name) != check['iso_sha256']:
        raise ValueError('7-Zip reassembly failed')
    archive = OUTPUT / 'novira-windows-bridge-lab12.13-source.zip'
    with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED) as out:
        for f in ('bridge.py', 'associations.py', 'native_icon.py', 'office_bundle.py', 'runtime_catalog.py', 'build.sh'):
            raw = subprocess.check_output(['git', 'show', BRIDGE + ':custom/windows-bridge/' + f], cwd=ROOT)
            out.writestr(f, raw.replace(b'\r\n', b'\n'))
        out.write(ROOT / 'LICENSE', 'LICENSE')
        out.write(ROOT / 'LICENSES.md', 'LICENSES.md')
        out.writestr('README.txt', 'NOVIRA Windows Bridge lab12.13\nSource commit ' + BRIDGE
                     + '\nLinux amd64 build with dpkg-deb and Bash\numask 022\nSOURCE_DATE_EPOCH=0 bash build.sh\n')
    with (OUTPUT / 'SHA256SUMS').open('x', encoding='ascii', newline='\n') as out:
        for f in [src, *parts, archive]:
            out.write(digest(f) + '  ' + f.name + '\n')
    print('Verified reconstructed ISO', check['iso_sha256'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seven-zip', required=True)
    prepare(parser.parse_args().seven_zip)
