import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

BASE = Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location('desktop_adapters', BASE / 'desktop_adapters.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
SOURCE = Path(os.environ['CUSTOMOS_BRANDING_ROOTFS'])
BRAND = {'product_name': 'NOVIRA', 'palette': {'primary': '#10283f', 'accent': '#37c7df'}}


def function(text, name):
    match = re.search(r'^function ' + name + r'\([^\n]*\) \{\n.*?^\}', text, re.M | re.S)
    if not match:
        raise AssertionError('Function not found: ' + name)
    return match.group()


def method(text, name):
    match = re.search(r'^    ' + name + r'\([^\n]*\) \{\n.*?^    \}', text, re.M | re.S)
    if not match:
        raise AssertionError('Method not found: ' + name)
    return match.group()


class DesktopAdapterTests(unittest.TestCase):
    def original(self, name):
        path = SOURCE / name
        self.assertFalse(path.is_symlink(), name)
        return path.read_text(encoding='utf-8')

    def js(self, source):
        if not shutil.which('node'):
            self.skipTest('Node is unavailable; JavaScript behavioral test NOT RUN')
        run = subprocess.run(['node'], input=source, check=True, capture_output=True, text=True)
        return json.loads(run.stdout)

    def test_stage_uses_original_collector_and_keeps_wallpaper_decisions(self):
        collected, written = [], {}
        def original(name):
            collected.append(name)
            return self.original(name)
        m.adapt(Path('unused'), SOURCE, BRAND, original,
                lambda root, name, text: written.__setitem__(name, text))
        self.assertEqual(set(written), set(collected))
        self.assertEqual(len(written), 4)
        before = self.original(m.CONTROL)
        after = written[m.CONTROL]
        for name in ('planWallpaperSwitch', 'wallpaperMarkerPath'):
            self.assertEqual(function(before, name), function(after, name))
        # Preserve all actual wallpaper/personal-state handling, not just guards.
        self.assertEqual(method(before, '_applyWallpaperForMode'),
                         method(after, '_applyWallpaperForMode'))

    def test_drift_fails_before_any_output_is_written(self):
        written = []
        def changed(name):
            text = self.original(name)
            if name == m.CONTROL:
                text = text.replace('LIGHT_DEFAULT_WALLPAPERS.indexOf(state.uri)', 'NEW_DEFAULTS.indexOf(state.uri)')
            return text
        with self.assertRaisesRegex(ValueError, 'wallpaper preservation'):
            m.adapt(Path('unused'), SOURCE, BRAND, changed,
                    lambda *args: written.append(args))
        self.assertFalse(written)
        for version in ('4.0', '5.8'):
            text = self.original(f'{m.MENU}/{version}/applet.js')
            patched = m.menu_source(text, version)
            with self.assertRaises(ValueError):
                m.menu_source(patched, version)

    def test_history_opt_in_preserves_saved_data_both_versions(self):
        for version in ('4.0', '5.8'):
            with self.subTest(version=version):
                text = m.menu_source(self.original(f'{m.MENU}/{version}/applet.js'), version)
                start = text.index('\nclass RecentApps') + 1
                recent = text[start:text.index('\nfunction main(', start)]
                result = self.js("const REMEMBER_RECENT_KEY='remember-recent-files'; let allowed=false;\n" + recent + '''
const owner={settings:{recentApps:['old.desktop']},privacy_settings:{get_boolean:()=>allowed}};
const recent=new RecentApps(owner);
recent.add('new.desktop');
const disabled={stored:owner.settings.recentApps.slice(),visible:recent.getApps(20)};
allowed=true; recent.add('new.desktop');
const enabled=recent.getApps(20);
allowed=false;
console.log(JSON.stringify({disabled,enabled,hidden:recent.getApps(20),retained:owner.settings.recentApps}));
''')
                self.assertEqual(result['disabled'], {'stored': ['old.desktop'], 'visible': []})
                self.assertEqual(result['enabled'], ['new.desktop', 'old.desktop'])
                self.assertEqual(result['hidden'], [])
                self.assertEqual(result['retained'], result['enabled'])

    def test_search_ranking_ignores_history_until_consent(self):
        text = m.search_source(self.original(f'{m.MENU}/5.8/caramosSearch.js'))
        result = self.js(function(text, 'searchApps') + '''
let seen; function rank(q,entries,recent){seen=recent;return [];} function entryFor(x){return x;}
let allowed=false;
const applet={settings:{recentApps:['old.desktop']},privacy_settings:{get_boolean:()=>allowed},apps:{listApplications:()=>[]}};
searchApps(applet,'old'); const disabled=seen;
allowed=true;searchApps(applet,'old');
console.log(JSON.stringify({disabled,enabled:seen}));
''')
        self.assertEqual(result, {'disabled': [], 'enabled': ['old.desktop']})

    def test_wallpaper_personal_slideshow_and_restore_behavior(self):
        text = m.control_source(self.original(m.CONTROL), BRAND)
        constants = ('const LIGHT_DEFAULT_WALLPAPERS=' + json.dumps([m.LIGHT]) + ';\n'
                     'const DARK_DEFAULT_WALLPAPER=' + json.dumps(m.DARK) + ';\n')
        result = self.js(constants + function(text, 'planWallpaperSwitch') + '''
const state={uri:LIGHT_DEFAULT_WALLPAPERS[0],slideshow:false,darkAvailable:true,savedUri:null};
console.log(JSON.stringify({
 switch:planWallpaperSwitch(true,state),
 personal:planWallpaperSwitch(true,{...state,uri:'file:///home/qa/Pictures/personal.jpg'}),
 slideshow:planWallpaperSwitch(true,{...state,slideshow:true}),
 missing:planWallpaperSwitch(true,{...state,darkAvailable:false}),
 manualDark:planWallpaperSwitch(false,{...state,uri:DARK_DEFAULT_WALLPAPER}),
 restore:planWallpaperSwitch(false,{...state,uri:DARK_DEFAULT_WALLPAPER,savedUri:state.uri}),
 changedAfterDark:planWallpaperSwitch(false,{...state,uri:'file:///home/qa/personal.jpg',savedUri:state.uri})
}));
''')
        self.assertEqual(result['switch'], {'uri': m.DARK, 'saved': m.LIGHT})
        self.assertEqual(result['restore'], {'uri': m.LIGHT, 'saved': None})
        for key in ('personal', 'slideshow', 'missing', 'manualDark', 'changedAfterDark'):
            self.assertEqual(result[key], {'uri': None, 'saved': None}, key)

    def test_brand_automatic_accent_preserves_user_color_and_other_themes(self):
        text = m.control_source(self.original(m.CONTROL), BRAND)
        methods = method(text, '_customAccentColor') + '\n' + method(text, '_currentAccentKey')
        result = self.js(function(text, 'noviraAccentForAppearance') + '''
function findActiveAppearance(styles,current){return current.style ? {style:{name:current.style}} : null;}
function appearanceIsDark(styles,current){return current.dark;}
function accentKeyFor(choice,styles,current){return choice==='auto'?'green':choice;}
function parseHexColor(color){return /^#[0-9a-f]{6}$/.test(color);}
const ACCENT_CUSTOM_KEY='custom-accent', ACCENTS=[{color:'#f59f22'}];
class Applet {
 constructor(choice,current){this.choice=choice;this.current=current;this._appearanceStyles=[];this._accentSettings={get_string:()=> '#123456'};}
 _accentChoice(){return this.choice;} _currentAppearance(){return this.current;}
''' + methods + '''
}
const light=new Applet('auto',{gtk:'Cinnamon-Delight',dark:false});
const dark=new Applet('auto',{gtk:'Cinnamon-Delight-Dark',dark:true});
const manual=new Applet('custom',{gtk:'Cinnamon-Delight',dark:false});
const other=new Applet('auto',{gtk:'Mint-Y-Green',dark:false});
const explicit=new Applet('orange',{gtk:'Cinnamon-Delight',dark:false});
console.log(JSON.stringify({light:[light._currentAccentKey(),light._customAccentColor()],dark:[dark._currentAccentKey(),dark._customAccentColor()],manual:[manual._currentAccentKey(),manual._customAccentColor()],other:other._currentAccentKey(),explicit:explicit._currentAccentKey()}));
''')
        self.assertEqual(result['light'], ['custom', BRAND['palette']['primary']])
        self.assertEqual(result['dark'], ['custom', BRAND['palette']['accent']])
        self.assertEqual(result['manual'], ['custom', '#123456'])
        self.assertEqual(result['other'], 'green')
        self.assertEqual(result['explicit'], 'orange')

    def test_patched_javascript_syntax(self):
        if not shutil.which('node'):
            self.skipTest('Node unavailable; JavaScript syntax validation NOT RUN')
        written = {}
        m.adapt(Path('unused'), SOURCE, BRAND, self.original,
                lambda root, name, text: written.__setitem__(name, text))
        with tempfile.TemporaryDirectory() as temp:
            for number, (name, text) in enumerate(written.items()):
                path = Path(temp) / f'{number}.js'
                path.write_text(text, encoding='utf-8')
                with self.subTest(path=name):
                    subprocess.run(['node', '--check', str(path)], check=True, capture_output=True)


if __name__ == '__main__':
    unittest.main()
