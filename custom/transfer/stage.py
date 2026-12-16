"""Apply the NOVIRA UI overlay to a reviewed copy of Windows Data Transfer."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import tempfile

APP = Path("usr/share/caramos-ota/windows-transfer/caramos_transfer/app.py")
LOGO = Path("usr/share/customos/branding/runtime/logo.png")
PIN = "58a46b4898224e781a794f7baacf3c54fe3bab2ab61272ec6adb18821dcfaf44"
PATCHED = "fee0a0294652967f1975bc5bf8db0bc3a16517c98536b84ed118afaf966eda58"
OLD = 'LOGO = Path("/usr/share/pixmaps/caramos-logo.png")'
NEW = f'LOGO = Path("/{LOGO.as_posix()}")'
NOTICE = '''    # NOVIRA overlay. Keep disk encryption enabled during transfer.
    if prefers_vietnamese():
        return ("Ổ đĩa này được bảo vệ bằng BitLocker. NOVIRA không thể đọc ổ đang khóa. "
                "Trong Windows, hãy chép các tệp cần chuyển vào thiết bị lưu trữ tin cậy, "
                "rồi chọn thư mục chứa bản sao tại đây.")
    return ("BitLocker protects this disk. NOVIRA cannot read it while it is locked. "
            "In Windows, copy the files you need to trusted storage, "
            "then choose the folder containing the copies here.")'''


def render(source):
    if sha256(source).hexdigest() != PIN:
        raise ValueError("Review the new upstream Windows Data Transfer source")
    text = source.decode().replace(OLD, NEW)
    start = text.index('    return _("BitLocker,')
    end = text.index('\n\n\ndef build_window', start)
    text = text[:start] + NOTICE + text[end:]
    compile(text, str(APP), "exec")
    return text.encode()


def stage(root):
    root = Path(root).resolve(strict=True)
    if root == root.parent:
        raise ValueError("Expected an offline rootfs")
    app, logo = root / APP, root / LOGO
    for path in (app, logo):
        if path.resolve(strict=True) != path or not path.is_file():
            raise ValueError("Expected a regular file inside rootfs")
    if not logo.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Missing NOVIRA PNG")
    current = app.read_bytes()
    if sha256(current).hexdigest() == PATCHED:
        return False
    updated = render(current)
    if sha256(updated).hexdigest() != PATCHED:
        raise ValueError("Unexpected overlay output")
    with tempfile.TemporaryDirectory(dir=app.parent) as folder:
        out = Path(folder) / app.name
        out.write_bytes(updated)
        out.chmod(app.stat().st_mode & 0o777)
        os.replace(out, app)
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rootfs", required=True, type=Path)
    args = parser.parse_args()
    print("NOVIRA transfer changed", stage(args.rootfs))
