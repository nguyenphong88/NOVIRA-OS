# Baseline downloaded runtime code review

Date: 2026-12-09, Asia/Saigon. Review target: completed baseline rootfs `/home/builder/src/CaramOS/build/squashfs` inside the isolated project build VM, accessed read-only over SSH localhost:58222. CaramOS source pin: `0da43babd28467a667dfd05e55ad8fff3ac862c6`. Review performed after the master reported baseline build completion; guest manifest time `2026-12-09T11:17:18.953960+00:00` (18:17:18 local).

This is a bounded static review before first offline Live boot, not full security certification, malware clearance, dynamic network audit or acceptance of CustomOS. No applet, action, remote script, physical disk operation or document was executed by this review. No guest/source modifications were made. File transfer/hash verification is completed; the earlier quota-blocked attempt alone was not considered evidence.

## Snapshot and integrity evidence

Ignored evidence under `artifacts/upstream-audit/runtime-review/` contains actual copies of Cinnamenu, weather, CaramOS control-center/help/printer applets, installed extensions, Nemo actions, system panel dconf and user skeleton .config. `guest-manifest.json` records relative guest path, bytes and SHA256. `snapshot-verification.json` confirms **709 files checked, zero mismatches** between copies and a subsequent read of the stable completed rootfs. This verifies the reviewed snapshot, not equivalence to a separately re-extracted ISO filesystem. The master must preserve ISO checksum/build provenance and repeat if rootfs changes.

Selected SHA256 anchors:

| Guest relative file | SHA256 |
|---|---|
| `usr/share/cinnamon/applets/Cinnamenu@json/5.8/applet.js` | `1b046eb9b84b757b2b1cc84d55dafdbbab0fa8ead86439595624351b74e545b4` |
| `usr/share/cinnamon/applets/Cinnamenu@json/5.8/caramosSearch.js` | `86b9eb979d007a921f3774f958336c4fc4dddfafb9f8a789c904b0d3ed8390ba` |
| `usr/share/cinnamon/applets/caramos-help@caramos/applet.js` | `1730f617b2ef1eac7508a1b0318a97e33616b662dcd94459210f7c2d0cf06340` |
| `usr/share/nemo/actions/copy-path-to-clipboard@claudiux.nemo_action` | `422c9beec486e9bc5ccbbe4b9db784b440cf426d42383efc6b46cc94d46a7d9b` |
| `etc/dconf/db/local.d/01-caramos-task17-panel` | `a1a0f70d00e3dffc9c35a8c5af91513c2adabc4424e87bff3ed67148106ba987` |

Guest DPKG status reports Cinnamon `6.6.4+zena`. Cinnamenu is multiversion, metadata version 5.7, with 4.0 and 5.8 source directories. Review concentrates on 5.8 as the matching latest implementation below installed Cinnamon version; actual loader selection/logs still require runtime confirmation.

## What can start by default

Actual panel dconf enables Cinnamenu, grouped-window-list, systray, caramos-printers, notifications, calendar, caramos-control-center, caramos-help and cornerbar. Weather is installed but absent from this enabled list. Actual panel pinned list is `mintinstall.desktop`, `cinnamon-settings.desktop`, different from initial source overlay due to baseline migrations; customization must derive from built state as well as original config.

Installed extensions found are Blur Overview 2.0.0 and Cinnamon Dynamic Wallpaper 2.4. Owning Cinnamon XML `org.cinnamon.gschema.xml` defines `enabled-extensions` default `[]`; no enabling override or skeleton entry was found in inspected config. This is configuration evidence, not observation of loaded extensions. Watermark was not present in final copied extension directory despite an install attempt in build hook.

Autostart inventory includes App Center --first-run, Driver Check --autostart, OTA notifier --autostart, theme apply, Lotus, CaramOS lab session, plus Mint update/report and desktop services. Listing an autostart entry does not establish that OnlyShowIn/conditions permit it or that its helper ran; helper chains outside copied applets need separate audit. An offline boot should use an isolated VM without writable host shares/passthrough and dummy users/data, under the master's VM configuration.

## Cinnamenu findings

`5.8/settings-schema.json`: web-suggestions=false, browser history search=false, browser bookmarks search=false. Web search option defaults 1 (Google): `applet.js` creates xdg-open argv only when a web result is activated. `suggestions.js` has DuckDuckGo HTTPS JSON requests for typed query when suggestions are enabled; a Google HTTP branch exists but `GOOGLE=false`. No downloaded response evaluation or download-and-shell execution was found in these reviewed paths. These defaults must be checked in runtime effective settings before enabling network.

Browser helpers inspect local browser profile/bookmark/history data when enabled; prefix search can invoke bookmark/history paths even if general toggles are off. `caramosSearch.js` reads local App Center catalog and cached alternatives JSON, ranks Vietnamese-folded query results and passes a `caramos-app://install/...` URI as an argv to App Center upon activation. It does not itself install a package or execute catalog command text. The downstream URI/catalog backend remains separately audited.

`applet.js` calculator rewrites identifiers to Math-prefixed strings and calls `eval?.` in strict mode. This is execution of transformed typed input inside the desktop process. Identifier rewriting is not a demonstrated security boundary. No exploit or remote execution was reproduced here; for CustomOS, use a constrained arithmetic parser/disable this provider after baseline and test malicious/oversized input. Do not paste untrusted test payloads into a live desktop without containment.

