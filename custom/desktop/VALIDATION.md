# Desktop defaults validation — 2026-12-10

## 2026-12-12 · Nemo desktop template

The primary Desktop Entry lacked a Vietnamese name despite translated action
labels. Preview 1 Live showed “Files”. The lead verified that dev7's staged
template has mode 0755 and the same SHA-256 as the LF source overlay
(`ac51300154e0ac9607ff61b6572f2c9a5ecfdf962d65f837fb29fc3b0e15391c`).

Run `python -m unittest discover -s custom/desktop/tests -p test_sync_nemo.py -v`.
Windows exercised label translation, idempotency, command and action preservation,
home isolation and refusal of unexpected content. POSIX symlink and mode checks
require Linux. On a new ISO verify new desktop launch labels under vi_VN and
English, actual double-click launch, right-click actions, existing user
preservation and that Super+E continues to open Nemo. These VM checks are pending.

## NOVIRA0.1.3 shell wrapper revision — 2026-12-11

Added original NOVIRA/NOVIRA-Dark wrappers importing the actual installed
Cinnamon-Delight/-Dark CSS, plus 40_novira.styles using the inspected upstream
30_caramos.styles schema. Shell default becomes NOVIRA; GTK/window themes stay
upstream. Dark URI is the local NOVIRA dark SVG. Palette is loaded centrally from
branding/brand.json at package build. No upstream themes/assets are copied or
rewritten. Default changes keep user database priority and no preference locks.

Inspected actual baseline CSS copied by master to artifacts/upstream-audit/novira-themes:

- light.css SHA256: 1d07381c9eb9bc69100265e21fed811e926050d99c49bf7430a09c39c9548a76
- dark.css SHA256: b83a48e03043637d7870b5f6ad0cd29d04c03cac82b725fef40ab9af2868c8ac

Both contain #panel, .panelLeft/.panelCenter/.panelRight, grouped-window-list
island rules and round-menu/search overrides. The new wrappers use these actual
selectors to remove floating margins/pill radii and join the bottom taskbar.
Inherited CSS still resolves its own assets at the imported stylesheet location.
Actual St import resolution and visual rendering remain NOT RUN for0.1.3.

Windows py_compile and git diff --check: PASS. Linux eight-test suite, DEB build,
theme selection/light-dark transitions, applet visuals and actual VM performance:
NOT RUN for0.1.3. Master reported the preceding0.1.2 seven-test suite PASS2.285s;
that result does not accept these later CSS changes.

## NOVIRA0.1.2 source revision — 2026-12-11

Source prepared: official NOVIRA package description/maintainer, stable package
identity, native Start favourites and default-panel removal of the vendor help
applet. Existing user overrides and local-only wallpaper URIs are retained.

Read actual sources at config/includes.chroot/etc/dconf/db/local.d/01-caramos-task17-panel,
config/includes.chroot/usr/share/cinnamon/applets/grouped-window-list@cinnamon.org/settings-schema.json,
and artifacts/upstream-audit/runtime-review/{Cinnamenu@json/5.8,caramos-control-center@caramos,caramos-help@caramos}.
Grouped-window-list already defaults to grouping/pinning and Super-number keys;
its settings are applet JSON, not invented global GSettings. Cinnamenu applet
schema/history/search defaults need separate reversible runtime adaptation if
changed. The global remember-recent-files setting remains false.

Windows Python syntax compilation: PASS. Linux seven-test suite (including new
real-rootfs applet metadata and favourite Desktop Entry existence checks):
NOT RUN for0.1.2. DEB build, actual package lifecycle/new-login/UI, user preference
preservation, settings controls, input indicator, shortcuts, Light/Dark visual
acceptance and 2vCPU/4GiB measurements: NOT RUN for this revision. Historical
results below are not a new acceptance claim.

Prepared, **NOT INTEGRATED**. Tests ran as unprivileged builder on existing isolated
Ubuntu24.04 under `/home/builder/customos-desktop-validation/source`; no real
package installed, existing default/user/profile/database modified, or process
restarted. Linux source checked at baseline CaramOS pin0da43bab.

