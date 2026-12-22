# Branding review previews

We set aside the first design because the traced drum, narrow lettering and colors did not match the intended look.
That identity is not visually accepted; do not integrate its candidate DEBs into
a new ISO on the strength of earlier source/package tests.

`revision2.py` generates a separate preview for review. It does not change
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
structure only. They do not establish visual approval or playback in Plymouth or a VM.

Status at the time: **Awaiting visual review**. No ISO/VM integration authorized by
approval of previous package tests. Preserve earlier sources for comparison.

## Revision 3 — two rotating rims and revised lettering

We kept the rotating drum from revision 2 and proposed two blue rims moving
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

At this stage, the effects in revision 3 still needed visual review. Shipping generators/packages/ISO
are unchanged; all effects must be ported/measured before backend acceptance.

## Revision 4 — slower rotation, detached A middle and silk background

In revision 4 we replaced the previous design’s continuous A bar, permanent blue
right-hand lettering and artificial point glint. The actual concept A detail has
one central piece detached from both legs, implemented here with visible gaps.
All six letters share the same silver vertical material and traveling cyan sweep;
A returns to silver when the sweep passes. There is no point/star light sprite.

Rotation is reduced by one third:7.2seconds/180frames/25fps,2degrees perframe.
Drum remains clockwise and rims counter-clockwise. The accepted canonical drum
pixels are unchanged. Original cubic ribbon sheets form a navy/cobalt/cyan silk
background inspired by the supplied concept; only their color flows. No raster
concept is embedded. Endpoints taper and the credit/letter positions stay fixed.

Generate: `python custom/branding/previews/revision4.py --output artifacts/qa/novira-v4`.
Checks: `python -m unittest discover -s custom/branding/previews -p test_revision4.py -v`.
All6 tests PASS0.730s: unchanged master, slower timing, detached A gaps, neutral A
and shared sweep, moving silk colors, full loop pixel equality, no SVG point flash,
counter-rotation directions and decoded180frame timing. This is not VM playback.

Outputs: animated GIF/APNG/SVG, static SVG and three PNG phases, review manifest.
**Preview only.** We did not change the packages or ISO, and the backend still needed testing.

### Revision 4 cleanup — ribbon tips

We kept the rest of the composition and removed the two visible ribbon tips
behind the drum (upper right/lower left). Removed only that diagonal silk sheet.
Both lower silk sheets, logo geometry, lettering, credit, colors and timing are
retained. Export to `artifacts/qa/novira-v4-clean` to preserve the previous preview.
Pixel comparison confirmed protected drum/text/credit/lower ribbon regions match
the prior phase0 image; the two marked exterior patches are now plain navy.
Canonical rotor hash, all timing/effect metadata and180frames/40ms are unchanged.
This records visual refinement, not ISO/backend integration acceptance.
