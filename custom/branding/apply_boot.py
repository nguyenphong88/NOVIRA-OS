#!/usr/bin/env python3
"""Adapt only displayed boot-media branding, preserving kernel/boot commands exactly."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
from generate import read_brand

COMMANDS=('linux','linuxefi','initrd','initrdefi','append','kernel')
def boot_commands(text):
    return [line for line in text.splitlines() if line.lstrip().split(' ',1)[0].split('\t',1)[0].lower() in COMMANDS]

def plan(tree,assets,brand):
    tree,assets=Path(tree).resolve(strict=True),Path(assets).resolve(strict=True)
    files=list((tree/'boot/grub').glob('*.cfg'))+list((tree/'isolinux').glob('*.cfg'))+[tree/'boot/grub/live-theme/theme.txt']
    changed={}
    for path in files:
        if path.is_symlink() or not path.is_file(): raise ValueError('Expected regular boot file: '+str(path))
        text=path.read_text(encoding='utf-8')
        title=brand['product_name']+' '+brand['display_version']
        updated=text.replace('CaramOS 1.5.4.5',title).replace('CustomOS 0.1 Preview',title)
        for old in ('CaramOS','CustomOS'):
            updated=updated.replace(old,brand['product_name'])
        # The 800x600 Live menu clips the distinguishing words at the end.
        updated=updated.replace(f'menuentry "Start {title} Cinnamon 64-bit (compatibility mode)"',
                                f'menuentry "{brand["product_name"]} (compatibility mode)"')
        if boot_commands(text)!=boot_commands(updated): raise ValueError('Refusing to change a kernel/initrd command')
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
    args=parser.parse_args()
    tree=args.iso_tree.resolve(strict=True); backup=args.backup.resolve()
    if backup.is_relative_to(tree) or backup.exists(): parser.error('Use a new backup directory outside ISO tree')
    brand=read_brand(Path(__file__).with_name('brand.json'))
    changes=plan(tree,args.assets,brand)
    backup.mkdir(parents=True)
    record={}
    for name,payload in changes.items():
        target=tree/name; original=target.read_bytes()
        saved=backup/name; saved.parent.mkdir(parents=True,exist_ok=True); saved.write_bytes(original)
        target.write_bytes(payload)
        record[name]={'before':hashlib.sha256(original).hexdigest(),'after':hashlib.sha256(payload).hexdigest()}
    (backup/'changes.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({'changed':len(record),'backup':str(backup),'kernel_commands_unchanged':True}))

if __name__=='__main__': main()