`rar.sh` invokes `pkexec env DISPLAY=... XAUTHORITY=...` with argv for the menu's explicit Run as root path. This is user-action privilege escalation, not automatic boot execution. Reassess exposing it for the target novice-user product; preserve polkit authentication. `search.py` scans local selected/home paths and launches selected items through Gio on user action. Recent-items category defaults true and home-folder category true, so recent-use consent/privacy requirements are not satisfied merely because browser-history search is disabled.

## CaramOS enabled applets

- Printer applet subscribes to local CUPS D-Bus and runs fixed argv `/usr/bin/lpstat -o`; opens caramos-print-queue on click. No remote installer path was found in the applet itself.
- Help applet reads `$XDG_STATE_HOME/caramos-help/requests.json` (fallback ~/.local/state), accepts HTTPS request links, and schedules `caramos-help --refresh` 60 seconds after login then every 30 minutes **only when stored requests exist**. Actual submission/refresh helper is outside this copied applet; do not claim help is fully offline or certify its networking from this review.
- Control-center source uses fixed-command allowlist and argv helpers for system operations, local NM/CUPS/brightness/settings integrations. Explicit captive-portal activation may open `http://nmcheck.gnome.org/`. It writes user theme/accent configuration. This limited inspection did not find automatic remote response execution; all helper authorization paths were not audited.

All these run with desktop user privileges, which include that user's files/settings; applets are not sandboxes. Guest paths in reviewed code are not authorization to access Windows host data. No assumption of host sharing or physical device isolation is inferred solely from source.

## Optional weather/extensions

Weather's bundled 3.8 implementation has multiple HTTPS forecast providers plus geolocation services; these require user privacy consideration if enabled. It is not enabled by inspected default panel. The large bundled file was searched around network/process paths, not line-by-line certified.

Dynamic Wallpaper code has HTTP IP-location providers (`get.geojs.io`, `ip-api.com`, `ipwho.is`), starts local Python loop and offers polkit operations to change LightDM configuration. Blur Overview handles compositor effects. Both are installed but no enablement was found; keep them disabled during baseline smoke. Their presence does not establish safe optional-feature acceptance. Future CustomOS default should avoid automatic IP geolocation without consent.

## Nemo actions and concrete release risks

Actual top-level copy-path action executes `bash -c` with `%F %U` interpolated into command text. It sets Quote=double and EscapeSpaces=true; this does not by itself prove shell expansion characters are safe after Nemo substitution and nested shell parsing. Helper `copy-pah.sh` quotes its printf/clipboard argument, but shell interpolation occurs earlier. Treat as an unverified command-injection surface; replace with direct argv-compatible action or validate exact Nemo escaping with inert hostile filenames in a disposable VM before retaining. No exploit was executed.

Actual desktop-shortcut top-level action points to `/usr/share/caramos-ota/desktop-shortcut/caramos-desktop-shortcut`, rather than the original nested action.py. That external helper was not copied/reviewed here. Original nested implementation creates symlinks/trashes conflicting entries after UI prompts; do not assume that describes the active CaramOS helper.

Send-with-KDEConnect invokes local kdeconnect-cli after a target-selection dialog; its arguments are quoted. Top-level dependency name `xenity` appears in the source instead of usual zenity; functionality is unverified. Warpinator send is explicit user action. Mintstick format/image actions remain installed and can operate on disks when selected: do not invoke during smoke or expose a new automatic wrapper. Basic Cinnamon workspace/settings and archive-mount actions use local commands; all filename handling/authorization was not exhaustively tested.

## Build-time and baseline networking caveats

The earlier source audit remains applicable: build hooks fetch moving spice/theme archives and execute a Tela installer in chroot without immutable content verification. Reviewed resulting files improve evidence but do not retrospectively prove the entire supply chain. Future CustomOS release must pin/download/verify dependencies and retain licenses.

Upstream OTA stats defaults ON without readable STATS=no and contacts `/api/active`; daily updater can fetch upstream packages and migrations; wallpaper/notices/help endpoints exist. Those findings are documented in `customos-initial-audit.md` and `../architecture/update-recovery-source-audit.md`. Do not turn on baseline networking with real identities and call it a no-telemetry product. Offline baseline smoke preserves unchanged upstream artifact while isolating contact; CustomOS OTA/privacy isolation must be implemented and tested later.

## Disposition

Proceed only with the master's planned isolated **offline** Live VM baseline smoke and dummy user data. Do not enable optional weather/extensions, invoke disk-format actions, run arbitrary root menu commands or use hostile-file action tests during that smoke. This is a limited risk disposition based on reviewed paths, not a guarantee that the full OS is safe.

Remaining release gates: exact ISO/rootfs equivalence or re-extraction evidence; effective loaded applet/extensions/defaults; no-network startup observation; downstream autostart/helper audit; Nemo filename handling tests/remediation; constrained calculator handling; privacy-consent defaults; dependency pinning/licenses; CustomOS update/telemetry isolation; update/restore and functional acceptance tests. No runtime behavior PASS is assigned by static review.
