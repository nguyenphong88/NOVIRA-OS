"""Approved NOVIRA Plymouth assets with bounded color strips and static fallback.

SPDX-License-Identifier: GPL-3.0-or-later
No installation, alternatives changes or initramfs regeneration occurs here.
"""
import configparser
import hashlib
import io
import json
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET

THEME = Path('usr/share/plymouth/themes/novira')
STATIC_THEME = Path('usr/share/plymouth/themes/novira-static')
FPS, FRAMES = 25, 180
LOOP_SECONDS = FRAMES / FPS
SVG = 'http://www.w3.org/2000/svg'
LAYERS = {'drum': (256, 256), 'tracks': (256, 256), 'rim-0': (256, 256), 'rim-1': (256, 256),
          'credit': (384, 25)}
WORD_SIZE = (308, 41)
SILK_SIZE = (384, 96)
STATIC_SIZE = (336, 336)
API_SOURCE = 'https://raw.githubusercontent.com/freedesktop-unofficial-mirror/plymouth/master/src/plugins/splash/script/'


def _rgb(color):
    if not isinstance(color, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', color):
        raise ValueError('Plymouth background requires hexadecimal RGB')
    return ', '.join(f'{int(color[i:i+2], 16)/255:.8f}' for i in (1, 3, 5))


def _art():
    # Never silently fall back to the rejected engraving identity.
    import approved_mark
    return approved_mark


def script(brand, animated=True):
    """One immutable image per rotor; bounded word/silk color phase cache.

    The inspected plugin has SetRefreshRate, but no monotonic GetTime API.
    180 callbacks at25Hz is nominal7.2s; actual timing remains a VM measurement.
    """
    background = _rgb(brand['palette']['primary'])
    preamble = '''# NOVIRA approved identity; no exit callback or animation-cycle wait.
# SetRefreshRate verified in baseline script.so and script-lib-plymouth.c.
# 180 callbacks/25Hz = nominal7.2s, not a wall-clock guarantee under contention.
Window.SetBackgroundTopColor(BACKGROUND);
Window.SetBackgroundBottomColor(BACKGROUND);
global.scale = Math.Min(0.5, Math.Min(Window.GetWidth(), Window.GetHeight())*7/12288);
global.origin_x = Math.Int((Window.GetWidth()-768*global.scale)/2);
global.origin_y = Math.Int((Window.GetHeight()-768*global.scale)/2);

fun scaled(image, width, height) {
    local.w = Math.Max(1, Math.Int(width*global.scale+0.5));
    local.h = Math.Max(1, Math.Int(height*global.scale+0.5));
    if (image.GetWidth() == local.w && image.GetHeight() == local.h) return image;
    return image.Scale(local.w, local.h);
}

global.drum_base = scaled(Image("drum.png"), 512, 512);
global.tracks_image = scaled(Image("tracks.png"), 512, 512);
global.rim_0_base = scaled(Image("rim-0.png"), 512, 512);
global.rim_1_base = scaled(Image("rim-1.png"), 512, 512);
global.credit_image = scaled(Image("credit.png"), 768, 50);
global.word_frames[0] = scaled(Image("word-0.png"), 616, 81);
global.silk_frames[0] = scaled(Image("silk-0.png"), 768, 192);
global.drum = Sprite(global.drum_base);
global.tracks = Sprite(global.tracks_image);
global.rim_0 = Sprite(global.rim_0_base);
global.rim_1 = Sprite(global.rim_1_base);
global.credit = Sprite(global.credit_image);
global.wordmark = Sprite(global.word_frames[0]);
global.silk = Sprite(global.silk_frames[0]);
global.prompt = Sprite();
global.message = Sprite();
global.prompt.SetOpacity(0);
global.message.SetOpacity(0);
global.frame = 0;
global.prompt_active = 0;
global.message_active = 0;

fun position_rotor(sprite, image, z) {
    sprite.SetImage(image);
    sprite.SetPosition(Math.Int(global.origin_x+384*global.scale-image.GetWidth()/2),
                       Math.Int(global.origin_y+280*global.scale-image.GetHeight()/2), z);
}

fun layout() {
    position_rotor(global.tracks, global.tracks_image, 0);
    position_rotor(global.rim_0, global.rim_0_base, 1);
    position_rotor(global.rim_1, global.rim_1_base, 1);
    position_rotor(global.drum, global.drum_base, 2);
    global.wordmark.SetPosition(Math.Int(global.origin_x+76*global.scale),
                                Math.Int(global.origin_y+548*global.scale), 3);
    global.credit.SetPosition(global.origin_x, Math.Int(global.origin_y+636*global.scale), 3);
    global.silk.SetPosition(global.origin_x, Math.Int(global.origin_y+576*global.scale), -5);
}

fun show_text(sprite, text, y) {
    local.image = Image.Text(text, 0.95, 0.97, 0.99, 1, "Sans 12", "center");
    if (local.image.GetWidth() > Window.GetWidth()-48) {
        local.factor = (Window.GetWidth()-48)/local.image.GetWidth();
        local.image = local.image.Scale(Math.Max(1, Math.Int(local.image.GetWidth()*local.factor)),
                                        Math.Max(1, Math.Int(local.image.GetHeight()*local.factor)));
    }
    sprite.SetImage(local.image);
    sprite.SetPosition(Math.Int((Window.GetWidth()-local.image.GetWidth())/2), Math.Int(y), 20);
    sprite.SetOpacity(1);
}

fun display_password(text, bullets) {
    global.prompt_active = 1;
    local.mask = "";
    for (local.i=0; local.i<bullets && local.i<24; local.i++) local.mask += "*";
    show_text(global.prompt, text+" "+local.mask, Window.GetHeight()*0.86);
}

fun display_question(text, entry) {
    global.prompt_active = 1;
    show_text(global.prompt, text+" "+entry, Window.GetHeight()*0.86);
}

fun display_normal() {
    global.prompt_active = 0;
    global.prompt.SetOpacity(0);
}

fun display_message(text) {
    # Casper uses display-message rather than a question to request media removal.
    global.message_active = 1;
    show_text(global.message, text, Window.GetHeight()*0.94);
}

fun hide_message(text) {
    global.message_active = 0;
    global.message.SetOpacity(0);
}

layout();
Plymouth.SetDisplayPasswordFunction(display_password);
Plymouth.SetDisplayQuestionFunction(display_question);
Plymouth.SetDisplayNormalFunction(display_normal);
Plymouth.SetDisplayMessageFunction(display_message);
if (Plymouth.SetHideMessageFunction) Plymouth.SetHideMessageFunction(hide_message);
'''.replace('BACKGROUND', background)
    if not animated:
        return preamble + '\n# Script static fallback: phase0 only, no refresh callback or rotation.\n'
    return preamble + '''
fun refresh() {
    if (global.prompt_active || global.message_active) return;
    global.frame = (global.frame+1)%180;
    local.angle = global.frame*2*Math.Pi/180;
    # Image.Rotate positive radians are clockwise in the inspected renderer.
    position_rotor(global.drum, global.drum_base.Rotate(local.angle), 2);
    position_rotor(global.rim_0, global.rim_0_base.Rotate(-local.angle), 1);
    position_rotor(global.rim_1, global.rim_1_base.Rotate(-local.angle), 1);
    global.wordmark.SetImage(global.word_frames[global.frame]);
    global.silk.SetImage(global.silk_frames[global.frame]);
}

# An older script plugin loads only phase0. The separate two-step theme does
# not depend on this script plugin at all. Both boot and shutdown can finish now.
if (Plymouth.SetRefreshRate) {
    for (local.i=1; local.i<180; local.i++) {
        global.word_frames[local.i] = scaled(Image("word-"+local.i+".png"), 616, 81);
        global.silk_frames[local.i] = scaled(Image("silk-"+local.i+".png"), 768, 192);
    }
    Plymouth.SetRefreshRate(25);
    Plymouth.SetRefreshFunction(refresh);
}
'''


def theme_file(brand, animated=True):
    name = brand['product_name']
    if not isinstance(name, str) or not name.strip() or any(c in name for c in '\r\n'):
        raise ValueError('Invalid Plymouth theme name')
    _rgb(brand['palette']['primary'])
    parser = configparser.ConfigParser(interpolation=None)
    parser.optionxform = str
    parser['Plymouth Theme'] = {'Name': name + (' animated' if animated else ' static'),
        'Description': 'Approved NOVIRA identity; boot and shutdown; no finish delay',
        'ModuleName': 'script' if animated else 'two-step'}
    if animated:
        parser['script'] = {'ImageDir': '/' + THEME.as_posix(),
            'ScriptFile': '/' + (THEME/'novira.script').as_posix()}
    else:
        parser['two-step'] = {'Font': 'Sans 12', 'ImageDir': '/' + STATIC_THEME.as_posix(),
            'HorizontalAlignment': '.5', 'VerticalAlignment': '.5',
            'WatermarkVerticalAlignment': '-1', 'Transition': 'none',
            'BackgroundStartColor': '0x'+brand['palette']['primary'][1:],
            'BackgroundEndColor': '0x'+brand['palette']['primary'][1:],
            'MessageBelowAnimation': 'true'}
        parser['boot-up'] = {'UseEndAnimation': 'false'}
        parser['shutdown'] = {'UseEndAnimation': 'false'}
    stream = io.StringIO()
    parser.write(stream, space_around_delimiters=False)
    return stream.getvalue()


def _silk_crop(svg):
    """Keep only the lower quarter:768x192, not180 full-screen frame buffers."""
    source = ET.fromstring(svg)
    if source.tag != '{'+SVG+'}svg' or tuple(map(float, source.get('viewBox', '').split())) != (0,0,768,768):
        raise ValueError('Expected approved768square background SVG')
    source.attrib.update(x='0', y='0', width='768', height='768')
    crop = ET.Element('{'+SVG+'}svg', {'viewBox': '0 576 768 192', 'width': '768', 'height': '192'})
    crop.append(source)
    return ET.tostring(crop, encoding='unicode')


def export(root, brand, render_svg_to_png):
    """Export canonical layers, bounded color strips, and independent static theme.

    The supplied Linux renderer must produce each exact requested PNG size.
    Rasterization and export are not Plymouth parser, timing or visual acceptance.
    """
    root=Path(root); destination=root/THEME; static=root/STATIC_THEME
    if destination.exists() or static.exists():
        raise ValueError('Refusing to overwrite an existing Plymouth export')
    animated_script, static_script = script(brand), script(brand, False)
    animated_theme, static_theme = theme_file(brand), theme_file(brand, False)
    art=_art()
    # Fully validate phase0 SVG recipes before creating staging directories.
    canonical = {'drum': art.drum_svg(brand), 'tracks': art.tracks_svg(brand), 'rim-0': art.rim_svg(brand, 0),
                 'rim-1': art.rim_svg(brand, 1), 'credit': art.credit_svg(brand)}
    word0=art.wordmark_svg(brand, frame=0)
    silk0=_silk_crop(art.background_svg(brand, frame=0, inset=True))
    full=art.complete_mark_svg(brand, frame=0, background=True, inset=True)
    destination.mkdir(parents=True); static.mkdir(parents=True)
    manifest = {'schema_version': 2, 'status': 'VM_VALIDATION_REQUIRED',
        'animation': {'fps_requested': FPS, 'frame_count': FRAMES,
            'nominal_loop_seconds': LOOP_SECONDS, 'clock': 'refresh callback count',
            'wall_clock_timing_measured': False,
            'rotation': {'drum': 'clockwise', 'rim-0': 'counter-clockwise', 'rim-1': 'counter-clockwise'},
            'color_effects': ['shared wordmark sweep including A', 'lower silk color flow'],
            'point_glint': False, 'modes': ['boot', 'shutdown'], 'finish_delay': False},
        'assets': {}, 'api_reference': API_SOURCE,
        'static_theme': '/' + (STATIC_THEME/'novira-static.plymouth').as_posix(),
        'estimated_source_rgba_bytes': sum(w*h*4 for w,h in LAYERS.values())+FRAMES*sum(w*h*4 for w,h in (WORD_SIZE,SILK_SIZE)),
        'estimated_static_rgba_bytes': STATIC_SIZE[0]*STATIC_SIZE[1]*4,
        'measurement_note': 'Decoded source-pixel estimate only; excludes engine, transforms, framebuffer/fonts and cache policy. Not measured RAM/CPU/boot time.'}

    def render(name, svg, dimensions, directory=destination, transparent=True, save_svg=False):
        ET.fromstring(svg)
        if save_svg: (directory/(name+'.svg')).write_text(svg, encoding='utf-8', newline='\n')
        path=directory/(name+'.png')
        render_svg_to_png(svg,path,*dimensions)
        header=path.read_bytes()[:26]
        kinds=(4,6) if transparent else (0,2,3,4,6)
        if (len(header)!=26 or header[:8]!=b'\x89PNG\r\n\x1a\n' or header[12:16]!=b'IHDR'
            or struct.unpack('>II',header[16:24])!=dimensions or header[25] not in kinds):
            raise ValueError('Renderer did not produce requested '+('transparent ' if transparent else '')+'PNG: '+name)
        manifest['assets'][name]={'width':dimensions[0], 'height':dimensions[1],
            'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'svg_sha256':hashlib.sha256(svg.encode()).hexdigest()}

    for name,svg in canonical.items(): render(name,svg,LAYERS[name],save_svg=True)
    for i in range(FRAMES):
        word=word0 if i==0 else art.wordmark_svg(brand,frame=i)
        silk=silk0 if i==0 else _silk_crop(art.background_svg(brand,frame=i,inset=True))
        render('word-'+str(i),word,WORD_SIZE,save_svg=i==0)
        render('silk-'+str(i),silk,SILK_SIZE,transparent=False,save_svg=i==0)
    render('animation-0001',full,STATIC_SIZE,directory=static,transparent=False,save_svg=True)
    for path,text in ((destination/'novira.script',animated_script),(destination/'static.script',static_script),
                      (destination/'novira.plymouth',animated_theme),(static/'novira-static.plymouth',static_theme)):
        path.write_text(text,encoding='utf-8',newline='\n')
    (destination/'validation.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    return manifest
