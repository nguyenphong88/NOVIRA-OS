"""Build a lab9.1 kit for one reviewed preview manifest."""
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1] / 'artifacts'
PIN = '8cb2ea6f9333f559daef7cf5df933ae86ad0c5732e7b2b707c1daecdf69f98b5'
MANIFEST = {'6': 'c8bce3b7e9f1e540e7610952087c8c81efa4f5b390a1aa7f307987b0204133ee',
            '7': '4392543df7c2e771b648c537f62178e20d8f059ffa64aeb243a06040471ef7df'}


def package(target='6'):
    expected = MANIFEST[target]
    deb = (ART / 'qa/lab9.1/novira-windows-bridge.deb').read_bytes()
    manifest = (ART / f'customos/novira-preview{target}-meta/filesystem.manifest').read_bytes()
    if sha256(deb).hexdigest() != PIN or sha256(manifest).hexdigest() != expected:
        raise ValueError('Unexpected package or target manifest')
    versions = dict(line.split() for line in manifest.decode().splitlines())
    script = (HERE / 'preview5.sh').read_text(encoding='utf8')
    guide = (HERE / 'THU-PREVIEW5.txt').read_text(encoding='utf8')
    old = 'customos-desktop-defaults=0.1.7~dev1 customos-branding-runtime=0.1.10~dev1'
    if script.count(old) != 1 or PIN not in script:
        raise ValueError('Review changed installer')
    checks = ' '.join(k + '=' + versions[k] for k in ('customos-desktop-defaults',
                       'customos-branding-runtime', 'customos-app-catalog', 'customos-app-center-ui'))
    script = script.replace(old, checks).replace('Preview 5', 'Preview ' + target)
    guide = guide.replace('Preview 5', 'Preview ' + target).replace('preview5.sh', f'preview{target}.sh')
    files = {'novira-windows-bridge.deb': deb, f'preview{target}.sh': script.encode(),
             f'THU-PREVIEW{target}.txt': guide.encode()}
    zip_path = ART / f'customos/NOVIRA-Bridge-lab9.1-Preview{target}.zip'
    with ZipFile(zip_path, 'x') as output:
        for name, data in files.items():
            entry = ZipInfo(name, (2026, 12, 16, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            output.writestr(entry, data, compress_type=ZIP_DEFLATED)
    with ZipFile(zip_path) as check:
        if check.testzip() or {n: check.read(n) for n in check.namelist()} != files:
            raise ValueError('Archive verification failed')
    digest = sha256(zip_path.read_bytes()).hexdigest()
    zip_path.with_suffix('.zip.sha256').write_bytes((digest + '  ' + zip_path.name + '\n').encode())
    print(digest, zip_path)


if __name__ == '__main__':
    package(*sys.argv[1:])
