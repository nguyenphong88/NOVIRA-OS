"""Generate a dummy QA VM password, stored only as current-user Windows DPAPI ciphertext."""
import argparse
from pathlib import Path
import secrets
import subprocess
import sys

root = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument('action', choices=['create', 'type', 'serial'])
parser.add_argument('--port', type=int, choices=[58242, 58243], default=58242)
parser.add_argument('--profile', choices=['baseline', 'preview5', 'bridge20'], default='baseline')
args = parser.parse_args()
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
        console_port = '58224' if args.port == 58242 else '58225'
        command = [sys.executable, str(root / 'tools/customos/vm-console.py'), '--port', console_port, '--send-stdin', '--enter', '--wait', '3']
    else:
        command = [sys.executable, str(root / 'tools/customos/qmp.py'), '--port', str(args.port), 'text-stdin']
    subprocess.run(command, input=password, text=True, check=True)
    print('Sent QA credential without printing it or placing it in a process command line.')
