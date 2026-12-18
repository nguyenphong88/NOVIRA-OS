# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare two offline package inventories. No archive or signature verification."""

import argparse
import hashlib
import json
from pathlib import Path
import re


R4 = ('cc4ba9e8d6b6f77c824174673618604c7b319a9a085bc328c7d5fd5e683cc5e6',
      'dfbb022834a29bfeb1fe1bd8bd917625729a915a5ff5d8ec5a11fb72df29fdec')
FCITX = {'fcitx5', 'fcitx5-data', 'fcitx5-modules', 'libfcitx5config6',
         'libfcitx5core7', 'libfcitx5utils2'}
LOCAL = {'caramos-ota', 'caramos-app-center'}
OTHER = {'caram-os-demo', 'caramos-business', 'caramos-ky-so', 'opensc',
         'opensc-pkcs11', 'printer-driver-captdriver', 'xfce4-caramos-plugin',
         'xfce4-docklike-plugin', 'libveyon-core'}


def inventory(data):
    rows = {}
    for number, line in enumerate(data.decode('utf-8-sig').splitlines(), 1):
        if not line.strip():
            continue
        fields = line.split()
        if (len(fields) != 2 or not re.fullmatch(r'[a-z0-9][a-z0-9+.-]+(?::[a-z0-9-]+)?', fields[0])
                or not re.fullmatch(r'[0-9][a-zA-Z0-9.+:~-]*', fields[1])
                or fields[0] in rows):
            raise ValueError(f'invalid or duplicate inventory row {number}')
        rows[fields[0]] = fields[1]
    if not rows:
        raise ValueError('empty inventory')
    return rows


def group(key, versions):
    name = key.partition(':')[0]
    if name in LOCAL:
        return 'local-bootstrap-recipe'
    if name == 'fcitx5-lotus':
        return 'separate-lotus-hook'
    if name in FCITX or name == 'fastfetch':
        return 'migration-review'
    if name in OTHER or name.startswith(('caramos-', 'veyon-')):
        return 'related-recipe'
    if any(re.search('caram|ppa|vietnamlinuxfamily', v, re.I) for v in versions if v):
        return 'version-marker'
    return None


def compare(live_bytes, installed_bytes):
    hashes = [hashlib.sha256(data).hexdigest() for data in (live_bytes, installed_bytes)]
    live, installed = map(inventory, (live_bytes, installed_bytes))
    common = live.keys() & installed.keys()
    review = {}
    for key in sorted(live.keys() | installed.keys()):
        versions = live.get(key), installed.get(key)
        reason = group(key, versions)
        if reason:
            review[key] = dict(reason=reason, live=versions[0], installed=versions[1])
    return dict(archive_origin='UNVERIFIED', upgrade_candidates='UNVERIFIED',
                exact_r4_inputs=tuple(hashes) == R4, sha256=hashes,
                live=len(live), installed=len(installed),
                live_only=sorted(live.keys() - installed.keys()),
                installed_only=sorted(installed.keys() - live.keys()),
                changed={k: [live[k], installed[k]] for k in sorted(common)
                         if live[k] != installed[k]}, review=review)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('installed', type=Path)
    parser.add_argument('--require-r4', action='store_true', help='require both recorded file hashes')
    args = parser.parse_args()
    try:
        report = compare(args.manifest.read_bytes(), args.installed.read_bytes())
    except (OSError, ValueError):
        parser.exit(2, 'Unreadable or invalid inventory pair\n')
    if args.require_r4 and not report['exact_r4_inputs']:
        parser.exit(2, 'Inputs differ from Preview 10 R4 / dev34 inventory bytes\n')
    print(json.dumps(report, indent=2))
