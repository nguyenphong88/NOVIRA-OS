"""Observe only the named dev28 diskless Live guest or dev30 installer, with no input injection."""
import argparse
import json
from pathlib import Path
import socket
import time

parser = argparse.ArgumentParser()
parser.add_argument('mode', choices=('control', 'trial', 'diagnostic', 'ordering', 'usb', 'restart', 'preview10'))
parser.add_argument('--round', type=int, choices=range(3, 100), default=3)
args = parser.parse_args()
name = 'dev28-' + args.mode + str(args.round)
port, device = (58241, 'usbboot') if args.mode == 'usb' else (58242, 'ide0-cd0')
if args.mode == 'preview10':
    from qa_preview9 import checked_vm
    port = 58244
    if checked_vm(r2=True)['boot'] != 'live':
        raise SystemExit('Require Preview 10 Live')
    name = 'novira-dev30'
prefix = f'{name}-{args.round}' if args.mode == 'preview10' else name
dest = Path(__file__).resolve().parents[2] / 'artifacts/qa'
start = time.monotonic()
prev = None
capture = 0
while time.monotonic() - start < 300:
    try:
        with socket.create_connection(('127.0.0.1', port), timeout=10) as sock:
            sock.settimeout(45)
            stream = sock.makefile('rwb')
            assert 'QMP' in json.loads(stream.readline())

            def call(command, **arguments):
                stream.write(json.dumps(dict(execute=command, arguments=arguments, id=command)).encode() + b'\n')
                stream.flush()
                while True:
                    raw = stream.readline()
                    if not raw:
                        raise EOFError()
                    info = json.loads(raw)
                    if 'event' in info:
                        print(round(time.monotonic()-start, 2), info['event'], info.get('data'), flush=True)
                    if info.get('id') == command:
                        return info['return']

            call('qmp_capabilities')
            if call('query-name')['name'] != name:
                raise SystemExit('Wrong VM')
            seconds = round(time.monotonic() - start, 2)
            cd = next(d for d in call('query-block') if d['device'] == device)
            stats = next(d['stats'] for d in call('query-blockstats') if d['device'] == device)
            values = (cd.get('tray_open', cd.get('tray-open')), 'inserted' in cd, stats['rd_bytes'], stats.get('failed_rd_operations'))
            if values != prev:
                print(seconds, *values, flush=True)
                prev = values
            if seconds >= capture:
                call('screendump', filename=str(dest/f'{prefix}-off-{capture:03d}.png'), format='png')
                capture += 8
            stream.close()
        time.sleep(1)
    except (EOFError, ConnectionError):
        print('QMP closed', flush=True)
        break
