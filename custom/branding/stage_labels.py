"""Patch only known ISO inputs. Leave future Mint package updates in control."""
import hashlib
import json
from pathlib import Path
import stat
import sys
import tempfile

REPORT = 'usr/lib/linuxmint/mintreport/app.py'
DRIVER = 'usr/share/applications/caramos-driver-check.desktop'


def stage(root):
    root = root.resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline tree required')
    brand = json.loads(Path(__file__).with_name('brand.json').read_text(encoding='utf8'))
    product = brand['product_name']
    changes = {
        REPORT: ('d0557a7fd96fff8b9f9ce7ad99658e4aadcef8eee624ee9008cd1e55c14a8024', [
            ('distribution = "CaramOS"', 'distribution = ' + json.dumps(product)),
            ("release = config['RELEASE']", 'release = ' + json.dumps(brand['display_version']))]),
        DRIVER: ('9503ac5bbbdf46aab87b3b6ddc4011575125aaa95e1b85889fd8afd15df6914e', [
            ('Keywords=CaramOS;', 'Keywords=' + product + ';')]),
    }
    pending = {}
    for name, (digest, pairs) in changes.items():
        path = root / name
        if path.resolve(strict=True) != path or not path.is_file():
            raise ValueError(name)
        current = path.read_bytes()
        original = current
        for old, new in pairs:
            original = original.replace(new.encode(), old.encode(), 1)
        if hashlib.sha256(original).hexdigest() != digest:
            raise ValueError('Unknown source, review before staging ' + name)
        output = original
        for old, new in pairs:
            if output.count(old.encode()) != 1:
                raise ValueError(name)
            output = output.replace(old.encode(), new.encode())
        if name == REPORT:
            compile(output, name, 'exec')
        if current != output:
            pending[path] = output
    for path, data in pending.items():
        with tempfile.TemporaryDirectory(dir=path.parent) as folder:
            tmp = Path(folder) / path.name
            tmp.write_bytes(data)
            tmp.chmod(stat.S_IMODE(path.stat().st_mode))
            tmp.replace(path)


if __name__ == '__main__':
    stage(Path(sys.argv[1]))
