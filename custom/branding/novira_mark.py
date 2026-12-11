"""NOVIRA vector mark from one preserved Ngoc Lu engraving reference.

The detailed drum is an exact threshold contour trace, not invented iconography.
Only the drum group rotates. All rotation frames derive geometrically from one
master; SVG positive angles and Pillow negative angles are clockwise on screen.
"""
from functools import lru_cache
import hashlib
import html
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

SOURCES = Path(__file__).resolve().parent / "sources"
FRAME_COUNT = 120
FPS = 25
LOOP_SECONDS = FRAME_COUNT / FPS
CENTER = (64, 64)
SOURCE_CENTER = (243.5, 242.5)
SOURCE_SCALE = .235
SOURCE_HASH = "2a7a44c4d5493eb32dbc6fa7870e6df6a0ca7c18dd164e5cb65aeda2a6fe86f2"
TRACE_HASH = "a78c7a6e64ae6f9342dbb900e6425bd59a8d922799318a40611dcc83f56bd567"


def _color(brand, key, fallback):
    value = brand.get("palette", {}).get(key, fallback)
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("Invalid color: " + key)
    return value.lower()


def _colors(brand):
    return (_color(brand, "bronze", "#c99b52"),
            _color(brand, "accent", "#35c4d8"),
            _color(brand, "paper", "#f3f8fc"))


def angle_for_frame(index):
    """One seamless 120-frame loop: 0,3,...357 degrees; 120 wraps to 0."""
    if type(index) is not int or index < 0:
        raise ValueError("Frame index must be a nonnegative integer")
    return 360 * (index % FRAME_COUNT) / FRAME_COUNT


def rotation_transform(index):
    return f"rotate({angle_for_frame(index):g} 64 64)"


@lru_cache(maxsize=1)
def _trace_path():
    data = (SOURCES / "ngoc-lu-trace.svg").read_bytes()
    if hashlib.sha256(data).hexdigest() != TRACE_HASH:
        raise ValueError("Detailed drum master differs from the reviewed trace")
    root = ET.fromstring(data)
    paths = root.findall("{http://www.w3.org/2000/svg}path")
    if len(paths) != 1 or paths[0].get("fill-rule") != "evenodd":
        raise ValueError("Unexpected detailed trace structure")
    return paths[0].attrib["d"]


def _star_points(cx=64, cy=64, outer=27, inner=10.5):
    # A deliberately simplified 14-ray sun and concentric rings. This geometric
    # small-size variant does not claim to reproduce the entire artifact.
    return [(cx + (outer if i % 2 == 0 else inner)*math.cos(-math.pi/2+i*math.pi/14),
             cy + (outer if i % 2 == 0 else inner)*math.sin(-math.pi/2+i*math.pi/14))
            for i in range(28)]


def _drum_group(brand, frame=0, simplified=False):
    bronze, _, _ = _colors(brand)
    if simplified:
        points = " ".join(f"{x:.4f},{y:.4f}" for x, y in _star_points())
        inner = (f'<g fill="none" stroke="{bronze}" stroke-width="1.3">'
                 '<circle cx="64" cy="64" r="53"/><circle cx="64" cy="64" r="49"/>'
                 '<circle cx="64" cy="64" r="34"/></g>'
                 f'<polygon points="{points}" fill="{bronze}"/>')
    else:
        inner = (f'<g transform="translate(64 64) scale({SOURCE_SCALE}) translate(-243.5 -242.5)">'
                 f'<path fill="{bronze}" fill-rule="evenodd" d="{_trace_path()}"/></g>')
    return f'<g id="drum-rotor" transform="{rotation_transform(frame)}">{inner}</g>'


def _halo_group(brand):
    _, cyan, _ = _colors(brand)
    return (f'<g id="technology-halo" fill="none" stroke="{cyan}">'
            '<circle cx="64" cy="64" r="60.5" stroke-width=".5" opacity=".35"/>'
            '<path d="M64 2A62 62 0 0 1 126 64" stroke-width="1.3" opacity=".9"/>'
            '<path d="M64 126A62 62 0 0 1 2 64" stroke-width="1.3" opacity=".9"/>'
            '<path d="M95 117.6936A62 62 0 0 1 64 126" stroke-width=".6" opacity=".7"/>'
            '</g>')


def _svg(body, title, viewbox="0 0 128 128"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" '
            'role="img" aria-labelledby="title">'
            f'<title id="title">{html.escape(title)}</title>{body}</svg>\n')


def drum_svg(brand, frame=0, simplified=False):
    """Standalone drum layer, including its clockwise geometric rotation."""
    return _svg(_drum_group(brand, frame, simplified), "NOVIRA source-derived drum")


def halo_svg(brand):
    """Stationary technology layer; no drum or background included."""
    return _svg(_halo_group(brand), "NOVIRA technology halo")


def logo_svg(brand, simplified=False, frame=0):
    """Square transparent mark for Start/System icons; halo remains stationary."""
    return _svg(_halo_group(brand) + _drum_group(brand, frame, simplified),
                brand.get("product_name", "NOVIRA"))


