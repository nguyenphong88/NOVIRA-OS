"""Require the verified dev25 QA target, separate from the dev23 Bridge session."""
from pathlib import Path
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
NAME = 'NOVIRA-0.1-preview9-cinnamon-amd64.iso'


def checked_vm(*, preview10=False, r2=False):
    qa = ROOT / 'artifacts/qa'
    preview10 = preview10 or r2
    qmp, serial = (58244, 58226) if r2 else (58242, 58224)
    dev = 'dev30' if r2 else 'dev29' if preview10 else 'dev25'
    record = json.loads((qa / f'novira-{dev}-config.json').read_text(encoding='utf-8-sig'))
    iso = ROOT / 'artifacts/customos' / (NAME.replace('preview9', 'preview10-r2' if r2 else 'preview10') if preview10 else NAME)
    result = json.loads(iso.with_name(iso.stem + '-metadata-verification.json').read_text())
    if (record['qmpPort'] != qmp or record['network'] != 'none' or record['directKernelDebug']
            or not record['serialSocket'] or record['firmware'] != 'uefi'
            or Path(record['disk']) != qa / f'customos-{dev}-install.qcow2'
            or Path(record['iso']) != iso or not result['manifest_exact']
            or not result['removal_policy_exact'] or not result['metadata_md5_covered']
            or not re.fullmatch('[a-f0-9]{64}', result['iso_sha256'])
            or record['isoSHA256'] != result['iso_sha256']):
        raise SystemExit(f'Require verified offline {dev}')
    cmd = (f"Get-NetTCPConnection -LocalPort {qmp},{serial} -State Listen -LocalAddress 127.0.0.1 "
           "| Select-Object -ExpandProperty OwningProcess")
    pids = subprocess.check_output(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', cmd],
                                   timeout=30, text=True).split()
    if pids != [str(record['pid'])] * 2:
        raise SystemExit(f'{dev} port ownership changed')
    return record
