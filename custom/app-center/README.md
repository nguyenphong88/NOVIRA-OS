# CustomOS App Center catalog foundation

Development source, not integrated or release accepted. Keeps inherited App Center1.2.0 installation backends, Polkit helper, protected.json and protected removal simulation unchanged. A separately named `customos-app-catalog` package owns catalog data and one fixed reviewed ArtCraft recipe. It diverts only the fixed upstream catalog path to a relative symlink; removal restores the retained latest upstream catalog. Foreign diversions/occupied backups fail closed. No personal files or installed packages are removed by changing the catalog. An optional, separately packaged UI adapter is described below.

The catalog package alone removes LibreOffice/WPS and CaramOS Business from initial picker steps, clears selections and adds only ArtCraft. Their metadata remains for installed-app management and detection. Without the optional UI adapter, search can still show retained metadata/upstream web recommendations. This distinction must remain explicit in integration results.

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

## Signed catalog gate

This local unsigned development DEB is review material, not a signed remote catalog update implementation. Before release: separate signed catalog manifest/schema/version and trusted key distribution; reject untrusted content before any write; strict backend/recipe allowlist; atomic last-known-good cache; replay/downgrade handling; offline/error/rollback VM tests. No private signing key or remote-fetch daemon is created here. This foundation never consumes remotely supplied catalog/command data. Package APT signing and catalog signing are separate required trust decisions. Unsigned development packages must not become production automatic updates.
