"""Compare R4 High flags to cached, signed Noble security indexes offline."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def signed_indexes(lists):
    prefix = 'security.ubuntu.com_ubuntu_dists_noble-security_'
    release = lists / (prefix + 'InRelease')
    # Parse the same bytes that gpgv authenticates. Trust is relative to guest keyring.
    data = release.read_bytes()
    # Only consume authenticated cleartext. Ignore stdout entirely on failure.
    text = subprocess.check_output(['gpgv', '--keyring',
                                    '/usr/share/keyrings/ubuntu-archive-keyring.gpg',
                                    '--output', '-', '-'], input=data).decode('utf-8')
    require('\nSuite: noble-security\n' in text and '\nCodename: noble\n' in text, 'suite')
    print(next(s for s in text.splitlines() if s.startswith('Date:')))
    require(text.count('\nSHA256:\n') == 1, 'unexpected SHA256 section')
    rules = text.split('\nSHA256:\n', 1)[1]
    for section in ('main', 'universe', 'restricted', 'multiverse'):
        relative = f'{section}/binary-amd64/Packages'
        rows = re.findall(r'^ ([a-f0-9]{64}) +([0-9]+) ' + relative + '$', rules, re.M)
        require(len(rows) == 1, relative)
        index = lists / (prefix + relative.replace('/', '_'))
        with index.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
            require((digest, str(os.fstat(stream.fileno()).st_size)) == rows[0], 'index mismatch ' + section)
            stream.seek(0)
            yield stream


def prepare(report):
    # qa-usn.summarize orders each binary's hits by Debian version. Source
    # thresholds cannot be shared (e.g. telnet and inetutils-telnet).
    require(report['inventory_sha256'] == 'dfbb022834a29bfeb1fe1bd8bd917625729a915a5ff5d8ec5a11fb72df29fdec'
            and report['feed_sha256'] == '20e1337c5f4478ec65b32a82375cf95e9fa30813519611ad45fdc9bb6727a341',
            'expected R4 installed report and December 17 feed')
    rows = [f"{name} {row['installed']} {row['review'][-1][0]}\n"
            for name, row in sorted(report['candidates'].items()) if row['advisory_severity'] == 'High']
    require(len(rows) == 19, 'unexpected high list')
    return ''.join(rows).encode('ascii')


def main():
    import apt_pkg
    apt_pkg.init()
    goals = {}
    targets = Path(sys.argv[1]).read_bytes()
    require(hashlib.sha256(targets).hexdigest() ==
            '64962140712283bda52b0633532a88572484ceb7ca722d1fb9e20941763c7af9', 'R4 targets changed')
    for line in targets.decode('ascii').splitlines():
        binary, installed, floor = line.split()
        name = binary.removesuffix(':amd64')
        require(re.fullmatch(r'[a-z0-9][a-z0-9+.-]+', name) and name not in goals, 'binary')
        goals[name] = (installed, floor)
    require(len(goals) == 19, 'need R4 high list')
    state = subprocess.check_output(['dpkg-query', '-W', '-f=${Package} ${Version} ${Status}\\n',
                                     *goals], text=True)
    actual = {s.split()[0]: s.split()[1] for s in state.splitlines()
              if s.endswith(' install ok installed')}
    require(actual == {k: v[0] for k, v in goals.items()}, 'inventory drift')
    versions = {}
    for stream in signed_indexes(Path('/var/lib/apt/lists')):
        for entry in apt_pkg.TagFile(stream):
            name = entry['Package']
            if name in goals and entry['Architecture'] in ('all', 'amd64'):
                v = entry['Version']
                if name not in versions or apt_pkg.version_compare(v, versions[name]) > 0:
                    versions[name] = v
    print('SIGNED_INDEXES_OK')
    for name, (_, floor) in goals.items():
        v = versions.get(name)
        verdict = 'MISSING' if not v else 'BELOW' if apt_pkg.version_compare(v, floor) < 0 else 'COVERS'
        print(name, v, floor, verdict)
    print('NO_DEB_VERIFICATION_OR_INSTALL')


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == '--prepare':
        data = prepare(json.loads(Path(sys.argv[2]).read_bytes()))
        with Path(sys.argv[3]).open('xb') as target:
            target.write(data)
    elif len(sys.argv) == 2:
        main()
    else:
        sys.exit('Use --prepare report.json r4-high.txt on host, or r4-high.txt in guest')
