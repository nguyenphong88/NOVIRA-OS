"""Render original raster assets from the same palette and geometry as the SVG brand."""
from pathlib import Path
from PIL import Image, ImageDraw

def logo_image(brand, size=256):
    from novira_mark import render_png
    return render_png(brand, size)



def render(brand, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    logo = logo_image(brand)
    logo.save(output/'logo.png')
    from offline_wallpapers import render_png
    render_png(brand, 'light', output/'wallpaper.png')
    for filename, dimensions, icon_size, y in [('boot-background.png',(1920,1080),160,60),('boot-bios.png',(640,480),96,28)]:
        image=Image.new('RGB',dimensions,tuple(bytes.fromhex(brand['palette']['primary'][1:])))
        icon=logo_image(brand,icon_size)
        image.paste(icon,((dimensions[0]-icon_size)//2,y),icon)
        image.save(output/filename)
