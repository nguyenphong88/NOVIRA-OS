"""Original geometric NOVIRA backgrounds, generated offline without user-state changes.

SVG and PNG use the same gradient and primitives. ``export`` takes a package
staging root, never a home directory or live-system configuration destination.
Artwork is original project material under GPL-3.0-or-later, matching branding.
No cultural/historical accuracy claim, drum motif, external image or font is used.
"""
from __future__ import annotations

from pathlib import Path
import os
import re
import xml.etree.ElementTree as ET

VARIANTS = ("light", "dark", "calm")
ASSET_PATH = Path("usr/share/customos/branding/wallpapers")
COLLECTION_PATH = Path("usr/share/gnome-background-properties/novira.xml")
WIDTH, HEIGHT = 1920, 1080


def _color(value):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("Wallpaper colors must use #RRGGBB")
    return value.lower()


def _scene(brand, variant):
    if variant not in VARIANTS:
        raise ValueError("Unknown wallpaper variant: " + str(variant))
    palette = brand["palette"]
    navy = _color(palette.get("navy", palette.get("ink", "#0b1c32")))
    cyan = _color(palette.get("accent", "#35c4d8"))
    bronze = _color(palette.get("bronze", "#c99b52"))
    paper = _color(palette.get("paper", "#f3f8fc"))
    # Coordinates are in one fixed 1920x1080 design space; raster outputs scale
    # uniformly in each axis and contain no embedded wordmark or personal data.
    if variant == "light":
        return paper, "#dfedf1", (
            ("ellipse", (1210, 50, 1890, 730), cyan, .10),
            ("polygon", ((0, 900), (800, 705), (1920, 910), (1920, 1080), (0, 1080)), navy, .12),
            ("polygon", ((0, 1000), (1080, 830), (1920, 965), (1920, 1080), (0, 1080)), cyan, .20),
            ("polygon", ((820, 836), (1100, 793), (1660, 892), (1380, 863)), bronze, .65),
        )
    if variant == "dark":
        return "#081321", navy, (
            ("ellipse", (1240, -160, 2300, 900), cyan, .06),
            ("polygon", ((500, 1080), (1490, 290), (1920, 470), (1920, 1080)), cyan, .10),
            ("polygon", ((1050, 1080), (1710, 530), (1920, 615), (1920, 1080)), navy, .60),
            ("polygon", ((1490, 290), (1500, 284), (1920, 458), (1920, 470)), bronze, .70),
        )
    return "#102b3b", "#193d48", (
        ("ellipse", (1200, 40, 1840, 680), cyan, .06),
        ("polygon", ((0, 820), (520, 690), (1160, 850), (1920, 680), (1920, 1080), (0, 1080)), cyan, .08),
        ("polygon", ((0, 970), (650, 800), (1250, 975), (1920, 825), (1920, 1080), (0, 1080)), navy, .45),
        ("polygon", ((520, 690), (531, 687), (1160, 844), (1150, 848)), bronze, .55),
    )


def render_svg(brand, variant):
    """Return a standalone SVG containing only original vector primitives."""
    start, end, shapes = _scene(brand, variant)
    root = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg",
                             "width": str(WIDTH), "height": str(HEIGHT),
                             "viewBox": f"0 0 {WIDTH} {HEIGHT}",
                             "role": "img", "aria-labelledby": "title"})
    ET.SubElement(root, "title", {"id": "title"}).text = f"NOVIRA — {variant}"
    gradient = ET.SubElement(ET.SubElement(root, "defs"), "linearGradient",
                             {"id": "sky", "x1": "0", "y1": "0", "x2": "0", "y2": "1"})
    ET.SubElement(gradient, "stop", {"offset": "0", "stop-color": start})
    ET.SubElement(gradient, "stop", {"offset": "1", "stop-color": end})
    ET.SubElement(root, "rect", {"width": str(WIDTH), "height": str(HEIGHT), "fill": "url(#sky)"})
    for kind, coordinates, fill, opacity in shapes:
        attrs = {"fill": fill, "fill-opacity": str(opacity)}
        if kind == "ellipse":
            x1, y1, x2, y2 = coordinates
            attrs.update(cx=str((x1+x2)/2), cy=str((y1+y2)/2),
                         rx=str((x2-x1)/2), ry=str((y2-y1)/2))
        else:
            attrs["points"] = " ".join(f"{x},{y}" for x, y in coordinates)
        ET.SubElement(root, kind, attrs)
    return ET.tostring(root, encoding="unicode") + "\n"


