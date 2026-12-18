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
sys.path.insert(0, str(root / 'custom/windows-bridge'))
import check_iso
if not __debug__:
    raise SystemExit('Verification requires Python assertions enabled')
p = argparse.ArgumentParser()
p.add_argument('--iso-name', default='CustomOS-0.1-dev-cinnamon-amd64.iso')
p.add_argument('--expected-meta', type=Path)
a = p.parse_args()
preview = {f'NOVIRA-0.1-preview{v}-cinnamon-amd64.iso': v for v in range(1, 10)}
preview["NOVIRA-0.1-preview10-r2-cinnamon-amd64.iso"] = 10
preview["NOVIRA-0.1-preview10-r3-cinnamon-amd64.iso"] = 10
preview["NOVIRA-0.1-preview10-r3b-cinnamon-amd64.iso"] = 10
preview["NOVIRA-0.1-preview10-r4-cinnamon-amd64.iso"] = 10
preview["NOVIRA-0.1-preview10-r5-cinnamon-amd64.iso"] = 10
legacy_bridge = a.iso_name == 'NOVIRA-0.1-preview8-bridge-cinnamon-amd64.iso'
revision = 8 if legacy_bridge else preview.get(a.iso_name, 0)
r5 = a.iso_name == 'NOVIRA-0.1-preview10-r5-cinnamon-amd64.iso'
r4 = a.iso_name in ('NOVIRA-0.1-preview10-r4-cinnamon-amd64.iso',
                    'NOVIRA-0.1-preview10-r5-cinnamon-amd64.iso')
r3b = r4 or a.iso_name == 'NOVIRA-0.1-preview10-r3b-cinnamon-amd64.iso'
r3 = r3b or a.iso_name == 'NOVIRA-0.1-preview10-r3-cinnamon-amd64.iso'
bridge = legacy_bridge or revision >= 9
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


class ChecksumSink:
    def __init__(self):
        self.digest = hashlib.md5()
        self.size = 0

    def write(self, data):
        self.digest.update(data)
        self.size += len(data)
        return len(data)


def casper_digest(name):
    # On a multi-extent ISO the Rock Ridge name lookup can select only the
    # last extent. Resolve the first ISO9660 record and stream the full chain.
    record, = (entry for entry in iso.list_children(rr_path='/casper')
               if entry.rock_ridge and entry.rock_ridge.name() == name.encode())
    key = '/' + record.parent.file_identifier().decode() + '/' + record.file_identifier().decode()
    assert iso.get_record(iso_path=key) is record
    size = 0
    while record:
        assert bool(record.file_flags & 0x80) == (record.data_continuation is not None)
        size += record.data_length
        record = record.data_continuation
    sink = ChecksumSink()
    iso.get_file_from_iso_fp(sink, iso_path=key, blocksize=4 * 1024 * 1024)
    assert sink.size == size > 0
    return sink.digest.hexdigest()


