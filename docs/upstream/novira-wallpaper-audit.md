# NOVIRA wallpaper source audit

Scope: static inspection of the pinned Windows checkout and existing CustomOS adapters on 2026-12-11. No VM, network-capture or newly built package acceptance is claimed by this report. Owner requests a few simple bundled static defaults; live wallpaper belongs to a later optional App Center application.

## Findings

**Not all CaramOS wallpapers point to a server.** Three separate paths exist:

1. `config/includes.chroot/usr/share/backgrounds/caramos/` contains local image assets. `config/includes.chroot/usr/bin/caramos-theme-apply` writes `file:///usr/share/backgrounds/caramos/default.png` to both Cinnamon and GNOME background keys at first login. These paths do not require a wallpaper server.
2. `packages/caramos-ota/usr/lib/python3/dist-packages/caramos_ota_update/migrations/20260804223346_change_default_wallpaper/migration.py` copies five bundled JPG payloads (Paper Dawn, Indigo Night, Sage Mist, Terracotta Cutout, Glass Aurora) into `/usr/share/backgrounds/caramos`, makes Sage Mist the default, and creates `/usr/share/cinnamon-background-properties/caramos.xml`. It also modifies the collection label in Cinnamon's `cs_backgrounds.py`. This is a local collection, not a remote image feed. The migration can change open-session defaults; do not replay it for NOVIRA.
3. The optional daily-photo component does use a remote service. `packages/caramos-ota/usr/lib/python3/dist-packages/caramos_daily_wallpaper/core.py` defines `LIST_URL=https://caramos.vietnamlinuxfamily.net/wallpapers/photos.json`; allowed photo hosts are that host, `upload.wikimedia.org` and `thumb.wikimedia.org`. The packaged `usr/share/caramos-ota/daily-wallpaper/photos.json` includes CaramOS-hosted photo URLs with source/author/license/hash metadata. Cached and packaged manifests are fallback lists, not a guarantee all actual photo bytes are available offline. A hash matching a remotely supplied manifest is an integrity check against that manifest, not independent authentication of the manifest publisher.

## Daily network and settings entrypoints

- `packages/caramos-ota/usr/lib/systemd/user/caramos-daily-wallpaper.timer`: startup after 2 minutes, daily at 00:05, randomized delay up to 20 minutes, persistent, excluded from Casper Live sessions.
- Matching `caramos-daily-wallpaper.service` launches `/usr/bin/caramos-daily-wallpaper`, oneshot, up to 10 minutes. Thus a Live-only network test cannot establish installed-session behavior.
- `packages/caramos-ota/usr/lib/python3/dist-packages/caramos_daily_wallpaper/cli.py::run` registers `~/.local/share/caramos/wallpapers/Việt Nam mỗi ngày` in `~/.config/cinnamon/backgrounds/user-folders.lst`, then fetches a daily image even when the user has not selected the daily folder as the active wallpaper. Changing the user's visible background requires following that folder or its slideshow. Choosing another background stops automatic display changes; it does not by itself suppress the periodic fetch. Removing the registered folder stops future runs after registration state exists.
- State/cache: `~/.local/state/caramos/daily-wallpaper.json`, `~/.cache/caramos/daily-wallpaper/photos.json`. Never delete personal downloads or edit these files merely to hide the default collection.
- `.../migrations/20261117100200_daily_wallpaper/migration.py` reloads user managers and starts the timer for open desktop users. Blocking only the timer at image-build time without blocking this migration would be incomplete.
- `packages/caramos-ota/usr/share/caramos-ota/applets/caramos-control-center@caramos/applet.js`: constants `LIGHT_DEFAULT_WALLPAPERS`, `DARK_DEFAULT_WALLPAPER`, `planWallpaperSwitch`, `_scheduleWallpaperForMode`, `_applyWallpaperForMode`. Light/dark mode changes can switch a recognized CaramOS local default to Indigo Night and remember the former selection. These paths are local and guarded for custom wallpapers/slideshows; NOVIRA custom paths are not in the recognized light-default list. Audit the actual staged applet before changing/removing it. No claim that all applet behavior is isolated by the OTA command wrappers.

