# NOVIRA native desktop defaults

The Preview 6 candidate is 0.1.8~dev1. With NOVIRA_UHD_DIR set, the package registers the same pinned images in Cinnamon and GNOME. It diverts five inherited launchers and the CaramOS wallpaper index, keeping their files available for removal rollback. It does not uninstall the lab software. Nemo defaults to double-click, Trash and confirmation for permanent deletion. The offline sync_nemo.py step also seeds monitor 0 for new users. Never run it on a personal home directory.
See ../../docs/compatibility/novira-preview1.md for the actual scope of QA.
The existing package
name and /usr/share/customos paths stay stable to preserve upgrade compatibility.
The official product is NOVIRA, a project by Dong Duong Tech.

## Local UHD build and appearance

For the internal test build, copy the eight approved PNG files from
`artifacts/novira-landscapes/UHD` to the Linux build guest, then
`export NOVIRA_UHD_DIR=/absolute/path/to/UHD` before **both** branding
and desktop builds. Build fresh package roots, bump the branding version and
verify the ISO pins before integration. Desktop checks the eight hashes in
`landscapes.sha256` and stages the Vietnam collection. Hạ Long is the new
default, Hội An the GNOME dark URI. Cinnamon retains its separate wallpaper
choice. Branding keeps two private legacy SVGs for saved URIs and omits the
old picker. Without the variable, both builds retain the geometric fallback.
Never publish the local images without rights review.

Open System Settings → NOVIRA Appearance (Cài đặt hệ thống → Giao diện NOVIRA) for light or dark
shell, GTK, icon, window and color-scheme settings. Personal backgrounds
are untouched. Full theme controls remain in Cinnamon Settings. Test
theme synchronization, GTK and desktop rendering in the guest before release.

## New-user Nemo shortcut for the next preview

Run `python3 custom/desktop/sync_nemo.py --rootfs "$WORK_DIR/squashfs"` only
on the staged ISO root. The helper accepts the reviewed executable
`etc/skel/Desktop/nemo.desktop` or its exact localized result. It supplies
“Tệp” in Vietnamese and “File Explorer” in English while retaining Nemo's
actions, file associations, other locales and upstream launch command.
Existing home directories and global Nemo application entries are out of scope.
To revert before repacking, restore the original executable from the clean
upstream overlay in a new staging tree and omit the helper.

## Earlier package changes

0.1.3 adds original NOVIRA and NOVIRA-Dark Cinnamon shell wrappers importing the
installed Cinnamon-Delight light/dark CSS. The panel becomes a joined rectangular
taskbar; Start/menu/search edges are square or lightly rounded. Native GTK/window
decorations, applet behavior and upstream assets remain in place. The package's
40_novira.styles exposes both modes in existing Cinnamon Themes/Control Center.
Colors are read at package build time from central custom/branding/brand.json.
No network theme or Microsoft artwork is used. Import resolution and visual
changes still need actual Cinnamon VM QA.

The Windows-10-inspired desktop is a v0.1 release gate: a bottom taskbar with
Start on the left, pinned/grouped applications, tray and input indicator,
clock/calendar, sound/network/battery controls and Show Desktop. The existing
Cinnamenu supplies search, app categories, favourites and session actions; Nemo
supplies file management, Computer, Trash and mounted devices. These capabilities
still require actual UI acceptance; package compilation is not that evidence.

0.1.6 puts Nemo first in favourites and adds GNOME System Monitor, keeps
the Nemo tree sidebar and shows Network alongside Computer, Trash and volumes.
Super opens Cinnamenu with an application list and left-side favourites.
The runtime branding build uses `start_menu.py` to set schema defaults for
both pinned versions, without writing per-user JSON. Existing user settings
take priority. Web search is off by default. The 5.8 adapter skips catalog
suggestions even for existing profiles so hidden apps cannot resurface via
the separate store cache. Installed applications retain their search aliases.
Check both fresh and existing profiles, keyboard navigation and light/dark
contrast in a Cinnamon session before acceptance.

