"""Select high-priority binaries for read-only comparison with the guest APT cache."""
import json
from pathlib import Path
import sys


def select(report):
    if report['feed_sha256'] != '0555d21a7964e6351a0ec67735f704ecbbe2942399df5e4868448065c9fa3a18':
        raise ValueError('Review changed feed before comparing with dev17')
    if report['inventory_sha256'] != '5ac4d777b8dc4d67269ddf23479bad142808a5cec03672606ebc384b6ae5455d':
        raise ValueError('Expected dev14 installed inventory')
    # qa-usn.py orders reviews by Debian version, then by advisory identifier.
    values = {name: data['review'][-1][0] for name, data in report['candidates'].items()
              if data['advisory_severity'] in ('Critical', 'High') or name in ('sudo', 'systemd')}
    values['linux-image-generic-hwe-24.04'] = None
    return values


if __name__ == '__main__':
    print(json.dumps(select(json.loads(Path(sys.argv[1]).read_bytes()))))
