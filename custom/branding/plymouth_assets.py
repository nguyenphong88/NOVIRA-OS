"""Export a NOVIRA Plymouth script-theme candidate and an explicit static variant.

This does not select a system theme, change alternatives or regenerate initrd.
The caller supplies a real SVG renderer: callback(svg_text, png_path, width, height).
VM rendering, timing under load and prompt handling are release gates, not implied
by successful export. No unsupported Plymouth.GetTime API is used.
"""
import configparser
import hashlib
import json
from pathlib import Path
import re
import struct

import novira_mark

THEME = Path('usr/share/plymouth/themes/novira')
STATIC_THEME = Path('usr/share/plymouth/themes/novira-static')
FPS = 25
FRAMES = 120
LOOP_SECONDS = FRAMES / FPS
LAYERS = {'drum': (256, 256), 'halo': (256, 256),
          'wordmark': (300, 90), 'credit': (480, 34)}
API_SOURCE = 'https://raw.githubusercontent.com/freedesktop-unofficial-mirror/plymouth/master/src/plugins/splash/script/'


def _rgb(hex_color):
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', hex_color):
        raise ValueError('Plymouth background requires hexadecimal RGB')
    return ', '.join(f'{int(hex_color[i:i+2], 16)/255:.8f}' for i in (1, 3, 5))


def script(brand, animated=True):
    """Source-native script; callback-count timing is explicitly provisional."""
    background = _rgb(brand['palette']['primary'])
    preamble = '''# NOVIRA Plymouth preview; static fallback is exported separately.
# Only drum_base is rotated, always from the same canonical raster.
# SetRefreshRate is verified in script.so and script-lib-plymouth.c.
# No time API exists in the inspected baseline. 120 callbacks / 25Hz = 4.8s
# nominal, NOT a measured wall-clock guarantee under CPU contention.
Window.SetBackgroundTopColor(BACKGROUND);
Window.SetBackgroundBottomColor(BACKGROUND);
global.scale = Math.Min(1, Math.Min(Window.GetWidth()/800, Window.GetHeight()/650));
global.drum_base = Image("drum.png");
global.drum_base = global.drum_base.Scale(Math.Int(256*global.scale), Math.Int(256*global.scale));
global.halo_image = Image("halo.png");
global.halo_image = global.halo_image.Scale(Math.Int(256*global.scale), Math.Int(256*global.scale));
global.wordmark_image = Image("wordmark.png");
global.wordmark_image = global.wordmark_image.Scale(Math.Int(300*global.scale), Math.Int(90*global.scale));
global.credit_image = Image("credit.png");
global.credit_image = global.credit_image.Scale(Math.Int(480*global.scale), Math.Int(34*global.scale));
global.drum = Sprite(global.drum_base);
global.halo = Sprite(global.halo_image);
global.wordmark = Sprite(global.wordmark_image);
global.credit = Sprite(global.credit_image);
global.prompt = Sprite();
global.message = Sprite();
global.prompt.SetOpacity(0);
global.message.SetOpacity(0);
global.frame = 0;
global.prompt_active = 0;

fun position_drum(image) {
    global.drum.SetImage(image);
    global.drum.SetPosition(Math.Int((Window.GetWidth()-image.GetWidth())/2),
                            Math.Int(Window.GetHeight()*0.38-image.GetHeight()/2), 2);
}

fun layout() {
    local.cx = Window.GetWidth()/2;
    local.cy = Window.GetHeight()*0.38;
    global.halo.SetPosition(Math.Int(local.cx-global.halo_image.GetWidth()/2),
                           Math.Int(local.cy-global.halo_image.GetHeight()/2), 1);
    local.word_y = local.cy+global.drum_base.GetHeight()/2+14*global.scale;
    global.wordmark.SetPosition(Math.Int(local.cx-global.wordmark_image.GetWidth()/2), Math.Int(local.word_y), 3);
    global.credit.SetPosition(Math.Int(local.cx-global.credit_image.GetWidth()/2),
                             Math.Int(local.word_y+global.wordmark_image.GetHeight()+12*global.scale), 3);
    position_drum(global.drum_base);
}

fun show_text(sprite, text, y) {
    local.image = Image.Text(text, 0.95, 0.97, 0.99, 1, "Sans 12", "center");
    if (local.image.GetWidth() > Window.GetWidth()-48) {
        local.factor = (Window.GetWidth()-48)/local.image.GetWidth();
        local.image = local.image.Scale(Math.Int(local.image.GetWidth()*local.factor),
                                        Math.Int(local.image.GetHeight()*local.factor));
    }
    sprite.SetImage(local.image);
    sprite.SetPosition(Math.Int((Window.GetWidth()-local.image.GetWidth())/2), Math.Int(y), 10);
    sprite.SetOpacity(1);
}

fun display_password(text, bullets) {
    global.prompt_active = 1;
    local.mask = "";
    for (local.i=0; local.i<bullets && local.i<24; local.i++) local.mask += "*";
    show_text(global.prompt, text+" "+local.mask, Window.GetHeight()*0.78);
}

fun display_question(text, entry) {
    global.prompt_active = 1;
    show_text(global.prompt, text+" "+entry, Window.GetHeight()*0.78);
}

fun display_normal() {
    global.prompt_active = 0;
    global.prompt.SetOpacity(0);
}

fun display_message(text) {
    show_text(global.message, text, Window.GetHeight()*0.90);
}

fun hide_message(text) {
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
        return preamble + '\n# Static variant: no refresh callback, frame cache or rotation.\n'
    return preamble + '''
