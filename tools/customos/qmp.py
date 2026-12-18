"""Inspect project QEMU VMs and capture QA evidence through loopback QMP."""
import argparse
import json
from pathlib import Path
import socket
import time
import struct
import sys
import re

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument('--port', type=int, choices=[58241, 58242, 58243, 58244, 58245, 58246, 58247, 58248, 58249], required=True)
parser.add_argument('action', choices=['status', 'disk-stats', 'screenshot', 'key', 'text', 'text-file', 'text-stdin', 'click', 'double-click', 'right-click', 'checkpoint', 'checkpoints', 'load-checkpoint', 'resume', 'powerdown', 'quit', 'package-media'])
parser.add_argument('value', nargs='?')
parser.add_argument('--timeout', type=int, default=55, help='QMP reply timeout in seconds (10..600); long saves may continue after client timeout')
args = parser.parse_args()
if not 10 <= args.timeout <= 600:
    parser.error('--timeout must be 10..600 seconds')
if args.port >= 58244:
    from qa_preview9 import checked_vm
    checked_vm(r2=args.port == 58244, r3=args.port - 58214 if args.port > 58244 else 0)
with socket.create_connection(('127.0.0.1', args.port), timeout=10) as sock:
    sock.settimeout(args.timeout)
    stream = sock.makefile('rwb')
    greeting = json.loads(stream.readline())
    if 'QMP' not in greeting:
        raise SystemExit('Not a QMP endpoint')
    def request(command, arguments=None):
        payload = {'execute': command, 'id': command}
        if arguments is not None:
            payload['arguments'] = arguments
        stream.write(json.dumps(payload).encode() + b'\n')
        stream.flush()
        while True:
            line = stream.readline()
            if not line:
                raise SystemExit('QMP disconnected')
            result = json.loads(line)
            if result.get('id') == command:
                if 'error' in result:
                    raise SystemExit(json.dumps(result['error']))
                return result.get('return')
    request('qmp_capabilities')
    if args.action == 'status':
        print(json.dumps(request('query-status')))
    elif args.action == 'disk-stats':
        for drive in request('query-blockstats'):
            print(drive.get('device'), {key: drive['stats'][key] for key in ('rd_bytes', 'wr_bytes')})
    elif args.action == 'package-media':
        media = (ROOT / (args.value or '')).resolve(strict=True)
        if not media.is_relative_to(ROOT / 'artifacts/qa') or not media.name.startswith('customos-packages-') or media.suffix != '.iso':
            parser.error('Only project QA package ISO media may be changed')
        blocks = request('query-block')
        matches = [b for b in blocks if b.get('removable') and 'customos-packages-' in b.get('inserted', {}).get('file', '')]
        if len(matches) == 2 and media.name == 'customos-packages-gl32.iso':
            matches = [b for b in matches if Path(b['inserted']['file']).name == 'customos-packages-lab10.iso']
        if len(matches) == 2 and media.name == 'customos-packages-egl32.iso':
            matches = [b for b in matches if Path(b['inserted']['file']).name == 'customos-packages-gl32.iso']
        if len(matches) == 2 and media.name in ('customos-packages-lab11.iso', 'customos-packages-wine11.iso'):
            matches = [b for b in matches if Path(b['inserted']['file']).name == 'customos-packages-bridge32.iso']
        if len(matches) != 1:
            raise SystemExit('Expected exactly one existing package CD; original boot media is never changed')
        device = matches[0]['device']
        request('blockdev-open-tray', {'device': device})
        request('blockdev-change-medium', {'device': device, 'filename': str(media), 'format': 'raw'})
        request('blockdev-close-tray', {'device': device})
        print(json.dumps({'package_medium': str(media), 'device': device}))
    elif args.action == 'powerdown':
        print(json.dumps(request('system_powerdown')))
    elif args.action == 'quit':
        print(json.dumps(request('quit')))
    elif args.action == 'resume':
        print(json.dumps(request('cont')))
    elif args.action == 'checkpoints':
        print(request('human-monitor-command', {'command-line': 'info snapshots'}))
    elif args.action == 'load-checkpoint':
        if not args.value or not re.fullmatch(r'quota-[0-9]+', args.value):
            parser.error('load-checkpoint requires the exact recorded quota snapshot name; verify target VM first')
        request('stop')
        sock.settimeout(args.timeout)
        print(request('human-monitor-command', {'command-line': 'loadvm ' + args.value}))
        print(json.dumps(request('query-status')))
    elif args.action == 'checkpoint':
        name = 'quota-' + str(int(time.time()))
        request('stop')
        sock.settimeout(args.timeout)
        result = request('human-monitor-command', {'command-line': 'savevm ' + name})
        record = {'name': name, 'port': args.port, 'result': result, 'status': request('query-status')}
        destination = ROOT / ('artifacts/qa/checkpoint-' + str(args.port) + '.json')
        destination.write_text(json.dumps(record, indent=2), encoding='utf-8')
        print(json.dumps(record))
        if result and str(result).strip():
            raise SystemExit('Snapshot not verified; VM remains paused. Do not treat the checkpoint as successful.')
    elif args.action == 'key':
        if not args.value:
            parser.error('key requires QEMU qcode combination, e.g. ctrl-alt-t')
        keys = [{'type': 'qcode', 'data': item} for item in args.value.split('-')]
        print(json.dumps(request('send-key', {'keys': keys, 'hold-time': 80})))
        time.sleep(0.12)  # Let QEMU release keys before the next short-lived client call.
    elif args.action in ('click', 'double-click', 'right-click'):
        if not args.value:
            parser.error('click requires x,y coordinates from an observed screenshot')
        x, y = map(int, args.value.split(','))
        screenshot = ROOT / 'artifacts/qa/last-before-click.png'
        request('screendump', {'filename': str(screenshot), 'format': 'png'})
        width, height = struct.unpack('>II', screenshot.read_bytes()[16:24])
        if not (0 <= x < width and 0 <= y < height):
            parser.error('Click outside observed display')
        request('input-send-event', {'events': [{'type': 'abs', 'data': {'axis': 'x', 'value': round(x * 32767 / (width - 1))}}, {'type': 'abs', 'data': {'axis': 'y', 'value': round(y * 32767 / (height - 1))}}]})
        button = 'right' if args.action == 'right-click' else 'left'
        for _ in range(2 if args.action == 'double-click' else 1):
            request('input-send-event', {'events': [{'type': 'btn', 'data': {'button': button, 'down': True}}]})
            time.sleep(0.08)
            request('input-send-event', {'events': [{'type': 'btn', 'data': {'button': button, 'down': False}}]})
            time.sleep(0.1)
        print(json.dumps({'clicked': [x, y], 'display': [width, height]}))
    elif args.action in ('text', 'text-file', 'text-stdin'):
        if args.value is None and args.action != 'text-stdin':
            parser.error('text requires text; text-file requires a UTF-8 file path')
        value = sys.stdin.read() if args.action == 'text-stdin' else (Path(args.value).read_text(encoding='utf-8') if args.action == 'text-file' else args.value)
        plain = {' ': 'spc', '\n': 'ret', '\t': 'tab', '-': 'minus', '=': 'equal', '[': 'bracket_left', ']': 'bracket_right', ';': 'semicolon', "'": 'apostrophe', '`': 'grave_accent', '\\': 'backslash', ',': 'comma', '.': 'dot', '/': 'slash'}
        shifted = dict(zip('!@#$%^&*()_+{}:"~|<>?', ['1','2','3','4','5','6','7','8','9','0','minus','equal','bracket_left','bracket_right','semicolon','apostrophe','grave_accent','backslash','comma','dot','slash']))
        sequences = []
        for char in value.replace('\r\n', '\n'):
            if 'a' <= char <= 'z' or '0' <= char <= '9': codes = [char]
            elif 'A' <= char <= 'Z': codes = ['shift', char.lower()]
            elif char in plain: codes = [plain[char]]
            elif char in shifted: codes = ['shift', shifted[char]]
            else: parser.error('Only ASCII US keyboard text supported; no partial text sent')
            sequences.append(codes)
        for codes in sequences:
            request('send-key', {'keys': [{'type': 'qcode', 'data': code} for code in codes], 'hold-time': 20})
            time.sleep(0.07)
        print(json.dumps({'characters_sent': len(sequences)}))
    else:
        if not args.value:
            parser.error('screenshot requires a relative PNG evidence filename')
        target = (ROOT / 'artifacts/qa' / args.value).resolve()
        if not target.is_relative_to((ROOT / 'artifacts/qa').resolve()) or target.suffix != '.png':
            parser.error('screenshot must stay inside artifacts/qa and use .png')
        target.parent.mkdir(parents=True, exist_ok=True)
        request('screendump', {'filename': str(target), 'format': 'png'})
        print(str(target))
