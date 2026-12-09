"""Prepare only project-local virtual media; no host installation or configuration."""
import hashlib
import io
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'artifacts/toolchain/python'))
import pycdlib

VM = ROOT / 'artifacts/vm'
BASE = VM / 'ubuntu-24.04-server-cloudimg-amd64.img'
EXPECTED = '04e8f2461a16a44e78a370284471f29616cdd9baf1893df25807b71f985b6c94'
if hashlib.file_digest(BASE.open('rb'), 'sha256').hexdigest() != EXPECTED:
    raise SystemExit('Ubuntu base digest mismatch; refusing to create media')
key = (VM / 'build_ed25519.pub').read_text().strip()
if not key.startswith('ssh-ed25519 '):
    raise SystemExit('Expected project-specific generated public key')
seed = VM / 'seed.iso'
disk = VM / 'build.qcow2'
if seed.exists() or disk.exists():
    raise SystemExit('Existing VM media preserved; use start-build-vm.ps1 to resume')
userdata = f'''#cloud-config
hostname: customos-builder
timezone: Asia/Ho_Chi_Minh
ssh_pwauth: false
disable_root: true
users:
  - name: builder
    groups: [sudo]
    shell: /bin/bash
    lock_passwd: true
    sudo: ALL=(ALL) NOPASSWD:ALL
    ssh_authorized_keys:
      - {key}
growpart:
  mode: auto
  devices: ['/']
resize_rootfs: true
'''
metadata = 'instance-id: customos-builder-20261209-v1\nlocal-hostname: customos-builder\n'
iso = pycdlib.PyCdlib()
iso.new(interchange_level=3, joliet=3, rock_ridge='1.09', vol_ident='CIDATA')
for name, content in [('user-data', userdata), ('meta-data', metadata)]:
    raw = content.encode()
    iso.add_fp(io.BytesIO(raw), len(raw), iso_path='/' + name.replace('-', '_').upper() + ';1', rr_name=name, joliet_path='/' + name)
iso.write(str(seed))
iso.close()
subprocess.run([str(ROOT / 'artifacts/toolchain/qemu/qemu-img.exe'), 'create', '-f', 'qcow2', '-F', 'qcow2', '-b', str(BASE), str(disk), '80G'], check=True)
print('Created project-only 80 GiB sparse build disk and cloud-init seed.')