fun refresh() {
    if (global.prompt_active) return;
    global.frame = (global.frame+1)%120;
    local.angle = global.frame*2*Math.Pi/120;
    # Positive radians are clockwise in the inspected screen-coordinate renderer.
    local.image = global.drum_base.Rotate(local.angle);
    position_drum(local.image);
}

# Feature detection keeps the logo static on an older script plugin.
# Both boot and shutdown use this same clockwise rotor; there is no exit delay.
if (Plymouth.SetRefreshRate) {
    Plymouth.SetRefreshRate(25);
    Plymouth.SetRefreshFunction(refresh);
}
'''


def theme_file(brand, animated=True):
    name = brand['product_name'] + (' animated preview' if animated else ' static')
    if any(c in name for c in '\r\n'):
        raise ValueError('Invalid Plymouth theme name')
    parser = configparser.ConfigParser(interpolation=None)
    parser.optionxform = str
    parser['Plymouth Theme'] = {'Name': name,
        'Description': 'Source-derived drum; boot and shutdown; no finish delay',
        'ModuleName': 'script'}
    parser['script'] = {'ImageDir': '/' + THEME.as_posix(),
        'ScriptFile': '/' + (THEME / ('novira.script' if animated else 'static.script')).as_posix()}
    import io
    stream = io.StringIO()
    parser.write(stream, space_around_delimiters=False)
    return stream.getvalue()


def export(root, brand, render_svg_to_png):
    """Export separate source layers, four finite PNGs and two theme choices.

    ``root`` is a new package staging tree. Rendering must be offline and return
    transparent PNGs of the supplied dimensions. Only the unrotated drum raster
    is shipped; Plymouth geometrically rotates it without accumulating resamples.
    """
    root = Path(root)
    destination = root / THEME
    static = root / STATIC_THEME
    if destination.exists() or static.exists():
        raise ValueError('Refusing to overwrite an existing Plymouth export')
    # Validate before creating files, including theme-name and color boundaries.
    animated_script, static_script = script(brand), script(brand, animated=False)
    animated_theme, static_theme = theme_file(brand), theme_file(brand, animated=False)
    svgs = {'drum': novira_mark.drum_svg(brand), 'halo': novira_mark.halo_svg(brand),
            'wordmark': novira_mark.wordmark_svg(brand), 'credit': novira_mark.credit_svg(brand)}
    destination.mkdir(parents=True)
    static.mkdir(parents=True)
    manifest = {'schema_version': 1, 'status': 'VM_VALIDATION_REQUIRED',
        'animation': {'fps_requested': FPS, 'frame_count': FRAMES,
            'nominal_loop_seconds': LOOP_SECONDS, 'clock': 'refresh callback count',
            'wall_clock_timing_measured': False, 'rotation': 'clockwise',
            'modes': ['boot', 'shutdown'], 'finish_delay': False},
        'assets': {}, 'api_reference': API_SOURCE,
        'static_theme': '/' + (STATIC_THEME / 'novira-static.plymouth').as_posix(),
        'estimated_source_rgba_bytes': sum(w*h*4 for w, h in LAYERS.values()),
        'measurement_note': 'Raw source raster estimate excludes engine/framebuffer/fonts; not a benchmark.'}
    for name, dimensions in LAYERS.items():
        svg = svgs[name]
        (destination / (name + '.svg')).write_text(svg, encoding='utf-8', newline='\n')
        png = destination / (name + '.png')
        render_svg_to_png(svg, png, *dimensions)
        header = png.read_bytes()[:26]
        if (len(header) != 26 or header[:8] != b'\x89PNG\r\n\x1a\n' or header[12:16] != b'IHDR'
                or struct.unpack('>II', header[16:24]) != dimensions or header[25] not in (4, 6)):
            raise ValueError('Renderer did not produce the requested transparent PNG: ' + name)
        manifest['assets'][name] = {'width': dimensions[0], 'height': dimensions[1],
            'sha256': hashlib.sha256(png.read_bytes()).hexdigest(),
            'svg_sha256': hashlib.sha256(svg.encode()).hexdigest(),
            'animated': name == 'drum'}
    for path, text in ((destination/'novira.script', animated_script),
                       (destination/'static.script', static_script),
                       (destination/'novira.plymouth', animated_theme),
                       (static/'novira-static.plymouth', static_theme)):
        path.write_text(text, encoding='utf-8', newline='\n')
    (destination/'validation.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    return manifest
