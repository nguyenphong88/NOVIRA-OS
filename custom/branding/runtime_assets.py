"""Render original raster assets from the same palette and geometry as the SVG brand."""
from pathlib import Path
from PIL import Image, ImageDraw

def logo_image(brand, size=256):
    image = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    palette = brand['palette']
    draw.polygon([(64,4),(116,34),(116,94),(64,124),(12,94),(12,34)], fill=palette['primary'])
    draw.polygon([(64,4),(116,34),(64,64),(12,34)], fill=palette['accent'])
    draw.polygon([(37,49),(54,49),(54,79),(91,79),(91,95),(37,95)], fill='white')
    draw.rectangle((63,34,79,62), fill='white')
    return image.resize((size,size), Image.Resampling.LANCZOS)

def render(brand, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    logo = logo_image(brand)
    logo.save(output/'logo.png')
    paper = tuple(bytes.fromhex(brand['palette']['paper'][1:]))
    end = (217,234,251)
    wall = Image.new('RGB',(1920,1080))
    draw = ImageDraw.Draw(wall)
    for y in range(1080):
        ratio=y/1079
        draw.line((0,y,1919,y),fill=tuple(round(a*(1-ratio)+b*ratio) for a,b in zip(paper,end)))
    draw.polygon([(0,900),(500,700),(950,940),(1450,760),(1920,840),(1920,1080),(0,1080)],fill=brand['palette']['accent'])
    draw.polygon([(0,1020),(650,880),(1180,1030),(1650,850),(1920,960),(1920,1080),(0,1080)],fill=brand['palette']['primary'])
    wall.save(output/'wallpaper.png')
    for filename, dimensions, icon_size, y in [('boot-background.png',(1920,1080),160,60),('boot-bios.png',(640,480),96,28)]:
        image=Image.new('RGB',dimensions,(14,26,43))
        icon=logo_image(brand,icon_size)
        image.paste(icon,((dimensions[0]-icon_size)//2,y),icon)
        image.save(output/filename)
