"""Generate a dummy QA VM password, stored only as current-user Windows DPAPI ciphertext."""
import argparse
from pathlib import Path
import secrets
import subprocess
import sys

root = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument('action', choices=['create', 'type', 'serial'])
parser.add_argument('--port', type=int, choices=[58242, 58243, 58244, 58245, 58246, 58247, 58248, 58249], default=58242)
parser.add_argument('--profile', choices=['baseline', 'preview5', 'bridge20', 'preview8', 'preview9', 'preview10', 'preview10-r2','dev31','dev32','dev33','dev34','dev35'], default='baseline')
args = parser.parse_args()
r2 = args.profile == 'preview10-r2'
r3 = int(args.profile[3:]) if args.profile in ('dev31','dev32','dev33','dev34','dev35') else 0
if (r3 or args.port > 58244) and (not r3 or args.port != 58214 + r3):
    parser.error('Require dedicated R3 port')
if r2 != (args.port == 58244):
    parser.error('Require dedicated dev30 port')
if r3 or args.profile in ('preview9', 'preview10', 'preview10-r2'):
    from qa_preview9 import checked_vm
    if checked_vm(preview10=args.profile == 'preview10', r2=r2, r3=r3)['qmpPort'] != args.port:
        parser.error('Require the verified QA port')
if args.profile == 'preview8':
    import json
    vm = json.loads((root / 'artifacts/qa/novira-dev24-config.json').read_text(encoding='utf-8-sig'))
    if (args.port != 58242 or vm['qmpPort'] != args.port or vm['network'] != 'none'
            or Path(vm['disk']) != root / 'artifacts/qa/customos-dev24-install.qcow2'
            or vm['isoSHA256'] != '3b5907994ae963ace365a095e2f65e3830725f1e6f3aca850222a4142b14287e'):
        parser.error('Preview 8 requires the isolated dev24 VM')
sealed_file = root / 'artifacts/qa' / f'{args.profile}-qa-password.dpapi'
shell = r'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'
def powershell(code, value):
    result = subprocess.run([shell, '-NoProfile', '-NonInteractive', '-Command', code], input=value, text=True, capture_output=True)
    if result.returncode:
        raise SystemExit('DPAPI helper failed: ' + result.stderr.replace(value, '<redacted>'))
    return result.stdout.strip()
if args.action == 'create':
    if sealed_file.exists():
        raise SystemExit('Existing QA credential preserved')
    password = secrets.token_urlsafe(18)
    sealed = powershell("[void][Reflection.Assembly]::LoadWithPartialName('System.Security'); $d=[Text.Encoding]::UTF8.GetBytes([Console]::In.ReadToEnd()); [Console]::Write([Convert]::ToBase64String([Security.Cryptography.ProtectedData]::Protect($d,$null,[Security.Cryptography.DataProtectionScope]::CurrentUser)))", password)
    with sealed_file.open('x', encoding='ascii') as output:
        output.write(sealed)
    print('Created random QA credential; only current-user DPAPI ciphertext persisted.')
else:
    password = powershell("[void][Reflection.Assembly]::LoadWithPartialName('System.Security'); $d=[Convert]::FromBase64String([Console]::In.ReadToEnd()); [Console]::Write([Text.Encoding]::UTF8.GetString([Security.Cryptography.ProtectedData]::Unprotect($d,$null,[Security.Cryptography.DataProtectionScope]::CurrentUser)))", sealed_file.read_text(encoding='ascii'))
    if args.action == 'serial':
        # Invoke only after observing the guest's password prompt (TTY echo off).
        console_port = str(58196 + r3) if r3 else '58226' if r2 else '58224' if args.port == 58242 else '58225'
        command = [sys.executable, str(root / 'tools/customos/vm-console.py'), '--port', console_port, '--send-stdin', '--enter', '--wait', '3']
        if r2 or r3:
            command.append('--preview10')
    else:
        command = [sys.executable, str(root / 'tools/customos/qmp.py'), '--port', str(args.port), 'text-stdin']
    subprocess.run(command, input=password, text=True, check=True)
    print('Sent QA credential without printing it or placing it in a process command line.')
