## Preview 10 R5 · Windows apps

UI 0.1.9~dev1 adds a separate section to the existing GTK sidebar. It refreshes on demand, in a worker thread, using the current account and the fixed command `/usr/bin/novira-bridge-inventory --json-v1`. The helper comes from Bridge commit `3de0d20` and ships separately as `novira-bridge-inventory` 0.1~qa1. Its absence leaves the normal Linux catalog and installation workflow intact.

The page shows verified local versions, unknown or busy installations and unsupported upgrades in Vietnamese and English. The helper does not launch Wine, enumerate personal documents or call an update server. R5 has no live vendor update action. A matching executable identifies a local version only. See [NOV-010](../../docs/architecture/novira-bridge-updates.md) for the handoff and data protection tests.

## Internal packages after Preview 10 R3B

UI 0.1.8~dev1 pairs with catalog 0.1.4~dev1. The reviewed opt-in packages are ArtCraft Launcher 0.21.0-1 and Mister Download Manager 0.6.0. Run `python3 -IB tools/customos/check-update-inputs.py --apps-only` from the project root to check the two release tags. A newer release requires a new signature and package review. See the [test record](../../docs/compatibility/novira-after-r3b.md). Older sections describe earlier builds.

## After Preview 10 R2

UI 0.1.7~dev1 adds six bilingual [ArtCraft discovery rows](../../docs/compatibility/novira-craft-r2.md) to the picker and category search. The adapter now checks and diverts upstream `ui/search.py` as well. The only installable Craft package remains the existing Launcher in catalog 0.1.3~dev1. WordCraft's input help does not edit any Lotus configuration or permissions. Older packaging notes below describe their own builds.

## Preview 2 development pins

The current 0.1.1~dev1 catalog supersedes the single-app development record below. The UI 0.1.3~dev1 requires this exact catalog and checks its bytes before parsing. The two opt-in recipes select their reviewed pin from their package-owned file name. Neither is installed by default. See [Mister audit](../../docs/upstream/mister-download-manager.md). A signed external catalog and last-known-good recovery remain open.

# CustomOS App Center catalog foundation

Development source, not integrated or release accepted. Keeps inherited App Center1.2.0 installation backends, Polkit helper, protected.json and protected removal simulation unchanged. A separately named `customos-app-catalog` package owns catalog data and two fixed reviewed recipes. It diverts only the fixed upstream catalog path to a relative symlink; removal restores the retained latest upstream catalog. Foreign diversions/occupied backups fail closed. No personal files or installed packages are removed by changing the catalog. An optional, separately packaged UI adapter is described below.

The catalog package alone removes LibreOffice/WPS and CaramOS Business from initial picker steps, clears selections and adds ArtCraft and Mister Download Manager. Their metadata remains for installed-app management and detection. Without the optional UI adapter, search can still show retained metadata/upstream web recommendations. This distinction must remain explicit in integration results.

Builder refuses semantically changed upstream catalog bytes until its canonical SHA256 is reviewed. The package requires exact App Center1.2.0 to avoid silent API/schema drift. Offline data is available without a catalog server. OTA isolation must be installed first before online VM validation. No protected policy, keyring or installation backend is replaced by this module.

## Optional checked UI adapter

`customos-app-center-ui` applies a static, exact-source-SHA256-checked patch set at package build time. Five unprivileged UI modules and the main desktop entry get package-owned reversible diversions; foreign ownership/occupied backups are refused before any diversion changes. Latest upstream originals are restored on removal. No runtime monkeypatch, global text replacement, helper/Polkit/protected code replacement or App ID change is used. Keep running App Center windows closed during offline install/remove; reopen after package transaction completes.

Display name and logo read centralized customos-branding data. About retains GPL and explicit CaramOS/Vietnam Linux Family attribution; desktop entry uses generic local-language App Center name and stable technical Exec/actions. Original logo remains available after adapter removal. New icon path points to CustomOS's original SVG.

UI0.1.1 additionally patches only the inherited Live-session notice in ui/wizard.py: Vietnamese/English text reads the centralized product name twice and still warns apps installed in a nonpersistent Live session are lost at shutdown. The original Live-only condition remains unchanged. Attribution stays in About/copyright; catalog package0.1.0~dev1 is unchanged by this follow-up.

The actual existing search API interface is served by `LocalCatalog`, a read-only provider of the loaded packaged catalog. It opens no socket, fetches no icons/screenshots and prefetches no upstream recommendations. Known entries map back to the existing catalog detail/install handlers, preserving native backends. Browse/search excludes LO/WPS/CaramOS Business while the original metadata remains available to installed-app management. Optional step promotional links are removed from the browsing view. Local picker displays offline; actual package downloads retain existing failure/retry reporting. Category results and accent-insensitive searches reuse existing model functions.

