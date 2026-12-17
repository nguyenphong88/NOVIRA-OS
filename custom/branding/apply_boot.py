#!/usr/bin/env python3
"""Brand boot media. Only opt-in Casper live identity can change boot arguments."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import shutil
from generate import read_brand

COMMANDS=('linux','linuxefi','initrd','initrdefi','append','kernel')
def boot_commands(text):
    return [line for line in text.splitlines() if line.lstrip().split(' ',1)[0].split('\t',1)[0].lower() in COMMANDS]

LIVE_CONFIGS = ('boot/grub/grub.cfg', 'isolinux/live.cfg')


def live_identity(text, product):
    user = product.lower()
    if user != 'novira':
        raise ValueError('Review Casper account before changing product')
    pair = f'username={user} hostname={user}'
    result = []
    found = 0
    for line in text.splitlines(keepends=True):
        fields = line.split()
        if fields and fields[0] in ('linux', 'linuxefi', 'append') and 'boot=casper' in fields:
            identity = [arg for arg in fields if arg.startswith(('username=', 'hostname='))]
            if identity not in (['username=caram', 'hostname=caram'], pair.split()):
                raise ValueError('Unknown Casper live user or host')
            line, count = re.subn(r'(?<!\S)username=caram hostname=caram(?!\S)', pair, line)
            if count != int(identity[0] == 'username=caram'):
                raise ValueError('Unexpected Casper argument order')
            found += 1
        result.append(line)
    if found != 3:
        raise ValueError('Review Live, compatibility and OEM boot entries')
    return ''.join(result)


def plan(tree,assets,brand,novira_live=False):
    tree,assets=Path(tree).resolve(strict=True),Path(assets).resolve(strict=True)
    files=list((tree/'boot/grub').glob('*.cfg'))+list((tree/'isolinux').glob('*.cfg'))+[tree/'boot/grub/live-theme/theme.txt']
    changed={}
    if novira_live and any(tree/name not in files for name in LIVE_CONFIGS):
        raise ValueError('Missing Live boot configuration')
    for path in files:
        if path.resolve(strict=True)!=path or not path.is_file(): raise ValueError('Expected regular boot file: '+str(path))
        text=path.read_text(encoding='utf-8')
        title=brand['product_name']+' '+brand['display_version']
        updated=text.replace('CaramOS 1.5.4.5',title).replace('CustomOS 0.1 Preview',title)
        for old in ('CaramOS','CustomOS'):
            updated=updated.replace(old,brand['product_name'])
        # The 800x600 Live menu clips the distinguishing words at the end.
        updated=updated.replace(f'menuentry "Start {title} Cinnamon 64-bit (compatibility mode)"',
                                f'menuentry "{brand["product_name"]} (compatibility mode)"')
        if boot_commands(text)!=boot_commands(updated): raise ValueError('Refusing to change a kernel/initrd command')
        if novira_live and path.relative_to(tree).as_posix() in LIVE_CONFIGS:
            updated=live_identity(updated,brand['product_name'])
        if updated!=text: changed[path.relative_to(tree).as_posix()]=updated.encode()
    for name,source in [('boot/grub/live-theme/background.png','boot-background.png'),('boot/grub/splash.png','boot-bios.png'),('isolinux/splash.png','boot-bios.png')]:
        target=tree/name
        if target.is_symlink() or not target.is_file(): raise ValueError('Unknown boot artwork target: '+name)
        changed[name]=(assets/source).read_bytes()
    return changed

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--iso-tree',required=True,type=Path)
    parser.add_argument('--assets',required=True,type=Path)
    parser.add_argument('--backup',required=True,type=Path)
    parser.add_argument('--novira-live',action='store_true')
    args=parser.parse_args()
    tree=args.iso_tree.resolve(strict=True); backup=args.backup.resolve()
    if backup.is_relative_to(tree) or backup.exists(): parser.error('Use a new backup directory outside ISO tree')
    brand=read_brand(Path(__file__).with_name('brand.json'))
    changes=plan(tree,args.assets,brand,args.novira_live)
    backup.mkdir(parents=True)
    record={}
    for name,payload in changes.items():
        target=tree/name; original=target.read_bytes()
        saved=backup/name; saved.parent.mkdir(parents=True,exist_ok=True); saved.write_bytes(original)
        target.write_bytes(payload)
        record[name]={'before':hashlib.sha256(original).hexdigest(),'after':hashlib.sha256(payload).hexdigest()}
    (backup/'changes.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({'changed':len(record),'backup':str(backup),
                      'live_account': 'novira' if args.novira_live else 'unchanged'}))

if __name__=='__main__': main()