manifest = read('/casper/filesystem.manifest')
removal = read('/casper/filesystem.manifest-remove')
sums = read('/md5sum.txt').decode()
if a.expected_meta:
    metadata = a.expected_meta.resolve(strict=True)
    assert metadata.is_relative_to(root / 'artifacts/customos')
    assert manifest == (metadata / 'filesystem.manifest').read_bytes()
    policy = metadata / 'filesystem.manifest-remove'
    if revision == 7 and not policy.exists():
        # P7 exported only its manifest. Independently matched against the P6 policy.
        policy = path.parent / 'novira-preview6-meta/filesystem.manifest-remove'
        assert hashlib.sha256(removal).hexdigest() == '0aa6db2b8b47d9c64f752397f7684d0079ac5e2dc632154760f0b311851a161b'
    assert removal == policy.read_bytes()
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
    if revision >= 2:
        versions.update({'app-center-ui':'0.1.3~dev1', 'app-catalog':'0.1.1~dev1',
                         'branding-plymouth':'0.1.0~dev3','branding-live':'0.1.4~dev1'})
        if revision >= 3:
            versions['branding-live']='0.1.5~dev1'
        if revision >= 4:
            versions.update({'branding':'0.1.3~dev1', 'branding-ubiquity':'0.1.3~dev1',
                             'app-center-ui':'0.1.4~dev2', 'app-catalog':'0.1.2~dev1',
                             'desktop-defaults':'0.1.5~dev1', 'branding-runtime':'0.1.8~dev1'})
            if revision == 5:
                versions.update({'desktop-defaults':'0.1.7~dev1', 'branding-runtime':'0.1.10~dev1'})
            if revision >= 6:
                versions.update({'desktop-defaults':'0.1.8~dev2', 'branding-runtime':'0.1.10~dev1',
                                 'app-center-ui':'0.1.5~dev1', 'app-catalog':'0.1.3~dev1'})
                if revision >= 7:
                    versions.update({'desktop-defaults':'0.1.9~dev1', 'branding-runtime':'0.1.11~dev1',
                                     'app-center-ui':'0.1.6~dev1', 'branding-live':'0.1.6~dev1'})
                if revision >= 8:
                    versions['desktop-defaults'] = '0.1.10~dev1' if revision >= 9 else '0.1.9~dev2'
                    if r3:
                        versions.update({'desktop-defaults':'0.1.11~dev1','app-center-ui':'0.1.7~dev1','branding-live':'0.1.7~dev1'})
                    if r4:
                        for name, pin in (check_iso.R5_PINS if r5 else check_iso.R4_PINS).items():
                            if name.startswith('customos-'):
                                versions[name.removeprefix('customos-')] = pin
                    assert b'novira-windows-transfer 0.1~lab1' in manifest.splitlines()
                    assert not any(line.split()[0].split(b':')[0] in
                                   (b'novira-windows-transfer', b'customos-desktop-defaults')
                                   for line in removal.splitlines() if line.strip())
                previous = path.parent / 'novira-preview5-meta'
                before = dict(line.split() for line in (previous / 'filesystem.manifest').read_bytes().splitlines())
                for key in ('desktop-defaults', 'app-center-ui', 'app-catalog', 'branding-live', 'branding-runtime'):
                    before[('customos-' + key).encode()] = versions[key].encode()
                assert len(before) == 2077
                if revision >= 8:
                    before[b'novira-windows-transfer'] = b'0.1~lab1'
                packages = dict(line.split() for line in manifest.splitlines())
                assert len(manifest.splitlines()) == len(packages)
                if bridge:
                    # Runtime installation adds packages and may upgrade the base.
                    assert before.keys() <= packages.keys()
                else:
                    assert packages == before
                check_iso.verify(manifest.decode(), removal.decode(), bridge, revision >= 9, preview10=revision == 10, r3=r3, r3b=r3b, r4=r4, r5=r5)
                if revision == 10:
                    prior = path.parent / 'novira-preview9-meta' / 'filesystem.manifest'
                    allowed = dict(row.split() for row in prior.read_bytes().splitlines())
                    allowed[b'novira-windows-bridge'] = b'0.1~lab12.13'
                    allowed[b'novira-device-manager'] = b'0.1~lab1'
                    if r3:
                        allowed[b'customos-branding-live'] = versions['branding-live'].encode()
                        for key, version in (check_iso.R5_PINS if r5 else check_iso.R4_PINS if r4 else check_iso.R3B_PINS if r3b else check_iso.R3_PINS).items():
                            if key == 'mesa-vulkan-drivers':
                                key += ':amd64'
                            allowed[key.encode()] = version.encode()
                    assert packages == allowed
                    for cfg in ('/boot/grub/grub.cfg', '/isolinux/live.cfg'):
                        live = [row.split() for row in read(cfg).splitlines() if b'boot=casper' in row.split()]
                        assert live and all([v for v in row if v.startswith((b'username=', b'hostname='))]
                                            == [b'username=novira', b'hostname=novira'] for row in live)
                assert removal == (previous / 'filesystem.manifest-remove').read_bytes()
                boot = iso.eltorito_boot_catalog
                assert boot.initial_entry.boot_indicator == 0x88
                assert any(section.platform_id == 0xef and entry.boot_indicator == 0x88
                           for section in boot.sections for entry in section.section_entries)
                for filename in ('filesystem.squashfs', 'initrd.lz', 'vmlinuz', 'filesystem.size'):
                    assert f'{casper_digest(filename)}  ./casper/{filename}' in sums.splitlines(), filename
            if not bridge:
                assert not any(row.split()[0].split(b':')[0] in (b'novira-windows-bridge', b'wine32', b'wine64')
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
