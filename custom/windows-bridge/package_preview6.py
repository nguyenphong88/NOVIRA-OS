"""Build the local lab9 kit from the reviewed DEB and Preview 6 manifest."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1] / 'artifacts'
PIN = 'dd0276786ba2af26bce1069461d6aaa09403b680120fbdb90e5b7857c17c525f'
MANIFEST = 'c8bce3b7e9f1e540e7610952087c8c81efa4f5b390a1aa7f307987b0204133ee'


def package():
    deb = (ART / 'qa/lab9/novira-windows-bridge.deb').read_bytes()
    manifest = (ART / 'customos/novira-preview6-meta/filesystem.manifest').read_bytes()
    if sha256(deb).hexdigest() != PIN or sha256(manifest).hexdigest() != MANIFEST:
        raise ValueError('Unexpected package or target manifest')
    versions = dict(line.split() for line in manifest.decode().splitlines())
    script = (HERE / 'preview5.sh').read_text(encoding='utf8')
    guide = (HERE / 'THU-PREVIEW5.txt').read_text(encoding='utf8')
    old = 'customos-desktop-defaults=0.1.7~dev1 customos-branding-runtime=0.1.10~dev1'
    if script.count(old) != 1 or PIN not in script:
        raise ValueError('Review changed installer')
    checks = ' '.join(k + '=' + versions[k] for k in ('customos-desktop-defaults',
                       'customos-branding-runtime', 'customos-app-catalog', 'customos-app-center-ui'))
    script = script.replace(old, checks).replace('Preview 5', 'Preview 6')
    guide = guide.replace('Preview 5', 'Preview 6').replace('preview5.sh', 'preview6.sh')
    files = {'novira-windows-bridge.deb': deb, 'preview6.sh': script.encode(),
             'THU-PREVIEW6.txt': guide.encode()}
    zip_path = ART / 'customos/NOVIRA-Bridge-lab9-Preview6.zip'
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
    package()
