# NOVIRA identity sources and asset contract

The official product name is **NOVIRA** and brand credit is **A project by Dong Duong Tech**. Navy, cyan and bronze follow the supplied material direction. This module supplies source-backed artwork to the existing central branding system; integration, package migration, Plymouth and VM acceptance are separate work.

## Preserved references

- Owner concept: `novira_materials/07_latest_reference.png`, visually inspected. `README_Codex.md` correctly identifies it as an AI-stylized raster reference, not a verified Ngọc Lũ drawing or production spritesheet. Its animal/human arrangement is not copied into the drum master.
- Engraving reference: [Commons NgocLu.gif](https://commons.wikimedia.org/wiki/File:NgocLu.gif), [preserved page revision](https://commons.wikimedia.org/w/index.php?title=File:NgocLu.gif&oldid=934748709), [original binary](https://upload.wikimedia.org/wikipedia/commons/8/87/NgocLu.gif). The downloaded 486×487 GIF is preserved as `sources/NgocLu.gif`, SHA256 `2a7a44c4d5493eb32dbc6fa7870e6df6a0ca7c18dd164e5cb65aeda2a6fe86f2`. Commons attributes the edit to Paris 16, dated 2008-03-22, identifies the ancient Ngọc Lũ work and labels the reproduction PD-Art / Public Domain Mark 1.0. Its template also requests more precise underlying-work parameters; retain that provenance limitation rather than claiming an independent legal certification. Ancient work/reproduction source status does not license unrelated modern concept graphics or fonts automatically.
- The owner/master supplied a National Museum of History scientific PDF as additional historical reference. Retrieval through this agent's web tool failed. This agent does not claim to have independently verified its text about decorative-band counts or every motif. The detailed source trace is therefore described as an engraving-derived drawing, not a measured archaeological facsimile.

The copied source bytes remain separate from newly authored GPL-3.0-or-later module/layout code. Preserve Commons/Paris 16 credit in distribution attribution. No Microsoft asset/font, third-party proprietary wordmark or AI-generated independent animation frame is included.

## Master and exact vector tracing

`sources/trace_ngoc_lu.py` deterministically decodes the preserved GIF. It keeps near-neutral pixels with `min(R,G,B)>128` and channel spread below 16, excluding the blue reference background. It traces the union of those pixel cells as 4-connected polygon boundaries, removes only collinear vertices and preserves holes using even-odd fill. It does not invent, repair, mirror, repeat or smooth animals, dancers, buildings or decorative bands.

The result `sources/ngoc-lu-trace.svg` has 4,007 contours and 45,644 vertices. Its exact signed polygon area is 68,225 foreground pixels. Source/trace hashes, dimensions, method and limitations are recorded in `sources/ngoc-lu-provenance.json`. The trace retains the reference's low resolution, irregularities and negative-space sun; it cannot restore details absent from that source. Do not call it a historically complete reconstruction.

Reproduce with:

```text
python custom/branding/sources/trace_ngoc_lu.py
```

The source center `(243.5,242.5)` is the center of the thresholded outer bounding extent, mapped to exact icon/rotation center `(64,64)` with scale `0.235`. This is a documented image alignment, not a measurement of the physical drum.

## Separated APIs

`novira_mark.py` provides independent SVG layers:

- `drum_svg(brand, frame=0, simplified=False)`: source-derived bronze contour; only layer receiving rotation.
- `halo_svg(brand)`: stationary cyan technology rings/arcs, explicitly modern artwork separate from the cultural source.
- `wordmark_svg(brand)`: stationary NOVIRA lettering drawn as original geometric paths, not a copied font/logo. A changed non-NOVIRA product name uses a generic SVG text fallback until a replacement wordmark is supplied.
- `credit_svg(brand)`: stationary editable credit text. It names free distro font families; those fonts are not embedded or copied here. A selected Linux renderer/font must be validated when rasterizing the full credit.
- `logo_svg(brand, simplified=False, frame=0)`: transparent square Start/System mark containing halo plus drum.
- `complete_mark_svg(brand, frame=0)`: transparent composed mark with separately nested drum, halo, wordmark and credit; background is deliberately a separate wallpaper layer.
- `render_png(brand, size=256, frame=0)`: transparent Pillow icon image. At sizes ≤64 only the documented simplified concentric-ring/14-ray sun is used. This is geometric reduction, not a substitute claim of full Ngọc Lũ accuracy. Larger sizes use the same thresholded source geometry as the detailed SVG.

The module accepts palette `bronze` (fallback `#c99b52`), `accent` (cyan) and `paper`; no remote resources or scripts occur in the SVGs. Existing package/OS identity names are not changed by the artwork module.

## Animation contract

`FRAME_COUNT=120`, `FPS=25`, duration `4.8` seconds. `angle_for_frame(i)=360*(i%120)/120`; export only frames 0…119. The last-to-first step is 3°, exactly the step between all other frames. SVG positive angles around `(64,64)` rotate clockwise in screen coordinates; Pillow uses the corresponding negative angle. Halo, text, credit and background never inherit the drum transform. Frames originate from the single preserved/verified master, never independently generated images.

Plymouth integration must pick the actual supported renderer, preserve a static fallback and allow boot/shutdown to finish immediately without waiting for an animation cycle. This module writes no service, timeout or boot dependency. Render only the small rotor when possible, not 120 full-screen frames. Actual memory, CPU and visible cadence need Linux/VM measurements; constants alone do not prove seamless playback in Plymouth.

## Validation limits

Source/code tests verify hashes, contour area/hole preservation, valid standalone/offline SVG, independent layers, exact linear angle steps, 14-ray reduction and real transparent PNG output at 16/24/32/48/64/256/512/1024. They do not verify historical completeness, cultural expert acceptance, font rendering, GTK theme consistency, Plymouth playback, shutdown behavior, boot time or physical hardware.

New acceptance gates remain **NOT RUN** until independently recorded: full mark visual approval at target sizes, monochrome/light/dark contrast variants, complete exported asset manifest, actual Plymouth 1024×768 and 1920×1080 on 2 vCPU/4 GiB, no visible seam/text jitter, boot/shutdown not delayed, fallback on animation failure, installer integration and final ISO install/reboot.
