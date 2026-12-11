# Branding review — revision 2

Owner rejected the earlier traced drum, tall/condensed lettering and colors.
That identity is not visually accepted; do not integrate its candidate DEBs into
a new ISO on the strength of earlier source/package tests.

`revision2.py` creates an independent owner-review proposal. It does not change
brand.json, shipping mark generators, package versions or Plymouth selection.

- Navy `#010e39` follows the dominant background color of supplied material07.
- Bright gold and silver-to-blue wide original vector lettering replace the
  muted bronze/teal and tall narrow lettering. This is bespoke lettering, not a
  claim that the unidentified concept font has been found.
- The emblem is deliberately geometric: fourteen-ray sun, concentric rings,
  dotted circles and an open triangular band. It omits scene figures rather than
  inventing birds, people or animals. It is a reduction, not a full Ngoc Lu replica.
- One canonical rotor generates all120frames at3degree clockwise steps. Halo,
  background, lettering and credit remain stationary; SVG animation is linear.
- Preview GIF/APNG:25fps,4.8seconds, no duplicate360degree terminal frame.

Generate with `python custom/branding/previews/revision2.py --output artifacts/qa/novira-v2`.
Outputs include static SVG/PNG, animated SVG, APNG, GIF, canonical rotor and manifest.
Local concept rasters are not embedded/copied into these outputs or published.

Executed checks:120APNGframes,40ms perframe, visible changes at selected angles,
unchanged bottom lettering/credit region in everyframe, exactly one SVG animation
attached to the rotor with linear4.8second settings. These checks establish preview
structure; they are not owner visual acceptance or actual Plymouth/VM playback.

Status: **AWAITING OWNER VISUAL REVIEW**. No ISO/VM integration authorized by
approval of previous package tests. Preserve earlier sources for comparison.