## Existing project protections

- `custom/update-isolation/build.py` already diverts `/usr/bin/caramos-daily-wallpaper` to a passive wrapper, retains the original with `.customos-upstream`, and installs `ConditionPathExists=!/usr/share/customos-update-isolation/active` drop-ins for both the daily timer and service. It also blocks CaramOS OTA entrypoints and pins `caramos-ota`/`caramos-app-center`; Mint/Ubuntu security updates remain available. Do not add an unrelated global network block.
- `custom/update-isolation/cinnamon_adapter.py` permits only password/lunar-calendar/tray-order restoration; wallpaper/taskbar restoration is excluded. This prevents the DPKG helper restoring those upstream defaults. Existing Linux validation is documented in `custom/update-isolation/VALIDATION.md`; revalidation in the final NOVIRA ISO is still needed.
- `custom/branding/build_runtime.py` uses a checked reversible diversion to remove only the first-login wallpaper writes from `caramos-theme-apply`, keeping its other first-login work. See runtime0.1.3 evidence in `custom/branding/RUNTIME-VALIDATION.md`. It separately adapts the greeter to the bundled runtime wallpaper.
- `custom/desktop/data/00-customos-desktop` provides `file:///usr/share/customos/branding/wallpaper.svg` defaults in both Cinnamon and GNOME schemas, including GNOME's dark key. Dconf user preferences remain higher priority; no preference lock is installed. `custom/branding/generate.py` and `runtime_assets.py` already generate local wallpapers.

## Recommended minimal extension

1. Extend the existing branding package to generate a small original NOVIRA collection (navy, cyan, light neutral), with SVG source and local runtime PNG output. Install a new package-owned `/usr/share/cinnamon-background-properties/novira.xml`; each image path must be local. Record source/license and include no remote image dependencies or live-wallpaper daemon.
2. Keep local wallpaper identity in the centralized brand data/asset manifest. Use the default only for fresh profiles, the greeter and installer; retain explicit user-selected wallpaper and slideshow settings. Do not blanket-reset dconf, delete users' daily-photo caches, or replace arbitrary personal wallpaper with NOVIRA.
3. Retain and verify the daily timer/service and CLI protections already present. Do not purge all `caramos-ota` files or remove local historical artwork indiscriminately. For cleaner fresh-install UI, a checked reversible adapter may hide only the package-owned CaramOS collection XML, after confirming its actual staged ownership/content; do not edit personal `user-folders.lst` or upstream `cs_backgrounds.py` without a proven need.
4. If retaining the upstream Control Center, adapt only its checked local default URI constants to NOVIRA equivalents and verify light/dark round trips preserve custom selections. If replacing the panel applet with stock Cinnamon components, verify network/audio/battery/accessibility coverage first. The source audit alone does not justify removing functioning controls.
5. A future optional App Center live-wallpaper package must have separate lifecycle, explicit opt-in and tested resource usage. It is not needed for NOVIRA boot, login, settings or static wallpaper selection.

## Acceptance ledger

All following checks are **NOT RUN** for the new NOVIRA assets/package:

- Fresh installed user offline: three local backgrounds listed/selectable; login/lock/desktop usable with no CaramOS wallpaper endpoint.
- Installed system user timer/service cannot start while isolation policy is active; direct public CLI remains passive. Do not infer this from Casper's own exclusion.
- Light/dark toggles and first login keep a chosen personal image/slideshow unchanged; pristine NOVIRA defaults use only bundled assets.
- Package install/upgrade/remove restores only package-owned diversions and collection files without losing personal files or silently re-enabling remote downloads mid-session.
- Controlled network observation through an installed-session timer window shows no wallpaper manifest/photo request. Do not call an offline/no-NIC VM test proof of absent attempted requests.
- 2 vCPU / 4 GiB VM: compare actual idle resources and login time with the same workload; no static wallpaper daemon; physical hardware remains NOT RUN.
