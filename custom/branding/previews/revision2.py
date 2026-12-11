"""Owner-review candidate, deliberately separate from shipping branding.

SPDX-License-Identifier: GPL-3.0-or-later
Geometric reduction of the fourteen-ray sun/concentric/dotted-circle vocabulary;
not a reconstruction of all Ngoc Lu scenes. No invented human/animal motifs.
"""
import argparse
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PALETTE = dict(navy='#010e39', cyan='#00baff', blue='#0074f4',
               gold='#ffc34c', silver='#edf3fb')
SIZE = 768
CENTER = (384, 280)
FRAMES = 120
FPS = 25


def rgb(value):
    return tuple(bytes.fromhex(value[1:]))


def point(radius, angle, center=(256, 256)):
    a = math.radians(angle)
    return center[0]+radius*math.cos(a), center[1]+radius*math.sin(a)


def rounded(x, y, w, h, r):
    result = []
    for cx, cy, start in [(x+w-r,y+r,-90),(x+w-r,y+h-r,0),
                          (x+r,y+h-r,90),(x+r,y+r,180)]:
        result.extend(point(r,start+i*90/8,(cx,cy)) for i in range(9))
    return result


def word_shapes():
    # Original wide glyph geometry; no font file or commercial outline copied.
    return [
        (0, [[(0,42),(0,4),(4,0),(12,0),(41,29),(41,0),(50,0),
              (50,38),(46,42),(38,42),(9,13),(9,42)]]),
        (61, [rounded(0,0,58,42,12), rounded(10,9,38,24,5)]),
        (129, [[(0,0),(11,0),(29,31),(47,0),(58,0),(34,42),(24,42)]]),
        (197, [[(0,0),(10,0),(10,42),(0,42)]]),
        (219, [[(0,42),(0,8),(2.34,2.34),(8,0),(48,0),(53.66,2.34),
                (56,8),(56,18),(53.66,23.66),(48,26),(41.33,26),
                (60,42),(46,42),(27.33,26),(10,26),(10,42)],
               rounded(10,8,36,10,3)]),
        (289, [[(0,42),(23,4),(28,0),(34,0),(39,4),(62,42),(50,42),
                (31,11),(12,42)]])]


def polygon_path(points):
    return 'M'+' '.join(f'{x:.3f},{y:.3f}' for x,y in points)+'Z'


def wordmark_svg():
    paths=[]
    for offset, shapes in word_shapes():
        paths.append('<path d="%s"/>' %
                     ''.join(polygon_path([(offset+x,y) for x,y in p]) for p in shapes))
    return '<g fill="url(#metal)" fill-rule="evenodd">'+''.join(paths)+'</g>'


def rotor_svg():
    rays=[point(88 if i%2==0 else 31,-90+i*360/28) for i in range(28)]
    items=['<circle cx="256" cy="256" r="214" fill="#061742"/>',
           '<g fill="none" stroke="url(#bronze)">']
    for radius,width in ((212,3),(204,1.3),(188,1.2),(178,2),(112,2.4),(103,1.2)):
        items.append(f'<circle cx="256" cy="256" r="{radius}" stroke-width="{width}"/>')
    for i in range(48):
        x,y=point(195.5,-90+i*7.5)
        items.append(f'<circle cx="{x:.4f}" cy="{y:.4f}" r="3.2" stroke-width="1.1"/>')
        items.append(f'<circle cx="{x:.4f}" cy="{y:.4f}" r=".8" fill="url(#bronze)" stroke="none"/>')
    items.append('</g>')
    # One open geometric band replaces the noisy full engraving. Its simple
    # chevrons deliberately do not stand in for archaeological scene figures.
    for i in range(28):
        a=-90+i*360/28
        tri=[point(166,a-3.2),point(126,a),point(166,a+3.2)]
        items.append('<path d="'+polygon_path(tri)+'" fill="none" stroke="url(#bronze)" stroke-width="1.9"/>')
    items.append('<path d="'+polygon_path(rays)+'" fill="url(#bronze)"/>')
    return ''.join(items)