## Source evidence

Read baseline rootfs installed schema XML and compiled schema database. Confirmed
all configured global/keybinding/privacy/Nemo keys exist with their actual types
and accepted ranges. SuperE, D, arrows and AltTab already exist natively; SuperR
extends panel-run-dialog. Relocatable custom shortcut schema is
org.cinnamon.desktop.keybindings.custom-keybinding. Global privacy supports
remember-recent-files=false; actual inherited Cinnamenu5.8/applet.js uses that
setting (lines32,62,89,321). No claims about unrelated apps' private histories.

Installed themes inspected include Cinnamon-Delight and Cinnamon-Delight-Dark.
Existing profile exactly user-db:user/system-db:local and inherited taskbar
instance IDs read from actual upstream configuration. Applet JSON settings are
not mislabeled as global GSettings keys; grouping/pins retain inherited behavior.

## Executed checks

`python3 -m unittest discover -s tests -v`: **6 tests PASS**,2.245s final revision.

- Every key/value parsed through GLib.Variant with its actual baseline schema
  type and Gio.SettingsSchemaKey.range_check, including relocatable shortcuts.
- Real target dconf compile creates a nonempty precompiled database.
- Real DPKG temporary-root install/reinstall/remove/purge and dpkg-divert retain
  original profile, restore newest simulated upstream profile on removal, remove
  own database and preserve no unexpected session commands.
- Abort-install restores original; foreign diversion, custom/symlink profile and
  occupied database refuse instead of taking over configuration.
- Profile ordering is user/customos/local, no locks/skel/user writes and no
  dconf update/systemctl calls in scripts. This static ordering check does not
  establish actual user-overrides/UI behavior in a running desktop.

The builder lacks dconf CLI/library, so exact baseline dconf executable and
libdconf.so.1 were copied READ-ONLY into own validation/runtime folder and run
with that folder as LD_LIBRARY_PATH. No host/guest system packages installed.
Schemas read directly from baseline rootfs. Package build itself supports normal
Linux installed dconf via --dconf; no runtime loader-variable changes are shipped.

`python3 build.py --output ../build/run-2 --dconf <validated-runtime-dconf>`: PASS.
Payload inspected root/root, directories0755, files0644, maintainer scripts0755.
No service/autostart/session launcher, arbitrary user script or Microsoft asset.

Final artifact downloaded and Windows SHA256 independently matched Linux:

`custom/desktop/build/customos-desktop-defaults_0.1.0~dev1_all.deb`

SHA256 `10d3f7c79b113cfe83e40d5a844e922ff9e4754281a1b1814e8991eef617f333`.

| Final Linux source | SHA256 |
|---|---|
| build.py | 8b79a7a7a6e5517c08742b7759eb8ef2f3e1c5bbf37452e942e8f837bff8fd41 |
| data/00-customos-desktop | 1f73a7d3406c90f98751c56659b9e791b36b23f1fe99185a72faee2db0b39d0e |
| tests/test_desktop.py | 66f03bcb3d8243d3a9c31b2d6a5f4f951c342f1a72ccc3e44fcefed250f692c1 |

## Remaining gates

Actual disposable-VM package lifecycle, new-login activation, profile precedence,
user preservation, applet ordering/pinning/tray, original SVG rendering, theme
light/dark appearance, shortcut actions/collisions and privacy behavior remain
**NOT RUN**. Existing explicit user values (including Live skel) correctly outrank
new defaults; root must inspect fresh-user state before claiming changed layout.
No performance, security certification, full localization or license acceptance
is established. Separate group/app/menu recent-history consent is still a gate.

Ubuntu builder at 970c4dc ran the complete desktop suite with CaramOS build/squashfs/usr/share/glib-2.0/schemas and /usr/bin/dconf. 12/12 passed including four Nemo tests. This does not establish graphical or performance acceptance.
