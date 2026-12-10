# Native desktop defaults

Version0.1.1 adds GNOME background/dark-URI defaults alongside Cinnamon after an
actual Live test identified the effective renderer preference. See branding's
RUNTIME-VALIDATION.md for the new build/hash and actual schema/lifecycle tests;
the older validation below describes0.1.0 history. No user DB is rewritten.

Prepared source, not integrated or accepted in a CustomOS ISO. Uses existing
Cinnamon/Muffin/Nemo and inherited applets; no new desktop shell, daemon or theme.
Original artwork comes from the central customos-branding package. Existing
Cinnamon-Delight light and Cinnamon-Delight-Dark remain selectable in Settings.

The bottom40px panel places the existing Cinnamenu0 and grouped-window-list1 next
to each other on the left, retaining all inherited instance IDs/right applets.
Existing grouped-window-list defaults/backend retain pin/unpin/grouping behavior;
this package does not invent dconf keys for its separate JSON settings. Tray,
calendar, printer/control/help/cornerbar applets are preserved. Those upstream
help/control surfaces still need branding/endpoint review by integration.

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
