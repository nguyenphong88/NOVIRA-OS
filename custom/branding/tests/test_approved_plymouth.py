"""Behavior/export checks; Node translation is not the native Plymouth parser."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from PIL import Image

BASE=Path(__file__).parents[1]
sys.path.insert(0,str(BASE))
import plymouth_assets as m
BRAND=json.loads((BASE/'brand.json').read_text(encoding='utf-8'))


class ApprovedPlymouthTests(unittest.TestCase):
    def test_two_ribbons_taper_inside_sprite_without_clipping(self):
        import approved_mark as art
        strips=art.silk_strips(True)
        self.assertEqual(len(strips),36)
        for polygon,_ in strips:
            self.assertTrue(all(4<x<764 and 580<y<764 for x,y in polygon))
            self.assertAlmostEqual(polygon[0][0],polygon[-1][0])
            self.assertAlmostEqual(polygon[72][0],polygon[73][0])
        for phase in (0,90,179):
            svg=art.background_svg(BRAND,phase,inset=True)
            self.assertEqual(svg.count('stop-opacity="0"'),2)
            self.assertEqual(svg,art.background_svg(BRAND,phase+180,inset=True))

    def test_phase_sources_preserve_color_changes_without_fullscreen_cache(self):
        with tempfile.TemporaryDirectory() as temporary:
            def renderer(svg,path,width,height):Image.new('RGBA',(width,height)).save(path)
            manifest=m.export(temporary,BRAND,renderer)
            assets=manifest['assets']
            self.assertNotEqual(assets['word-0']['svg_sha256'],assets['word-90']['svg_sha256'])
            self.assertNotEqual(assets['silk-0']['svg_sha256'],assets['silk-90']['svg_sha256'])
            self.assertEqual(len([k for k in assets if k.startswith('word-')]),180)
            self.assertEqual(len([k for k in assets if k.startswith('silk-')]),180)
            self.assertEqual((assets['silk-179']['width'],assets['silk-179']['height']),(384,96))
            self.assertGreater(manifest['estimated_source_rgba_bytes'],34*1024*1024)
            self.assertLess(manifest['estimated_source_rgba_bytes'],36*1024*1024)
            crop=ET.fromstring((Path(temporary)/m.THEME/'silk-0.svg').read_text())
            self.assertEqual(crop.get('viewBox'),'0 576 768 192')
            self.assertNotIn('a-glint',(Path(temporary)/m.THEME/'word-0.svg').read_text())

    def test_image_directory_matches_the_audited_initrd_hook(self):
        config=m.theme_file(BRAND)
        self.assertIn('ImageDir=/usr/share/plymouth/themes/novira',config)
        self.assertIn('ScriptFile=/usr/share/plymouth/themes/novira/novira.script',config)
        # Baseline hook derives IMAGE_NAME from this basename and copies the
        # entire sibling theme folder, including all color phases.
        self.assertEqual(Path('/usr/share/plymouth/themes/novira').name,'novira')
        self.assertIn('UseEndAnimation=false',m.theme_file(BRAND,False))

    @unittest.skipUnless(shutil.which('node'),'Node required for translated behavior harness')
    def test_translated_refresh_wrap_prompts_and_feature_fallback(self):
        # Only language-surface translation is performed. Native parser/API,
        # renderer, timing and memory still require root's actual VM validation.
        for enabled,animated,width,height in [(True,True,1024,768),(True,True,1920,1080),(True,True,1280,720),(True,True,800,600),
                                              (False,True,1024,768),(True,False,1024,768)]:
            code=m.script(BRAND,animated)
            code=re.sub(r'(?m)^\s*#(.*)$',r'//\1',code)
            code=re.sub(r'\bfun\s+(\w+)\s*\(([^)]*)\)\s*\{',r'function \1(\2) { let local = {};',code)
            harness=r'''
const vm=require('vm'), assert=require('assert');
const data=JSON.parse(process.argv[1]); let loaded=0; const callbacks={};
function image(name,w,h,text='',source=name,angle=0) { return {
 name,w,h,text,source,angle,GetWidth(){return this.w},GetHeight(){return this.h},
 Scale(w,h){return image(name,w,h,text,source,angle)},
 Rotate(a){return image(name,w,h,text,source,a)} }; }
function Image(name){ loaded++; const dimensions={drum:[256,256],tracks:[256,256],
 'rim-0':[256,256],'rim-1':[256,256],credit:[384,25]};
 let size=name.startsWith('word-')?[308,41]:name.startsWith('silk-')?[384,96]:dimensions[name.replace('.png','')];
 assert(size,'Unknown asset '+name); return image(name,...size); }
Image.Text=(text)=>image('text',text.length*7,18,text);
function Sprite(start){return {image:start,position:null,opacity:1,
 SetImage(x){this.image=x},SetPosition(...p){this.position=p},SetOpacity(x){this.opacity=x}};}
const Plymouth={SetDisplayPasswordFunction:f=>callbacks.password=f,
SetDisplayQuestionFunction:f=>callbacks.question=f,SetDisplayNormalFunction:f=>callbacks.normal=f,
SetDisplayMessageFunction:f=>callbacks.message=f,SetHideMessageFunction:f=>callbacks.hide=f};
if(data.enabled){Plymouth.SetRefreshRate=n=>assert.equal(n,25);Plymouth.SetRefreshFunction=f=>callbacks.refresh=f;}
const context={global:{word_frames:{},silk_frames:{}},local:{},Image,Sprite,Plymouth,
Math:{Min:Math.min,Max:Math.max,Int:Math.floor,Pi:Math.PI},
Window:{GetWidth:()=>data.width,GetHeight:()=>data.height,SetBackgroundTopColor(){},SetBackgroundBottomColor(){}}};
vm.runInNewContext(data.code,context); const g=context.global;
assert.equal(loaded,data.enabled&&data.animated?365:7);
const side=Math.min(384,Math.min(data.width,data.height)*7/16);
assert.equal(g.drum.image.w,g.drum.image.h);
assert.equal(g.drum.image.w,Math.round(side*2/3));
assert.equal(g.wordmark.image.w,Math.round(side*616/768));
for(const sprite of [g.drum,g.wordmark,g.credit,g.silk]){
 assert(Math.abs(sprite.position[0]+sprite.image.w/2-data.width/2)<=2);
 assert(sprite.position[1]>=0 && sprite.position[1]+sprite.image.h<data.height*.86);
}
assert(g.drum.position[0]>=0);assert(g.credit.position[1]+g.credit.image.h<data.height);
const wordPosition=JSON.stringify(g.wordmark.position), silkPosition=JSON.stringify(g.silk.position);
if(callbacks.refresh){callbacks.refresh();assert(Math.abs(g.drum.image.angle-2*Math.PI/180)<1e-10);
 assert(g.rim_0.image.angle<0&&g.rim_1.image.angle<0);assert.equal(g.tracks.image.angle,0);
 assert.equal(g.drum.image.source,'drum.png');
 const eject='Please remove the installation medium, then press ENTER:';
 callbacks.message(eject);callbacks.normal();
 const frozen=g.drum.image;
 for(let i=0;i<250;i++)callbacks.refresh();
 assert.equal(g.frame,1);assert.strictEqual(g.drum.image,frozen);
 assert.equal(g.message.image.text,eject);assert.equal(g.message.opacity,1);
 callbacks.password('Disk password',4);assert.equal(g.prompt.image.text,'Disk password ****');
 callbacks.hide(eject);assert.equal(g.message.opacity,0);
 const frame=g.frame;callbacks.refresh();assert.equal(g.frame,frame);
 callbacks.question('Continue?','yes');assert.equal(g.prompt.image.text,'Continue? yes');
 callbacks.normal();assert.equal(g.prompt.opacity,0);
 for(let i=1;i<180;i++)callbacks.refresh();assert.equal(g.frame,0);
 assert.equal(g.wordmark.image.name,'word-0.png');assert.equal(g.silk.image.name,'silk-0.png');
 assert.equal(JSON.stringify(g.wordmark.position),wordPosition);assert.equal(JSON.stringify(g.silk.position),silkPosition);
} else {assert.equal(callbacks.refresh,undefined);}
callbacks.message('Checking file system');assert.equal(g.message.image.text,'Checking file system');
callbacks.hide('Checking file system');assert.equal(g.message.opacity,0);
'''
            result=subprocess.run([shutil.which('node'),'-e',harness,json.dumps({'code':code,'enabled':enabled,
                'animated':animated,'width':width,'height':height})],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)


if __name__=='__main__':unittest.main()
