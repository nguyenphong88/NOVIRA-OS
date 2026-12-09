"""Inspect project QEMU VMs and capture QA evidence through loopback QMP."""
import argparse
import json
from pathlib import Path
import socket

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument('--port', type=int, choices=[58241, 58242, 58243], required=True)
parser.add_argument('action', choices=['status', 'screenshot', 'key', 'powerdown', 'quit'])
parser.add_argument('value', nargs='?')
args = parser.parse_args()
with socket.create_connection(('127.0.0.1', args.port), timeout=10) as sock:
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
    elif args.action == 'powerdown':
        print(json.dumps(request('system_powerdown')))
    elif args.action == 'quit':
        print(json.dumps(request('quit')))
    elif args.action == 'key':
        if not args.value:
            parser.error('key requires QEMU qcode combination, e.g. ctrl-alt-t')
        keys = [{'type': 'qcode', 'data': item} for item in args.value.split('-')]
        print(json.dumps(request('send-key', {'keys': keys, 'hold-time': 80})))
    else:
        if not args.value:
            parser.error('screenshot requires a relative PNG evidence filename')
        target = (ROOT / 'artifacts/qa' / args.value).resolve()
        if not target.is_relative_to((ROOT / 'artifacts/qa').resolve()) or target.suffix != '.png':
            parser.error('screenshot must stay inside artifacts/qa and use .png')
        target.parent.mkdir(parents=True, exist_ok=True)
        request('screendump', {'filename': str(target), 'format': 'png'})
        print(str(target))
