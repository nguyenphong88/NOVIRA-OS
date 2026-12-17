"""Read-only validation of dev28 serial and QMP evidence. Not release acceptance."""
import argparse
from pathlib import Path
import re

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('mode', choices=('ordering', 'restart', 'usb'))
parser.add_argument('--round', type=int, default=3)
args = parser.parse_args()
if not 3 <= args.round <= 99:
    parser.error('Use QA round 3..99')
prefix = f'dev28-{args.mode}{args.round}'
qa = Path(__file__).resolve().parents[2] / 'artifacts/qa'
samples = (qa / (prefix + '-off.log')).read_bytes()
encoding = 'utf-16' if samples.startswith(b'\xff\xfe') else 'utf-8-sig'
lines = samples.decode(encoding).splitlines()
errors = []
rows = [row.split() for row in lines if re.fullmatch(r'[0-9.]+ (?:True|False) True \d+ \d+', row)]
if len(rows) < 2 or not lines or lines[-1] != 'QMP closed':
    errors.append('incomplete observation')
if any(int(row[4]) for row in rows):
    errors.append('read failures')
ejected = any(row[1] == 'True' for row in rows)
if ejected != (args.mode == 'restart'):
    errors.append('unexpected tray state')

if args.mode != 'usb':
    log = (qa / (prefix + '.log')).read_text(encoding='utf-8', errors='replace')
    log = re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', log)
    _, marker, shutdown = log.rpartition('Broadcast message from root@novira')
    if not marker or 'DEV28 READY' not in log or 'FragmentPath=/run/systemd/generator/cdrom.mount' not in log:
        errors.append('check QA staging and console')
    if not re.search(r'Finished casper\.service', shutdown):
        errors.append('Casper completion missing')
    if re.search(r'SQUASHFS error|I/O error|\[FAILED\]|Failed to unmount|Could not detach|Unable to finalize', shutdown, re.I):
        errors.append('shutdown failure in serial log')
    if args.mode == 'restart':
        if 'Please remove the installation medium' not in shutdown or 'reboot: Restarting system' not in shutdown:
            errors.append('check installer prompt and restart')
        if 'Starting novira-live-poweroff' in shutdown:
            errors.append('poweroff marker ran during restart')
    elif ('reboot: Power down' not in shutdown or 'Finished novira-live-poweroff' not in shutdown
          or 'Please remove the installation medium' in shutdown):
        errors.append('check poweroff')
if errors:
    raise SystemExit(prefix + ' FAILED ' + ', '.join(errors))
print(prefix, 'QMP samples', len(rows), 'ejected', ejected,
      'no serial assertion' if args.mode == 'usb' else 'serial shutdown checked')
