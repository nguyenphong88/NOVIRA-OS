"""Create one disposable QCOW2 overlay and a read-only reviewed-package ISO."""
from pathlib import Path
import hashlib
import argparse
import io
import json
import socket
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'artifacts/toolchain/python'))
import pycdlib

qa = ROOT / 'artifacts/qa'
disk = qa / 'customos-bios-integration.qcow2'
medium = qa / 'customos-packages-01.iso'
packages = [
    ROOT / 'artifacts/packages/customos-live-integrity-policy_0.1.1_all.deb',
    ROOT / 'artifacts/packages/customos-installer_0.1.1_all.deb',
    ROOT / 'custom/branding/build/validation/customos-branding_0.1.0~dev1_all.deb',
    ROOT / 'custom/branding/build/validation/customos-branding-ubiquity_0.1.0~dev1_all.deb',
]
expected = [
    'd10f3e0e530016abdc258668a60f6ccc86fd036b1f427db818ec8318fe684b4a',
    'a990adc48877aeee8dbb9e8e36393ddc8f2a4f5c5a717e1bdf79948d87e02047',
    'c5170f91abfa6105d546d4a08385503a18614d95c777479df1adeca0a2296c80',
    '78deb9195094aa12b573b5aaf03550ab3d1eafbec574dfd293291a49a5c1ac37',
]
parser = argparse.ArgumentParser()
parser.add_argument('--existing-overlay', action='store_true', help='Finish media after interrupted preparation; verify exact backing without recreating disk')
args = parser.parse_args()
if (disk.exists() and not args.existing_overlay) or medium.exists():
    raise SystemExit('Existing integration artifacts preserved; inspect them, do not recreate')
try:
    with socket.create_connection(('127.0.0.1', 58242), timeout=5):
        raise SystemExit('QA VM is running; shut down baseline cleanly first')
except ConnectionRefusedError:
    pass
for package, digest in zip(packages, expected):
    if hashlib.sha256(package.read_bytes()).hexdigest() != digest:
        raise SystemExit(f'Reviewed package hash mismatch: {package.name}')
qemu_img = ROOT / 'artifacts/toolchain/qemu/qemu-img.exe'
base = qa / 'baseline-bios-install.qcow2'
subprocess.run([str(qemu_img), 'check', '-f', 'qcow2', str(base)], check=True)
if args.existing_overlay:
    info = json.loads(subprocess.check_output([str(qemu_img), 'info', '--output=json', str(disk)]))
    if Path(info.get('full-backing-filename', '')).resolve() != base.resolve() or info.get('virtual-size') != 64 * 1024**3:
        raise SystemExit('Existing overlay identity mismatch')
else:
    subprocess.run([str(qemu_img), 'create', '-f', 'qcow2', '-F', 'qcow2', '-b', str(base), str(disk)], check=True)
iso = pycdlib.PyCdlib()
iso.new(interchange_level=3, joliet=3, rock_ridge='1.09', vol_ident='CUSTOMOS_QA')
for index, package in enumerate(packages):
    iso.add_file(str(package), iso_path=f'/PKG{index}.DEB;1', rr_name=package.name, joliet_path='/' + package.name)
sums = ''.join(f'{digest}  {package.name}\n' for package, digest in zip(packages, expected)).encode()
iso.add_fp(io.BytesIO(sums), len(sums), iso_path='/SHA256SUM;1', rr_name='SHA256SUMS', joliet_path='/SHA256SUMS')
iso.write(str(medium))
iso.close()
record = {'disk': str(disk), 'backing': str(base), 'package_medium': str(medium), 'packages': dict(zip([p.name for p in packages], expected)), 'network': 'none'}
(qa / 'integration-media-01.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
print(json.dumps(record, indent=2))
