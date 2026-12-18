#!/usr/bin/env python3
"""Build a source-checked native branding activation package, without installing it."""
import argparse
import configparser
import hashlib
import json
import os
from greeter import configure
from pathlib import Path
import shlex
import subprocess
import sys
from generate import read_brand
from runtime_assets import render

PACKAGE='customos-branding-runtime'
VERSION='0.1.11~dev1'
LIVE_VERSION='0.1.7~dev1'
GUIDE='file:///usr/share/doc/novira/help.html'
LIVE_PRELOAD='usr/lib/customos/preload-live-shutdown'
LIVE_CACHE='usr/lib/systemd/system/casper.service.d/50-novira-preload.conf'
DRIVER='usr/share/caramos-ota/driver-check/caramos_driver_check'
MENU='usr/share/cinnamon/applets/Cinnamenu@json'
GREETER='etc/lightdm/slick-greeter.conf'
PLYMOUTH='etc/plymouth/plymouthd.conf'
LABEL_HOOK='usr/lib/ubiquity/target-config/50caramos_root_label'
LABEL_SOURCE_SHA256='4a1f8b00c8afbc4a0d7af7a114bbff2f70c30a82f394ef07598d8e8b9322d194'

def label_hook(brand,source):
    path=Path(source)/'usr/lib/ubiquity/target-config/50caramos_root_label'
    if path.is_symlink() or not path.is_file(): raise ValueError('Unknown inherited target label hook')
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=LABEL_SOURCE_SHA256: raise ValueError('Target label hook source drift')
    if len(brand['product_name'].encode('utf-8'))>16: raise ValueError('Filesystem label requires product name <=16 UTF-8 bytes')
    text=once(data.decode('utf-8'),'NAME=CaramOS','NAME='+shlex.quote(brand['product_name']))
    text=once(text,'rm -f "$TARGET/usr/lib/ubiquity/target-config/50caramos_root_label"',
              'rm -f "$TARGET/'+LABEL_HOOK+'" "$TARGET/'+LABEL_HOOK+'.customos-upstream"')
    # Ubiquity passes stdout straight to debconf. sfdisk prints the new
    # partition name there, which can block the next installer command.
    text=once(text,'#!/bin/sh\n','#!/bin/sh\nexec 1>&2\n')
    return text.replace('echo "CaramOS:','echo "NOVIRA:')

def write(root,name,text,mode=0o644):
    path=root/name
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(text,encoding='utf-8',newline='\n')
    path.chmod(mode)

def once(text,old,new):
    if text.count(old)!=1:
        raise ValueError('Source context drift: '+old[:75])
    return text.replace(old,new,1)

