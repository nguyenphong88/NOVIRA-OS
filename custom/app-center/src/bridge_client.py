"""NOV-010. Unprivileged, read-only inventory. Never run an EXE or a catalog command."""
from datetime import datetime, timedelta, timezone
import json
import os
import re
import selectors
import stat
import subprocess
import time

CLI = '/usr/bin/novira-bridge-inventory'
LIMIT = 1024 * 1024
FIELDS = {'install_id', 'name', 'installed_version', 'target_version', 'state', 'checked_at', 'reason'}
STATES = {'unknown', 'unsupported', 'busy', 'current', 'available'}


def _unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('Duplicate field')
    return obj


def _plain(value, maximum):
    return isinstance(value, str) and len(value) <= maximum and value.isprintable()


def parse(data):
    if len(data) > LIMIT:
        raise ValueError('Oversize inventory')
    obj = json.loads(data.decode('utf-8'), object_pairs_hook=_unique)
    if (type(obj) is not dict or set(obj) != {'schema', 'apps'}
            or type(obj['schema']) is not int or obj['schema'] != 1
            or type(obj['apps']) is not list or len(obj['apps']) > 512):
        raise ValueError('Invalid inventory')
    seen = set()
    for row in obj['apps']:
        if type(row) is not dict or set(row) != FIELDS:
            raise ValueError('Invalid row')
        key = row['install_id']
        if not isinstance(key, str) or not re.fullmatch('[a-f0-9]{64}', key) or key in seen:
            raise ValueError('Invalid installation ID')
        seen.add(key)
        if (not _plain(row['name'], 160) or not row['name'].strip()
                or not isinstance(row['state'], str) or row['state'] not in STATES
                or (row['reason'] is not None and not _plain(row['reason'], 200))):
            raise ValueError('Invalid display fields')
        for field in ('installed_version', 'target_version'):
            value = row[field]
            if value is not None and (not _plain(value, 64) or not value.strip()):
                raise ValueError('Invalid version')
        stamp = row['checked_at']
        if stamp is not None:
            if not _plain(stamp, 40) or not stamp.endswith(('Z', '+00:00')):
                raise ValueError('Expected UTC')
            checked = datetime.fromisoformat(stamp.replace('Z', '+00:00'))
            if checked.utcoffset() != timedelta(0) or checked > datetime.now(timezone.utc):
                raise ValueError('Invalid check date')
        if row['state'] in ('current', 'available'):
            if not stamp or not row['installed_version']:
                raise ValueError('Unverified version')
            target = row['target_version']
            if row['state'] == 'available' and (not target or target == row['installed_version']):
                raise ValueError('Missing update target')
            if row['state'] == 'current' and target not in (None, row['installed_version']):
                raise ValueError('Contradictory update')
    return sorted(obj['apps'], key=lambda row: (row['name'].casefold(), row['install_id']))


def _capture(command, timeout):
    # Only the pipe is watched. Never let a slow helper block GTK or fill memory.
    deadline = time.monotonic() + timeout
    data = bytearray()
    with subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, cwd='/') as proc:
        try:
            with selectors.DefaultSelector() as poll:
                poll.register(proc.stdout, selectors.EVENT_READ)
                while True:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0 or not poll.select(remaining):
                        raise TimeoutError('Inventory timed out')
                    block = os.read(proc.stdout.fileno(), 65536)
                    if not block:
                        break
                    data.extend(block)
                    if len(data) > LIMIT:
                        raise ValueError('Oversize inventory')
            if proc.wait(timeout=max(0, deadline - time.monotonic())) != 0:
                raise ValueError('Inventory failed')
        finally:
            if proc.poll() is None:
                proc.kill()
    return bytes(data)


def inventory():
    info = os.lstat(CLI)
    if (os.geteuid() == 0 or not stat.S_ISREG(info.st_mode) or info.st_uid != 0
            or info.st_mode & 0o6022 or not os.access(CLI, os.X_OK)):
        raise PermissionError('Unsafe inventory helper')
    rows = parse(_capture([CLI, '--json-v1'], 15))
    # This preview reads installed versions only. A newer Bridge can support
    # more states, but a timestamp alone cannot authorize update claims.
    for item in rows:
        if item['state'] in ('available', 'current'):
            item.update(state='unknown', target_version=None, checked_at=None, reason=None)
    return rows
