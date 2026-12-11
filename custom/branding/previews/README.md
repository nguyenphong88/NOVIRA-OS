# Branding review previews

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

## Revision 3 — owner refinement

Owner accepted revision2 rotating drum/detail and requested two blue rims moving
counter-clockwise, a traveling wordmark color effect, blue glint on A and its
missing crossbar. This explicitly supersedes the earlier stationary-halo rule.
`revision3.py` reuses the exact revision2 canonical drum without alteration.
The first five letters are unchanged; A gains a crossbar. Letter positions,
credit and background remain fixed. One soft A glint occurs per4.8second loop.

Generate: `python custom/branding/previews/revision3.py --output artifacts/qa/novira-v3`.
Review assets: GIF, lossless APNG, static PNGs at phases0/22, static/animated SVG,
manifest with accepted rotor hash. No raster concept is embedded or published.
Source/preview tests: `python -m unittest discover -s custom/branding/previews -p test_revision3.py -v`.
All4 tests PASS: unchanged accepted geometry, A crossbar, three independent SVG
rotation directions, decoded120frames/40ms, fixed credit, visible A glint and
actualRGB frame0/frame120 equality at loop boundary. No Plymouth/VM claim.

Revision3 effects await owner visual review. Shipping generators/packages/ISO
are unchanged; all effects must be ported/measured before backend acceptance.