def stage(root,source):
    root,source=Path(root),Path(source)
    if PACKAGE=='customos-branding-live':
        return stage_live(root,source)
    brand=read_brand(Path(__file__).with_name('brand.json'))
    originals={}
    def original(name,optional=False):
        path=source/name
        if path.is_symlink():
            raise ValueError('Refusing input symlink: '+name)
        if optional and not path.exists():
            originals[name]=None
            return ''
        data=path.read_bytes()
        originals[name]=hashlib.sha256(data).hexdigest()
        return data.decode('utf-8')
    from html import escape
    product=brand['product_name']
    guide=Path(__file__).with_name('help.html').read_text(encoding='utf-8')
    write(root,'usr/share/doc/novira/help.html',guide.replace('@@PRODUCT@@',escape(product)))
    welcome='usr/share/applications/mintwelcome.desktop'
    original(welcome)
    write(root,welcome,f"""[Desktop Entry]
Type=Application
Name={product} Help
Name[vi]=Trợ giúp {product}
Exec=/usr/bin/xdg-open {GUIDE}
Icon=help-browser
Categories=Utility;
""")
    autostart='etc/xdg/autostart/mintwelcome.desktop'
    original(autostart)
    write(root,autostart,'[Desktop Entry]\nType=Application\nName=Welcome\nHidden=true\n')
    style='usr/share/cinnamon/styles.d/30_caramos.styles'
    styles=json.loads(original(style))
    if [item['name'] for item in styles['styles']] != ['CaramOS']:
        raise ValueError('Unexpected theme list')
    styles['styles'][0]['name']=product
    write(root,style,json.dumps(styles,indent=2)+'\n')
    schemas=list((source/MENU).glob('*/settings-schema.json'))
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'desktop'))
    try:
        from start_menu import (configure as configure_start_menu, local_search,
                                menu_translation, panel_translation, panel_metadata, help_applet)
    finally:
        sys.path.pop(0)
    if {path.parent.name for path in schemas}!={'4.0','5.8'}:
        raise ValueError('Unknown Cinnamenu schema versions')
    for path in schemas:
        name=path.relative_to(source).as_posix()
        menu=json.loads(original(name))
        if menu['menu-icon']['default']!='/usr/share/pixmaps/caramos-logo.png' or menu['menu-icon-custom']['default'] is not True:
            raise ValueError('Unknown Cinnamenu defaults; review before adapting')
        menu['menu-icon']['default']='/usr/share/customos/branding/runtime/logo.png'
        menu['menu-icon']['default_icon']='/usr/share/customos/branding/runtime/logo.png'
        configure_start_menu(menu, path.parent.name)
        write(root,name,json.dumps(menu,ensure_ascii=False,indent=2)+'\n')
        utils=f'{MENU}/{path.parent.name}/utils.js'
        write(root,utils,menu_translation(original(utils)))
    from desktop_adapters import adapt, CONTROL
    def write_applet(root,name,text):
        write(root,name,panel_translation(text) if name==CONTROL else text)
    adapt(root, source, brand, original, write_applet, local_search)
    for uuid,label in [('caramos-control-center@caramos','Control Center'),
                       ('caramos-printers@caramos','Print Queue'),
                       ('caramos-help@caramos','Feedback & Help')]:
        base=f'usr/share/cinnamon/applets/{uuid}'
        meta=base+'/metadata.json'
        write(root,meta,panel_metadata(original(meta),uuid,label,brand['product_name']))
        js=base+'/applet.js'
        if uuid=='caramos-printers@caramos':
            write(root,js,panel_translation(original(js)))
        elif uuid=='caramos-help@caramos':
            write(root,js,help_applet(original(js),brand['product_name'],GUIDE))
    landscapes = 'NOVIRA_UHD_DIR' in os.environ
    write(root,GREETER,configure(original(GREETER), landscapes))
    first_login='usr/bin/caramos-theme-apply'
    text=original(first_login)
    text=once(text,"WALLPAPER_URI='file:///usr/share/backgrounds/caramos/default.png'\ngsettings set org.cinnamon.desktop.background picture-uri \"$WALLPAPER_URI\" 2>/dev/null || true\ngsettings set org.gnome.desktop.background picture-uri \"$WALLPAPER_URI\" 2>/dev/null || true",
              '# CustomOS: background defaults belong to the system dconf profile.\n# Preserve explicit user preferences; do not create first-login overrides.')
    text=once(text,"gsettings set org.cinnamon.theme name 'Cinnamon-Delight' 2>/dev/null || true",
              '# NOVIRA: shell theme comes from desktop defaults; preserve personal choices.')
    for key in ('computer-icon-visible', 'network-icon-visible', 'volumes-visible'):
        text=once(text, f'gsettings set org.nemo.desktop {key} false 2>/dev/null || true',
                  f'# NOVIRA: {key} follows desktop defaults and user preferences.')
    write(root,first_login,text,0o755)
    plymouth=original(PLYMOUTH,optional=True)
    if (source/'usr/share/plymouth/plymouthd.defaults').exists():
        raise ValueError('Plymouth daemon defaults require integration review before relying on its default-theme link')
    config=configparser.ConfigParser()
    config.optionxform=str
    if plymouth:
        config.read_string(plymouth)
    if not config.has_section('Daemon'):
        config.add_section('Daemon')
    # The selected alternative is authoritative for both initrd population and
    # runtime. A forced Theme would silently override a foreign administrator choice.
    if config.has_option('Daemon','Theme'):
        raise ValueError('Explicit upstream Plymouth Theme needs integration review')
    from io import StringIO
    stream=StringIO(); config.write(stream,space_around_delimiters=False)
    write(root,PLYMOUTH,stream.getvalue())
    write(root,'etc/default/grub.d/90-customos-branding.cfg',
          '# Display identity only; distribution/package compatibility IDs stay upstream.\nGRUB_DISTRIBUTOR='+shlex.quote(brand['product_name'])+'\n'
          '# Replace only the inherited CaramOS theme; explicit foreign/empty choices stay.\n'
          'if [ "${GRUB_THEME:-}" = /boot/grub/themes/caramos/theme.txt ]; then\n'
          ' GRUB_THEME=/boot/grub/themes/customos/theme.txt\nfi\n')
    write(root,'DEBIAN/conffiles','/etc/default/grub.d/90-customos-branding.cfg\n')
    write(root,'usr/lib/customos-branding-runtime/plymouth-alternative.py',
          Path(__file__).with_name('plymouth_alternative.py').read_text())
    write(root,'DEBIAN/postinst','''#!/bin/sh
set -eu
case "$1" in configure)
 /usr/bin/python3 -I "${DPKG_ROOT:-}/usr/lib/customos-branding-runtime/plymouth-alternative.py" configure
esac
''',0o755)
    write(root,'DEBIAN/prerm','''#!/bin/sh
set -eu
case "$1" in remove)
 /usr/bin/python3 -I "${DPKG_ROOT:-}/usr/lib/customos-branding-runtime/plymouth-alternative.py" remove
esac
''',0o755)
    for path,key in [('usr/lib/os-release','PRETTY_NAME'),('etc/lsb-release','DISTRIB_DESCRIPTION')]:
        text=original(path)
        lines=text.splitlines()
        if not any(line.startswith(key+'=') for line in lines): raise ValueError('Unknown release metadata: '+path)
        values={key:brand['product_name']+' '+brand['display_version']}
        if path.endswith('/os-release'):
            values['NAME']=brand['product_name']
            for link in ('HOME_URL','SUPPORT_URL'):
                if sum(line.startswith(link+'=') for line in lines)!=1:
                    raise ValueError('Unknown release URL: '+link)
                values[link]=GUIDE
            # Upstream's issue tracker and policy do not cover this fork.
            lines=[line for line in lines if not (
                line.startswith(('BUG_REPORT_URL=', 'PRIVACY_POLICY_URL=')) and 'caramos' in line.lower())]
        updated=[line.split('=',1)[0]+'='+json.dumps(values[line.split('=',1)[0]],ensure_ascii=False) if line.split('=',1)[0] in values else line for line in lines]
        if path.endswith('/os-release'): updated.append('CUSTOMOS_VERSION='+json.dumps(brand['display_version'],ensure_ascii=False))
        write(root,path,'\n'.join(updated)+'\n')
    info='etc/linuxmint/info'
    lines=original(info).splitlines()
    links=('NEW_FEATURES_URL','RELEASE_NOTES_URL','USER_GUIDE_URL')
    for key in ('DESCRIPTION','GRUB_TITLE',*links):
        if sum(line.startswith(key+'=') for line in lines)!=1: raise ValueError('Unknown Mint display metadata: '+key)
    title=brand['product_name']+' '+brand['display_version']+' Cinnamon'
    lines=[('DESCRIPTION='+json.dumps(title,ensure_ascii=False)) if line.startswith('DESCRIPTION=') else
           (line.split('=',1)[0]+'='+GUIDE) if line.split('=',1)[0] in links else
           ('GRUB_TITLE='+title) if line.startswith('GRUB_TITLE=') else line for line in lines]
    write(root,info,'\n'.join(lines)+'\n')
    issue='etc/issue'
    write(root,issue,once(original(issue),'CaramOS 1.5.4.5',brand['product_name']+' '+brand['display_version']))
    for name in ('results.py','scan.py','install.py'):
        path=f'{DRIVER}/ui/{name}'
        text=original(path)
        text=once(text,'from caramos_ota.i18n import _, ngettext','from caramos_ota.i18n import ngettext\nfrom ..customos_brand import _')
        compile(text,path,'exec'); write(root,path,text)
    path=f'{DRIVER}/ui/common.py'
    text=original(path)
    text=once(text,'from caramos_ota.i18n import _  # noqa: E402','from caramos_ota.i18n import _  # noqa: E402\nfrom ..customos_brand import visible  # noqa: E402')
    text=once(text,'APP_ICON = "caramos-driver-check"','APP_ICON = "customos-driver-check"')
    text=once(text,'APP_ICON_FILE = APP_DIR.parents[1] / "icons/hicolor/scalable/apps" / f"{APP_ICON}.svg"','APP_ICON_FILE = Path("/usr/share/customos/branding/runtime/logo.png")')
    text=once(text,'widget = Gtk.Label(label=text, xalign=xalign)','widget = Gtk.Label(label=visible(text), xalign=xalign)')
    compile(text,path,'exec'); write(root,path,text)
    write(root,f'{DRIVER}/customos_brand.py',Path(__file__).with_name('driver_brand.py').read_text())
    render(brand,root/'usr/share/customos/branding/runtime')
    grub_theme=(source/'boot/grub/themes/caramos/theme.txt').read_text(encoding='utf-8')
    if 'desktop-image: "background.png"' not in grub_theme or grub_theme.count('"#f6a623"')!=2:
        raise ValueError('Unknown inherited installed GRUB theme')
    write(root,'boot/grub/themes/customos/theme.txt',grub_theme.replace('"#f6a623"',json.dumps(brand['palette']['accent'])))
    (root/'boot/grub/themes/customos/background.png').write_bytes((root/'usr/share/customos/branding/runtime/boot-background.png').read_bytes())
    theme='usr/share/plymouth/themes/customos'
    logo=root/theme/'animation-0001.png'
    logo.parent.mkdir(parents=True,exist_ok=True)
    logo.write_bytes((root/'usr/share/customos/branding/runtime/logo.png').read_bytes())
    write(root,f'{theme}/customos.plymouth',f'''[Plymouth Theme]
Name={brand['product_name']}
Description=Original CustomOS boot logo
ModuleName=two-step

[two-step]
Font=Sans 12
ImageDir=/usr/share/plymouth/themes/customos
HorizontalAlignment=.5
VerticalAlignment=.5
WatermarkVerticalAlignment=-1
Transition=none
BackgroundStartColor=0x{brand['palette']['primary'][1:]}
BackgroundEndColor=0x{brand['palette']['primary'][1:]}
MessageBelowAnimation=true

[boot-up]
UseEndAnimation=false

[shutdown]
UseEndAnimation=false

[reboot]
UseEndAnimation=false
''')
    # Stable alternative identity; initramfs hook follows ImageDir=novira and
    # copies both directories. Heavy assets are built once in a data-only DEB.
    (root/theme/'customos.plymouth').unlink()
    (root/theme/'customos.plymouth').symlink_to('../novira/novira.plymouth')
    icon=root/'usr/share/icons/hicolor/scalable/apps/customos-driver-check.svg'
    icon.parent.mkdir(parents=True,exist_ok=True)
    icon.symlink_to('../../../../customos/branding/logo.svg')
    write(root,'DEBIAN/control',f'''Package: {PACKAGE}
Version: {VERSION}
Architecture: all
Maintainer: CustomOS Project <customos@localhost>
Depends: customos-branding (>= 0.1.2~dev1), customos-branding-plymouth (>= 0.1.0~dev1), customos-desktop-defaults (>= 0.1.6~dev1), dpkg (>= 1.19.0), plymouth, python3, xdg-utils
Section: x11
Priority: optional
Description: Checked CustomOS desktop login splash and driver presentation
 Preserves upstream backend behavior and identities with reversible UI adaptations.
''')
    finish_package(root,originals)
    return originals

