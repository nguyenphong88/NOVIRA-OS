"""Build an inert, reproducible, local-only R3B recovery DEB."""
import gzip
import hashlib
import io
from pathlib import Path
import sys
import tarfile

BRIDGE_SHA = '57c3fc26a2696b45d0ea832103471d35b4573a493e4a936ba6c943c015149555'
NAME = 'novira-zalo-recovery'
CONTROL = f"""Package: {NAME}
Version: 0.1~lab1
Architecture: amd64
Maintainer: NOVIRA <novira@localhost>
Depends: novira-windows-bridge (>= 0.1~lab12.21), novira-wine-zalo-lab, python3 (>= 3.11), python3-gi, gir1.2-gtk-3.0
Description: Local Zalo environment checks for NOVIRA R3B
"""
ENTRY = f"""[Desktop Entry]
Type=Application
Name=NOVIRA Zalo Check
Name[vi]=Kiểm tra Zalo
Exec=/usr/bin/{NAME}
Icon=utilities-system-monitor
Categories=Utility;
Terminal=false
"""


def archive(files):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode='w', format=tarfile.USTAR_FORMAT) as tar:
        for path, contents in files.items():
            member = tarfile.TarInfo('./' + path)
            raw = contents.encode()
            member.size = len(raw)
            member.mode = 0o755 if path.startswith('usr/bin/') else 0o644
            tar.addfile(member, io.BytesIO(raw))
    return gzip.compress(data.getvalue(), mtime=0)


def package():
    script = Path(__file__).with_name('recovery.py').read_text(encoding='utf8')
    compile(script, NAME, 'exec')
    files = {'usr/bin/' + NAME: script, 'usr/share/applications/' + NAME + '.desktop': ENTRY}
    data = bytearray(b'!<arch>\n')
    for name, part in [('debian-binary', b'2.0\n'), ('control.tar.gz', archive({'control': CONTROL})),
                       ('data.tar.gz', archive(files))]:
        data.extend(f'{name:<16}{0:<12}{0:<6}{0:<6}{"100644":<8}{len(part):<10}`\n'.encode())
        data.extend(part)
        if len(part) % 2:
            data.extend(b'\n')
    return data


if __name__ == '__main__':
    bridge = Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(bridge).hexdigest() != BRIDGE_SHA:
        sys.exit('Require reviewed lab12.21')
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    sums = ''
    for name, content in [('novira-windows-bridge_0.1~lab12.21_amd64.deb', bridge),
                          (NAME + '_0.1~lab1_amd64.deb', package())]:
        with (out / name).open('xb') as file:
            file.write(content)
        sums += hashlib.sha256(content).hexdigest() + '  ' + name + '\n'
    (out / 'SHA256SUMS').write_text(sums, encoding='ascii', newline='\n')
    print(sums)
