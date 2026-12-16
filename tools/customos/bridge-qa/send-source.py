"""Send only Bridge source and tests to the verified dev23 Live console."""
from pathlib import Path
import hashlib
import io
import json
import subprocess
import sys
import tarfile
import tempfile


def main():
    project = Path('E:/customOS')
    vm = json.loads((project / 'artifacts/qa/customos-dev-config.json').read_text('utf-8-sig'))
    if (vm['boot'] != 'live' or not vm['serialSocket'] or vm['network'] != 'none'
            or vm['qmpPort'] != 58243 or not vm['bootIsoAttached']
            or Path(vm['disk']) != project / 'artifacts/qa/customos-dev23-install.qcow2'
            or vm['isoSHA256'] != '3d878d98e57fd860d683398abbc7e92bd75102f36cd7d5d784e5a06dd9bdc222'
            or sys.argv[1:] != ['--confirm-dev23', str(vm['pid'])]):
        sys.exit('Verify dev23 Live and serial port owner before transferring.')
    root = Path(__file__).resolve().parents[3]
    source = root / 'custom/windows-bridge'
    out = root / 'artifacts/bridge-independent'
    out.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:xz') as bundle:
        for file in sorted([source / 'build.sh', *source.glob('*.py')]):
            if file.resolve(strict=True) != file or not file.is_file():
                sys.exit('Require regular source files')
            data = file.read_bytes().replace(b'\r\n', b'\n')
            info = tarfile.TarInfo(file.name)
            info.size = len(data)
            bundle.addfile(info, io.BytesIO(data))
    content = buf.getvalue()
    digest = hashlib.sha256(content).hexdigest()
    print(digest, flush=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        for i in range(0, len(content), 2350):
            part = Path(tmp) / f'bridge-{digest[:10]}-{i:06d}'
            part.write_bytes(content[i:i + 2350])
            subprocess.run([sys.executable, '-B', str(project / 'tools/customos/vm-console.py'),
                            '--port', '58225', '--upload', str(part), '--verify-upload',
                            '--wait', '25'], check=True)
    print(f'cat /tmp/customos-qa/bridge-{digest[:10]}-* > lab.tar.xz && '
          f'echo "{digest}  lab.tar.xz" | sha256sum -c - && mkdir lab && tar xf lab.tar.xz -C lab')


if __name__ == '__main__':
    main()
