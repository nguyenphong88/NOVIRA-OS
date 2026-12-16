import importlib.util
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image

BASE=Path(__file__).parents[1]
sys.path.insert(0,str(BASE))
import build_runtime as m
import apply_boot
from runtime_assets import render
from generate import read_brand

SOURCE=Path(os.environ['CUSTOMOS_BRANDING_ROOTFS'])

class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name)
        self.root=self.base/'package'
        m.PACKAGE='customos-branding-runtime'
    def stage(self):
        return m.stage(self.root,SOURCE)
    def test_raster_geometry_palette_and_rebrand(self):
        brand=read_brand(BASE/'brand.json')
        render(brand,self.base/'assets')
        with Image.open(self.base/'assets/wallpaper.png') as image:
            self.assertEqual(image.size,(1920,1080)); self.assertEqual(image.getpixel((0,0)),tuple(bytes.fromhex(brand['palette']['paper'][1:])))
        with Image.open(self.base/'assets/boot-bios.png') as image: self.assertEqual(image.size,(640,480))
        changed=json.loads(json.dumps(brand)); changed['palette']['bronze']='#ff0033'
        render(changed,self.base/'other')
        self.assertNotEqual(hashlib.sha256((self.base/'assets/logo.png').read_bytes()).hexdigest(),hashlib.sha256((self.base/'other/logo.png').read_bytes()).hexdigest())
    def test_checked_actual_source_payload_and_compatibility(self):
        original=self.stage()
        for version in ('4.0','5.8'):
            data=json.loads((self.root/m.MENU/version/'settings-schema.json').read_text())
            self.assertEqual(data['menu-icon']['default'],'/usr/share/customos/branding/runtime/logo.png')
            self.assertIn(f'{m.MENU}/{version}/utils.js',original)
        for kind in ('control-center','printers','help'):
            folder=f'usr/share/cinnamon/applets/caramos-{kind}@caramos'
            self.assertIn(folder+'/metadata.json',original)
            self.assertIn(folder+'/applet.js',original)
            self.assertTrue(json.loads((self.root/folder/'metadata.json').read_text())['name'].startswith('NOVIRA '))
        help_js=(self.root/'usr/share/cinnamon/applets/caramos-help@caramos/applet.js').read_text()
        self.assertIn(m.GUIDE,help_js)
        guide=(self.root/'usr/share/doc/novira/help.html').read_text()
        self.assertIn('NOVIRA Help',guide)
        self.assertIn('Trợ giúp NOVIRA',guide)
        self.assertIn(m.GUIDE,(self.root/'usr/share/applications/mintwelcome.desktop').read_text())
        self.assertIn('Hidden=true',(self.root/'etc/xdg/autostart/mintwelcome.desktop').read_text())
        self.assertNotIn('CaramOS',(self.root/'usr/share/cinnamon/styles.d/30_caramos.styles').read_text())
        self.assertNotIn('--refresh',help_js)
        self.assertNotIn('Theme=',(self.root/m.PLYMOUTH).read_text())
        first_login=self.root/'usr/bin/caramos-theme-apply'
        self.assertNotIn('gsettings set org.cinnamon.desktop.background',first_login.read_text())
        self.assertNotIn('gsettings set org.gnome.desktop.background',first_login.read_text())
        self.assertNotIn('gsettings set org.cinnamon.theme name',first_login.read_text())
        for key in ('computer-icon-visible', 'network-icon-visible', 'volumes-visible'):
            self.assertNotIn(f'gsettings set org.nemo.desktop {key} ', first_login.read_text())
        self.assertIn('gsettings set org.nemo.desktop trash-icon-visible true', first_login.read_text())
        self.assertIn('caramos-theme-applied',first_login.read_text())
        self.assertTrue(first_login.stat().st_mode & 0o111)
        subprocess.run(['bash','-n',str(first_login)],check=True)
        self.assertIn('GRUB_DISTRIBUTOR=NOVIRA',(self.root/'etc/default/grub.d/90-customos-branding.cfg').read_text())
        subprocess.run(['sh','-n',str(self.root/'etc/default/grub.d/90-customos-branding.cfg')],check=True)
        old=(SOURCE/'usr/lib/os-release').read_text().splitlines()
        new=(self.root/'usr/lib/os-release').read_text().splitlines()
        for key in ('ID=','ID_LIKE=','VERSION_ID=','VERSION_CODENAME=','UBUNTU_CODENAME=','CARAMOS_BASE='):
            self.assertEqual([line for line in old if line.startswith(key)],[line for line in new if line.startswith(key)])
        self.assertIn('PRETTY_NAME="NOVIRA 0.1 Preview"',new)
        for key in ('HOME_URL','SUPPORT_URL'):
            self.assertIn(key+'="'+m.GUIDE+'"',new)
        self.assertFalse(any('caramos' in line.lower() for line in new if '_URL=' in line))
        original_info=(SOURCE/'etc/linuxmint/info').read_text().splitlines()
        updated_info=(self.root/'etc/linuxmint/info').read_text().splitlines()
        for key in ('NEW_FEATURES_URL=','RELEASE_NOTES_URL=','USER_GUIDE_URL='):
            self.assertIn(key+m.GUIDE,updated_info)
        for key in ('RELEASE=','CODENAME=','EDITION=','DESKTOP=','TOOLKIT='):
            self.assertEqual([line for line in original_info if line.startswith(key)],[line for line in updated_info if line.startswith(key)])
        self.assertIn('GRUB_TITLE=NOVIRA 0.1 Preview Cinnamon',updated_info)
        self.assertTrue((self.root/'etc/issue').read_text().startswith('NOVIRA 0.1 Preview'))
        self.assertTrue((self.root/'boot/grub/themes/customos/background.png').is_file())
        dropin=self.root/'etc/default/grub.d/90-customos-branding.cfg'
        for initial,expected in [('/boot/grub/themes/caramos/theme.txt','/boot/grub/themes/customos/theme.txt'),('/admin/theme.txt','/admin/theme.txt'),('','')]:
            script='GRUB_THEME='+__import__('shlex').quote(initial)+'; . '+__import__('shlex').quote(str(dropin))+'; printf %s "$GRUB_THEME"'
            self.assertEqual(subprocess.check_output(['sh','-c',script],text=True),expected)
        for path in self.root.rglob('*.py'): compile(path.read_text(),str(path),'exec')
        self.assertFalse(any('helper.py' in path for path in original))
    def test_live_entry_routes_guard_and_is_independent_package(self):
        m.PACKAGE='customos-branding-live'
        original=m.stage(self.root,SOURCE)
        self.assertEqual(set(original),{'usr/share/applications/ubiquity.desktop',m.LABEL_HOOK})
        text=(self.root/'usr/share/applications/ubiquity.desktop').read_text()
        self.assertIn('Exec=/usr/bin/customos-installer\n',text)
        self.assertNotIn('Exec=sudo ',text)
        self.assertIn('Name[vi]=Cài đặt NOVIRA',text)
        self.assertIn('Name[en]=Install NOVIRA',text)
        self.assertNotIn('caramos',text.lower())
        self.assertFalse((self.root/'usr/share/doc/customos-branding-runtime').exists())
        hook=self.root/m.LABEL_HOOK
        self.assertTrue(hook.stat().st_mode & 0o111)
        self.assertNotIn('.',hook.name)
        self.assertFalse((self.root/'usr/lib/ubiquity/target-config/49customos_root_label').exists())
    def test_boot_branding_preserves_all_boot_commands(self):
        self.stage()
        tree=Path(os.environ['CUSTOMOS_BRANDING_ISOTREE'])
        brand=read_brand(BASE/'brand.json')
        changes=apply_boot.plan(tree,self.root/'usr/share/customos/branding/runtime',brand)
        self.assertIn(b'menuentry "NOVIRA (compatibility mode)"',changes['boot/grub/grub.cfg'])
        self.assertIn('boot/grub/live-theme/background.png',changes)
        self.assertIn('isolinux/splash.png',changes)
        self.assertNotIn('.disk/info',changes)
        for name,payload in changes.items():
            if name.endswith(('.cfg','.txt')):
                self.assertEqual(apply_boot.boot_commands((tree/name).read_text()),apply_boot.boot_commands(payload.decode()))
                self.assertNotIn('CaramOS',payload.decode())
    def test_live_diversion_restore_and_installer_consumed_backup_cleanup(self):
        m.PACKAGE='customos-branding-live'
        inputs=m.stage(self.root,SOURCE)
        deb=self.base/'live.deb'
        subprocess.run(['dpkg-deb','--root-owner-group','--build',str(self.root),str(deb)],check=True,capture_output=True)
        target=self.base/'live-system'; (target/'var/lib/dpkg').mkdir(parents=True)
        (target/'var/lib/dpkg/status').write_text('')
        for name in inputs:
            dest=target/name; dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(SOURCE/name,dest)
        env=dict(os.environ,DPKG_ROOT=str(target),DPKG_ADMINDIR=str(target/'var/lib/dpkg'),DPKG_FORCE='not-root,script-chrootless,depends')
        def dpkg(*args):
            result=subprocess.run(['dpkg','--root='+str(target),'--force-not-root','--force-script-chrootless','--force-depends',*args],env=env,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        dpkg('-i',str(deb))
        cache=target/m.LIVE_CACHE
        self.assertIn('ExecStartPre=-/'+m.LIVE_PRELOAD,cache.read_text())
        helper=target/m.LIVE_PRELOAD
        self.assertTrue(os.access(helper, os.X_OK))
        subprocess.run(['/bin/sh','-n',str(helper)],check=True)
        self.assertEqual(helper.read_bytes(),(BASE/'preload-live-shutdown.sh').read_bytes())
        self.assertNotIn('ExecStart=',cache.read_text())
        dpkg('--remove',m.PACKAGE)
        self.assertFalse(cache.exists())
        self.assertFalse(helper.exists())
        for name in inputs: self.assertEqual((target/name).read_bytes(),(SOURCE/name).read_bytes())
        dpkg('-i',str(deb))
        # The executed adapter removes these copies only inside the installer
        # target, while its original backup remains available in the Live root.
        (target/m.LABEL_HOOK).unlink()
        (target/(m.LABEL_HOOK+'.customos-upstream')).unlink()
        dpkg('--remove',m.PACKAGE); dpkg('--purge',m.PACKAGE)
        self.assertFalse((target/m.LABEL_HOOK).exists())
        self.assertFalse((target/(m.LABEL_HOOK+'.customos-upstream')).exists())
    def test_driver_presentation_keeps_upstream_help_attribution(self):
        import driver_brand
        data={'schema_version':1,'product_name':'TestOS'}
        with patch.object(driver_brand.Path,'read_text',return_value=json.dumps(data)):
            self.assertEqual(driver_brand.visible('CaramOS found no Wi-Fi card'),'TestOS found no Wi-Fi card')
            self.assertEqual(driver_brand.visible('CaramOS team and VNLF'),'CaramOS team and VNLF')
    def test_real_temporary_dpkg_lifecycle_and_preflight_preservation(self):
        inputs=self.stage()
        deb=self.base/'runtime.deb'
        subprocess.run(['dpkg-deb','--root-owner-group','--build',str(self.root),str(deb)],check=True,capture_output=True)
        target=self.base/'system'; (target/'var/lib/dpkg').mkdir(parents=True)
        (target/'var/lib/dpkg/status').write_text('')
        for name in inputs:
            source=SOURCE/name; dest=target/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            if source.exists(): shutil.copyfile(source,dest)
        from plymouth_alternative import LINK, GROUP, REVIEWED, OWN
        import plymouth_assets
        # Supply the data package's actual descriptor in the isolated dpkg root.
        theme=target/plymouth_assets.THEME/'novira.plymouth'
        theme.parent.mkdir(parents=True)
        theme.write_text(plymouth_assets.theme_file(read_brand(BASE/'brand.json')))
        reviewed=target/REVIEWED.lstrip('/'); reviewed.parent.mkdir(parents=True,exist_ok=True); reviewed.write_text('reviewed theme')
        subprocess.run(['update-alternatives','--root',str(target),'--install',LINK,GROUP,REVIEWED,'300'],check=True,capture_output=True)
        env=dict(os.environ,DPKG_ROOT=str(target),DPKG_ADMINDIR=str(target/'var/lib/dpkg'),DPKG_FORCE='not-root,script-chrootless,depends')
        def dpkg(*args,ok=True):
            result=subprocess.run(['dpkg','--root='+str(target),'--force-not-root','--force-script-chrootless','--force-depends',*args],env=env,capture_output=True,text=True)
            if ok: self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            else: self.assertNotEqual(result.returncode,0)
            return result
        dpkg('-i',str(deb)); dpkg('-i',str(deb))
        self.assertTrue((target/OWN.lstrip('/')).samefile(theme))
        for name in inputs: self.assertTrue((target/name).exists())
        dpkg('--remove',m.PACKAGE); dpkg('--purge',m.PACKAGE)
        for name,digest in inputs.items():
            dest=target/name
            if digest is None: self.assertFalse(dest.exists())
            else: self.assertEqual(dest.read_bytes(),(SOURCE/name).read_bytes())
        name=m.GREETER; (target/name).write_text('[Greeter]\nbackground=/home/user/personal.png\n')
        dpkg('-i',str(deb),ok=False)
        self.assertIn('personal.png',(target/name).read_text())
        self.assertFalse((target/(name+'.customos-upstream')).exists())

if __name__=='__main__': unittest.main()
