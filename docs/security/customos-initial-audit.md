# CustomOS initial security and Vietnamese input audit

Date: 2026-12-09 (Asia/Saigon). Source-only review of CaramOS commit `0da43babd28467a667dfd05e55ad8fff3ac862c6`. No Linux build, VM boot, input, token, or update execution was performed by this audit. Baseline CaramOS must build and boot before deep customization.

## Update trust and overwrite risks

| Area | Actual owning source | Finding |
|---|---|---|
| Distribution package feed | `packages/caramos-ota/etc/apt/sources.list.d/caramos-ppa.sources` | HTTPS Launchpad PPA `vietnamlinuxfamily/caram-os`, suite noble, signed by `/usr/share/keyrings/caramos-archive-keyring.gpg`. It is an upstream channel, not a CustomOS channel. |
| Feed check | `packages/caramos-ota/usr/lib/python3/dist-packages/caramos_ota/repo.py`, `apt.py`, `constants.py` | Checks for CaramOS key/feed and refreshes it. Constants retain upstream package identity and paths. |
| Automatic execution | `packages/caramos-ota/lib/systemd/system/caramos-ota-check.timer`, `caramos-ota-check.service`, `caramos-ota-auto-update.service`; Python `caramos_ota/auto_update.py` | Daily and post-boot check; success starts root auto-upgrade. Automatic update is enabled when config is absent/unreadable. Upgrade can modify users' home settings. Turning off its UI switch alone is not channel isolation. |
| App Center binary feed | Python `caramos_ota/app_center.py` | GitHub `VN-Linux-Family/CaramOS-app-center/releases/latest/download/latest.json`; detached GPG verification using `/usr/share/caramos-ota/keys/caramos-app-center-release.gpg`, manifest field validation, SHA256 check and version comparison before apt installation. Root daily check can replace a customized App Center with a newer upstream package independently of custom catalog overlays. Signature failure skips this updater. Key fingerprints/revocation/rotation still need verification on Linux. |
| Migrations | `caramos_ota_update/migrations/20260715090258_install_control_center/migration.py`, `20260803120000_apply_three_dock_taskbar/migration.py` | Writes system dconf, applets/theme and per-user panel settings. Existing backup/deferred mechanisms improve upstream behavior but do not establish preservation of future CustomOS changes. |
| Other online endpoints | Python `caramos_ota/notices.py`, `stats.py`; `caramos_daily_wallpaper/core.py` | Notices: `/api/thong-bao`; activity POST: `/api/active`; wallpapers: `/wallpapers/photos.json` on caramos.vietnamlinuxfamily.net. CustomOS must make explicit product/privacy choices rather than retain misleading upstream attribution or telemetry. |

CustomOS RC is BLOCKED on tested isolation of distribution-specific updates. Proposed implementation after baseline: own separately named configuration/branding packages; retain Mint/Ubuntu security sources; remove or redirect only the upstream distribution feed and its automatic migration/App Center replacement paths in the CustomOS image; provide a local, signed-package/manual update policy until a dedicated channel exists. Do not disable all APT updates. Test apt upgrade plus explicit upstream OTA attempts in a disposable installed VM, verifying branding/catalog/panel/input remain owned by CustomOS. Include rollback package set, VM snapshot, package/version manifest and configuration backup. Do not alter upstream baseline for this purpose.

## Additional security issue requiring a product decision

`packages/caramos-ota/usr/lib/python3/dist-packages/caramos_ota_update/autologin_keyring.py` explicitly creates an empty-password, unencrypted keyring for a LightDM automatic login, and moves existing password-protected default/login keyring files to `locked-by-password`. `deferred.py` calls it during deferred login work. This should not silently become a CustomOS security default. Audit installer autologin choices and preserve encrypted keyring behavior before RC; explain the security tradeoff if passwordless login is offered. This is a code finding, not a reproduced host/VM behavior.

## Vietnamese support present in source

- `config/hooks/live/0150-fcitx5-lotus.hook.chroot` installs Lotus using an amd64-only APT source `https://fcitx5-lotus.pages.dev/apt/<codename>`, with `signed-by=/etc/apt/keyrings/fcitx5-lotus.gpg`; the key is downloaded from the same HTTPS origin. Independently pin/verify its fingerprint and package versions for a reproducible release. No remote script is piped into a shell in this hook.
- The hook installs GTK 2/3/4 and Qt 5/6 input frontends, fcitx5-config-qt and im-config with no recommends. New accounts receive keyboard-us + lotus, Telex, Preedit and Unicode defaults. It exports GTK/QT/SDL input variables and XMODIFIERS. Hook additionally sets `GLFW_IM_MODULE=ibus`; do not assume that covers a Rust/native Craft UI.
- It disables conflicting IBus autostart entries and provides Fcitx and helper autostarts. The helper only fills missing user defaults, retaining settings such as VNI. `caramos_ota_update/migrations/20261105120000_keep_lotus_settings/migration.py` documents the earlier per-login settings reset and its fix.
- `config/includes.chroot/etc/default/locale` selects `vi_VN.UTF-8`, `LANGUAGE=vi_VN:vi`. Hook `0100-caramos-setup.hook.chroot` generates and checks the locale, leaves LC_ALL unset, and sets `/etc/localtime` and `/etc/timezone` to `Asia/Ho_Chi_Minh`.
- That hook downloads Be Vietnam Pro from an unpinned master archive, copies TTFs only; review retaining font license notices. `config/packages.txt` includes Carlito. Neither a complete font license inventory nor Vietnamese glyph/runtime checks is complete.
- No Ctrl+Shift input shortcut acceptance is established by this review. Need inspect active Fcitx hotkeys and Cinnamon conflicts in the installed VM.

Required runtime matrix: fresh live session and installed new user, Telex and VNI, English/Vietnamese toggle, persistence after reboot, combining characters and Unicode save/reopen in GTK, Qt, Cinnamon/Nemo, browser, and each priority Craft app. Test each app's actual input toolkit; Wine matrix is deferred. All are NOT RUN.

## License and supply-chain gates

Root `LICENSE` is GNU GPL v3. `packages/caramos-ota/debian/copyright` declares GPL-3+ including the derived Cinnamon-Delight-Dark theme with upstream attribution. This does not license every bundled asset/package automatically. Preserve notices and corresponding source obligations; inventory icons, cursors, fonts, themes, firmware and optional proprietary applications separately before release.

`0100-caramos-setup.hook.chroot` downloads Tela icons from moving master and executes `./install.sh` within the build chroot without content pin/hash verification. Bibata is versioned 2.0.6 but no checksum verification is present in that hook. Be Vietnam Pro uses moving master. It also preseeds acceptance of Microsoft core-font EULA; this is not evidence fonts are bundled by default, and does not justify Microsoft asset reuse. A reviewed immutable dependency manifest is needed after an unchanged baseline attempt. No release compliance or artifact integrity PASS is assigned here.

## Future module boundaries

Wine remains optional and unimplemented for v0.1: separate user-owned prefixes, explicit EXE/MSI launch, no root Wine, Wine is not a security sandbox, per-application compatibility evidence. Do not delay the first ISO for it.

USB token work remains documentation-only for v0.1: PCSC/CCID detection, OpenSC/PKCS#11 support and vendor middleware must be verified against actual devices and services later. Never initialize/reset/update firmware, store PIN/export private keys or sign real data without explicit user authorization. No claim of provider compatibility is made.
