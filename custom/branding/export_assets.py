"""Export source-derived NOVIRA marks; no installation or network access.

SPDX-License-Identifier: GPL-3.0-or-later
"""
import copy
from pathlib import Path
from approved_mark import (logo_svg, drum_svg, halo_svg, wordmark_svg, credit_svg,
                         complete_mark_svg, render_png, rim_svg, background_svg,
                         render_scene_png)


def svg_to_png(svg, output, width, height):
    """Native Linux librsvg renderer, also used for Plymouth's fixed text layers."""
    import cairo
    import gi
    gi.require_foreign('cairo')
    gi.require_version('Rsvg', '2.0')
    from gi.repository import Rsvg
    image = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    handle = Rsvg.Handle.new_from_data(svg.encode('utf-8'))
    viewport = Rsvg.Rectangle()
    viewport.x = viewport.y = 0
    viewport.width, viewport.height = width, height
    handle.render_document(cairo.Context(image), viewport)
    image.write_to_png(str(output))


def export_marks(destination, brand):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    layers = {'drum': drum_svg(brand), 'halo': halo_svg(brand),
              'rim-1': rim_svg(brand,0), 'rim-2': rim_svg(brand,1),
              'wordmark': wordmark_svg(brand), 'brand-credit': credit_svg(brand),
              'logo-complete': complete_mark_svg(brand),
              'silk-background': background_svg(brand),
              'boot-scene': complete_mark_svg(brand,background=True),
              'start-menu': logo_svg(brand, simplified=True),
              'system-icon': logo_svg(brand)}
    for name, svg in layers.items():
        (destination / (name + '.svg')).write_text(svg, encoding='utf-8', newline='\n')
    for size in (16, 24, 32, 48, 64, 256, 512, 1024):
        render_png(brand, size).save(destination / f'logo-{size}.png')
    render_png(brand, 64).save(destination / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    render_scene_png(brand,background=False).save(destination/'logo-complete.png')
    render_scene_png(brand).save(destination/'boot-scene.png')
    for variant in ('light', 'dark', 'monochrome'):
        changed = copy.deepcopy(brand)
        if variant == 'light':
            changed['palette']['paper'] = brand['palette']['ink']
            changed['palette']['bronze'] = brand['palette']['primary']
            changed['palette']['accent'] = brand['palette']['bronze']
        elif variant == 'monochrome':
            for key in ('paper', 'bronze', 'accent'):
                changed['palette'][key] = brand['palette']['ink']
        (destination / f'logo-{variant}.svg').write_text(logo_svg(changed), encoding='utf-8', newline='\n')
        (destination / f'logo-complete-{variant}.svg').write_text(complete_mark_svg(changed), encoding='utf-8', newline='\n')
        render_png(changed, 512).save(destination / f'logo-{variant}.png')
        render_scene_png(changed,background=False).save(destination/f'logo-complete-{variant}.png')
