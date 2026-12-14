"""Verify development ISO identity and package metadata without executing payloads."""
import hashlib
import argparse
import io
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / 'artifacts/toolchain/python'))
import pycdlib
p = argparse.ArgumentParser()
p.add_argument('--iso-name', default='CustomOS-0.1-dev-cinnamon-amd64.iso')
p.add_argument('--expected-meta', type=Path)
a = p.parse_args()
if Path(a.iso_name).name != a.iso_name or not a.iso_name.startswith(('CustomOS-', 'NOVIRA-')) or not a.iso_name.endswith('.iso'):
    p.error('Require a CustomOS ISO basename')
path = root / 'artifacts/customos' / a.iso_name
entries = [line.split()[0] for line in (path.parent / 'SHA256SUMS').read_text().splitlines() if line.endswith('  ' + a.iso_name)]
assert len(entries) == 1
expected = entries[0]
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
if a.expected_meta:
    metadata = a.expected_meta.resolve(strict=True)
    assert metadata.is_relative_to(root / 'artifacts/customos')
    assert manifest == (metadata / 'filesystem.manifest').read_bytes()
    assert removal == (metadata / 'filesystem.manifest-remove').read_bytes()
else:
    assert a.iso_name == 'CustomOS-0.1-dev-cinnamon-amd64.iso'
    assert len(manifest.splitlines()) == 2074
    assert hashlib.sha256(manifest).hexdigest() == '93f9593f128a1f692ddfee793cb6e3aa97d34d04917bff9b2d4eb8f15f0d444a'
    assert hashlib.sha256(removal).hexdigest() == 'd1d9aa213049623ac70168e0fc02f9572300413bea306a0267e19e0da3c70714'
if a.iso_name.startswith('NOVIRA-'):
    versions = {'app-center-ui':'0.1.2~dev1', 'desktop-defaults':'0.1.4~dev1',
                'branding':'0.1.2~dev1', 'branding-ubiquity':'0.1.2~dev1',
                'branding-live':'0.1.3~dev1', 'branding-runtime':'0.1.7~dev1',
                'branding-plymouth':'0.1.0~dev2'}
    if a.iso_name in ('NOVIRA-0.1-preview2-cinnamon-amd64.iso',
                      'NOVIRA-0.1-preview3-cinnamon-amd64.iso',
                      'NOVIRA-0.1-preview4-cinnamon-amd64.iso',
                      'NOVIRA-0.1-preview5-cinnamon-amd64.iso',
                      'NOVIRA-0.1-preview6-cinnamon-amd64.iso'):
        versions.update({'app-center-ui':'0.1.3~dev1', 'app-catalog':'0.1.1~dev1',
                         'branding-plymouth':'0.1.0~dev3','branding-live':'0.1.4~dev1'})
        if a.iso_name != 'NOVIRA-0.1-preview2-cinnamon-amd64.iso':
            versions['branding-live']='0.1.5~dev1'
        if a.iso_name in ('NOVIRA-0.1-preview4-cinnamon-amd64.iso',
                          'NOVIRA-0.1-preview5-cinnamon-amd64.iso',
                          'NOVIRA-0.1-preview6-cinnamon-amd64.iso'):
            versions.update({'branding':'0.1.3~dev1', 'branding-ubiquity':'0.1.3~dev1',
                             'app-center-ui':'0.1.4~dev2', 'app-catalog':'0.1.2~dev1',
                             'desktop-defaults':'0.1.5~dev1', 'branding-runtime':'0.1.8~dev1'})
            if a.iso_name == 'NOVIRA-0.1-preview5-cinnamon-amd64.iso':
                versions.update({'desktop-defaults':'0.1.7~dev1', 'branding-runtime':'0.1.10~dev1'})
            if a.iso_name == 'NOVIRA-0.1-preview6-cinnamon-amd64.iso':
                versions.update({'desktop-defaults':'0.1.8~dev2', 'branding-runtime':'0.1.10~dev1',
                                 'app-center-ui':'0.1.5~dev1', 'app-catalog':'0.1.3~dev1'})
                previous = path.parent / 'novira-preview5-meta'
                before = dict(line.split() for line in (previous / 'filesystem.manifest').read_bytes().splitlines())
                for key in ('desktop-defaults', 'app-center-ui', 'app-catalog'):
                    before[('customos-' + key).encode()] = versions[key].encode()
                assert len(manifest.splitlines()) == len(before) == 2077
                assert dict(line.split() for line in manifest.splitlines()) == before
                assert removal == (previous / 'filesystem.manifest-remove').read_bytes()
                boot = iso.eltorito_boot_catalog
                assert boot.initial_entry.boot_indicator == 0x88
                assert any(section.platform_id == 0xef and entry.boot_indicator == 0x88
                           for section in boot.sections for entry in section.section_entries)
                for filename in ('filesystem.squashfs', 'initrd.lz', 'vmlinuz', 'filesystem.size'):
                    md5 = hashlib.md5()
                    with iso.open_file_from_iso(rr_path='/casper/' + filename) as stream:
                        while chunk := stream.read(4 * 1024 * 1024):
                            md5.update(chunk)
                    assert f'{md5.hexdigest()}  ./casper/{filename}' in sums.splitlines(), filename
            assert not any(row.startswith((b'novira-windows-bridge ', b'wine32:', b'wine64 '))
                           for row in manifest.splitlines())
        assert b'menuentry "NOVIRA (compatibility mode)"' in read('/boot/grub/grub.cfg')
    elif a.iso_name != 'NOVIRA-0.1-preview1-cinnamon-amd64.iso':
        p.error('Review version requirements for this NOVIRA image')
    for package,version in versions.items():
        assert f'customos-{package} {version}'.encode() in manifest.splitlines(), package
    for name in ('/boot/grub/grub.cfg','/isolinux/live.cfg','/boot/grub/live-theme/theme.txt'):
        text=read(name)
        assert b'NOVIRA' in text and b'CustomOS' not in text and b'CaramOS' not in text, name
    assert b'customos-branding-plymouth' not in removal.splitlines()
    assert b'customos-branding-live' in removal.splitlines()
else:
    assert b'customos-app-center-ui 0.1.1~dev1\n' in manifest
assert b'customos-live-integrity-policy 0.1.1\n' in manifest
assert not any(line.startswith(b'libreoffice') for line in manifest.splitlines())
for name, payload in (('filesystem.manifest', manifest), ('filesystem.manifest-remove', removal)):
    assert f'{hashlib.md5(payload).hexdigest()}  ./casper/{name}' in sums
iso.close()
record = {'iso_sha256': expected, 'bytes': path.stat().st_size, 'packages': len(manifest.splitlines()),
          'manifest_exact': True, 'removal_policy_exact': True, 'metadata_md5_covered': True,
          'installed_boot_test': 'NOT RUN', 'physical_hardware': 'NOT RUN'}
(path.parent / (path.stem + '-metadata-verification.json')).write_text(json.dumps(record, indent=2), encoding='utf-8')
print(json.dumps(record))
