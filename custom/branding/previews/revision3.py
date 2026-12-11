"""Owner-requested counter-rotating rims and NOVIRA lettering effects.

SPDX-License-Identifier: GPL-3.0-or-later
The accepted revision2 drum is reused unchanged. Shipping branding stays separate.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import revision2 as base

FRAMES, FPS = 120, 25
SVG = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVG)


def shapes():
    result=base.word_shapes()
    result[-1][1].append([(15,26),(47,26),(47,32),(15,32)])
    return result


def word_svg():
    paths=[]
    for index,(offset,contours) in enumerate(shapes()):
        groups=[[c] for c in contours] if index==5 else [contours]
        for group in groups:
            d=''.join(base.polygon_path([(offset+x,y) for x,y in c]) for c in group)
            paths.append(f'<path clip-rule="evenodd" fill-rule="evenodd" d="{d}"/>')
    return '<g fill="url(#metal)">'+''.join(paths)+'</g>'


def angle(frame):
    return 360*(frame%FRAMES)/FRAMES


def flash_strength(frame):
    # One soft blue glint per4.8seconds, not a high-frequency strobe.
    return max(0,math.cos(2*math.pi*(frame/FRAMES-.18)))**48


def text_mask():
    mask=Image.new('L',(1240,160)); d=ImageDraw.Draw(mask)
    for index,(offset,contours) in enumerate(shapes()):
        for n,contour in enumerate(contours):
            hole=(index==1 and n==1) or (index==4 and n==1)
            d.polygon([((offset+x)*3.51,y*3.51) for x,y in contour],fill=0 if hole else 255)
    return mask.resize((620,80),Image.Resampling.LANCZOS)


def rim_master(radius, start, width):
    scale=2; result=Image.new('RGBA',(1024,1024))
    glow=Image.new('RGBA',result.size); d=ImageDraw.Draw(glow)
    box=[(256-radius)*scale,(256-radius)*scale,(256+radius)*scale,(256+radius)*scale]
    d.arc(box,start=start,end=start+88,fill='#009fff',width=round((width+3)*scale))
    result=Image.alpha_composite(result,glow.filter(ImageFilter.GaussianBlur(4*scale)))
    d=ImageDraw.Draw(result)
    d.arc(box,start=start,end=start+88,fill='#20c6ff',width=max(1,round(width*scale)))
    d.arc(box,start=start+60,end=start+86,fill='#b2efff',width=max(1,round(width*.55*scale)))
    return result.resize((512,512),Image.Resampling.LANCZOS)


def background():
    result=Image.new('RGBA',(768,768),base.PALETTE['navy']);d=ImageDraw.Draw(result)
    for radius in (221,232):
        d.ellipse([384-radius,280-radius,384+radius,280+radius],outline='#075375',width=1)
    layer=Image.new('RGBA',(1536,1536));d=ImageDraw.Draw(layer)
    d.text((768,1340),'A project by Dong Duong Tech',font=ImageFont.load_default(size=44),
           anchor='ms',fill='#eaf0fa')
    return Image.alpha_composite(result,layer.resize(result.size,Image.Resampling.LANCZOS))


def lettering(frame, mask):
    image=base.gradient((620,80),[(0,'#e2eaf5'),(.48,'#f6f9fd'),(.7,'#a2d7ef'),(1,'#0074f4')])
    d=ImageDraw.Draw(image)
    center=-79+774*(frame/FRAMES)
    for x in range(620):
        # Periodic field avoids a brightness jump when the sweep wraps.
        distance=min(abs(x-center),abs(x-center-774),abs(x-center+774))
        glow=.72*math.exp(-.5*(distance/29)**2)
        old=image.getpixel((x,0))
        color=tuple(round(a*(1-glow)+b*glow) for a,b in zip(old[:3],(89,215,255)))+(255,)
        d.line((x,0,x,79),fill=color)
    image.putalpha(mask)
    return image


def a_glint(frame):
    power=flash_strength(frame)
    image=Image.new('RGBA',(768,768)); d=ImageDraw.Draw(image)
    x,y=638,595
    alpha=round(210*power)
    d.ellipse((x-13,y-13,x+13,y+13),fill=(0,140,255,alpha))
    image=image.filter(ImageFilter.GaussianBlur(7))
    d=ImageDraw.Draw(image)
    d.line((x-18,y,x+18,y),fill=(49,191,255,round(235*power)),width=2)
    d.line((x,y-11,x,y+11),fill=(91,218,255,round(235*power)),width=2)
    d.ellipse((x-2,y-2,x+2,y+2),fill=(219,251,255,round(255*power)))
    return image


def render_frame(index, components=None):
    if components is None:
        components=(background(),base.raster_rotor(),rim_master(221,151,2.8),rim_master(232,331,2),text_mask())
    canvas,rotor,inner,outer,mask=components
    result=canvas.copy()
    for rim in (inner,outer):
        # Pillow positive rotation is counter-clockwise; drum keeps negative.
        result.alpha_composite(rim.rotate(angle(index),Image.Resampling.BICUBIC,center=(256,256)),(128,24))
    result.alpha_composite(rotor.rotate(-angle(index),Image.Resampling.BICUBIC,center=(256,256)),(128,24))
    result.alpha_composite(lettering(index,mask),(76,548))
    return Image.alpha_composite(result,a_glint(index))


def document(animated=True):
    root=ET.fromstring(base.svg_document(False))
    root.find(f'{{{SVG}}}title').text='NOVIRA revision3 — owner review'
    defs=root.find(f'{{{SVG}}}defs')
    halo=root.find(f'{{{SVG}}}g[@id="technology-halo"]');halo.clear();halo.set('id','technology-halo')
    def add(parent,text):
        return parent.append(ET.fromstring(text.replace('<g','<g xmlns="'+SVG+'"',1)))
    for n,(radius,start,width) in enumerate(((221,151,2.8),(232,331,2))):
        p1=base.point(radius,start,(384,280));p2=base.point(radius,start+88,(384,280))
        path=f'M{p1[0]:.4f},{p1[1]:.4f}A{radius},{radius} 0 0 1 {p2[0]:.4f},{p2[1]:.4f}'
        rotation=('<animateTransform attributeName="transform" type="rotate" from="0 384 280" '
                  'to="-360 384 280" dur="4.8s" calcMode="linear" repeatCount="indefinite"/>') if animated else ''
        add(halo,f'<g><circle cx="384" cy="280" r="{radius}" fill="none" stroke="#075375"/>'
                 f'<g id="rim-{n+1}">{rotation}<path d="{path}" fill="none" stroke="#009fff" stroke-width="{width+3}" opacity=".7" filter="url(#glow)"/>'
                 f'<path d="{path}" fill="none" stroke="#44d4ff" stroke-width="{width}"/></g></g>')
    drum=root.find(f'.//{{{SVG}}}g[@id="drum-rotor"]')
    if animated:
        ET.SubElement(drum,f'{{{SVG}}}animateTransform',{'attributeName':'transform','type':'rotate',
            'from':'0 256 256','to':'360 256 256','dur':'4.8s','calcMode':'linear','repeatCount':'indefinite'})
    word=root.find(f'{{{SVG}}}g[@id="wordmark"]');word.clear()
    word.set('id','wordmark');word.set('transform','translate(76 548) scale(1.755)')
    add(word,word_svg())
    clip=ET.SubElement(defs,f'{{{SVG}}}clipPath',{'id':'word-clip','clipPathUnits':'userSpaceOnUse'})
    add(clip,word_svg())
    grad=ET.SubElement(defs,f'{{{SVG}}}linearGradient',{'id':'sweep'})
    for offset,color,opacity in [('0','#00aaff','0'),('.35','#4dd4ff','.5'),('.5','#b0f3ff','.9'),('.65','#4dd4ff','.5'),('1','#00aaff','0')]:
        ET.SubElement(grad,f'{{{SVG}}}stop',{'offset':offset,'stop-color':color,'stop-opacity':opacity})
    clipped=ET.SubElement(word,f'{{{SVG}}}g',{'clip-path':'url(#word-clip)'})
    sweep=ET.SubElement(clipped,f'{{{SVG}}}rect',{'x':'-90','y':'0','width':'90','height':'44','fill':'url(#sweep)'})
    if animated:
        ET.SubElement(sweep,f'{{{SVG}}}animate',{'attributeName':'x','from':'-90','to':'351',
            'dur':'4.8s','calcMode':'linear','repeatCount':'indefinite'})
    flare=ET.SubElement(root,f'{{{SVG}}}g',{'id':'a-glint','opacity':'0'})
    ET.SubElement(flare,f'{{{SVG}}}circle',{'cx':'638','cy':'595','r':'12','fill':'#009fff','filter':'url(#glow)'})
    ET.SubElement(flare,f'{{{SVG}}}path',{'d':'M620 595H656M638 584V606','stroke':'#82e8ff','stroke-width':'2'})
    if animated:
        ET.SubElement(flare,f'{{{SVG}}}animate',{'attributeName':'opacity','values':'0;0;1;0;0',
            'keyTimes':'0;.10;.18;.26;1','dur':'4.8s','repeatCount':'indefinite'})
    return ET.tostring(root,encoding='unicode')+'\n'


def export(output):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    parts=(background(),base.raster_rotor(),rim_master(221,151,2.8),rim_master(232,331,2),text_mask())
    frames=[]
    for index in range(FRAMES):
        image=render_frame(index,parts)
        if index in (0,22): image.convert('RGB').save(output/f'novira-v3-static-{index:03}.png')
        frames.append(image.convert('RGB').resize((512,512),Image.Resampling.LANCZOS))
    frames[0].save(output/'novira-v3-motion.png',save_all=True,append_images=frames[1:],duration=40,loop=0,disposal=0,blend=0)
    # Shared palette across all phases prevents color flicker in stationary text.
    samples=Image.new('RGB',(512*4,512))
    for x,index in enumerate((0,22,60,90)):samples.paste(frames[index],(x*512,0))
    palette=samples.quantize(colors=256)
    gif=[image.quantize(palette=palette,dither=Image.Dither.NONE) for image in frames]
    gif[0].save(output/'novira-v3-motion.gif',save_all=True,append_images=gif[1:],duration=40,loop=0,optimize=False,disposal=1)
    (output/'novira-v3-static.svg').write_text(document(False),encoding='utf-8')
    (output/'novira-v3-animated.svg').write_text(document(),encoding='utf-8')
    manifest={'status':'OWNER_REVIEW_ONLY','shipping_brand_changed':False,'frames':120,'fps':25,
        'duration_ms':4800,'drum_direction':'clockwise','rim_directions':['counter-clockwise']*2,
        'accepted_v2_drum_sha256':hashlib.sha256(parts[1].tobytes()).hexdigest(),
        'wordmark_geometry':'revision2 plus A crossbar','wordmark_effect':'traveling blue color sweep',
        'a_effect':'one soft blue glint per loop','stationary':['letter geometry','credit','background']}
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True)
    export(parser.parse_args().output)