This is not a complete network-privacy boundary: installed inventory/update/Windows-link/help/report functions remain inherited and need separate audit. Explicit official application websites/downloads are retained. Support-report actions and some other inherited source descriptions can still mention CaramOS. Do not claim every CaramOS string/endpoint removed. Signed catalog/LKG and full installed GTK/VM behavior remain required gates.

## ArtCraft ownership

Official release [v0.20.9](https://github.com/storytold/craft-launcher/releases/tag/v0.20.9), source7d6f4558fc4e3098991646a452ab589f87cb3217. ArtCraft official successor was preferred over archived GetCraft. Prior project audit authenticated release checksum signature and cross-checked signing fingerprint against source. Fixed recipe downloads only the official pinned25,834,590byte amd64DEB, checks pinned SHA256 then actual Package/Version/Architecture before APT. APT install uses --no-remove, refuses downgrade of newer installed versions and does not fetch arbitrary remote executable metadata. Standard HTTPS redirects are needed for GitHub release assets; byte identity remains mandatory. No ArtCraft logo/trademark assets bundled; generic office icon.

Remove delegates to inherited `Helper(...).dispatch(Request('pkg-remove',...))`, preserving its root protected-package planner and simulation. It does not recurse through the CLI lock already held by parent. It removes Launcher only; documents and separately installed Craft Apps are preserved by this module. Actual vendor maintainer-script behavior still needs VM lifecycle testing. Install recipe can be repeated via inherited recipe-reinstall, but pinned reinstall is **not new-release detection**. Launcher owns discovery of its own future releases for this foundation; App Center update integration remains a gate. Do not claim automatic Launcher updates in App Center.

No background/autostart file is added. Launcher defaults close-to-tray upstream, so actual close/exit and first-login behavior need review; no unverified configuration file is written. Official desktop entry comes from vendor DEB; Start Menu/Open/MIME behavior require actual VM tests. No Office compatibility claim and no Craft binaries/data bundled.

## Build and validation

On Linux, from this directory:

```sh
python3 -m unittest discover -s tests -v
python3 build.py --catalog /path/to/pinned/usr/share/caramos-app-center/catalog.json --output build/run-1
python3 build_ui.py --upstream /path/to/pinned/app-center-checkout --output build/ui-1
```

Tests need `CUSTOMOS_UPSTREAM_APP_CENTER` set to the pinned upstream checkout when it is outside the repository relative path. Neither build nor tests install system packages. Validation record distinguishes temp-root/package checks from installed VM tests.

## Windows apps in Preview 10 R5

The [read-only helper](inventory/appcenter_v1.py) runs as the desktop user. It imports `office_bundle` and `bridge_updates` from the installed NOVIRA Bridge package (lab12.21 or later). The older Bridge development sources on this branch cannot provide that runtime. The ISO builder still requires the separately verified local packages listed in [r5-inputs.py](../../tools/customos/r5-inputs.py).

The original R5 helper (qa1, Bridge commit `3de0d20`) is preserved in `7b22ca1`. The current helper matches qa2 from `52717c1`. Keep these versions separate when reproducing R5. See the [test report](../../docs/compatibility/novira-preview10-r5.md) for hashes and rollback checks.

## Offline catalog integrity for UI 0.1.3~dev1

The adapter patches the checked `ui/app.py` startup call to read the same fixed `CATALOG_FILE` as the inherited helper. The catalog lookup ignores the development `CARAMOS_APP_CENTER_DATA` override. The loader reads at most 95,199 bytes, checks the exact size and SHA-256 of the reviewed JSON in `customos-app-catalog 0.1.1~dev1`, and gives the same verified bytes to JSON decoding and the upstream parser. Picker, search and installed-app inventory receive that parsed model. Missing or changed bytes follow the upstream startup error path (stderr, exit 1). No online fallback or automatic repair occurs. Restore the reviewed package pair offline before retrying.

The pin covers this development catalog only. Review any catalog changes, including serialization and the pinned UI dependency, together before building. Keep the pin in the UI independent of the package under test. The privileged helper, recipe checks and removal policy retain their upstream behavior. Independent remote releases still require the signed catalog and last-known-good design below.

## Signed catalog gate

This local unsigned development DEB is review material, not a signed remote catalog update implementation. Before release: separate signed catalog manifest/schema/version and trusted key distribution; reject untrusted content before any write; strict backend/recipe allowlist; atomic last-known-good cache; replay/downgrade handling; offline/error/rollback VM tests. No private signing key or remote-fetch daemon is created here. This foundation never consumes remotely supplied catalog/command data. Package APT signing and catalog signing are separate required trust decisions. Unsigned development packages must not become production automatic updates.
