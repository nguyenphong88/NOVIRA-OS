# CustomOS desktop and performance source audit

Date: 2026-12-09. CaramOS pin: `0da43babd28467a667dfd05e55ad8fff3ac862c6`. Source review only. Baseline build/VM acceptance remains required before implementing these changes. No benchmark values or desktop behavior are asserted as measured.

## Native desktop mechanisms already present

| Source actually inspected | Keys / behavior in source | Implication |
|---|---|---|
| `config/includes.chroot/etc/dconf/profile/user` | `user-db:user`, `system-db:local` | Per-user choices can override system defaults; use defaults rather than locking preferences. |
| `config/includes.chroot/etc/dconf/db/local.d/00-caramos-theme` | `org/cinnamon`: `panels-enabled=['1:0:bottom']`, `panels-autohide`, `panels-height`; `org/cinnamon/theme:name`; `org/cinnamon/desktop/interface`: `gtk-theme`, `icon-theme`, `cursor-theme`, `font-name` | Bottom taskbar and consistent theme already have configuration surfaces. |
| `config/includes.chroot/etc/dconf/db/local.d/01-caramos-task17-panel` | `org/cinnamon:enabled-applets`: Cinnamenu left, grouped-window-list center, tray/printer/notifications/calendar/control-center/help/cornerbar right; `group-apps=true`, pinned Firefox/Nemo/App Center/Settings | Reuse current applets. Windows-like phase can move existing grouped list beside Start and apply CustomOS theme without introducing a new taskbar implementation. Runtime pin/unpin/context menu remain to test. |
| `config/includes.chroot/usr/share/glib-2.0/schemas/99_caramos.gschema.override` | `org.nemo.desktop`: computer/home false, trash true, volumes true; `org.nemo.preferences`: hidden false, icon view, `thumbnail-limit=34359738368`; `org.nemo.window-state:side-pane-view='tree'` | Keep Nemo operations; optionally enable This PC through existing computer icon and localized labels after actual Nemo source/runtime inspection. Do not rename virtual locations by inventing filesystem folders. |
| Same gschema override | Cinnamon/GTK theme, font, right-side window buttons, wallpaper; greeter theme; screensaver locking enabled | Branding change spans dconf, compiled schemas and greeter. Defaults overlap; inspect effective values in VM rather than infer from one file. |
| `packages/caramos-ota/usr/share/glib-2.0/schemas/60_caramos-ota.gschema.override` | `org.nemo.preferences:show-image-thumbnails='always'`; `com.linuxmint.report:automonitor-seconds=60`; Mint update welcome disabled | Existing thumbnail policy includes remote locations; Lite can use Nemo's supported settings later. Keep security update behavior. |
| `config/hooks/live/0170-cinnamon-task17-spices.hook.chroot` | Downloads Cinnamenu/weather; installs blur-overview, dynamic wallpaper and Watermark extensions without auto-enabling them; installs Nemo actions; rewrites Cinnamenu icon defaults and panel dconf | Additional blur removal may be unnecessary when extensions are not enabled. Downloads moving upstream archives, so baseline reproducibility needs dependency manifest before release. Overlay must apply after this hook and OTA bootstrap or it may be overwritten. |

No new applet, settings replacement or Nemo fork is justified by this review. Keep Cinnamon/Muffin/Nemo and existing control-center; small GTK/Python settings integration can expose named profiles after baseline. Applet JSON settings are not ordinary GSettings keys: use Cinnamon's existing settings API and validated instance IDs rather than blind writes while Cinnamon is using them.

## Shortcut coverage and gaps

`02-caramos-screenshot-keys` defines relocatable dconf custom0: `flameshot gui` on Super+Shift+S, custom1: `caramos-print-screen` on Print. `03-caramos-clipboard-key` defines custom2: `caramos-clipboard` on Super+V. `99_caramos.gschema.override` includes their `custom-list` under `org.cinnamon.desktop.keybindings` and clears native screenshot bindings under `org.cinnamon.desktop.keybindings.media-keys`.

Same override binds `screensaver` to Ctrl+Alt+L, Super+L and XF86ScreenSaver and clears `looking-glass-keybinding` to resolve the original Super+L debugger conflict. Owning migration: `packages/caramos-ota/usr/lib/python3/dist-packages/caramos_ota_update/migrations/20261120100700_windows_shortcuts/migration.py`. Super-alone search is described there, but has not been exercised.

Super+E/R/D/I, Ctrl+Shift+Esc, Super+arrows, Alt+Tab and F2 require checking installed Cinnamon, Muffin and Nemo schemas and runtime behavior. They may already be native defaults; absence from CaramOS overrides does not prove absence from the desktop. `20261112100000_screenshot_shortcuts/migration.py` enumerates real schema families `org.cinnamon.desktop.keybindings.media-keys`, `.wm`, and `org.cinnamon.muffin.keybindings` for accelerator collision checks.

Fcitx config in `migrations/v1_0_9/configure_fcitx5.py` has `[Hotkey/TriggerKeys]` values `Control+Shift_L` and `Control+Shift_R`, `ModifierOnlyKeyTimeout=500`, `EnumerateWithTriggerKeys=True` and `ActiveByDefault=True`. `20261105120000_keep_lotus_settings/migration.py` documents preserving user input configuration. This is source evidence for Ctrl+Shift, but does not establish absence of toolkit shortcuts being triggered early. Test modifier-only switching and Ctrl+Shift+S/T/N/Esc while focused in GTK, Qt, browser and Craft; confirm no unwanted language switch on three-key combinations. Do not install a second conflicting global handler.

