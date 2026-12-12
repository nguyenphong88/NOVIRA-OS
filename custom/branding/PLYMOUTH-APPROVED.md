# Approved NOVIRA Plymouth integration

The exporter now consumes production approved_mark.py. It does not install a
package, select an alternative, regenerate an initrd or claim VM acceptance.

## Content and bounded resources

- Approved canonical drum, two separate rim arcs and stationary tracks exported
  once at256 square. Each refresh rotates from the immutable source: drum positive
  radians(clockwise), two rims negative(counter-clockwise), tracks never rotated.
-180wordmark phases at308x41 and180lower-silk phases at384x96. The latter crops
  the source768square scene to viewBox0 576 768 192; no full-screen frame cache.
- All PNGs are loaded/scaled before SetRefreshFunction is registered. Refresh
  performs no file opening/Image construction. This matters at Casper ejection.
- Letter positions/credit stay fixed. Detached A uses the same phase images as
  the remaining lettering. No point/star glint or independent AI frames.
-25requested refreshes/s,180callbacks perloop: nominal7.2seconds. The inspected
  script plugin provides SetRefreshRate but no monotonic GetTime or refresh time
  argument. Do not claim measured wall-clock timing under CPU load.
- Estimated decoded source raster bytes 36,721,216 (~35.0 MiB), not measured peak RAM.
  This excludes engine, source-cache policy, rotated surfaces, fonts/framebuffers.
  The square scene uses 7/16 of the shorter edge, capped at 384 px.
  It is 336 px at 1024x768 and 384 px at 1920x1080. Smaller displays rescale once.

Plymouth password/question/message callbacks remain. Password displays only a
capped bullet count; there is no keyboard handler or secret logging. Animation
pauses while a prompt is active; it does not delay boot or shutdown completion.
No quit callback, cycle-completion wait or end-animation is added.

## Fallbacks and initrd

Main novira.script detects SetRefreshRate. Without it, only phase0 is loaded and
kept static. A separately exported novira-static two-step theme loads one 336 square
approved full composition, including lower silk. It is independent of script.so;
its boot/shutdown UseEndAnimation=false. static.script remains an optional
script-only phase0 diagnostic, not the independent two-step descriptor.

Audited baseline initrd hook derives THEME_NAME from the selected descriptor's
basename and IMAGE_NAME from ImageDir. A stable customos/customos.plymouth alias
pointing to ../novira/novira.plymouth works because both customos and novira folders
are copied; verify both alias and all365mainPNGs in the actual built initrd.
The alias must not be broken when the runtime package stages files. ScriptFile
and ImageDir are absolute novira paths. The static folder is copied only when
that descriptor is selected, unless a separate reviewed hook includes it.
Missing graphics support still falls back to native text/details; a logo cannot
be promised when no usable framebuffer/renderer exists.

## Executed checks and remaining gates

Host5legacy-contract tests PASS3.692s after updating obsolete four-layer/4.8s
assertions; export renderer is a dimension/PNG contract double, not visual proof.
Host3approved tests PASS2.782s: phaseSVGsources differ, crop/cache bounds, initrd
paths, translated Node behavior at1024x768/1920x1080, correct rotation signs,
canonical resampling sources,180callback wrap, prompt pause/masking, message/FSCK
text handling and old-plugin/static phase0 behavior. The Node harness translates
language surface and mocks APIs; it is explicitly not a native Plymouth parser.

NOT RUN here: Linux librsvg export, native script parser, device renderer, actual
VM loop direction/seam/timing, CPU/peakRAM and boot overhead, shutdown media-eject
behavior, password/question/FSCK native display, initrd file completeness and
selected-theme rollback/lifecycle. Root owns those guest/integration operations.
