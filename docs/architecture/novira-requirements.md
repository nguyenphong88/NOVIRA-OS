# NOVIRA additions and acceptance ledger

These requirements reflect our decisions on 11 December 2026 and later clarifications about priorities and wallpaper. Supplements PROJECT.md and the unchanged-source baseline/update/backup/recovery requirements, preserving upstream notices. Every new test below starts **NOT RUN**. Existing CustomOS evidence is not NOVIRA acceptance.

## Ordering and changed scope

1. Close exact dev5 install/reboot/GPT regression and investigate post-media-removal read errors.
2. Implement Windows-like desktop and NOVIRA branding together; validate VM behavior/performance.
3. Integrate Plymouth/installer into a distinct ISO and repeat install/reboot.
4. Complete remaining v0.1 application/input/performance/update/Timeshift gates.
5. Implement Windows Bridge as a separate package in stages; integrate after real Phase 1 validation. Advanced Bridge work must not delay first stable ISO.

NOVIRA replaces the temporary product name CustomOS. This does not authorize mass-renaming compatibility OS IDs, APT package identities, EFI paths or history. Bridge supersedes research-only Wine scope. App Center remains inherited/minimal: ArtCraft plus explicitly requested Mister Download Manager after source/license/release/integrity checks. USB Token is future research with existing safety rules. Future live wallpaper is optional App Center work, not needed for basic desktop use.

## Branding and wallpaper

Read and preserve `novira_materials/README_Codex.md` and supplied sources. PNGs are raster/AI concepts, not verified Ngoc Lu source vectors; GIF is preview, not approved release asset. Audit current central branding/package/Plymouth source before extension. Palette: navy, cyan, bronze. Credit: exactly `A project by Dong Duong Tech`.

| ID | Required behavior / evidence | Acceptance |
|---|---|---|
| NV-B01 | Separate editable SVG drum face, technology halo, NOVIRA wordmark, credit and background. Document references/rights and compare actual Dong Son, preferably Ngoc Lu, motifs; do not invent or claim historical precision without comparison. Preserve materials/source recipe. | NOT RUN |
| NV-B02 | Keep the drum rotating clockwise and the two cyan rims rotating counterclockwise. Revision 4 slows the rotation by one third, from 4.8 to 7.2 seconds per turn (180 frames at 25 fps, 2 degrees per frame). Geometry fixed except canonical rotations; background geometry fixed while silk colors flow. No independent AI frames or duplicate terminal frame. | Revision4 preview checks executed; visual speed review and Plymouth/VM NOT RUN |
| NV-B05 | A middle piece detached from both legs like actual concept detail; use same silver material/shared moving color sweep as other letters, never permanent blue. Remove artificial point/star glint. Add original navy/cobalt/cyan silk background with subtle moving colors. Preserve accepted drum and remaining letter geometry. Review the preview before integration and measure resource use. | Revision4 exported/tested; visual review and VM tests NOT RUN |
| NV-B03 | SVG logo, transparent PNG256/512/1024, monochrome/light/dark, Start/System icons, favicon, wallpaper, boot/shutdown animations, Plymouth theme, installer branding. Icons16/24/32/48/64; preview GIF/APNG distinct from backend assets. Record font/asset licenses. | NOT RUN |
| NV-B04 | Audit Plymouth backend: optimized runtime rotation or bounded frames as supported; static fallback. No animation completion wait/artificial boot delay. Validate no distortion/jitter/text flicker on2vCPU/4GiB at1024x768 and1920x1080 before official ISO; measure resource/boot impact. | NOT RUN |
| NV-W01 | Audit upstream wallpaper assets/selectors/services/timers/endpoints. Small packaged local default collection without server dependency/default network fetching; preserve personal selections/files. Optional live wallpaper is future App Center integration. | NOT RUN |

## Windows-like desktop is mandatory for v0.1

Reuse Cinnamon/Muffin/Nemo and stable native tools, no new DE/Electron/Microsoft commercial assets. Current style is Windows10-inspired familiarity; Windows7/11 are future extensions.