## Lite / Standard implementation path after baseline

Use a small user-session profile controller exposed through Settings. Validate available schema keys and ranges against the installed, pinned Cinnamon/Nemo packages (`gsettings list-schemas`, `list-keys`, `range` and `get`) before writing. The current checkout does not contain sufficient owning Cinnamon global effects schemas to assert exact global animation keys; do not guess `desktop-effects` or similar names.

Existing grouped-window-list schema at `config/includes.chroot/usr/share/cinnamon/applets/grouped-window-list@cinnamon.org/settings-schema.json` explicitly provides:

| Applet key | Current default | Candidate Lite setting |
|---|---|---|
| `launcher-animation-effect` | 3 (Scale), choices None=1/Fade=2/Scale=3 | 1 |
| `show-thumbnails` | true | false |
| `animate-thumbnails` | false | false |
| `enable-hover-peek` | true | false |
| `show-recent` | true | Separate consent/privacy preference; not a performance toggle |

Standard restores a saved prior value or validated distribution default; preserve unrelated user changes. Record only keys controlled by the profile and offer rollback. Global animation/transparency requires inspecting installed Cinnamon settings; Nemo thumbnail policy can use the verified schema key with installed enum validation. Do not restart Cinnamon or rebuild dconf under an open session: upstream deferred-update code documents Cinnamon 6.6 crashes from that operation. Profile changes should use supported session APIs and require next login only where needed.

ZRAM already exists in `packages/caramos-ota/usr/lib/python3/dist-packages/caramos_ota_update/migrations/v1_0_3/enable_zram_default.py`: installs `systemd-zram-generator`, writes `/etc/systemd/zram-generator.conf` with `[zram0]`, `zram-size = ram / 2`, `compression-algorithm = zstd`, `swap-priority = 100`. Verify actual device and kernel algorithm support in VM before changing it. Keep it in both profiles initially; benchmark before adjusting size or compression. Never restart/remove active swap as a casual user-session toggle under memory pressure. No measured gain is claimed.

Optional service reductions require measured process attribution first. Do not disable security updates/firewall, driver services, Fcitx, essential accessibility or logging. Existing weather/dynamic-wallpaper services should be inventoried for enabled state, not assumed running just because installed. Do not transplant Xfce-only optimization migrations into Cinnamon.

## Reproducible benchmark protocol (NOT RUN)

Reference VM: 2 vCPU, 4096 MiB RAM, x86-64, fixed virtual GPU/display (for example 1280x720), fixed disk image/controller; record hypervisor/version, host CPU/RAM/storage, acceleration mode, kernel, ISO SHA256, installed package versions, session X11/Wayland, profile, swap setup and background update state. Keep same VM configuration and source document checksums for every run. VM results must remain labeled VM, never physical hardware acceptance.

1. Test the installed OS separately from live ISO. Fresh reboot, login, wait 5 minutes with no foreground apps; record running services/processes and whether update/indexing jobs are active. Do not stop security services to improve results. Use the same network condition and profile order, three rebooted repetitions per profile.
2. Sample every second for 120 seconds at idle, using `/proc/meminfo` (`MemTotal`, `MemFree`, `MemAvailable`, `Cached`, `SReclaimable`, `Shmem`, `SwapTotal`, `SwapFree`) and `/proc/stat` cumulative CPU counters. Log monotonic timestamp. Compute memory pressure proxy as MemTotal minus MemAvailable; report MemAvailable explicitly. Define idle target as that proxy below 1 GiB, alongside other memory fields, to avoid confusing free memory/cache with used memory.
3. CPU: calculate aggregate non-idle percentage from deltas of first eight `/proc/stat` CPU counters; idle plus iowait is idle for this metric, report iowait separately. Exclude guest/guest_nice from a second addition because already counted in user/nice. Record `vmstat 1` or equivalent for runnable queue, si/so, and wait; report median and p95 with exact collection window.
4. Record `swapon --show --bytes`, `zramctl --output-all --bytes`, `/sys/block/zram0/mm_stat`, `/sys/block/zram0/comp_algorithm` and pressure-stall memory/CPU/I/O where supported before/after each workload. Record logical ZRAM data, compressed data and actual allocated memory separately; logical swap size is not RAM allocation.
5. Fixed workload: Firefox with the same three local test pages, then WordCraft DOCX, GridCraft XLSX and DeckCraft PPTX fixture copies (one app at a time and browser plus one Craft app concurrently). Record versions, launch-to-usable time, open/save correctness, peak MemTotal-MemAvailable, p95 CPU, swap-in/out and unresponsiveness/OOM. Include Vietnamese editing and export, without touching originals. Run PdfCraft and PhotoCraft compatibility/resource checks separately. If a Linux Craft binary is unavailable, mark its row BLOCKED rather than substitute a Windows host result.
6. Interaction checks during load: Start search, Nemo browsing a fixed folder, Alt+Tab, window tiling and Vietnamese input. Document actions/timing and freezes. Repeat after changing profiles and after reboot to verify persistence and rollback. Keep raw CSV/JSON and logs under artifacts with timestamp/config manifest; target success is empirical, not guaranteed by settings.

No benchmark PASS, sub-1-GiB claim or hardware acceptance is assigned until this protocol executes.
