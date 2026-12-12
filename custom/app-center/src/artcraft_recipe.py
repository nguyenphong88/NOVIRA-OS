#!/usr/bin/python3 -I
"""Fixed, reviewed native DEB recipes; catalog metadata never supplies executable code."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import urllib.request
import urllib.parse

ARCH = 'amd64'
# Only fixed package-owned recipe filenames select a pin. Never use catalog fields or CLI arguments here.
if Path(__file__).name == 'misterdownloadmanager':
    PACKAGE = 'misterdownloadmanager'
    VERSION = '0.5.2'
    SIZE = 17630732
    SHA256 = '9d330d9684a0819cea987cae7601b1c5078fc7752095ea6e6b2f2fef035a92e1'
    URL = 'https://github.com/anefzaoui/misterdownloadmanager/releases/download/v0.5.2/MisterDownloadManager-0.5.2-linux-x86_64.deb'
elif Path(__file__).name in ('artcraft-launcher', 'artcraft_recipe.py'):
    PACKAGE = 'artcraft-launcher'
    VERSION = '0.20.9-1'
    SIZE = 25834590
    SHA256 = 'e286e90bb27712c6897630bf9f29cc41e7d708d9965152f3ca8cb6353d606678'
    URL = 'https://github.com/storytold/craft-launcher/releases/download/v0.20.9/artcraft-launcher-0.20.9-linux-x86_64.deb'
else:
    raise RuntimeError('Unreviewed recipe name')
APT = ['/usr/bin/apt-get', '-o', 'DPkg::Lock::Timeout=600', '-o',
       'Dpkg::Options::=--force-confdef', '-o', 'Dpkg::Options::=--force-confold',
       '-o', 'APT::Get::AutomaticRemove=false']

class OfficialRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parts = urllib.parse.urlsplit(newurl)
        if (parts.scheme != 'https' or parts.hostname not in ('github.com', 'release-assets.githubusercontent.com',
                'objects.githubusercontent.com') or parts.username or parts.password or parts.port not in (None, 443)):
            raise RuntimeError(PACKAGE + ' download redirected outside official HTTPS asset hosts')
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def run(args):
    return subprocess.run(args, capture_output=True, text=True, check=True, timeout=120).stdout.strip()

def verify(deb):
    if deb.stat().st_size != SIZE or hashlib.sha256(deb.read_bytes()).hexdigest() != SHA256:
        raise RuntimeError(PACKAGE + ' package size/checksum mismatch; nothing installed')
    for field, expected in [('Package', PACKAGE), ('Version', VERSION), ('Architecture', ARCH)]:
        if run(['/usr/bin/dpkg-deb', '--field', str(deb), field]) != expected:
            raise RuntimeError(PACKAGE + ' package identity mismatch: ' + field)

def fetch(directory):
    deb = directory / (PACKAGE + '.deb')
    request = urllib.request.Request(URL, headers={'User-Agent': 'CustomOS-AppCenter/0.1'})
    opener = urllib.request.build_opener(OfficialRedirects())
    with opener.open(request, timeout=60) as response, deb.open('wb') as out:
        count = 0
        while chunk := response.read(1024 * 1024):
            count += len(chunk)
            if count > SIZE:
                raise RuntimeError(PACKAGE + ' download exceeds reviewed size')
            out.write(chunk)
    verify(deb)
    return deb

def install():
    if run(['/usr/bin/dpkg', '--print-architecture']) != ARCH:
        raise RuntimeError(PACKAGE + ' reviewed package requires amd64')
    current = subprocess.run(['/usr/bin/dpkg-query', '-W', '-f=${db:Status-Status}\n${Version}', PACKAGE],
                             capture_output=True, text=True, check=False)
    fields = current.stdout.splitlines()
    if current.returncode == 0 and fields and fields[0] == 'installed':
        newer = subprocess.run(['/usr/bin/dpkg', '--compare-versions', fields[-1], 'gt', VERSION], check=False)
        if newer.returncode == 0:
            raise RuntimeError('A newer version is installed; refusing downgrade to reviewed pin')
        if newer.returncode != 1:
            raise RuntimeError('Could not compare installed package version')
    with tempfile.TemporaryDirectory(prefix='customos-' + PACKAGE + '.') as work:
        deb = fetch(Path(work))
        print('PROGRESS 82', flush=True)
        subprocess.run([*APT, '--no-remove', 'install', '-y', str(deb)], check=True)
    print('PROGRESS 100', flush=True)

def remove():
    # Reuse the inherited protected-package planner and its second root simulation.
    # Calling its CLI would deadlock/reject: the parent already owns App Center's lock.
    from caramos_app_center.catalog import load_catalog
    from caramos_app_center.helper import Helper
    from caramos_app_center.helper_actions import Request
    if Helper(load_catalog()).dispatch(Request('pkg-remove', (PACKAGE,))) != 0:
        raise RuntimeError('Inherited protected removal planner refused package removal')

def main(argv):
    if len(argv) != 2 or argv[1] not in ('install', 'remove'):
        raise RuntimeError('usage: ' + PACKAGE + ' install|remove')
    if os.geteuid() != 0:
        raise RuntimeError('Use the inherited App Center privileged helper')
    os.environ.update(PATH='/usr/sbin:/usr/bin:/sbin:/bin', LC_ALL='C.UTF-8', DEBIAN_FRONTEND='noninteractive')
    (install if argv[1] == 'install' else remove)()

if __name__ == '__main__':
    try:
        main(sys.argv)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1)
