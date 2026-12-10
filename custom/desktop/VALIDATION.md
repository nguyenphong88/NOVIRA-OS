# Desktop defaults validation — 2026-12-10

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