def wordmark_svg(brand):
    """Original geometric NOVIRA lettering, independent of installed fonts."""
    _, cyan, paper = _colors(brand)
    name = brand.get("product_name", "NOVIRA")
    if name != "NOVIRA":
        return _svg(f'<text x="60" y="27" text-anchor="middle" fill="{cyan}" '
                    f'font-family="sans-serif" font-size="24">{html.escape(name)}</text>', name, "0 0 120 34")
    # Bespoke straight-line glyphs, not traced from a commercial font/logo.
    letters = (
        (0, "M0 32V0H4L12 22V0H16V32H12L4 10V32Z"),
        (21, "M4 0H12L16 4V28L12 32H4L0 28V4ZM4 5V27H12V5Z"),
        (42, "M0 0H4L8 24L12 0H16L10 32H6Z"),
        (63, "M0 0H5V32H0Z"),
        (73, "M0 32V0H12L16 4V15L12 19L18 32H13L7 19H4V32ZM4 5V14H12V5Z"),
        (96, "M0 32L6 0H12L18 32H14L12 22H6L4 32ZM7 17H11L9 6Z"),
    )
    gradient = (f'<defs><linearGradient id="wordmark-metal"><stop stop-color="{paper}"/>'
                f'<stop offset="1" stop-color="{cyan}"/></linearGradient></defs>')
    glyphs = ''.join(f'<path transform="translate({x} 1)" d="{path}"/>' for x, path in letters)
    return _svg(gradient + f'<g id="wordmark" fill="url(#wordmark-metal)" fill-rule="evenodd">{glyphs}</g>',
                "NOVIRA wordmark", "0 0 114 34")


def credit_svg(brand):
    """Credit is a separate text layer; uses the distro's free sans-serif fonts."""
    _, _, paper = _colors(brand)
    credit = brand.get("brand_credit", "A project by Dong Duong Tech")
    return _svg(f'<text id="brand-credit" x="240" y="24" text-anchor="middle" '
                f'font-family="Be Vietnam Pro,Noto Sans,DejaVu Sans,sans-serif" '
                f'font-size="20" fill="{paper}">{html.escape(credit)}</text>',
                credit, "0 0 480 34")


def _nested(svg, x, y, width, height):
    # Nested SVGs keep their own viewBox; no image links or external resources.
    root = ET.fromstring(svg)
    root.attrib.update(x=str(x), y=str(y), width=str(width), height=str(height))
    # Avoid duplicate title IDs when composing individually accessible layers.
    root.attrib.pop("aria-labelledby", None)
    for node in root.iter():
        if node.tag.endswith("}title"):
            node.attrib.pop("id", None)
    return ET.tostring(root, encoding="unicode")


def complete_mark_svg(brand, frame=0):
    """Transparent layered lockup; only drum is affected by ``frame``."""
    layers = (_nested(halo_svg(brand), 154, 8, 332, 332),
              _nested(drum_svg(brand, frame), 154, 8, 332, 332),
              _nested(wordmark_svg(brand), 80, 365, 480, 100),
              _nested(credit_svg(brand), 80, 488, 480, 34))
    return _svg(''.join(layers), brand.get("product_name", "NOVIRA"), "0 0 640 552")


def render_png(brand, size=256, frame=0):
    """Return a transparent Pillow logo image, never a full-screen frame.

    Sizes <=64 use only the documented simplified rings/14-ray star. Larger
    sizes derive from the preserved source threshold, the same pixel-cell
    geometry as the detailed SVG master. No source textures are synthesized.
    """
    from PIL import Image, ImageDraw
    if type(size) is not int or not 1 <= size <= 4096:
        raise ValueError("Logo size must be an integer between 1 and 4096")
    angle = angle_for_frame(frame)
    bronze, cyan, _ = _colors(brand)
    scale = 3
    work = size * scale
    unit = work / 128
    result = Image.new("RGBA", (work, work))
    painter = ImageDraw.Draw(result)
    cyan_rgb = tuple(bytes.fromhex(cyan[1:]))
    bronze_rgb = tuple(bytes.fromhex(bronze[1:]))
    box = lambda radius: ((64-radius)*unit, (64-radius)*unit, (64+radius)*unit, (64+radius)*unit)
    painter.ellipse(box(60.5), outline=cyan_rgb+(89,), width=max(1, round(.5*unit)))
    painter.arc(box(62), start=270, end=360, fill=cyan_rgb+(230,), width=max(1, round(1.3*unit)))
    painter.arc(box(62), start=90, end=180, fill=cyan_rgb+(230,), width=max(1, round(1.3*unit)))
    painter.arc(box(62), start=60, end=90, fill=cyan_rgb+(178,), width=max(1, round(.6*unit)))
    drum = Image.new("RGBA", (work, work))
    if size <= 64:
        draw = ImageDraw.Draw(drum)
        for radius in (53, 49, 34):
            draw.ellipse(box(radius), outline=bronze_rgb+(255,), width=max(1, round(1.3*unit)))
        draw.polygon([(x*unit, y*unit) for x, y in _star_points()], fill=bronze_rgb+(255,))
    else:
        source = SOURCES / "NgocLu.gif"
        if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_HASH:
            raise ValueError("Raster source differs from the reviewed reference")
        with Image.open(source) as opened:
            image = opened.convert("RGB")
        data = image.load()
        mask = Image.new("L", image.size)
        mask.putdata([255 if min(data[x, y]) > 128 and max(data[x, y])-min(data[x, y]) < 16 else 0
                      for y in range(image.height) for x in range(image.width)])
        factor = SOURCE_SCALE * unit
        offset_x = SOURCE_CENTER[0] - 64*unit/factor
        offset_y = SOURCE_CENTER[1] - 64*unit/factor
        alpha = mask.transform((work, work), Image.Transform.AFFINE,
                               (1/factor, 0, offset_x, 0, 1/factor, offset_y),
                               resample=Image.Resampling.BICUBIC)
        drum.paste(bronze_rgb+(255,), (0, 0, work, work))
        drum.putalpha(alpha)
    if angle:
        drum = drum.rotate(-angle, Image.Resampling.BICUBIC, center=(work/2, work/2), expand=False)
    return Image.alpha_composite(result, drum).resize((size, size), Image.Resampling.LANCZOS)
