#!/usr/bin/env python3
"""Build data-only approved Plymouth assets; never select/install a theme."""
import argparse
from pathlib import Path
import subprocess
from generate import read_brand
from export_assets import svg_to_png
from plymouth_assets import export

PACKAGE='customos-branding-plymouth'
VERSION='0.1.0~dev3'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',required=True,type=Path)
    a=p.parse_args();root=a.output/'package-root'
    if root.exists():p.error('Use fresh output; existing assets preserved')
    brand=read_brand(Path(__file__).with_name('brand.json'))
    export(root,brand,svg_to_png)
    debian=root/'DEBIAN';debian.mkdir()
    (debian/'control').write_text(f'''Package: {PACKAGE}
Version: {VERSION}
Architecture: all
Maintainer: NOVIRA Project <novira@localhost>
Depends: customos-branding (>= 0.1.2~dev1), plymouth
Section: x11
Priority: optional
Description: Approved NOVIRA animated and static Plymouth theme data
 Canonical drum and rim layers, bounded color frames, independent static fallback.
 No activation, initramfs generation or system configuration in package scripts.
''',encoding='utf-8')
    doc=root/'usr/share/doc'/PACKAGE;doc.mkdir(parents=True)
    (doc/'copyright').write_text('NOVIRA original geometric artwork and code, GPL-3.0-or-later.\nUpstream components retain their own notices.\nGPL text: /usr/share/common-licenses/GPL-3\n',encoding='utf-8')
    for d in [root]+[x for x in root.rglob('*') if x.is_dir()]:d.chmod(0o755)
    artifact=a.output/f'{PACKAGE}_{VERSION}_all.deb'
    subprocess.run(['dpkg-deb','--root-owner-group','--build',str(root),str(artifact)],check=True)
    print(artifact)

if __name__=='__main__':main()
