"""Exchange text with the project QA guest's serial console; no guest networking."""
import argparse
from pathlib import Path
import socket
import time
import sys
import base64
import shlex
import gzip
import hashlib
import json

parser = argparse.ArgumentParser()
parser.add_argument('--port', type=int, choices=range(58224, 58234), default=58224)
parser.add_argument('--send')
parser.add_argument('--send-file')
parser.add_argument('--send-stdin', action='store_true', help='Read payload from stdin; redact it from returned text')
parser.add_argument('--upload', help='Upload a small public diagnostic file into /tmp/customos-qa/')
parser.add_argument('--verify-upload', action='store_true', help='Wait for a matching SHA-256 printed by the guest')
parser.add_argument('--enter', action='store_true')
parser.add_argument('--wait', type=float, default=3)
parser.add_argument('--expect')
parser.add_argument('--live-login', action='store_true', help='Only send the public Live username after a fresh serial login prompt')
parser.add_argument('--preview9', action='store_true', help='Verify dev25 before contacting the Live console')
parser.add_argument('--preview10', action='store_true', help='Verify dev29 before contacting its console')
args = parser.parse_args()
r2 = args.port == 58226
r3 = args.port - 58196 if args.port > 58226 else 0
if (r2 or r3) and not args.preview10:
    parser.error('Require --preview10 for dev30')
if args.preview10:
    from qa_preview9 import checked_vm
    if args.preview9 or args.port == 58225 or (checked_vm(preview10=True, r2=r2, r3=r3)['boot'] != 'live' and args.live_login):
        parser.error('Require dev29 and the correct boot mode')
if args.preview9:
    from qa_preview9 import checked_vm
    if args.port != 58224 or checked_vm()['boot'] != 'live':
        parser.error('Require dev25 Live')
if args.verify_upload and (not args.upload or args.expect or args.enter):
    parser.error('Verified upload requires --upload and manages its own response and newline')
if args.live_login:
    if any((args.send is not None, args.send_file, args.upload, args.send_stdin, args.enter)):
        parser.error('Live login requires the dedicated development port and no payload')
    preview8 = args.port == 58224
    config = Path(__file__).resolve().parents[2] / 'artifacts/qa' / (
        f'novira-dev{r3}-config.json' if r3 else
        'novira-dev30-config.json' if r2 else
        'novira-dev29-config.json' if args.preview10 else
        'novira-dev25-config.json' if args.preview9 else
        'novira-dev24-config.json' if preview8 else 'customos-dev-config.json')
    vm = json.loads(config.read_text(encoding='utf-8-sig'))
    if not (vm['boot'] == 'live' and vm['bootIsoAttached'] and vm['serialSocket']
            and vm['network'] == 'none' and vm['qmpPort'] == (58214 + r3 if r3 else 58244 if r2 else 58242 if preview8 else 58243)):
        parser.error('Require the offline development Live VM')
    if preview8 and not args.preview10 and not args.preview9 and (Path(vm['disk']).name != 'customos-dev24-install.qcow2'
                     or vm['isoSHA256'] != '3b5907994ae963ace365a095e2f65e3830725f1e6f3aca850222a4142b14287e'):
        parser.error('Require the reviewed Preview 8 VM')
if sum([args.send is not None, bool(args.send_file), bool(args.upload), args.send_stdin]) > 1:
    parser.error('Choose send, send-file, or upload')
if not 0 < args.wait <= 55:
    parser.error('wait must be >0 and <=55 seconds')
payload = sys.stdin.read() if args.send_stdin else (Path(args.send_file).read_text(encoding='utf-8') if args.send_file else (args.send or ''))
redact = payload.encode() if args.send_stdin and payload else None
if args.upload:
    source = Path(args.upload)
    content = source.read_bytes()
    compressed = len(content) > 2400
    transfer = gzip.compress(content) if compressed else content
    target = '/tmp/customos-qa/' + source.name
    decoder = ' | base64 -d | gzip -d > ' if compressed else ' | base64 -d > '
    payload = 'mkdir -p /tmp/customos-qa && printf %s ' + shlex.quote(base64.b64encode(transfer).decode()) + decoder + shlex.quote(target)
    if args.verify_upload:
        payload += ' && sha256sum ' + shlex.quote(target)
        args.expect = hashlib.sha256(content).hexdigest() + '  ' + target
    # Budget for the actual base64, commands, quoted paths and optional hash.
    if len(payload.encode()) > 3800 or '\n' in payload or '\r' in payload:
        parser.error('Upload exceeds the safe terminal line budget')
    payload += '\n'
if args.enter:
    payload += '\n'
payload = payload.replace('\r\n', '\n')
data = bytearray()
with socket.create_connection(('127.0.0.1', args.port), timeout=5) as sock:
    sock.settimeout(0.25)
    if args.live_login:
        sock.sendall(b'\n')
        deadline = time.monotonic() + 8
        prompt = bytearray()
        while time.monotonic() < deadline:
            try:
                block = sock.recv(1024)
            except socket.timeout:
                if prompt.rstrip().splitlines()[-1:] == [b'novira login:' if args.preview10 else b'caram login:']:
                    break
                continue
            if not block or len(prompt) > 2048 or b'password' in block.lower():
                parser.error('Unexpected serial response')
            prompt.extend(block)
        else:
            parser.error('No fresh Live username prompt')
        payload = 'novira\n' if args.preview10 else 'caram\n'
    sock.sendall(payload.encode())
    deadline = time.monotonic() + args.wait
    while time.monotonic() < deadline:
        try:
            chunk = sock.recv(65536)
        except socket.timeout:
            continue
        if not chunk:
            break
        data.extend(chunk)
        if args.expect and args.expect.encode() in data:
            break
if not args.verify_upload:
    sys.stdout.buffer.write(data.replace(redact, b'<redacted>') if redact else data)
if args.expect and args.expect.encode() not in data:
    raise SystemExit(3)
if args.verify_upload:
    print(args.expect)
