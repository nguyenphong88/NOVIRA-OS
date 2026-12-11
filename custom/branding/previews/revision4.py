"""Slower owner-review proposal, broken A bar and flowing silk colors.

SPDX-License-Identifier: GPL-3.0-or-later
Uses the accepted canonical drum unchanged. No shipping/VM configuration writes.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import revision2 as base
import revision3 as previous

FRAMES, FPS, PERIOD = 180, 25, 7.2
SVG=previous.SVG
ET.register_namespace('',SVG)


def shapes():
    result=base.word_shapes()
    # The concept has an isolated middle piece, separated from both A legs.
    result[-1][1].append([(28,26),(34,26),(43,37),(19,37)])
    return result


def word_svg():
    result=[]
    for index,(offset,contours) in enumerate(shapes()):
        groups=[[c] for c in contours] if index==5 else [contours]
        for group in groups:
            path=''.join(base.polygon_path([(offset+x,y) for x,y in c]) for c in group)
            result.append(f'<path clip-rule="evenodd" fill-rule="evenodd" d="{path}"/>')
    return '<g xmlns="'+SVG+'" fill="url(#metal)">'+''.join(result)+'</g>'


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


def silk_strips():
    # Original curved sheets, inspired by the concept's lower silk sweep and
    # diagonal ribbon behind the drum. No reconstructed raster is embedded.
    curves=[(((-85,579),(175,770),(520,834),(852,592)),35,.85),
            (((-80,625),(188,795),(570,829),(858,652)),21,.5),
            (((168,463),(-30,315),(824,253),(597,95)),24,.52)]
    strips=[]
    for control,width,opacity in curves:
        for j in range(18):
            lo=-1+2*j/18;hi=-1+2*(j+1)/18;center=(lo+hi)/2
            edge=.12+.22*(.5+.5*math.cos((center+.15)*math.pi))+.63*math.exp(-((center-.55)/.16)**2)
            def boundary(s):
                points=[]
                for i in range(73):
                    t=i/72;p,n=bezier(control,t)
                    taper=max(0,math.sin(math.pi*t))**.4
                    points.append((p[0]+n[0]*width*s*taper,p[1]+n[1]*width*s*taper))
                return points
            strips.append((boundary(lo)+list(reversed(boundary(hi))),edge*opacity))
    return strips


def silk_mask():
    image=Image.new('L',(1536,1536));d=ImageDraw.Draw(image)
    for polygon,opacity in silk_strips():
        d.polygon([(x*2,y*2) for x,y in polygon],fill=round(255*opacity))
    return image.resize((768,768),Image.Resampling.LANCZOS)


def flow_color(x,phase):
    amount=.5+.5*math.sin(2*math.pi*(x/960-phase))
    return tuple(round(a*(1-amount)+b*amount) for a,b in zip((5,47,142),(3,198,248)))


def background(frame,mask):
    strip=Image.new('RGB',(768,1))
    strip.putdata([flow_color(x,(frame%FRAMES)/FRAMES) for x in range(768)])
    color=strip.resize((768,768)).convert('RGBA');color.putalpha(mask)
    return Image.alpha_composite(Image.new('RGBA',(768,768),base.PALETTE['navy']),color)


def lettering(frame,mask):
    # Identical silver vertical material for all six letters. A has no permanent
    # blue override and no separate point-light/star sprite.
    result=base.gradient((620,80),[(0,'#f6f8fc'),(.44,'#d9e5f2'),(.53,'#eef7ff'),(1,'#c0ccdc')],1)
    phase=(frame%FRAMES)/FRAMES;center=-79+774*phase
    overlay=Image.new('RGBA',result.size);d=ImageDraw.Draw(overlay)
    for x in range(620):
        distance=min(abs(x-center),abs(x-center-774),abs(x-center+774))
        strength=.77*math.exp(-.5*(distance/42)**2)
        d.line((x,0,x,79),fill=(65,188,255,round(255*strength)))
    result=Image.alpha_composite(result,overlay);result.putalpha(mask)
    return result


def components():
    credit=Image.new('RGBA',(1536,1536));d=ImageDraw.Draw(credit)
    d.text((768,1340),'A project by Dong Duong Tech',font=ImageFont.load_default(size=44),anchor='ms',fill='#eaf0fa')
    return (base.raster_rotor(),previous.rim_master(221,151,2.8),previous.rim_master(232,331,2),
            text_mask(),silk_mask(),credit.resize((768,768),Image.Resampling.LANCZOS))


def render_frame(index,parts=None):
    index%=FRAMES
    rotor,inner,outer,mask,silk,credit=parts or components()
    result=background(index,silk);d=ImageDraw.Draw(result)
    for r in (221,232):d.ellipse((384-r,280-r,384+r,280+r),outline='#075375',width=1)
    degrees=360*index/FRAMES
    for rim in (inner,outer):result.alpha_composite(rim.rotate(degrees,Image.Resampling.BICUBIC,center=(256,256)),(128,24))
    result.alpha_composite(rotor.rotate(-degrees,Image.Resampling.BICUBIC,center=(256,256)),(128,24))
    result.alpha_composite(lettering(index,mask),(76,548))
    return Image.alpha_composite(result,credit)


def document(animated=True):
    root=ET.fromstring(previous.document(animated));ns={'s':SVG}
    root.find('s:title',ns).text='NOVIRA revision4 — owner review'
    for item in root.findall('.//s:animate',ns)+root.findall('.//s:animateTransform',ns):item.set('dur','7.2s')
    root.remove(root.find('s:g[@id="a-glint"]',ns))
    defs=root.find('s:defs',ns)
    metal=defs.find('s:linearGradient[@id="metal"]',ns);metal.clear()
    metal.attrib.update(id='metal',gradientUnits='userSpaceOnUse',x1='0',y1='0',x2='0',y2='42')
    for offset,color in [('0','#f6f8fc'),('.44','#d9e5f2'),('.53','#eef7ff'),('1','#c0ccdc')]:
        ET.SubElement(metal,f'{{{SVG}}}stop',{'offset':offset,'stop-color':color})
    word=root.find('s:g[@id="wordmark"]',ns)
    word.remove(list(word)[0]);word.insert(0,ET.fromstring(word_svg()))
    clip=defs.find('s:clipPath[@id="word-clip"]',ns);clip.clear();clip.set('id','word-clip')
    clip.set('clipPathUnits','userSpaceOnUse');clip.append(ET.fromstring(word_svg()))
    flow=ET.SubElement(defs,f'{{{SVG}}}linearGradient',{'id':'silk-flow','gradientUnits':'userSpaceOnUse','x1':'0','y1':'0','x2':'768','y2':'0'})
    for position in (0,.2,.4,.6,.8,1):
        color=lambda phase:'#'+''.join(f'{v:02x}' for v in flow_color(position*768,phase))
        stop=ET.SubElement(flow,f'{{{SVG}}}stop',{'offset':str(position),'stop-color':color(0)})
        if animated:ET.SubElement(stop,f'{{{SVG}}}animate',{'attributeName':'stop-color','values':';'.join(color(i/6) for i in range(7)),
                         'dur':'7.2s','repeatCount':'indefinite'})
    old=root.find('s:rect[@id="background"]',ns);at=list(root).index(old);root.remove(old)
    bg=ET.Element(f'{{{SVG}}}g',{'id':'background-silk'})
    ET.SubElement(bg,f'{{{SVG}}}rect',{'width':'768','height':'768','fill':base.PALETTE['navy']})
    for polygon,opacity in silk_strips():
        ET.SubElement(bg,f'{{{SVG}}}path',{'d':base.polygon_path(polygon),'fill':'url(#silk-flow)','opacity':f'{opacity:.5f}'})
    root.insert(at,bg)
    return ET.tostring(root,encoding='unicode')+'\n'


def export(output):
    output=Path(output);output.mkdir(parents=True,exist_ok=True);parts=components();frames=[]
    for i in range(FRAMES):
        full=render_frame(i,parts)
        if i in (0,60,150):full.convert('RGB').save(output/f'novira-v4-static-{i:03}.png')
        frames.append(full.convert('RGB').resize((512,512),Image.Resampling.LANCZOS))
    frames[0].save(output/'novira-v4-motion.png',save_all=True,append_images=frames[1:],duration=40,loop=0,disposal=0,blend=0)
    samples=Image.new('RGB',(512*4,512))
    for x,i in enumerate((0,45,90,150)):samples.paste(frames[i],(x*512,0))
    palette=samples.quantize(colors=256)
    gif=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    gif[0].save(output/'novira-v4-motion.gif',save_all=True,append_images=gif[1:],duration=40,loop=0,optimize=False,disposal=1)
    (output/'novira-v4-static.svg').write_text(document(False),encoding='utf-8')
    (output/'novira-v4-animated.svg').write_text(document(),encoding='utf-8')
    data={'status':'OWNER_REVIEW_ONLY','shipping_brand_changed':False,'frames':FRAMES,'fps':FPS,'period_seconds':PERIOD,
          'angular_speed_degrees_per_second':50,'previous_speed':75,'speed_reduction_percent':100/3,
          'drum':'unchanged canonical revision2, clockwise','rims':'counter-clockwise',
          'drum_sha256':hashlib.sha256(parts[0].tobytes()).hexdigest(),
          'a_crossbar':'detached middle piece, separated from both legs like concept','a_color':'same silver material and moving cyan sweep as other letters',
          'point_light':False,'background':'original curved silk geometry, animated navy/cobalt/cyan color only'}
    (output/'manifest.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);export(p.parse_args().output)
