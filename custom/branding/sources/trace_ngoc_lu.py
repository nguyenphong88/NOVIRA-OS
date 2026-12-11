"""Deterministic boundary trace of the preserved NgocLu.gif, not motif synthesis.

Run from anywhere: python custom/branding/sources/trace_ngoc_lu.py
Requires Pillow for decoding only. Four-connected pixel boundaries become SVG
polygons; only exactly collinear vertices are removed. No smoothing, invented
animals, repeated motifs or AI-generated material is introduced.
"""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image

BASE = Path(__file__).resolve().parent
SOURCE_HASH = "2a7a44c4d5493eb32dbc6fa7870e6df6a0ca7c18dd164e5cb65aeda2a6fe86f2"


def boundaries(mask):
    """Trace union of foreground pixel cells clockwise in screen coordinates."""
    edges = defaultdict(set)
    for x, y in sorted(mask, key=lambda point: (point[1], point[0])):
        if (x, y-1) not in mask:
            edges[x, y].add((x+1, y))
        if (x+1, y) not in mask:
            edges[x+1, y].add((x+1, y+1))
        if (x, y+1) not in mask:
            edges[x+1, y+1].add((x, y+1))
        if (x-1, y) not in mask:
            edges[x, y+1].add((x, y))
    directions = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}
    contours = []
    while edges:
        start = min(edges)
        previous = start
        following = min(edges[start])
        points = [start]
        while True:
            edges[previous].remove(following)
            if not edges[previous]:
                del edges[previous]
            if following == start:
                break
            points.append(following)
            incoming = directions[following[0]-previous[0], following[1]-previous[1]]
            choices = edges[following]
            # Prefer a right turn: diagonal pixels remain separate at ambiguous
            # corners, with holes preserved by the final even-odd fill rule.
            priority = ((incoming+1) % 4, incoming, (incoming-1) % 4, (incoming+2) % 4)
            by_direction = {directions[p[0]-following[0], p[1]-following[1]]: p for p in choices}
            previous, following = following, next(by_direction[d] for d in priority if d in by_direction)
        simplified = []
        for i, point in enumerate(points):
            before, after = points[i-1], points[(i+1) % len(points)]
            if ((point[0]-before[0])*(after[1]-point[1])
                    != (point[1]-before[1])*(after[0]-point[0])):
                simplified.append(point)
        contours.append(simplified)
    return contours


def trace():
    original = BASE / "NgocLu.gif"
    if hashlib.sha256(original.read_bytes()).hexdigest() != SOURCE_HASH:
        raise ValueError("Source bytes do not match the reviewed reference")
    with Image.open(original) as opened:
        image = opened.convert("RGB")
    pixels = image.load()
    foreground = {(x, y) for y in range(image.height) for x in range(image.width)
                  if min(pixels[x, y]) > 128 and max(pixels[x, y])-min(pixels[x, y]) < 16}
    contours = boundaries(foreground)
    commands = []
    for contour in contours:
        commands.append("M" + "L".join(f"{x},{y}" for x, y in contour) + "Z")
    root = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "viewBox": "0 0 486 487"})
    ET.SubElement(root, "title").text = "Source-derived Ngoc Lu engraving contour trace"
    ET.SubElement(root, "path", {"fill": "currentColor", "fill-rule": "evenodd", "d": "".join(commands)})
    target = BASE / "ngoc-lu-trace.svg"
    target.write_text(ET.tostring(root, encoding="unicode") + "\n", encoding="utf-8", newline="\n")
    metadata = {
        "schema_version": 1,
        "source_page": "https://commons.wikimedia.org/wiki/File:NgocLu.gif",
        "source_page_revision": "https://commons.wikimedia.org/w/index.php?title=File:NgocLu.gif&oldid=934748709",
        "original_url": "https://upload.wikimedia.org/wikipedia/commons/8/87/NgocLu.gif",
        "source_file": "NgocLu.gif", "source_sha256": SOURCE_HASH,
        "source_dimensions": [486, 487],
        "source_credit": "Paris 16 (edit), Wikimedia Commons, 2008-03-22",
        "source_license_label": "PD-Art / Public Domain Mark 1.0 on Commons",
        "license_notes": "Ancient underlying work. Commons asserts public-domain reproduction; its PD-Art template also requests more precise underlying-work parameters. This record is source attribution, not an independent legal opinion.",
        "trace_file": target.name,
        "trace_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "method": "Four-connected exact pixel-cell boundaries, evenodd fill; remove collinear vertices only",
        "threshold": "min(R,G,B)>128 and max(R,G,B)-min(R,G,B)<16",
        "foreground_pixels": len(foreground),
        "contours": len(contours),
        "vertices": sum(map(len, contours)),
        "source_center": [243.5, 242.5],
        "icon_center": [64, 64],
        "source_scale": 0.235,
        "limitations": "Low-resolution engraving trace, including its defects and irregularities; not a measured archaeological facsimile. No source motif was synthesized or repaired.",
    }
    (BASE / "ngoc-lu-provenance.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({key: metadata[key] for key in ("contours", "vertices", "foreground_pixels", "trace_sha256")}))


if __name__ == "__main__":
    trace()
