import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile
import unittest


ota = runpy.run_path(str(Path(__file__).parents[1] / 'ota.py'))


class Archive(unittest.TestCase):
    def test_config(self):
        self.assertEqual(('https://example.invalid/apt', 'beta'),
                         ota['config'](dict(url='https://example.invalid/apt', channel='beta')))
        for url in ['http://example.invalid', 'file:/tmp', 'https://host\nTrusted: yes', 'https://a:b@host']:
            with self.assertRaises(ValueError):
                ota['config'](dict(url=url, channel='stable'))
        with self.assertRaises(ValueError):
            ota['config'](dict(url='https://example.invalid', channel='stable', command='anything'))

    def test_scope(self):
        self.assertEqual(ota['plan']('Inst novira-windows-bridge [1] (2 NOVIRA [amd64])'),
                         ['novira-windows-bridge  1 → 2'])
        for plan in ['Inst bash [1] (2 noble [amd64])', 'Remv bash',
                     'Inst customos-desktop-defaults (2 noble [all])']:
            with self.assertRaises(ValueError):
                ota['plan'](plan)

    @unittest.skipUnless(all(shutil.which(p) for p in ('apt-ftparchive', 'gpg', 'dpkg-deb', 'apt-get')),
                         'requires isolated Linux builder')
    def test_real_archive(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            home = base / 'gnupg'
            home.mkdir(mode=0o700)
            def run(*args, cwd=base):
                return subprocess.run(args, env=dict(os.environ, GNUPGHOME=str(home)), cwd=cwd,
                                      check=True, capture_output=True).stdout
            name = 'customos-desktop-defaults'
            control = f'Package: {name}\nArchitecture: amd64\nMaintainer: QA <qa@localhost>\nDescription: QA\n'
            status = base / 'status'
            status.write_text(control + 'Version: 1\nStatus: install ok installed\n\n')
            original = status.read_bytes()
            src = base / 'src/DEBIAN'
            src.mkdir(parents=True)
            (src / 'control').write_text(control + 'Version: 2\n')
            repo = base / 'repo'
            dist = repo / 'dists/noble-development'
            binary = dist / 'main/binary-amd64'
            binary.mkdir(parents=True)
            run('dpkg-deb', '--build', 'src', 'repo/qa.deb')
            (binary / 'Packages').write_bytes(run('apt-ftparchive', 'packages', '.', cwd=repo))
            release = run('apt-ftparchive', '-o', 'APT::FTPArchive::Release::Codename=noble-development',
                          '-o', 'APT::FTPArchive::Release::Components=main',
                          '-o', 'APT::FTPArchive::Release::Architectures=amd64', 'release', '.', cwd=dist)
            (dist / 'Release').write_bytes(release)
            run('gpg', '--batch', '--passphrase', '', '--quick-gen-key', 'NOVIRA QA <qa@localhost>',
                'ed25519', 'sign', '1d')
            key = base / 'qa.gpg'
            key.write_bytes(run('gpg', '--export'))
            def check():
                return ota['simulate'](repo.as_uri(), 'development', key, status)
            with self.assertRaises(subprocess.CalledProcessError):
                check()
            run('gpg', '--batch', '--clearsign', '--output', 'InRelease', 'Release', cwd=dist)
            try:
                self.assertEqual(check(), [name + '  1 → 2'])
                source = (f'Types: deb\nURIs: {repo.as_uri()}\nSuites: noble-development\n'
                          f'Components: main\nSigned-By: {key}\n')
                self.assertIn('1 upgraded', ota['dry_run'](source, status, base_system=True))
            except subprocess.CalledProcessError as e:
                self.fail((e.stdout, e.stderr))
            signed = dist / 'InRelease'
            signed.write_bytes(signed.read_bytes().replace(b'noble-development', b'noble-other'))
            with self.assertRaises(subprocess.CalledProcessError):
                check()
            self.assertEqual(status.read_bytes(), original)