def stage_live(root,source):
    brand=read_brand(Path(__file__).with_name('brand.json'))
    path='usr/share/applications/ubiquity.desktop'
    original=(source/path).read_bytes()
    text=original.decode('utf-8')
    if 'Name=Install CaramOS\n' not in text or 'Exec=sudo --preserve-env=' not in text: raise ValueError('Unknown vendor installer entry')
    text=once(text,'Keywords=ubiquity;installer;caramos;', 'Keywords=ubiquity;installer;'+brand['product_name']+';')
    lines=[]
    for line in text.splitlines():
        if line.startswith('Exec='): line='Exec=/usr/bin/customos-installer'
        elif line.startswith('Name='): line='Name=Install '+brand['product_name']
        elif line.startswith('Name[vi]='): line='Name[vi]=Cài đặt '+brand['product_name']
        elif line.startswith('Icon='): line='Icon=/usr/share/customos/branding/runtime/logo.png'
        elif line.startswith('Comment'): line=line.replace('CaramOS',brand['product_name'])
        lines.append(line)
        if line.startswith(('Name=', 'Comment=')):
            lines.append(line.replace('=', '[en]=', 1))
    write(root,path,'\n'.join(lines)+'\n')
    write(root,LABEL_HOOK,label_hook(brand,source),0o755)
    write(root,LIVE_PRELOAD,Path(__file__).with_name('preload-live-shutdown.sh').read_text(),0o755)
    write(root,LIVE_CACHE,f'[Service]\nExecStartPre=-/{LIVE_PRELOAD}\n')
    write(root,'usr/share/doc/customos-branding-live/root-label-source.sha256',LABEL_SOURCE_SHA256+'  50caramos_root_label\n')
    write(root,'DEBIAN/control',f'''Package: {PACKAGE}
Version: {LIVE_VERSION}
Architecture: all
Maintainer: CustomOS Project <customos@localhost>
Depends: customos-branding-runtime, customos-installer, ubiquity
Section: admin
Priority: optional
Description: Live-only CustomOS branding and guarded installer desktop routing
 Preserves the vendor desktop entry and restores it on removal.
''')
    originals={path:hashlib.sha256(original).hexdigest(), LABEL_HOOK:LABEL_SOURCE_SHA256}
    finish_package(root,originals)
    return originals

