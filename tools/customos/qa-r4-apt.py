# SPDX-License-Identifier: GPL-3.0-or-later
"""Probe the installed R4 guest's offline APT lists on a private copy only."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from urllib.parse import urlsplit

import cache


def check(value, msg):
    if not value:
        raise RuntimeError(msg)


def main():
    check(os.getuid() == 1000 and Path.home() == Path('/home/qa')
          and Path('/sys/block/vda/serial').read_text().strip() in ('NVR34INSTALL', 'NVR35INSTALL')
          and Path('/sys/class/dmi/id/sys_vendor').read_text().strip() == 'QEMU'
          and 'boot=casper' not in Path('/proc/cmdline').read_text().split()
          and {p.name for p in Path('/sys/class/net').iterdir()} == {'lo'},
          'Requires installed offline dev34/35, normal QA account')
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp).resolve() / 'build/customos/squashfs'
        lists = root / cache.LISTS
        (lists / 'partial').mkdir(parents=True)
        (root.parent / 'INTEGRATED').touch()
        sources = cache.stage.source_files(Path('/'))
        for source in sources:
            dest = root / source.relative_to('/')
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(source, dest)
        # Only the public top-level index files. No locks or private apt data.
        for src in (Path('/') / cache.LISTS).iterdir():
            if src.is_file() and not src.is_symlink() and src.name != 'lock':
                shutil.copy(src, lists / src.name)

        def inventory():
            return {f.name: cache.digest(f) for f in lists.iterdir() if f.is_file()}

        before = inventory()
        check(cache.run(root, 'apply'), 'expected four inherited indexes')
        cache.run(root, 'verify')
        check(not cache.run(root, 'apply'), 'second apply changed files')
        check(inventory() == {k: v for k, v in before.items() if k not in cache.NAMES},
              'unexpected index change')
        print('INDEX_COPY', len(before), 'REMOVED', len(cache.NAMES))
        # Keep the guest's actual Mint pinning and keyrings.
        opts = ['-o', f'Dir::State::lists={lists}',
                '-o', f'Dir::Etc::sourcelist={root}/etc/apt/sources.list',
                '-o', f'Dir::Etc::sourceparts={root}/etc/apt/sources.list.d',
                '-o', 'Dir::Cache::pkgcache=', '-o', 'Dir::Cache::srcpkgcache=']

        def apt(program, *args):
            return subprocess.check_output([program, *opts, *args], text=True,
                                           env=dict(os.environ, LC_ALL='C'))

        uris = apt('apt-get', '--print-uris', 'update')
        hosts = {urlsplit(line.split("'")[1]).hostname for line in uris.splitlines()
                 if line.startswith("'")}
        check(hosts == {'archive.ubuntu.com', 'security.ubuntu.com',
                        'fcitx5-lotus.pages.dev', 'packages.linuxmint.com'}, 'APT sources')
        print('SOURCES', sorted(hosts))
        names = sorted(['fcitx5', 'fcitx5-data', 'fcitx5-modules', 'libfcitx5config6',
                        'libfcitx5core7', 'libfcitx5utils2', 'fastfetch', 'fcitx5-lotus'])
        policy = apt('apt-cache', 'policy', *names)
        check('vietnamlinuxfamily' not in policy, 'unexpected inherited origin')
        for line in policy.splitlines():
            if line and not line.startswith(' '):
                name = line.rstrip(':')
            elif line.strip().startswith('Candidate:'):
                print('CANDIDATE', name, line.split()[-1])
        # No NIC, unprivileged simulation. --no-download would additionally
        # require the archives themselves in cache before simulating the plan.
        sim = apt('apt-get', '--simulate', 'upgrade').splitlines()
        upgrades = {s.split()[1] for s in sim if s.startswith('Inst ')}
        print('SIMULATED_UPGRADE', len(upgrades))
        print('PPA_REVIEW_UPGRADES', sorted(set(names) & upgrades))
        targets = Path(__file__).with_name('r4-high.txt')
        if targets.is_file():
            high = {s.split()[0].removesuffix(':amd64') for s in targets.read_text().splitlines()}
            print('HIGH_NOT_SCHEDULED', sorted(high - {n.removesuffix(':amd64') for n in upgrades}))
        check(not any(s.startswith('Remv ') for s in sim), 'unexpected removal')
        check(cache.run(root, 'restore') and inventory() == before, 'restore mismatch')
        cache.stage.run(root, 'verify')
        print('INDEX_RESTORE_OK')


if __name__ == '__main__':
    main()
