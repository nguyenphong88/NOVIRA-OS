"""Apply only to known, already localized NOVIRA Cinnamenu applets."""
from hashlib import sha256
from pathlib import Path
import sys
import tempfile

MENU = 'usr/share/cinnamon/applets/Cinnamenu@json'
PINS = {
    '4.0': '7589457e3cdc2795305dff09d51f376166fac6ca022fddbc76a226d55c754c08',
    '5.8': 'e042a579059a866b42e216a826b87f0cc4256524723632e920c9b4b942d31119',
}


def patch(data, version):
    helpers = Path(__file__).with_name('search_helpers.js').read_text(encoding='utf-8')
    if sha256(data).hexdigest() != PINS[version]:
        raise ValueError('Review Cinnamenu ' + version)
    text = data.decode()
    start = text.index('        let calculatorResult = null;')
    end = text.index('            let ans_str = ans.toString();', start)
    text = text[:start] + """        let calculatorResult = null;
        const ans = noviraCalculate(pattern_raw);
        if (ans !== null) {
""" + text[end:]
    prop = 'this._appsByCategory.all' if version == '5.8' else 'this.appsByCategory.all'
    key = prop + ' = Array.from(new Set(all));'
    fav = 'favApp.name = favApp.get_name();'
    if text.count(key) != 1 or text.count(fav) != 1:
        raise ValueError('Review Start categories')
    text = text.replace(fav, 'favApp.name = favApp.name || favApp.get_name();')
    pos = text.index('\n', text.index(key))
    text = text[:pos] + '\n        noviraNameCopies(' + prop + ');' + text[pos:]
    return (text + '\n' + helpers).encode()


def apply(root):
    updates = {}
    for version in PINS:
        path = root / MENU / version / 'applet.js'
        if path.resolve(strict=True) != path or not path.is_file():
            raise ValueError(str(path))
        data = path.read_bytes()
        if sha256(data).hexdigest() == PINS[version]:
            updates[path] = patch(data, version)
            if sha256(updates[path]).hexdigest() != OUTPUT[version]:
                raise ValueError('Review generated Cinnamenu ' + version)
        elif sha256(data).hexdigest() != OUTPUT[version]:
            raise ValueError('Review Cinnamenu source ' + version)
    for path, data in updates.items():
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            target = Path(tmp) / path.name
            target.write_bytes(data)
            target.chmod(path.stat().st_mode & 0o777)
            target.replace(path)


OUTPUT = {
    '4.0': '28e8eb2ed66c3b4ed11337310af1f5368a961c1d690e28e83f5f4a80d9059855',
    '5.8': 'cc358a49c0664fa581d427c8bd09448686316e9777a7558116a61dbfe8ba0ff9',
}


if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError('Offline image required')
    apply(root)
