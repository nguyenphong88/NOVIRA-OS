#!/usr/bin/env python3
"""Regenerate full Casper inventory; never derive installer removal policy."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

QUERY_FORMAT = '${Status}\t${binary:Package}\t${Version}\n'
NAME = re.compile(r'[a-z0-9][a-z0-9+.-]*(?::[a-z0-9][a-z0-9-]*)?\Z')
VERSION = re.compile(r'[0-9][A-Za-z0-9.+:~\-]*\Z')


def regular(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'Expected a regular, non-symlink file: {path}')
    return path.read_bytes()


def inventory(query):
    packages = {}
    for line in query.splitlines():
        fields = line.split('\t')
        if len(fields) != 3:
            raise ValueError('Malformed dpkg-query row')
        status, name, version = fields
        state = status.split()
        if len(state) != 3:
            raise ValueError('Malformed DPKG status')
        if state[2] != 'installed':
            continue
        if state[1] != 'ok':
            raise ValueError(f'Installed package needs repair: {name}')
        if not NAME.fullmatch(name) or not VERSION.fullmatch(version):
            raise ValueError('Invalid package name/version in query')
        if name in packages:
            raise ValueError(f'Duplicate package: {name}')
        packages[name] = version
    if not packages:
        raise ValueError('Refusing empty installed-package inventory')
    return ''.join(f'{name} {packages[name]}\n' for name in sorted(packages)).encode('ascii')


def regenerate(rootfs, casper, check=False):
    rootfs, casper = Path(rootfs).resolve(strict=True), Path(casper).resolve(strict=True)
    if not rootfs.is_dir() or not casper.is_dir() or casper.is_relative_to(rootfs):
        raise ValueError('Rootfs and Casper must be directories; output must be outside rootfs')
    admin = rootfs / 'var/lib/dpkg'
    if admin.resolve(strict=True) != admin:
        raise ValueError('DPKG admin path must not traverse symlinks')
    status = admin / 'status'
    original_status = regular(status)
    removal = casper / 'filesystem.manifest-remove'
    original_removal = regular(removal)
    for name in ('filesystem.manifest-desktop', 'filesystem.manifest-minimal-remove'):
        path = casper / name
        if path.exists() or path.is_symlink():
            raise ValueError(f'Unsupported installer policy: {name}; review its semantics first')
    destination = casper / 'filesystem.manifest'
    if destination.is_symlink() or (destination.exists() and not destination.is_file()):
        raise ValueError('Manifest destination must be a regular file or absent')
    query = subprocess.run(['dpkg-query', '--admindir=' + str(admin), '-W', '-f=' + QUERY_FORMAT],
                           check=True, capture_output=True, text=True,
                           env={**os.environ, 'LC_ALL': 'C', 'LANG': 'C'})
    payload = inventory(query.stdout)
    if regular(status) != original_status or regular(removal) != original_removal:
        raise ValueError('DPKG status or removal policy changed during query; retry quiescent build')
    if not check:
        descriptor, temporary = tempfile.mkstemp(prefix='.customos-manifest-', dir=casper)
        try:
            with os.fdopen(descriptor, 'wb') as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
                os.fchmod(stream.fileno(), 0o644)
            os.replace(temporary, destination)
            directory = os.open(casper, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
    return {'packages': payload.count(b'\n'), 'manifest_sha256': hashlib.sha256(payload).hexdigest(),
            'removal_sha256': hashlib.sha256(original_removal).hexdigest(),
            'written': not check}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rootfs', required=True, type=Path)
    parser.add_argument('--casper', required=True, type=Path)
    parser.add_argument('--check', action='store_true', help='Query/validate only; do not write')
    args = parser.parse_args()
    try:
        print(json.dumps(regenerate(args.rootfs, args.casper, args.check), sort_keys=True))
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f'Manifest generation failed: {error}\n')


if __name__ == '__main__':
    main()
