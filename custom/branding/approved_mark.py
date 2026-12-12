"""Production NOVIRA identity approved from cleaned revision4.

SPDX-License-Identifier: GPL-3.0-or-later
Geometric master only: no archaeological reconstruction claim and no dependency
on preview scripts or user-supplied raster material. No system mutations/network.
"""
from functools import lru_cache
import html
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FRAMES=180
FRAME_COUNT=FRAMES
FPS=25
PERIOD=7.2
LOOP_SECONDS=PERIOD
SVG='http://www.w3.org/2000/svg'
REFERENCE={'primary':'#010e39','accent':'#00baff','ink':'#0b1c32','paper':'#edf3fb','bronze':'#ffc34c'}


def _monochrome(brand):
    p=brand['palette'];return p['accent']==p['bronze']==p['paper']


def _check(brand):
    if not isinstance(brand,dict) or not isinstance(brand.get('palette'),dict):raise ValueError('Brand object required')
    if set(brand['palette'])!=set(REFERENCE):raise ValueError('Five central colors required')
    if any(not isinstance(v,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',v) for v in brand['palette'].values()):raise ValueError('Invalid central palette')
    for key in ('product_name','brand_credit'):
        value=brand.get(key)
        if not isinstance(value,str) or not value.strip() or len(value)>120 or any(ord(c)<32 for c in value):raise ValueError('Invalid branding text: '+key)


def tone(brand,key,reference):
    value=brand['palette'][key]
    if not isinstance(value,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',value):
        raise ValueError('Invalid branding color: '+key)
    if _monochrome(brand) and key in ('accent','bronze','paper'): return value
    current=tuple(bytes.fromhex(value[1:]));original=tuple(bytes.fromhex(REFERENCE[key][1:]));shade=tuple(bytes.fromhex(reference[1:]))
    return '#'+''.join(f'{max(0,min(255,a+b-c)):02x}' for a,b,c in zip(current,shade,original))


def angle_for_frame(index):
    if type(index) is not int or index<0: raise ValueError('Frame must be a nonnegative integer')
    return 360*(index%FRAMES)/FRAMES


def _svg(body,title,viewbox='0 0 512 512',defs=''):
    return f'<svg xmlns="{SVG}" viewBox="{viewbox}" role="img" aria-labelledby="title"><title id="title">{html.escape(title)}</title><defs>{defs}</defs>{body}</svg>\n'


def _bronze(brand):
    colors=[tone(brand,'bronze',c) for c in ('#ffe393','#ffc34c','#d89525')]
    return '<linearGradient id="bronze" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="512">'+''.join(f'<stop offset="{offset}" stop-color="{color}"/>' for offset,color in zip(('0','.48','1'),colors))+'</linearGradient>'


def _metal(brand):
    return '<linearGradient id="metal" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="42">'+''.join(f'<stop offset="{offset}" stop-color="{tone(brand,"paper",color)}"/>' for offset,color in [('0','#f6f8fc'),('.44','#d9e5f2'),('.53','#eef7ff'),('1','#c0ccdc')])+'</linearGradient>'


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

def shapes():
    result=word_shapes()
    # The concept has an isolated middle piece, separated from both A legs.
    result[-1][1].append([(28,26),(34,26),(43,37),(19,37)])
    return result

@lru_cache(maxsize=1)
def text_mask():
    mask=Image.new('L',(1240,160));d=ImageDraw.Draw(mask)
    for index,(offset,contours) in enumerate(shapes()):
        for n,contour in enumerate(contours):
            hole=(index==1 and n==1) or (index==4 and n==1)
            d.polygon([((offset+x)*3.51,y*3.51) for x,y in contour],fill=0 if hole else 255)
    return mask.resize((620,80),Image.Resampling.LANCZOS)

def bezier(control,t):
    u=1-t
    point=tuple(u**3*control[0][i]+3*u*u*t*control[1][i]+3*u*t*t*control[2][i]+t**3*control[3][i] for i in (0,1))
    derivative=tuple(3*u*u*(control[1][i]-control[0][i])+6*u*t*(control[2][i]-control[1][i])+3*t*t*(control[3][i]-control[2][i]) for i in (0,1))
    length=math.hypot(*derivative)
    return point,(-derivative[1]/length,derivative[0]/length)

@lru_cache(maxsize=2)
def silk_strips(inset=False):
    # Keep only the accepted lower silk sweep. The owner rejected the two
    # exposed tips of the diagonal sheet behind the drum; remove that sheet.
    # No reconstructed raster is embedded.
    curves=[(((-85,579),(175,770),(520,834),(852,592)),35,.85),
            (((-80,625),(188,795),(570,829),(858,652)),21,.5)]
    # Plymouth centers a small scene on a larger canvas. Finish both curves
    # inside its bounds, unlike a full-bleed wallpaper or GRUB background.
    if inset:
        curves=[(((12,605),(212,740),(535,782),(756,614)),28,.85),
                (((40,654),(235,778),(531,780),(728,662)),15,.5)]
    strips=[]
    for control,width,opacity in curves:
        for j in range(18):
            lo=-1+2*j/18;hi=-1+2*(j+1)/18;center=(lo+hi)/2
            edge=.12+.22*(.5+.5*math.cos((center+.15)*math.pi))+.63*math.exp(-((center-.55)/.16)**2)
            def boundary(s):
                points=[]
                for i in range(73):
                    t=i/72;p,n=bezier(control,t)
                    taper=max(0,math.sin(math.pi*t))**(1.15 if inset else .4)
                    points.append((p[0]+n[0]*width*s*taper,p[1]+n[1]*width*s*taper))
                return points
            strips.append((boundary(lo)+list(reversed(boundary(hi))),edge*opacity))
    return strips

@lru_cache(maxsize=1)
def silk_mask():
    image=Image.new('L',(1536,1536));d=ImageDraw.Draw(image)
    for polygon,opacity in silk_strips():
        d.polygon([(x*2,y*2) for x,y in polygon],fill=round(255*opacity))
    return image.resize((768,768),Image.Resampling.LANCZOS)

def _drum_body(brand, simplified=False):
    rays=[point(88 if i%2==0 else 31,-90+i*360/28) for i in range(28)]
    items=[('' if _monochrome(brand) else '<circle cx="256" cy="256" r="214" fill="'+tone(brand,'primary','#061742')+'"/>'),
           '<g fill="none" stroke="url(#bronze)">']
    for radius,width in ((212,3),(204,1.3),(188,1.2),(178,2),(112,2.4),(103,1.2)):
        items.append(f'<circle cx="256" cy="256" r="{radius}" stroke-width="{width}"/>')
    for i in range(0 if simplified else 48):
        x,y=point(195.5,-90+i*7.5)
        items.append(f'<circle cx="{x:.4f}" cy="{y:.4f}" r="3.2" stroke-width="1.1"/>')
        items.append(f'<circle cx="{x:.4f}" cy="{y:.4f}" r=".8" fill="url(#bronze)" stroke="none"/>')
    items.append('</g>')
    # One open geometric band replaces the noisy full engraving. Its simple
    # chevrons deliberately do not stand in for archaeological scene figures.
    for i in range(0 if simplified else 28):
        a=-90+i*360/28
        tri=[point(166,a-3.2),point(126,a),point(166,a+3.2)]
        items.append('<path d="'+polygon_path(tri)+'" fill="none" stroke="url(#bronze)" stroke-width="1.9"/>')
    items.append('<path d="'+polygon_path(rays)+'" fill="url(#bronze)"/>')
    return ''.join(items)

def _raster_rotor(brand):
    # Render the canonical geometry once, then rotate this one source image.
    scale=2; image=Image.new('RGBA',(512*scale,512*scale)); mask=Image.new('L',image.size)
    d=ImageDraw.Draw(image); m=ImageDraw.Draw(mask)
    def ellipse(radius, color, width=1):
        box=tuple(v*scale for v in (256-radius,256-radius,256+radius,256+radius))
        m.ellipse(box,outline=color,width=max(1,round(width*scale)))
    if not _monochrome(brand): d.ellipse(tuple(v*scale for v in (42,42,470,470)),fill=tone(brand,'primary','#061742'))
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
    gold=gradient(image.size,[(0,tone(brand,'bronze','#ffe393')),(.48,tone(brand,'bronze','#ffc34c')),(1,tone(brand,'bronze','#d89525'))],1)
    gold.putalpha(mask)
    return Image.alpha_composite(image,gold).resize((512,512),Image.Resampling.LANCZOS)

def _rim_master(brand, radius, start, width):
    scale=2; result=Image.new('RGBA',(1024,1024))
    glow=Image.new('RGBA',result.size); d=ImageDraw.Draw(glow)
    box=[(256-radius)*scale,(256-radius)*scale,(256+radius)*scale,(256+radius)*scale]
    d.arc(box,start=start,end=start+88,fill=tone(brand,'accent','#009fff'),width=round((width+3)*scale))
    result=Image.alpha_composite(result,glow.filter(ImageFilter.GaussianBlur(4*scale)))
    d=ImageDraw.Draw(result)
    d.arc(box,start=start,end=start+88,fill=tone(brand,'accent','#20c6ff'),width=max(1,round(width*scale)))
    d.arc(box,start=start+60,end=start+86,fill=tone(brand,'accent','#b2efff'),width=max(1,round(width*.55*scale)))
    return result.resize((512,512),Image.Resampling.LANCZOS)


def drum_svg(brand, frame=0, simplified=False):
    _check(brand)
    body=f'<g id="drum-rotor" transform="rotate({angle_for_frame(frame):g} 256 256)">{_drum_body(brand,simplified)}</g>'
    return _svg(body,brand['product_name']+' drum',defs=_bronze(brand))


def _rim_body(brand,index,frame=0):
    if index not in (0,1):raise ValueError('Rim index must be0 or1')
    radius,start,width=((221,151,2.8),(232,331,2))[index]
    p1=point(radius,start);p2=point(radius,start+88)
    path=f'M{p1[0]:.4f},{p1[1]:.4f}A{radius},{radius} 0 0 1 {p2[0]:.4f},{p2[1]:.4f}'
    cyan=tone(brand,'accent','#009fff');edge=tone(brand,'accent','#44d4ff')
    return (f'<g id="rim-{index+1}" transform="rotate({-angle_for_frame(frame):g} 256 256)">'
            f'<path d="{path}" fill="none" stroke="{cyan}" stroke-width="{width+3}" opacity=".7" filter="url(#rim-glow)"/>'
            f'<path d="{path}" fill="none" stroke="{edge}" stroke-width="{width}"/></g>')


RIM_FILTER='<filter id="rim-glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>'


def rim_svg(brand,index=0,frame=0):
    _check(brand)
    return _svg(_rim_body(brand,index,frame),brand['product_name']+' cyan rim',defs=RIM_FILTER)


def halo_svg(brand,frame=0):
    _check(brand)
    tracks=_tracks(brand)
    return _svg('<g id="technology-halo">'+tracks+''.join(_rim_body(brand,i,frame) for i in (0,1))+'</g>',brand['product_name']+' halo',defs=RIM_FILTER)


def _tracks(brand):
    color=brand['palette']['paper'] if _monochrome(brand) else tone(brand,'primary','#075375')
    return ''.join(f'<circle cx="256" cy="256" r="{r}" fill="none" stroke="{color}"/>' for r in (221,232))


def tracks_svg(brand):
    _check(brand)
    return _svg(_tracks(brand),brand['product_name']+' stationary rim tracks')


def _word_paths():
    result=[]
    for index,(offset,contours) in enumerate(shapes()):
        groups=[[c] for c in contours] if index==5 else [contours]
        for group in groups:
            path=''.join(polygon_path([(offset+x,y) for x,y in c]) for c in group)
            result.append(f'<path clip-rule="evenodd" fill-rule="evenodd" d="{path}"/>')
    return ''.join(result)


def wordmark_svg(brand,frame=0):
    _check(brand)
    frame=frame%FRAMES
    name=brand['product_name']
    # A later rebrand remains editable centrally; this original outlined mark
    # is intentionally specific to the approved NOVIRA spelling.
    if name!='NOVIRA':
        body=f'<text x="175.5" y="35" text-anchor="middle" fill="{brand["palette"]["paper"]}" font-size="36" font-family="Noto Sans,DejaVu Sans,sans-serif">{html.escape(name)}</text>'
        return _svg(body,name,'0 0 351 46')
    center=(-79+774*(frame/FRAMES))/1.755
    width=42/1.755
    stops=[]
    for offset in (0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1):
        x=351*offset
        distance=min(abs(x-center),abs(x-center-774/1.755),abs(x-center+774/1.755))
        strength=.77*math.exp(-.5*(distance/width)**2)
        stops.append(f'<stop offset="{offset}" stop-color="{tone(brand,"accent","#41bcff")}" stop-opacity="{strength:.7f}"/>')
    definitions=_metal(brand)+'<clipPath id="word-clip" clipPathUnits="userSpaceOnUse">'+_word_paths()+'</clipPath><linearGradient id="word-flow">'+''.join(stops)+'</linearGradient>'
    body='<g id="wordmark" fill="url(#metal)">'+_word_paths()+'<rect x="0" y="0" width="351" height="46" fill="url(#word-flow)" clip-path="url(#word-clip)"/></g>'
    return _svg(body,name,'0 0 351 46',definitions)


def credit_svg(brand):
    _check(brand)
    credit=html.escape(brand['brand_credit'])
    body=f'<text id="brand-credit" x="384" y="34" text-anchor="middle" fill="{tone(brand,"paper","#eaf0fa")}" font-family="Aileron,Noto Sans,DejaVu Sans,sans-serif" font-size="22">{credit}</text>'
    return _svg(body,brand['brand_credit'],'0 0 768 50')


def flow_color(brand,x,phase):
    amount=.5+.5*math.sin(2*math.pi*(x/960-phase))
    first=rgb(tone(brand,'accent','#052f8e'));last=rgb(tone(brand,'accent','#03c6f8'))
    return tuple(round(a*(1-amount)+b*amount) for a,b in zip(first,last))


def background_svg(brand,frame=0,*,inset=False):
    _check(brand)
    phase=(frame%FRAMES)/FRAMES
    stops=''.join(f'<stop offset="{p}" stop-color="#{"".join(f"{v:02x}" for v in flow_color(brand,p*768,phase))}"/>' for p in (0,.2,.4,.6,.8,1))
    if inset:
        stops=stops.replace('offset="0"', 'offset="0" stop-opacity="0"').replace('offset="1"', 'offset="1" stop-opacity="0"')
    definitions='<linearGradient id="silk-flow" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="768" y2="0">'+stops+'</linearGradient>'
    body=f'<g id="background-silk"><rect width="768" height="768" fill="{brand["palette"]["primary"]}"/>'
    body+=''.join(f'<path d="{polygon_path(poly)}" fill="url(#silk-flow)" opacity="{opacity:.5f}"/>' for poly,opacity in silk_strips(inset))+'</g>'
    return _svg(body,brand['product_name']+' silk background','0 0 768 768',definitions)


def _nested(svg,x,y,width,height):
    root=ET.fromstring(svg);root.attrib.update(x=str(x),y=str(y),width=str(width),height=str(height))
    root.attrib.pop('aria-labelledby',None)
    for node in list(root):
        if node.tag==f'{{{SVG}}}title':root.remove(node)
    return ET.tostring(root,encoding='unicode')


def logo_svg(brand,simplified=False,frame=0):
    _check(brand)
    return _svg(_nested(halo_svg(brand,frame),0,0,512,512)+_nested(drum_svg(brand,frame,simplified),0,0,512,512),brand['product_name'])


def complete_mark_svg(brand,frame=0,background=False,*,inset=False):
    _check(brand)
    body=_nested(background_svg(brand,frame,inset=inset),0,0,768,768) if background else ''
    body+=_nested(logo_svg(brand,frame=frame),128,24,512,512)
    body+=_nested(wordmark_svg(brand,frame),76,548,351*1.755,46*1.755)
    body+=_nested(credit_svg(brand),0,636,768,50)
    return _svg(body,brand['product_name'],'0 0 768 768')


def _background_png(brand,frame,mask):
    strip=Image.new('RGB',(768,1))
    strip.putdata([flow_color(brand,x,(frame%FRAMES)/FRAMES) for x in range(768)])
    color=strip.resize((768,768)).convert('RGBA');color.putalpha(mask)
    return Image.alpha_composite(Image.new('RGBA',(768,768),brand['palette']['primary']),color)


def _lettering_png(brand,frame,mask):
    if brand['product_name']!='NOVIRA':
        image=Image.new('RGBA',(620,80));d=ImageDraw.Draw(image)
        d.text((310,40),brand['product_name'],font=ImageFont.load_default(size=52),anchor='mm',fill=brand['palette']['paper'])
        return image
    result=gradient((620,80),[(position,tone(brand,'paper',color)) for position,color in [(0,'#f6f8fc'),(.44,'#d9e5f2'),(.53,'#eef7ff'),(1,'#c0ccdc')]],1)
    phase=(frame%FRAMES)/FRAMES;center=-79+774*phase
    overlay=Image.new('RGBA',result.size);d=ImageDraw.Draw(overlay)
    color=rgb(tone(brand,'accent','#41bcff'))
    for x in range(620):
        distance=min(abs(x-center),abs(x-center-774),abs(x-center+774))
        strength=.77*math.exp(-.5*(distance/42)**2)
        d.line((x,0,x,79),fill=color+(round(255*strength),))
    result=Image.alpha_composite(result,overlay);result.putalpha(mask)
    return result


def _components(brand):
    credit=Image.new('RGBA',(1536,1536));d=ImageDraw.Draw(credit)
    d.text((768,1340),brand['brand_credit'],font=ImageFont.load_default(size=44),anchor='ms',fill=tone(brand,'paper','#eaf0fa'))
    return (_raster_rotor(brand),_rim_master(brand,221,151,2.8),_rim_master(brand,232,331,2),
            text_mask(),silk_mask(),credit.resize((768,768),Image.Resampling.LANCZOS))


def render_png(brand,size=256,frame=0):
    _check(brand)
    if type(size) is not int or not 1<=size<=4096:raise ValueError('Logo size out of range')
    degrees=angle_for_frame(frame)
    result=Image.new('RGBA',(512,512))
    draw=ImageDraw.Draw(result)
    track=brand['palette']['paper'] if _monochrome(brand) else tone(brand,'primary','#075375')
    for radius in (221,232):draw.ellipse((256-radius,256-radius,256+radius,256+radius),outline=track,width=1)
    for radius,start,width in ((221,151,2.8),(232,331,2)):
        result=Image.alpha_composite(result,_rim_master(brand,radius,start,width).rotate(degrees,Image.Resampling.BICUBIC,center=(256,256)))
    result=Image.alpha_composite(result,_raster_rotor(brand).rotate(-degrees,Image.Resampling.BICUBIC,center=(256,256)))
    result=result.resize((size,size),Image.Resampling.LANCZOS)
    if _monochrome(brand):
        # Preserve antialiased coverage without RGB hue drift from resampling.
        ink=Image.new('RGBA',result.size,brand['palette']['paper'])
        ink.putalpha(result.getchannel('A'))
        return ink
    return result


def render_scene_png(brand,frame=0,parts=None,background=True):
    _check(brand)
    frame%=FRAMES
    rotor,inner,outer,mask,silk,credit=parts or _components(brand)
    result=_background_png(brand,frame,silk) if background else Image.new('RGBA',(768,768))
    d=ImageDraw.Draw(result)
    track=brand['palette']['paper'] if _monochrome(brand) else tone(brand,'primary','#075375')
    for radius in (221,232):d.ellipse((384-radius,280-radius,384+radius,280+radius),outline=track,width=1)
    degrees=angle_for_frame(frame)
    for rim in (inner,outer):result.alpha_composite(rim.rotate(degrees,Image.Resampling.BICUBIC,center=(256,256)),(128,24))
    result.alpha_composite(rotor.rotate(-degrees,Image.Resampling.BICUBIC,center=(256,256)),(128,24))
    result.alpha_composite(_lettering_png(brand,frame,mask),(76,548))
    return Image.alpha_composite(result,credit)


def background_png(brand,frame=0):
    _check(brand)
    return _background_png(brand,frame,silk_mask())
