"""Send the two reviewed DEBs to the ordinary QA shell in installed R3B only."""
import base64
import hashlib
import socket
import time
from qa_preview9 import ROOT, checked_vm

PACKAGES = {
    'novira-windows-bridge_0.1~lab12.21_amd64.deb': '57c3fc26a2696b45d0ea832103471d35b4573a493e4a936ba6c943c015149555',
    'novira-zalo-recovery_0.1~lab1_amd64.deb': '15e1f3f3a403354cfa3a2072eb7fe79575209145ca68f94203e5d4dedc73b48f',
}


def send(cmd):
    conn.sendall((cmd + " && printf '\\nNVR%sOK\\n' 33\n").encode())
    end = time.monotonic() + 10
    data = bytearray()
    while time.monotonic() < end:
        block = conn.recv(8192)
        if not block:
            break
        data.extend(block)
        if b'NVR33OK' in data:
            return
    raise SystemExit('No acknowledgement')


if __name__ == '__main__':
    if checked_vm(preview10=True, r3=33)['boot'] != 'installed':
        raise SystemExit('Not dev33 installed')
    with socket.create_connection(('127.0.0.1', 58229), timeout=10) as conn:
        send('test "$(id -un)" = qa && umask 077 && zdir=$(mktemp -d /tmp/lab21.XXXXXXXX)')
        for name, digest in PACKAGES.items():
            raw = (ROOT / 'artifacts/customos/R3B-Zalo-lab21' / name).read_bytes()
            if hashlib.sha256(raw).hexdigest() != digest:
                raise SystemExit('Unexpected DEB')
            for offset in range(0, len(raw), 1440):
                code = base64.b64encode(raw[offset:offset+1440]).decode()
                send(f'printf %s {code} | base64 -d >> "$zdir/{name}"')
            send(f'test "$(sha256sum "$zdir/{name}" | cut -d" " -f1)" = {digest}')
            print(name, digest)
