"""Render original raster assets from the same palette and geometry as the SVG brand."""
from pathlib import Path
from PIL import Image, ImageDraw

def logo_image(brand, size=256):
    from approved_mark import render_png
    return render_png(brand, size)



def render(brand, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    logo = logo_image(brand)
    logo.save(output/'logo.png')
    from offline_wallpapers import render_png
    render_png(brand, 'light', output/'wallpaper.png')
    for filename, dimensions, icon_size, y in [('boot-background.png',(1920,1080),160,60),('boot-bios.png',(640,480),96,28)]:
        from approved_mark import background_png
        # GRUB gets the approved lower-silk scene in a static phase, retaining
        # the established top-logo/menu geometry and avoiding a new boot wait.
        image=background_png(brand).convert('RGB').resize(dimensions,Image.Resampling.LANCZOS)
        icon=logo_image(brand,icon_size)
        image.paste(icon,((dimensions[0]-icon_size)//2,y),icon)
        image.save(output/filename)
