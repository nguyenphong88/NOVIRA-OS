#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Pack the reviewed non-test greeter for an isolated NOVIRA QA guest."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile


def package(binary, digest, dest):
    if dest.exists() or binary.is_symlink() or hashlib.sha256(binary.read_bytes()).hexdigest() != digest:
        raise ValueError('unreviewed input or existing output')
    if binary.read_bytes()[:6] != b'\x7fELF\x02\x01':
        raise ValueError('expected 64-bit ELF')
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        def put(name, data, mode=0o644):
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data if isinstance(data, bytes) else data.encode())
            path.chmod(mode)
        put('DEBIAN/control', '''Package: novira-login
Version: 0.1~qa2
Architecture: amd64
Section: x11
Priority: optional
Maintainer: NOVIRA QA <novira@localhost>
Depends: slick-greeter (>= 2.2.6+zena), lightdm
Description: NOVIRA sign-in layout for isolated Cinnamon testing
''')
        put('DEBIAN/conffiles', '/etc/lightdm/lightdm.conf.d/98-novira-login.conf\n')
        put('etc/lightdm/lightdm.conf.d/98-novira-login.conf',
            '[Seat:*]\ngreeter-session=novira\n')
        put('usr/share/xgreeters/novira.desktop', '''[Desktop Entry]
Name=NOVIRA
Comment=NOVIRA sign-in
Type=Application
Exec=/usr/lib/novira/start-greeter
''')
        # Never pin an older greeter over a distro fix. Only use our build
        # with the exact reviewed base, including when a query fails.
        put('usr/lib/novira/start-greeter', """#!/bin/sh
set -eu
base=$(/usr/bin/dpkg-query -W -f='${Status} ${Version}' slick-greeter 2>/dev/null) || base=''
if [ "$base" = 'install ok installed 2.2.6+zena' ] && [ -x /usr/lib/novira/novira-slick ]; then
    exec /usr/lib/novira/novira-slick
fi
exec /usr/sbin/slick-greeter
""", 0o755)
        put('usr/lib/novira/novira-slick', binary.read_bytes(), 0o755)
        if hashlib.sha256((root / 'usr/lib/novira/novira-slick').read_bytes()).hexdigest() != digest:
            raise ValueError('changed input')
        put('usr/share/doc/novira-login/copyright', '''Derived from Linux Mint Slick Greeter 2.2.6, Canonical Ltd and contributors.
https://github.com/linuxmint/slick-greeter/tree/d1f81b4406d5a756d2274c3dbbbd39bd1bd0f6d4
Layout changes copyright 2026 NOVIRA contributors.
GPL-3.0-only. See /usr/share/common-licenses/GPL-3 and /usr/share/doc/slick-greeter/copyright.
''')
        for path in [root, *root.rglob('*')]:
            if path.is_dir():
                path.chmod(0o755)
        subprocess.run(['dpkg-deb', '--build', '--root-owner-group', work, dest], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=Path)
    parser.add_argument('digest')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    package(args.binary, args.digest, args.output)