def svg_document(animated=False):
    rotate = ('<animateTransform attributeName="transform" type="rotate" '
              'from="0 256 256" to="360 256 256" dur="4.8s" '
              'calcMode="linear" repeatCount="indefinite"/>') if animated else ''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="768" height="768" viewBox="0 0 768 768">
<title>NOVIRA revision 2 — design review only</title>
<defs>
<linearGradient id="bronze" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="512"><stop stop-color="#ffe393"/><stop offset=".48" stop-color="#ffc34c"/><stop offset="1" stop-color="#d89525"/></linearGradient>
<linearGradient id="metal" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="351" y2="0"><stop stop-color="#e2eaf5"/><stop offset=".48" stop-color="#f6f9fd"/><stop offset=".70" stop-color="#a2d7ef"/><stop offset="1" stop-color="#0074f4"/></linearGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
</defs>
<rect id="background" width="768" height="768" fill="{PALETTE['navy']}"/>
<g id="technology-halo" fill="none" stroke="{PALETTE['cyan']}">
<circle cx="384" cy="280" r="228" stroke-width="2" opacity=".35"/>
<path d="M190 386A221 221 0 0 1 251 102M578 174A221 221 0 0 1 517 458" stroke-width="8" opacity=".7" filter="url(#glow)"/>
<path d="M190 386A221 221 0 0 1 251 102M578 174A221 221 0 0 1 517 458" stroke-width="2.5"/>
</g>
<g transform="translate(128 24)"><g id="drum-rotor">{rotate}{rotor_svg()}</g></g>
<g id="wordmark" transform="translate(76 548) scale(1.755)">{wordmark_svg()}</g>
<text id="brand-credit" x="384" y="670" text-anchor="middle" fill="#eaf0fa" font-family="Noto Sans,DejaVu Sans,sans-serif" font-size="22">A project by Dong Duong Tech</text>
</svg>'''


def gradient(size, stops, axis=0):
    image=Image.new('RGBA',size)
    draw=ImageDraw.Draw(image)
    length=size[axis]
    for i in range(length):
        t=i/max(1,length-1)
        for (lo,a),(hi,b) in zip(stops,stops[1:]):
            if lo<=t<=hi:
                mix=(t-lo)/(hi-lo)
                color=tuple(round(x*(1-mix)+y*mix) for x,y in zip(rgb(a),rgb(b)))+(255,)
                break
        draw.line((i,0,i,size[1]) if axis==0 else (0,i,size[0],i),fill=color)
    return image


def raster_rotor():
    # Render the canonical geometry once, then rotate this one source image.
    scale=2; image=Image.new('RGBA',(512*scale,512*scale)); mask=Image.new('L',image.size)
    d=ImageDraw.Draw(image); m=ImageDraw.Draw(mask)
    def ellipse(radius, color, width=1):
        box=tuple(v*scale for v in (256-radius,256-radius,256+radius,256+radius))
        m.ellipse(box,outline=color,width=max(1,round(width*scale)))
    d.ellipse(tuple(v*scale for v in (42,42,470,470)),fill='#061742')
    for r,w in ((212,3),(204,1.3),(188,1.2),(178,2),(112,2.4),(103,1.2)): ellipse(r,255,w)
    for i in range(48):
        x,y=point(195.5,-90+i*7.5)
        m.ellipse(tuple(v*scale for v in (x-3.2,y-3.2,x+3.2,y+3.2)),outline=255,width=2)
        m.ellipse(tuple(v*scale for v in (x-.8,y-.8,x+.8,y+.8)),fill=255)
    for i in range(28):
        a=-90+i*360/28
        pts=[point(166,a-3.2),point(126,a),point(166,a+3.2)]
        m.line([(round(x*scale),round(y*scale)) for x,y in pts+[pts[0]]],fill=255,width=4,joint='curve')
    m.polygon([(x*scale,y*scale) for x,y in [point(88 if i%2==0 else 31,-90+i*360/28) for i in range(28)]],fill=255)
    gold=gradient(image.size,[(0,'#ffe393'),(.48,'#ffc34c'),(1,'#d89525')],1)
    gold.putalpha(mask)
    return Image.alpha_composite(image,gold).resize((512,512),Image.Resampling.LANCZOS)


def base_raster():
    scale=2; canvas=Image.new('RGBA',(SIZE*scale,SIZE*scale),PALETTE['navy'])
    glow=Image.new('RGBA',canvas.size); d=ImageDraw.Draw(glow)
    box=[(384-221)*scale,(280-221)*scale,(384+221)*scale,(280+221)*scale]
    for a,b in ((151,233),(331,413)): d.arc(box,start=a,end=b,fill=PALETTE['cyan'],width=9*scale)
    canvas=Image.alpha_composite(canvas,glow.filter(ImageFilter.GaussianBlur(9*scale)))
    d=ImageDraw.Draw(canvas); d.ellipse([(384-228)*scale,(280-228)*scale,(384+228)*scale,(280+228)*scale],outline='#075981',width=scale)
    for a,b in ((151,233),(331,413)): d.arc(box,start=a,end=b,fill='#54d8ff',width=2*scale)
    mask=Image.new('L',(620*scale,80*scale)); painter=ImageDraw.Draw(mask)
    factor=1.755*scale
    for index,(offset,shapes) in enumerate(word_shapes()):
        for n,shape in enumerate(shapes):
            hole=(index==1 and n==1) or (index==4 and n==1)
            painter.polygon([((offset+x)*factor,y*factor) for x,y in shape],fill=0 if hole else 255)
    metal=gradient(mask.size,[(0,'#e2eaf5'),(.48,'#f6f9fd'),(.7,'#a2d7ef'),(1,'#0074f4')]);metal.putalpha(mask)
    canvas.alpha_composite(metal,(76*scale,548*scale))
    d=ImageDraw.Draw(canvas);font=ImageFont.load_default(size=22*scale)
    d.text((384*scale,670*scale),'A project by Dong Duong Tech',font=font,anchor='ms',fill='#eaf0fa')
    return canvas.resize((SIZE,SIZE),Image.Resampling.LANCZOS)


def export(output):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    base=base_raster(); rotor=raster_rotor()
    (output/'novira-v2-static.svg').write_text(svg_document(),encoding='utf-8')
    (output/'novira-v2-animated.svg').write_text(svg_document(True),encoding='utf-8')
    master=base.copy();master.alpha_composite(rotor,(128,24));master.convert('RGB').save(output/'novira-v2-static.png')
    rotor.save(output/'novira-v2-rotor.png')
    frames=[]
    for i in range(FRAMES):
        frame=base.copy()
        frame.alpha_composite(rotor.rotate(-i*3,Image.Resampling.BICUBIC,center=(256,256)),(128,24))
        frames.append(frame.convert('RGB').resize((512,512),Image.Resampling.LANCZOS))
    frames[0].save(output/'novira-v2-motion.png',save_all=True,append_images=frames[1:],duration=40,loop=0,disposal=0,blend=0)
    palette=frames[0].quantize(colors=256)
    gif=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    gif[0].save(output/'novira-v2-motion.gif',save_all=True,append_images=gif[1:],duration=40,loop=0,optimize=False,disposal=1)
    manifest={'status':'OWNER_REVIEW_ONLY','shipping_brand_changed':False,'palette':PALETTE,
              'frames':FRAMES,'fps':FPS,'duration_ms':4800,'last_angle':357,
              'rotation':'clockwise','stationary':['halo','wordmark','credit','background'],
              'historical_claim':'Geometric reduction, not full Ngoc Lu reconstruction',
              'wordmark':'Original wide vector lettering; original concept font name remains unknown'}
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True)
    export(parser.parse_args().output)
