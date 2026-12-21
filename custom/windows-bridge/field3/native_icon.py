"""PE icons for Bridge."""
import hashlib
import io
import os
from pathlib import Path
import re
import stat
import struct
import subprocess
import sys
import tempfile

FALLBACK = 'application-x-executable'
LIMIT = 512 * 1024


def _require(ok):
    if not ok:
        raise ValueError('Invalid icon resource')


def _icon(stream):
    def read(offset, length):
        _require(0 < length <= LIMIT)
        stream.seek(offset)
        data = stream.read(length)
        _require(len(data) == length)
        return data

    pe, = struct.unpack('<I', read(60, 4))
    signature, count, optsize = struct.unpack('<4s2xH12xH2x', read(pe, 24))
    _require(signature == b'PE\0\0' and 1 <= count <= 96)
    optional = read(pe + 24, optsize)
    directory = {b'\x0b\x01': 96, b'\x0b\x02': 112}[optional[:2]]
    root, size = struct.unpack_from('<II', optional, directory + 16)
    _require(root and 16 <= size <= 128 * 1024 * 1024)
    sections = list(struct.iter_unpack('<12xIII16x', read(pe + 24 + optsize, count * 40)))

    def resource(offset, length):
        _require(0 <= offset <= size - length)
        for address, length_raw, pointer in sections:
            delta = root + offset - address
            if 0 <= delta <= length_raw - length:
                return read(pointer + delta, length)
        raise ValueError('Missing resource section')

    def entries(offset, directory=True):
        named, ids = struct.unpack('<HH', resource(offset + 12, 4))
        _require(0 < named + ids <= 2048)
        table = resource(offset + 16, 8 * (named + ids))
        return {k: v & 0x7fffffff for k, v in struct.iter_unpack('<II', table)
                if bool(v & 0x80000000) == directory}

    def first_language(offset):
        leaf = next(iter(entries(offset, False).values()))
        rva, length = struct.unpack('<II', resource(leaf, 8))
        return resource(rva - root, length)

    types = entries(0)
    icons = entries(types[3])
    group = first_language(next(iter(entries(types[14]).values())))
    reserved, kind, count = struct.unpack_from('<HHH', group)
    _require(reserved == 0 and kind == 1 and 0 < count <= 64)
    variants = list(struct.iter_unpack('<BBBBHHIH', group[6:6 + 14 * count]))
    _require(len(variants) == count)
    w, h, colors, zero, planes, bits, length, icon = max(
        variants, key=lambda item: ((item[0] or 256) * (item[1] or 256), item[5]))
    data = first_language(icons[icon])
    _require(zero == 0)
    if length != len(data):
        # Zalo 26.11.12 stores only the low 16 bits in its group table.
        # Accept it only for a complete uncompressed 32-bit DIB and AND mask.
        width, height = w or 256, h or 256
        expected = 40 + height * (4 * width + 4 * ((width + 31) // 32))
        _require(len(data) == expected and length == expected % 65536
                 and (planes, bits) == (1, 32)
                 and struct.unpack_from('<IiiHHI', data) == (40, width, height * 2, 1, 32, 0))
        length = expected
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        _require(struct.unpack_from('>II', data, 16) == (w or 256, h or 256))
    else:
        _require(struct.unpack_from('<ii', data, 4) == (w or 256, 2 * (h or 256)))
    return struct.pack('<HHHBBBBHHII', 0, 1, 1, w, h, colors, 0, planes, bits, length, 22) + data


def _convert(blob):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = 256 * 512
    with Image.open(io.BytesIO(blob), formats=['ICO']) as image:
        _require(max(image.size) <= 256)
        pixels = image.convert('RGBA')
        pixels.info.clear()
        output = io.BytesIO()
        pixels.save(output, 'PNG')
        return output.getvalue()


def _decode(blob):
    cmd = ['/usr/bin/bwrap', '--unshare-all', '--die-with-parent', '--new-session',
           '--clearenv', '--ro-bind', '/usr', '/usr', '--dev', '/dev', '--tmpfs', '/tmp',
           '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
           '/usr/bin/python3', '-I', '-B', '/usr/lib/novira-windows-bridge/native_icon.py']
    return subprocess.run(cmd, input=blob, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          timeout=35, check=True).stdout


def extract_icon(exe: Path, home: Path, digest: str, *, crm_msi=None) -> str:
    try:
        _require(re.fullmatch('[a-f0-9]{64}', digest) and exe.suffix.lower() == '.exe')
        _require(exe.resolve(strict=True) == exe and home.resolve(strict=True) == home)
        _require(str(home).isprintable() and (os.name != 'posix' or '\\' not in str(home)))
        _require(exe.is_file() and 64 <= exe.stat().st_size <= 512 * 1024 * 1024)
        with os.fdopen(os.open(exe, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0)
                               | getattr(os, 'O_NONBLOCK', 0) | getattr(os, 'O_BINARY', 0)), 'rb') as src:
            meta = os.fstat(src.fileno())
            _require(stat.S_ISREG(meta.st_mode) and meta.st_size <= 512 * 1024 * 1024)
            if os.name == 'posix':
                os.set_blocking(src.fileno(), True)
            if crm_msi is None:
                group = _icon(src)
            else:
                from office_bundle import crm_icon
                group = crm_icon(crm_msi, digest)
            src.seek(0)
            _require(hashlib.file_digest(src, 'sha256').hexdigest() == digest)
        png = _decode(group)
        _require(24 < len(png) <= LIMIT and png.startswith(b'\x89PNG\r\n\x1a\n'))
        folder = home / '.local/share/icons/novira-bridge'
        _require(folder.resolve() == folder)
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        _require(folder.resolve(strict=True) == folder)
        target = folder / (digest + '.png')
        with tempfile.TemporaryDirectory(dir=folder) as scratch:
            temp = Path(scratch) / 'icon.png'
            temp.write_bytes(png)
            temp.chmod(0o600)
            try:
                os.link(temp, target)
            except FileExistsError:
                _require(target.resolve(strict=True) == target and target.is_file()
                         and target.stat().st_size == len(png) and target.read_bytes() == png)
        return str(target)
    except (ValueError, OSError, RuntimeError, KeyError, StopIteration, struct.error, subprocess.SubprocessError):
        return FALLBACK


if __name__ == '__main__':
    import math
    import resource
    import time
    resource.setrlimit(resource.RLIMIT_AS, (256 << 20, 256 << 20))
    # Load trusted system codecs before charging the decode budget on emulated CPUs.
    from PIL import Image, IcoImagePlugin, PngImagePlugin
    cap = math.ceil(time.process_time()) + 3
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
    sys.stdout.buffer.write(_convert(sys.stdin.buffer.read(LIMIT + 22)))