def render_png(brand, variant, output, size=(WIDTH, HEIGHT)):
    """Render the same geometry with Pillow; write only the supplied output."""
    from PIL import Image, ImageDraw

    if (not isinstance(size, (tuple, list)) or len(size) != 2
            or any(type(side) is not int or not 1 <= side <= 7680 for side in size)):
        raise ValueError("Require two integer dimensions between 1 and 7680")
    start, end, shapes = _scene(brand, variant)
    width, height = size
    rgb = lambda color: tuple(bytes.fromhex(color[1:]))
    first, last = rgb(start), rgb(end)
    image = Image.new("RGBA", size)
    draw = ImageDraw.Draw(image)
    for y in range(height):
        ratio = y / max(1, height-1)
        color = tuple(round(a*(1-ratio)+b*ratio) for a, b in zip(first, last))
        draw.line((0, y, width-1, y), fill=color + (255,))
    for kind, coordinates, fill, opacity in shapes:
        layer = Image.new("RGBA", size)
        painter = ImageDraw.Draw(layer)
        color = rgb(fill) + (round(opacity*255),)
        if kind == "ellipse":
            box = tuple(round(value * (width/WIDTH if i % 2 == 0 else height/HEIGHT))
                        for i, value in enumerate(coordinates))
            painter.ellipse(box, fill=color)
        else:
            points = [(round(x*width/WIDTH), round(y*height/HEIGHT)) for x, y in coordinates]
            painter.polygon(points, fill=color)
        image = Image.alpha_composite(image, layer)
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(target, format="PNG", optimize=True)
    return target


def collection_xml():
    """Cinnamon-compatible background catalog; every asset is a local path."""
    root = ET.Element("wallpapers")
    for variant in VARIANTS:
        item = ET.SubElement(root, "wallpaper", {"deleted": "false"})
        ET.SubElement(item, "name").text = "NOVIRA " + variant.capitalize()
        ET.SubElement(item, "filename").text = "/" + (ASSET_PATH / f"{variant}.svg").as_posix()
        ET.SubElement(item, "options").text = "zoom"
        ET.SubElement(item, "shade_type").text = "solid"
        ET.SubElement(item, "pcolor").text = "#0b1c32"
        ET.SubElement(item, "scolor").text = "#0b1c32"
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def export(root, brand):
    """Write package assets below ``root`` and return their paths in order.

    This function does not read or modify dconf, users' wallpaper folders,
    personal preferences, timers, network settings or the running system.
    """
    root = Path(root)
    outputs = []
    # Desktop package owns the UHD picker. Keep legacy fallback URIs usable
    # for existing personal preferences and the Control Center adapter.
    if "NOVIRA_UHD_DIR" in os.environ:
        for variant in ("light", "dark"):
            svg = root / ASSET_PATH / f"{variant}.svg"
            svg.parent.mkdir(parents=True, exist_ok=True)
            svg.write_text(render_svg(brand, variant), encoding="utf-8", newline="\n")
            outputs.append(svg)
        return outputs
    for variant in VARIANTS:
        svg = root / ASSET_PATH / f"{variant}.svg"
        svg.parent.mkdir(parents=True, exist_ok=True)
        svg.write_text(render_svg(brand, variant), encoding="utf-8", newline="\n")
        outputs.extend((svg, render_png(brand, variant, svg.with_suffix(".png"))))
    collection = root / COLLECTION_PATH
    collection.parent.mkdir(parents=True, exist_ok=True)
    collection.write_text(collection_xml(), encoding="utf-8", newline="\n")
    outputs.append(collection)
    return outputs
