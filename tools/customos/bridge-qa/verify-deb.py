"""Compare the local dev23 export with the Bridge checkout, without installing."""
import hashlib
import io
from pathlib import Path
import sys
import tarfile


def members(data):
    with tarfile.open(fileobj=io.BytesIO(data)) as bundle:
        files = {}
        for item in bundle:
            name = item.name.removeprefix('./')
            if item.isdir():
                continue
            if not item.isfile() or name in files or item.size > 200000:
                sys.exit('Unexpected member')
            files[name] = bundle.extractfile(item).read()
        return files


root = Path(__file__).resolve().parents[3]
deb = root / 'artifacts/bridge-independent/novira-windows-bridge.deb'
payload = deb.read_bytes()
digest = hashlib.sha256(payload).hexdigest()
if sys.argv[1:] != [digest] or not payload.startswith(b'!<arch>\n'):
    sys.exit('Pass the exact SHA-256 observed in dev23')
parts = {}
pos = 8
while pos < len(payload):
    header = payload[pos:pos + 60]
    name = header[:16].strip().rstrip(b'/').split(b'.')[0]
    size = int(header[48:58])
    pos += 60
    if header[-2:] != b'`\n' or name in parts or size < 0 or pos + size > len(payload):
        sys.exit('Invalid package')
    parts[name] = payload[pos:pos + size]
    pos += size + size % 2
if list(parts) != [b'debian-binary', b'control', b'data'] or parts[b'debian-binary'] != b'2.0\n':
    sys.exit('Unexpected ar contents')
control = members(parts[b'control'])
fields = control['control'].decode().splitlines()
if list(control) != ['control'] or fields[:3] != [
        'Package: novira-windows-bridge', 'Version: 0.1~lab12.3', 'Architecture: amd64']:
    sys.exit('Unexpected control archive')
files = members(parts[b'data'])
sources = {'usr/bin/novira-windows-bridge': 'bridge.py',
           'usr/bin/novira-bridge-associations': 'associations.py',
           'usr/lib/novira-windows-bridge/native_icon.py': 'native_icon.py',
           'usr/lib/novira-windows-bridge/runtime_catalog.py': 'runtime_catalog.py'}
menus = {'usr/share/applications/novira-' + stem + '.desktop'
         for stem in ('bridge-settings', 'windows-bridge')}
if set(files) != set(sources) | menus:
    sys.exit('Unexpected payload')
for name, source in sources.items():
    if files[name] != (root / 'custom/windows-bridge' / source).read_bytes().replace(b'\r\n', b'\n'):
        sys.exit('Mismatch ' + name)
for name in menus:
    if files[name] not in (root / 'custom/windows-bridge/build.sh').read_bytes().replace(b'\r\n', b'\n'):
        sys.exit('Mismatch ' + name)
print(*fields[:3], digest, len(payload), '6 files verified', sep='\n')
