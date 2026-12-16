"""Build an independent GPL Windows Transfer package from the pinned fork."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import stage

NAME = 'novira-windows-transfer'
SHARED = Path('usr/lib/python3/dist-packages/caramos_ota')
UI = Path('usr/share/applications/caramos-windows-transfer.desktop')
FILES = [stage.APP.parent / f'{n}.py' for n in ('__init__', 'app', 'input_method', 'sources', 'transfer')]
FILES += [SHARED / f'{n}.py' for n in ('i18n', 'adw_style', 'gtk_renderer')]
FILES.append(UI)


def sources(root):
    files = {p: (root / p).read_text(encoding='utf8').encode() for p in FILES}
    digest = hashlib.sha256(b'\0'.join(files.values())).hexdigest()
    if digest != '764292285103b523a6eed213b3d5b93db41f72eda0b4620998dc4957c918c804':
        raise ValueError('Review upstream sources ' + digest)
    return files


def run(*args):
    subprocess.run(args, check=True)


def build(source, output):
    files = sources(source)
    if output.exists():
        raise FileExistsError(output)
    live = source == Path('/')
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        root = base / 'deb'
        dest = root / 'usr/lib' / NAME
        app = dest / 'novira_transfer'
        app.mkdir(parents=True)
        for path, data in files.items():
            if path == stage.APP:
                data = stage.render(data)
            text = data.decode().replace('from caramos_ota', 'from novira_transfer')
            text = text.replace('net.vietnamlinuxfamily.CaramOSWindowsTransfer', 'org.novira.WindowsTransfer')
            text = text.replace('caramos-windows-transfer', NAME)
            text = text.replace('DOMAIN = "caramos-ota"', f'DOMAIN = "{NAME}"')
            text = text.replace('CARAMOS_OTA_LOCALEDIR', 'NOVIRA_TRANSFER_LOCALEDIR')
            if path == UI:
                entry = root / 'usr/share/applications' / (NAME + '.desktop')
                entry.parent.mkdir(parents=True)
                entry.write_text(text, encoding='utf8')
            else:
                compile(text, path.name, 'exec')
                (app / path.name).write_text(text, encoding='utf8')
        launcher = root / 'usr/bin' / NAME
        launcher.parent.mkdir()
        launcher.write_text('#!/usr/bin/python3 -I\nimport sys\nfrom pathlib import Path\n'
                            'sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib/novira-windows-transfer"))\n'
                            'from novira_transfer.app import main\nraise SystemExit(main())\n')
        launcher.chmod(0o755)
        copyright = source / ('usr/share/doc/caramos-ota/copyright' if live else 'debian/copyright')
        docs = root / 'usr/share/doc' / NAME
        docs.mkdir(parents=True)
        shutil.copyfile(copyright, docs / 'copyright')
        (docs / 'README.NOVIRA').write_text('Based on VN-Linux-Family/CaramOS Windows Transfer, GPL-3+.\n'
            'NOVIRA changes 2026-12-16: separate package, logo, translations and BitLocker notice.\n')
        vi = source / 'po/caramos-ota/vi.po'
        if live:
            vi = base / 'vi.po'
            run('msgunfmt', '/usr/share/locale/vi/LC_MESSAGES/caramos-ota.mo', '-o', vi)
        pot = base / 'transfer.pot'
        run('xgettext', '--language=Python', '--from-code=UTF-8', '--keyword=_', '-o', pot, *sorted(app.glob('*.py')))
        po = base / 'transfer.po'
        run('msgmerge', '--quiet', '--no-fuzzy-matching', vi, pot, '-o', po)
        local = root / 'usr/share/locale/vi/LC_MESSAGES'
        local.mkdir(parents=True)
        run('msgfmt', '--check-format', po, '-o', local / (NAME + '.mo'))
        (root / 'DEBIAN').mkdir()
        (root / 'DEBIAN/control').write_text("""Package: novira-windows-transfer
Version: 0.1~lab1
Architecture: all
Maintainer: NOVIRA <novira@localhost>
Depends: python3, python3-gi, gir1.2-gtk-4.0, gir1.2-adw-1, udisks2, util-linux, xdg-user-dirs, fontconfig
Recommends: pst-utils, gvfs-backends
Description: NOVIRA local data transfer from Windows
""")
        run('dpkg-deb', '--root-owner-group', '--build', root, output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--preview7-source', action='store_true')
    args = parser.parse_args()
    if os.geteuid() == 0:
        raise SystemExit('Build as an ordinary user')
    build(Path('/') if args.preview7_source else Path(__file__).resolve().parents[2] / 'packages/caramos-ota', args.output)