0.1.2 removes the vendor Feedback & Help applet from the default panel and adds
Start favourites for the browser, Nemo, App Center and native Settings. It does
not remove any installed applet, reset existing users' panels or delete their
preferences. The retained CaramOS control-center applet exposes existing native
network, volume and battery/power controls; its inspected source does not fetch
vendor wallpaper or ads. Its explicit captive-portal action uses NetworkManager's
existing connectivity endpoint. The separate help applet starts a vendor request
refresh after login and periodically, which is why it is not a NOVIRA default.

All wallpaper URIs in this database are local package paths. There is no network
wallpaper downloader, live-wallpaper service or custom desktop daemon here.
System-wide upstream wallpaper isolation and the local asset collection belong
to the branding/update-isolation packages and require separate integration tests.
Personal wallpaper overrides retain priority. Optional live wallpapers are
future App Center work.

Version0.1.1 adds GNOME background/dark-URI defaults alongside Cinnamon after an
actual Live test identified the effective renderer preference. See branding's
RUNTIME-VALIDATION.md for the new build/hash and actual schema/lifecycle tests;
the older validation below describes0.1.0 history. No user DB is rewritten.

Uses existing
Cinnamon/Muffin/Nemo and inherited applets; no new desktop shell or daemon.
Original artwork comes from the central customos-branding package. Existing
Cinnamon-Delight light and Cinnamon-Delight-Dark remain selectable in Settings
alongside the NOVIRA shell wrappers.

The bottom40px panel places the existing Cinnamenu0 and grouped-window-list1 next
to each other on the left, retaining all inherited instance IDs/right applets.
Existing grouped-window-list defaults/backend retain pin/unpin/grouping behavior;
this package does not invent dconf keys for its separate JSON settings. Tray,
calendar, printer/control/cornerbar applets are preserved. The vendor help applet
is omitted in0.1.2; existing sessions are not forcibly migrated.

Real pinned schemas provide SuperE/D/L, AltTab, Superarrows; SuperR adds Run with
AltF2 retained, SuperI uses named customos-settings, CtrlShiftEscape uses named
customos-system-monitor. Existing custom0..2 screenshot/clipboard defaults remain
in custom-list. SuperShiftS continues inherited custom0. F2 belongs to Nemo and
input hotkeys stay Fcitx/Lotus's; no additional global handler is installed.

Global Cinnamon remember-recent-files defaults false. It controls supporting
applications, not every program's private history or existing recent files; no
history is erased. Menu/applet-specific history and opt-in consent UI remain
integration gates. Computer and Trash icons use existing Nemo virtual locations.

## Activation and rollback

Build on Linux with dconf CLI: `python3 build.py --output build/run-1`.
Only a new package-owned dconf database is precompiled at build time. No global
`dconf update`, schema rewrite, user configuration writes, session restart or locks.

Optional distro-specific integration diverts the exact baseline profile
`/etc/dconf/profile/user` (user-db:user then system-db:local), retains it as
user.customos-upstream, and installs user/customos/local order. Personal settings
remain first priority. A customized/missing/symlink profile, existing backup or
foreign diversion aborts instead of silently discarding policy. No DCONF_PROFILE
environment override is changed. Rollback removes package database and restores
retained upstream profile; new login is required both ways. Already-open sessions
can cache the previous profile. Root/admin manual changes remain possible.

Install/upgrade/remove and profile precedence require real disposable-VM testing
before release. Default-only deployment preserves existing users' explicit panel,
wallpaper and custom-list overrides; it does not migrate those automatically.
This limits visual changes on preconfigured Live users: integration must inspect
actual skel/user defaults, never overwrite a running user's settings silently.

Schema/range validation and package tests are described in VALIDATION.md. Theme,
wallpaper SVG rendering, applet migration, shortcut collisions, recent-item
consent, actual user override and installed/Live UI checks remain NOT RUN until
performed by root integration. Existing theme/license inventory remains required.