| ID | Required behavior / evidence | Acceptance |
|---|---|---|
| NV-D01 | Bottom taskbar, Start left, pin/unpin, running-window grouping, tray, clock/calendar, network/sound/battery/input indicator, Show Desktop, familiar context actions. | NOT RUN |
| NV-D02 | Start list/search/pins; recent apps only with permission; Settings/File Explorer and shutdown/restart/sleep/lock/sign-out. | NOT RUN |
| NV-D03 | Nemo computer/personal folders/trash/local disks/USB/network; copy/cut/paste/rename/properties/context menus retained. Familiar labels without losing functions. | NOT RUN |
| NV-D04 | Consistent native Settings access/icons/language/grouping for System, Devices, Network, Personalization, Apps, Accounts, Time/Language, Accessibility, Privacy/Security and Update; reuse existing tools. | NOT RUN |
| NV-D05 | Super+E/R/D/I/L, Super+Shift+S, Ctrl+Shift+Esc, Super+Arrow, Alt+Tab, F2; Ctrl+Shift input switching only conflict-free. Test actual actions/collisions. | NOT RUN |
| NV-D06 | NOVIRA light/dark, readable Vietnamese fonts, consistent icons; Lite/Standard controls and responsiveness on2CPU/4GiB. Preserve security/input/drivers/logging/accessibility; consistent MemAvailable/swap/ZRAM/CPU/workload measurements. | NOT RUN |

## NOVIRA Windows Bridge

Audit [WineHQ](https://www.winehq.org/), [Winetricks](https://github.com/Winetricks/winetricks), [Bottles](https://github.com/bottlesdevs/Bottles), actual [CaramOS App Center](https://github.com/VN-Linux-Family/CaramOS-app-center) EXE/MSI recognition, [Zorin Windows App Support](https://help.zorin.com/docs/apps-games/windows-app-support/) and Freedesktop MIME/Desktop Entry specifications. Verify maintenance/licenses/dependencies, do not rewrite Wine or assume every EXE is an installer. These links are research inputs, not a completed audit.

| ID | Phase | Required behavior / evidence | Acceptance |
|---|---|---|---|
| NV-X01 | 1 | Independent `novira-windows-bridge.deb` and existing builder integration. Nemo MIME double-click plus run/install/troubleshoot/properties. Native GTK confirmation before execution; no auto-run downloads. Distinguish installer/portable/installed only within actual detection limits. | NOT RUN |
| NV-X02 | 1 | Name/icon, verified publisher if available, architecture, signature status if supported, compatibility/dependencies/progress/errors. Unknown stays unknown; valid signature is not safety proof. | NOT RUN |
| NV-X03 | 1 | Wine on demand, never root; per-app prefix default, shared only for demonstrated interaction, reusable runtimes. Validate32/64bit and EXE/MSI/portable paths. Prefix is not sandbox; research real filesystem isolation, no implicit full personal-filesystem grant. | NOT RUN |
| NV-X04 | 1 | Correct runner/prefix launch, icon extraction if feasible, Start entry, optional desktop shortcut, taskbar pin support, associations only with consent. No manual Wine/Bottles opening. | NOT RUN |
| NV-X05 | 2 | Versioned JSON schema: appID, installer identification/supported versions/architecture, runner/runtime, prefix/dependencies/registry/launch, install detection/uninstall, known issues/status. Tested profiles selected automatically; explicit Generic Mode warning for unknown apps. | NOT RUN |
| NV-X06 | 2 | Signed independent profiles/version/schema/backend allowlists, offline cache/LKG; no arbitrary remote shell. Only profile-required .NET/VC++/DirectX via official sources, no bulk libraries/unofficial DLLs. | NOT RUN |
| NV-X07 | 2 | Manager launch/install/update only if reliable/uninstall/repair/logs/advanced settings. Distinguish uninstall from data deletion; never silently delete important prefixes. | NOT RUN |
| NV-X08 | 3 | Data backup/restore with future Restic interfaces, advanced accounting compatibility and token research. Preserve consistency/privacy and explicit token/signing safeguards. | NOT RUN |
| NV-X09 | All | No Electron/default Windows VM/unnecessary daemon. Measure CPU/RAM/disk/runtime duplication. Do not disable Linux security or hardcode secrets. | NOT RUN |
| NV-X10 | All | Prioritize Zalo PC,HTKK,iTaxViewer,7-Zip; MISA SME advanced. Per version test launch/Vietnamese input/save/print/update/uninstall/business functions. Install alone is not compatible. Use test data/copies. | NOT RUN |
| NV-X11 | P0 | [Per-app network policy](novira-bridge-updates.md). Offline by default, separate consent for connectivity and automatic updates, revocation, child process coverage and offline fallback. Test NET-01 and NET-02. | NOT RUN |
| NV-X12 | P0 | Preserve installation identity, user data, settings, approved associations and shortcuts across in-app and manual EXE/MSI updates. Verify the replacement, test interruption and recovery. Test UPD-01 through UPD-04. | NOT RUN |

## Evidence policy

Record logs/checksums/screenshots and exact package/ISO/VM configuration. Preserve failures; never alter fixtures merely for PASS. VM testing is not physical hardware or full application compatibility acceptance. Document blockers/limits and keep original v0.1 ISO install/reboot criteria intact.
