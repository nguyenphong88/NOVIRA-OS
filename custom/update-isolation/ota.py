#!/usr/bin/python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the separate NOVIRA archive. Never change the system's APT state."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

CONFIG = Path('/etc/novira/ota.json')
KEY = Path('/usr/share/keyrings/novira-archive.gpg')
ALLOWED = ('customos-desktop-defaults', 'customos-app-catalog',
           'customos-app-center-ui', 'customos-update-isolation',
           'novira-windows-bridge', 'novira-windows-transfer', 'customos-branding')
CHANNELS = ('development', 'beta', 'stable')


def trusted(path):
    for p in (path, *path.parents):
        if p.is_symlink() or p.stat().st_uid != 0 or p.stat().st_mode & 0o022:
            raise ValueError('untrusted configuration')
    if not path.is_file() or not path.stat().st_size:
        raise ValueError('missing file')


def config(data):
    if (not isinstance(data, dict) or set(data) != {'url', 'channel'}
            or data['channel'] not in CHANNELS
            or not isinstance(data['url'], str)
            or not re.fullmatch(r'https://[a-z0-9][a-z0-9.-]+(?:/[a-zA-Z0-9_-]+)*', data['url'])):
        raise ValueError('invalid archive')
    return data['url'], data['channel']


def plan(output):
    updates = []
    for line in output.splitlines():
        if line.startswith(('Remv ', 'Purg ')):
            raise ValueError('removal')
        if line.startswith(('Inst ', 'Conf ')):
            package = line.split()[1]
            if package not in ALLOWED:
                raise ValueError('outside archive scope')
            if line.startswith('Inst '):
                match = re.fullmatch(r'Inst \S+ \[([^ ]+)\] \((\S+) .+\)', line)
                if not match:
                    raise ValueError('unexpected install')
                updates.append(f'{package}  {match[1]} → {match[2]}')
    return updates


def dry_run(sources, status, *, base_system=False):
    with tempfile.TemporaryDirectory(prefix='novira-ota-', dir='/tmp') as d:
        base = Path(d)
        (base / 'lists/partial').mkdir(parents=True)
        (base / 'archives/partial').mkdir(parents=True)
        (base / 'archive.sources').write_text(sources)
        # Read before apt.conf.d so normal system refresh hooks never run here.
        (base / 'private.conf').write_text(f'''
Dir::Etc "{base}";
Dir::Etc::parts "-";
Dir::Etc::main "-";
Dir::Etc::sourcelist "archive.sources";
Dir::Etc::sourceparts "-";
Dir::State "{base}";
Dir::State::status "{status}";
Dir::State::lists "lists/";
Dir::Cache "{base}";
Dir::Cache::pkgcache "";
Dir::Cache::srcpkgcache "";
Dir::Log "{base}";
Acquire::Languages "none";
Acquire::Retries "0";
Acquire::https::Timeout "15";
Acquire::https::AllowRedirect "false";
Acquire::http::AllowRedirect "false";
Acquire::AllowInsecureRepositories "false";
Acquire::AllowWeakRepositories "false";
Acquire::Check-Date "true";
Acquire::Check-Valid-Until "true";
''')
        def apt(*args):
            return subprocess.run(['/usr/bin/apt-get', *args], check=True,
                                  timeout=300 if base_system else 60,
                                  env={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C',
                                       'APT_CONFIG': str(base / 'private.conf')},
                                  capture_output=True, text=True).stdout

        apt('update', '--error-on=any')
        if base_system:
            return apt('-s', '--no-remove', '-o', 'APT::Get::Always-Include-Phased-Updates=true',
                       'dist-upgrade')
        if not list((base / 'lists').glob('*_InRelease')):
            raise ValueError('signed InRelease required')
        result = apt('-s', '--no-remove', '--no-install-recommends', 'upgrade')
        if not re.search(r'^\d+ upgraded, 0 newly installed, 0 to remove and 0 not upgraded\.$',
                         result, re.M):
            raise ValueError('incomplete transaction')
        updates = plan(result)
        if len(updates) != int(re.search(r'^(\d+) upgraded,', result, re.M)[1]):
            raise ValueError('inconsistent transaction')
        return updates


def simulate(url, channel, key, status=Path('/var/lib/dpkg/status')):
    # Called from the CLI only with validated settings. file: is for offline tests.
    return dry_run(f'Types: deb\nURIs: {url}\nSuites: noble-{channel}\nComponents: main\n'
                   f'Architectures: amd64\nSigned-By: {key}\nCheck-Valid-Until: yes\n'
                   'Valid-Until-Max: 604800\n', status)


def main():
    if os.geteuid() == 0 or len(sys.argv) != 1:
        return 64
    if not CONFIG.exists():
        return 78
    try:
        trusted(CONFIG)
        trusted(KEY)
        url, channel = config(json.loads(CONFIG.read_text()))
        if (subprocess.check_output(['/usr/bin/dpkg', '--print-architecture']).strip() != b'amd64'
                or 'UBUNTU_CODENAME=noble' not in Path('/etc/os-release').read_text().splitlines()):
            return 65
        updates = simulate(url, channel, KEY)
        print('\n'.join(updates))
        return 0
    except (OSError, ValueError, subprocess.SubprocessError):
        return 1


if __name__ == '__main__':
    sys.exit(main())
