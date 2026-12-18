#!/usr/bin/env python3
"""Pre-release checks only. No installation, no persistent APT cache or remote code."""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import tempfile
import urllib.request

BASE = Path(__file__).resolve().parents[2] / 'custom'


def check_tag(recipe, release):
    asset = [a for a in release['assets'] if a['browser_download_url'] == recipe['URL']]
    if (release['draft'] or release['prerelease'] or len(asset) != 1
            or release['tag_name'] != recipe['URL'].split('/')[-2]
            or asset[0]['size'] != recipe['SIZE']
            or (asset[0].get('digest') and asset[0]['digest'] != 'sha256:' + recipe['SHA256'])):
        raise ValueError(recipe['PACKAGE'] + ' needs review of release, signature and pins')


def apps():
    with tempfile.TemporaryDirectory() as tmp:
        for package, repo in (('artcraft-launcher', 'storytold/craft-launcher'),
                              ('misterdownloadmanager', 'anefzaoui/misterdownloadmanager')):
            # Read trusted local recipes exactly as they are named in the catalog DEB.
            local = Path(tmp) / package
            local.write_bytes((BASE / 'app-center/src/artcraft_recipe.py').read_bytes())
            recipe = runpy.run_path(str(local))
            url = f'https://api.github.com/repos/{repo}/releases/latest'
            with urllib.request.urlopen(url, timeout=25) as response:
                if response.geturl() != url:
                    raise ValueError('release endpoint changed')
                check_tag(recipe, json.loads(response.read(2**20)))
            print(package, recipe['VERSION'], 'latest stable tag and asset metadata match')


def official_sources(root):
    specs = [('packages.linuxmint.com', 'zena', 'main upstream import backport', 'linuxmint'),
             ('archive.ubuntu.com/ubuntu', 'noble noble-updates noble-backports',
              'main restricted universe multiverse', 'ubuntu-archive'),
             ('security.ubuntu.com/ubuntu', 'noble-security',
              'main restricted universe multiverse', 'ubuntu-archive')]
    result = []
    for host, suites, sections, key in specs:
        path = root / 'usr/share/keyrings' / (key + '-keyring.gpg')
        if (not path.is_file() or path.resolve() != path
                or not re.fullmatch(r'/[a-zA-Z0-9_./-]+', str(path))):
            raise ValueError('check image keyrings and staging path')
        result.append(f'Types: deb\nURIs: https://{host}\nSuites: {suites}\n'
                      f'Components: {sections}\nArchitectures: amd64 i386\nSigned-By: {path}\n')
    return '\n'.join(result)


def system(root):
    if os.name != 'posix' or os.geteuid() == 0 or root == Path('/') or root != root.resolve():
        raise ValueError('use a non-root account and an absolute, separate Linux staging tree')
    if runpy.run_path(str(BASE / 'apt-isolation/check.py'))['check'](root):
        raise ValueError('NOV-001 unresolved or sources unknown')
    status = root / 'var/lib/dpkg/status'
    if (status.resolve() != status or not status.is_file() or not status.stat().st_size
            or not (root / 'usr/share/customos-update-isolation/active').is_file()):
        raise ValueError('not an integrated NOVIRA tree')
    audit = subprocess.run(['dpkg', '--admindir=' + str(status.parent), '--audit'],
                           capture_output=True, check=True)
    if audit.stdout or audit.stderr or b'\nStatus: hold ' in status.read_bytes():
        raise ValueError('audit failed or held packages need review')
    helper = runpy.run_path(str(BASE / 'update-isolation/ota.py'))
    result = helper['dry_run'](official_sources(root), status, base_system=True)
    if not re.search(r'^0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded\.$', result, re.M):
        print(result)
        raise ValueError('review and apply base updates in a fresh isolated build before rechecking')
    print('No pending changes in simulated Mint and Ubuntu upgrade')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apps-only', action='store_true', help='partial check of the two reviewed DEBs')
    parser.add_argument('--root', type=Path)
    args = parser.parse_args()
    if not args.apps_only and not args.root:
        parser.error('supply --root for full check or --apps-only for partial verification')
    try:
        if not args.apps_only:
            system(args.root)
        apps()
    except (OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(1, f'BLOCKED: {exc}\n')