def finish_package(root,originals):
    paths=' '.join('/'+name for name in originals)
    checks=[]
    for name,digest in originals.items():
        path='/'+name
        condition='[ ! -e "$check" ] && [ ! -L "$check" ]' if digest is None else '[ -f "$check" ] && [ ! -L "$check" ] && [ "$(sha256sum < "$check" | cut -d " " -f1)" = '+digest+' ]'
        checks.append(f'''  path={shlex.quote(path)}
  owner=$(dpkg-divert --listpackage "$path")
  check="${{DPKG_ROOT:-}}$path"
  if [ "$owner" = {PACKAGE} ]; then check="$check.customos-upstream"; fi
  if ! {{ {condition}; }}; then echo "Unknown source/custom setting: $path" >&2; exit 1; fi''')
    write(root,'DEBIAN/preinst',f'''#!/bin/sh
set -eu
case "$1" in install|upgrade)
 for path in {paths}; do
  owner=$(dpkg-divert --listpackage "$path")
  if [ -n "$owner" ] && [ "$owner" != {PACKAGE} ]; then echo "Foreign diversion: $path" >&2; exit 1; fi
  if [ -z "$owner" ] && {{ [ -e "${{DPKG_ROOT:-}}$path.customos-upstream" ] || [ -L "${{DPKG_ROOT:-}}$path.customos-upstream" ]; }}; then echo "Occupied backup: $path" >&2; exit 1; fi
 done
{chr(10).join(checks)}
 for path in {paths}; do dpkg-divert --package {PACKAGE} --add --rename --divert "$path.customos-upstream" "$path"; done
esac
''',0o755)
    write(root,'DEBIAN/postrm',f'''#!/bin/sh
set -eu
case "$1" in remove|purge|abort-install)
 for path in {paths}; do
  if [ "$(dpkg-divert --listpackage "$path")" = {PACKAGE} ]; then dpkg-divert --package {PACKAGE} --remove --rename --divert "$path.customos-upstream" "$path"; fi
 done
esac
''',0o755)
    # Initramfs belongs to the image build/update transaction, never a hidden package postinst reboot.
    write(root,f'usr/share/doc/{PACKAGE}/inputs.json',json.dumps(originals,indent=2)+'\n')
    write(root,f'usr/share/doc/{PACKAGE}/copyright','CustomOS additions copyright2026 CustomOS contributors; GPL-3.0-or-later.\nAdapted UI/defaults copyright their CaramOS/Cinnamenu authors; original source/notices retained.\nGPL text: /usr/share/common-licenses/GPL-3\n')
    for directory in [root]+[path for path in root.rglob('*') if path.is_dir()]: directory.chmod(0o755)

def main():
    global PACKAGE
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rootfs',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--live',action='store_true',help='Build only the removable Live installer-entry adapter')
    args=parser.parse_args()
    if args.live:
        PACKAGE='customos-branding-live'
        # The unchanged Live adapter remains the separately tested0.1.0 artifact.
    root=args.output/'package-root'
    if root.exists(): parser.error('Use a fresh output directory; existing files preserved')
    root.mkdir(parents=True)
    stage(root,args.rootfs)
    output=args.output/f'{PACKAGE}_{LIVE_VERSION if args.live else VERSION}_all.deb'
    subprocess.run(['dpkg-deb','--root-owner-group','--build',str(root),str(output)],check=True)
    print(output)

if __name__=='__main__': main()
