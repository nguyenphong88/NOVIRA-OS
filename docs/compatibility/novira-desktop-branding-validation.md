# NOVIRA desktop and identity implementation

This is source/package validation, not NOVIRA ISO or desktop visual acceptance.
Native tests/builds ran in the isolated Ubuntu24.04 builder against the pinned
CaramOS rootfs and App Center submodule. Windows host components were not installed.

| Check | Actual result |
|---|---|
| Desktop0.1.3 schemas/ranges, applet/Desktop Entry existence, DPKG lifecycle, actual theme import selectors/style links | 8 Linux tests PASS2.350s |
| Branding/runtime/label/provenance/assets/Plymouth source suite | 49 discovered,43PASS/6NodeSKIPPED,138.958s |
| Desktop adapter tests after Node installed in builder | All7 Linux PASS11.266s, including the six skipped above |
| App Center schema1/2 and NOVIRA policy/foundation | All21 Linux PASS7.480s |
| Corrected Light/Dark/monochrome exports and native librsvg full lockup | All3 Linux PASS28.751s |
| First-login shell/Computer writer regression on actual baseline | 1 Linux PASS10.760s |
| Debian package builds | Six candidate DEBs built; host/guest SHA256 independently matched |
| Plymouth source layers | Actual librsvg/Cairo PNG export succeeded; animated/static candidates exported separately |
| Cinnamon CSS load, taskbar/menu interactions, Light/Dark switch, personal preferences in VM | NOT RUN for NOVIRA packages |
| Plymouth parser/playback/prompt/fallback/boot impact at target resolutions | NOT RUN |
| New NOVIRA ISO build/install/reboot | NOT RUN |

Local evidence is in artifacts/novira-packages (ignored): logs, six DEBs,
SHA256SUMS.builder and plymouth-candidate. The rendered full mark is in
artifacts/qa/novira-complete-mark-linux.png. These artifacts are not public releases.

Candidate versions: branding/slideshow0.1.1~dev1, desktop0.1.3~dev1,
runtime0.1.6~dev1, Live0.1.3~dev1, App Center UI0.1.2~dev1.
Runtime0.1.5 was superseded before integration: inherited first-login script still
forced Cinnamon-Delight and hid Computer. Runtime0.1.6 removes those two writes,
keeps the checked first-login marker and other inherited behavior, and relies on
desktop defaults for these preferences. Neither version has been installed into
the dev5 QA target; that exact ISO remains frozen for baseline regression testing.

NOVIRA and NOVIRA-Dark shell wrappers import the existing Cinnamon-Delight themes.
Original overrides join the bottom panel, remove island/pill gaps and reduce menu
corner radii. GTK/window themes remain upstream. Existing user settings retain
priority. Cinnamenu history writing/search respects its existing privacy switch;
stored history is not erased. Control Center retains its personal/slideshow guards.

Three original wallpaper variants and a local XML collection need no remote server.
CaramOS also contains bundled local wallpapers; only its daily-photo mechanism
depends on the upstream list endpoint. Existing update-isolation policy blocks
that fetch mechanism. Installed-session network/timer acceptance remains NOT RUN.

Detailed drum paths trace the preserved Commons engraving with hashes/provenance;
small icons use a documented14-ray/concentric-ring reduction. This is not a claim
of complete archaeological reconstruction. Supplied raster concepts stay local.
Plymouth candidate requests25refreshes/s and120callbacks per clockwise loop from
one raster master. The4.8second duration is nominal until measured under load.
No boot-completion wait or forced animation cycle is introduced. Candidate themes
are not selected by the runtime package; its static two-step theme remains the
safe default pending VM animation validation.
