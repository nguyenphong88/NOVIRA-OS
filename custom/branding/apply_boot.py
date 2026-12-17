#!/usr/bin/env python3
"""Brand boot media. Optionally change Live identity and omit the OEM menu entries."""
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
PUBLIC_MENU = '# NOVIRA: standard and compatibility boot choices'


def check_public_menu(text):
    if text.splitlines().count(PUBLIC_MENU) != 1 or re.search('oem|only-ubiquity', text, re.I):
        raise ValueError('Unexpected installer entry in public menu')
    commands = [line.split() for line in boot_commands(text) if 'boot=casper' in line.split()]
    if (len(commands) != 2 or 'quiet' not in commands[0] or 'splash' not in commands[0]
            or 'nomodeset' in commands[0] or 'nomodeset' not in commands[1]):
        raise ValueError('Expected normal and compatibility modes')


def hide_oem_entry(text, name):
    """Omit only the recognized R2 stanza. Preserve every other line verbatim."""
    if name not in LIVE_CONFIGS:
        raise ValueError('Unknown boot configuration')
    if PUBLIC_MENU in text:
        check_public_menu(text)
        return text
    grub = name == 'boot/grub/grub.cfg'
    title = 'OEM install (for manufacturers)'
    header = f'menuentry "{title}" {{' if grub else 'label oem'
    lines = text.splitlines(keepends=True)
    locations = [i for i, line in enumerate(lines) if line.strip() == header]
    if len(locations) != 1:
        raise ValueError('Expected one OEM menu entry in ' + name)
    start = locations[0]
    end = start + (6 if grub else 4)
    block = [line.strip() for line in lines[start:end]]
    # The manufacturer command must be the normal command with exactly two
    # extra flags. Never remove a new boot mode or guess its block boundary.
    normal = [line.split() for line in boot_commands(text) if 'boot=casper' in line.split()]
    if len(block) != end - start or len(normal) != 3:
        raise ValueError('Review OEM menu layout in ' + name)
    prefix = ['linux', '/casper/vmlinuz'] if grub else ['append']
    flags = ['oem-config/enable=true', 'only-ubiquity']
    if (normal[0][:len(prefix)] != prefix or block[3].split() !=
            prefix + flags + normal[0][len(prefix):]):
        raise ValueError('Unexpected OEM boot command in ' + name)
    if grub:
        if (block[1] != 'set gfxpayload=keep' or not block[2].startswith("echo -e '")
                or block[4].split() != ['initrd', '/casper/initrd.lz'] or block[5] != '}'):
            raise ValueError('Unexpected GRUB OEM entry')
    elif block[1] != 'menu label ' + title or block[2].split() != ['linux', '/casper/vmlinuz']:
        raise ValueError('Unexpected ISOLINUX OEM entry')
    lines[start:end] = [PUBLIC_MENU + '\n']
    result = ''.join(lines)
    check_public_menu(result)
    return result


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
    if PUBLIC_MENU in text:
        check_public_menu(text)
        if found != 2:
            raise ValueError('Expected two Live boot commands')
    elif found != 3:
        raise ValueError('Review Live, compatibility and OEM boot entries')
    return ''.join(result)


def plan(tree,assets,brand,novira_live=False,hide_oem=False):
    if hide_oem and not novira_live:
        raise ValueError('Use --hide-oem with --novira-live')
    tree,assets=Path(tree).resolve(strict=True),Path(assets).resolve(strict=True)
    files=list((tree/'boot/grub').glob('*.cfg'))+list((tree/'isolinux').glob('*.cfg'))+[tree/'boot/grub/live-theme/theme.txt']
    if hide_oem:
        # Validate secondary menus too (e.g. the two EFI architecture selectors).
        # Do not rewrite them or the installed system's OEM utilities.
        for directory in ('boot/grub', 'isolinux'):
            for path in (tree/directory).rglob('*.cfg'):
                if path.relative_to(tree).as_posix() in LIVE_CONFIGS:
                    continue
                if (path.resolve(strict=True) != path or not path.is_file()
                        or re.search(b'oem|only-ubiquity', path.read_bytes(), re.I)):
                    raise ValueError('Review unexpected installer configuration: ' + str(path))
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
            if hide_oem:
                updated=hide_oem_entry(updated,path.relative_to(tree).as_posix())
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
    parser.add_argument('--hide-oem',action='store_true',
                        help='Omit OEM install in both NOVIRA Live menus, keeping the originals in backup')
    args=parser.parse_args()
    tree=args.iso_tree.resolve(strict=True); backup=args.backup.resolve()
    if backup.is_relative_to(tree) or backup.exists(): parser.error('Use a new backup directory outside ISO tree')
    brand=read_brand(Path(__file__).with_name('brand.json'))
    changes=plan(tree,args.assets,brand,args.novira_live,args.hide_oem)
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
