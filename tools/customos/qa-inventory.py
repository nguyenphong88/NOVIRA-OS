"""Create a local review inventory bound to an ISO checksum. No network."""
import argparse
import hashlib
import json
from pathlib import Path


def inventory(directory, iso):
    expected, name = (directory / (iso.name + '.sha256')).read_text().split()
    with iso.open('rb') as stream:
        actual = hashlib.file_digest(stream, 'sha256').hexdigest()
    if actual != expected or name != iso.name:
        raise ValueError('ISO digest mismatch')
    manifest = (directory / 'filesystem.manifest').read_bytes()
    removal = (directory / 'filesystem.manifest-remove').read_bytes()
    removed = set(removal.decode().split())
    packages = {}
    for line in manifest.decode().splitlines():
        key, version = line.split()
        if key in packages:
            raise ValueError('Duplicate package: ' + key)
        packages[key] = dict(version=version, listed_for_removal=key in removed)
    if not packages:
        raise ValueError('Empty manifest')
    return dict(iso=name, sha256=actual, manifest=hashlib.sha256(manifest).hexdigest(),
                removal_manifest=hashlib.sha256(removal).hexdigest(),
                coverage='Live manifest only. Security and privacy checks pending.',
                packages=packages)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', type=Path)
    parser.add_argument('iso', type=Path)
    args = parser.parse_args()
    print(json.dumps(inventory(args.directory, args.iso), indent=2, sort_keys=True))
