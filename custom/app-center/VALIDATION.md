# Catalog foundation validation — 2026-12-10

Status: source and development DEB prepared. No App Center source outside custom/app-center changed; no host/guest system package installed and no baseline rootfs/QA disk changed. No git operation performed during this check.

Linux directory: `/home/builder/customos-apps-validation/revision-2` on project Ubuntu24.04 builder. Source input uses clean native checkout `/home/builder/src/CaramOS/packages/caramos-app-center` at pinned1.2.0. Windows initial exploratory test run encountered expected upstream POSIX-only path/fcntl errors; final test class explicitly requires Linux. Windows is not the validation platform.

`CUSTOMOS_UPSTREAM_APP_CENTER=... python3 -m unittest discover -s tests -v`: **11 tests PASS**, 2.617s. Actual upstream schema parser accepted generated52-entry catalog;51 original entries retained. LO/WPS/CaramOS Business absent from picker steps and no apps selected by default. Recipe tests cover checksum/identity/size rejection, downgrade refusal before download, --no-remove installation, official HTTPS redirect allowlist, delegation to inherited protected removal backend. Actual temporary-root DPKG install/reinstall/remove/purge restored the newest retained original catalog and refused foreign-owned diversion. These tests do not establish full installed VM behavior.

`python3 build.py --catalog .../usr/share/caramos-app-center/catalog.json --output build/run-2`: **PASS**. Independently matched Windows artifact SHA256:

`custom/app-center/build/customos-app-catalog_0.1.0~dev1_all.deb`

`1f83c9280b7f88bb0f4803bf3b2387dd995bff17ed03f8e165395500dc354a02`

Build log and tests remain in guest revision-2; host tests.log copied under ignored build/. Unsigned local development package only; no repository/signing key generated or published.

Final maintainer scripts both passed `sh -n`. DPKG metadata: customos-app-catalog0.1.0~dev1, Architectureall, Depends caramos-app-center (=1.2.0), python3. Payload tar SHA256 `e01edd285e6826391087a1fffc9d1964b6bcf60858ad97f7d43fc9c41f4017d8`. LF source SHA256: build.py `0aee0caed20b7d072c7dadc78c0e50181f158c8bbc8713f4d88ba0fe8643da9d`; src/artcraft_recipe.py `f9e2906268aced93525fc8ee939ba5b5e378cc4dc4004bc8b721de45f62057c1`; tests/test_foundation.py `d2c011b3b3376e30b20d0239bdbe70d76fea36435db061eb3b1618d132d5e436`.

Actual network read-only verification: final recipe fetched the official fixed release URL, followed allowed HTTPS GitHub asset redirects and successfully checked25,834,590 bytes, SHA256 `e286e90bb27712c6897630bf9f29cc41e7d708d9965152f3ca8cb6353d606678`, actual Package `artcraft-launcher`, Version `0.20.9-1`, Architecture `amd64`. No DEB code/maintainer script or Launcher executed; TemporaryDirectory removed only that guest's downloaded audit bytes after verification. Official release page rechecked [v0.20.9](https://github.com/storytold/craft-launcher/releases/tag/v0.20.9), commit7d6f455. Prior checksum-signature fingerprint evidence stays in docs/upstream/customos-apps-audit.md; this recipe uses reviewed pinned hash/identity, not runtime replacement trust keys.

## Remaining release gates

- Actual installed VM package install/remove/upgrade/downgrade, protected dependency rejection and interruption/recovery; App Center real GUI rendering/install/open/recipe-reinstall/remove; official desktop/MIME integration.
- App Center update detection for new Launcher releases, one update mechanism per app, close-to-tray/no-unneeded-background behavior.
- Full promotional/title/icon/support/web search adaptation described in UI-SEAMS.md. Picker filtering does not remove all browse/search promotion.
- Separate signed catalog manifest, schema/backend allowlist, verified trusted key distribution, atomic LKG/offline cache, rollback/replay/network error tests. No remotely supplied catalog or commands are consumed by this foundation; this is intentionally incomplete against UBR-C01–C05.
- OTA/App Center replacement isolation plus desktop trigger ownership, network capture, base security updates preserved; module requires isolation before online integration.
- Lotus typing, Vietnamese rendering, WordCraft/GridCraft/DeckCraft/PdfCraft/PhotoCraft launch/document/PDF/print/association matrix, performance and hardware tests. All NOT RUN. No full Microsoft Office compatibility claim.

## Follow-up checked UI adapter and final artifacts

Actual Linux revision-3: **17 tests PASS in8.732s**, superseding the11-test count for combined module validation. Six added tests exercise centralized renaming/fallback/attribution; actual local SiteApp/SearchPage contract with socket connections blocked; hidden browse metadata/links with original installed metadata preserved; exact-hash source drift rejection and UI-only payload compilation; executing actual patched MainWindow methods with lightweight widget stubs to prove offline picker/local provider/no upstream prefetch; actual temp-root UI DPKG lifecycle/latest-original restoration and all-path foreign-diversion preflight. Widget stubs are not full GTK rendering or installed GUI acceptance.

Final packages independently matched on Windows under `custom/app-center/build/`:

| Package | SHA256 |
|---|---|
| customos-app-catalog_0.1.0~dev1_all.deb | 3ced7e50a7b30e8d364b15c7906b99c2cd81ad9efa04147a6629f3fa0a0809db |
| customos-app-center-ui_0.1.0~dev1_all.deb | f44061bfa215483fdb661ca3ecedd55ddb418eb96910a7b1c8c1da32e335b0b3 |

Catalog final build `revision-3/build/catalog-3` refreshes explicit upstream copyright and latest README; older catalog hashes above are historical and superseded. Payload tar SHA256 `deebbba797fcbde96cdee431abc030f31323e16387577a08c80a529c116eb121`. UI build `revision-3/build/ui-1`, payload tar SHA256 `3a8aaa77a6fe9742ef537bd08c69c61176a43050e33b696e7b81cfb2a00ffbba`. Both UI maintainer scripts `sh -n` PASS. UI metadata depends on exact App Center1.2.0/catalog0.1.0~dev1 and customos-branding/python3. UI diversion list is only app.py/common.py/shell.py/window.py under unprivileged ui/ and the main .desktop; no helper/protected/Polkit/runtime monkeypatch. App ID/Exec/actions remain original.

Final LF UI source hashes: build_ui.py `841bceca2669b47de42fd61726856a0ed7ce9e755aa5161405cfe306877c076f`; src/customos_policy.py `e7e69a207e8e5f4df8268012c75d6a1a34952e41bec2e0572fb2574de7650de5`; tests/test_ui_policy.py `70d79e2195824b3407d612b1666c64b62c6647cff82ec2c40b407df89f98d321`. Catalog build.py/source recipe/test hashes from the preceding build remain unchanged.

The UI source now implements central display name/logo/About attribution, local browse/search, offline picker and no upstream catalog prefetch. This narrows the earlier promotional-UI gate; actual GTK/installed VM/network capture remain NOT RUN. Other inherited update inventory, Windows links and explicit support-report actions can still perform network operations; not a full privacy boundary. No signed remote catalog/LKG claim. No DEB installed into any guest/system/rootfs during this check.

## UI0.1.1 Live notice follow-up

Parent's actual Live GUI test identified the remaining Vietnamese CaramOS Live-session notice in ui/wizard.py:110–112. Added its exact pinned SHA256 to the UI-only diversion/patch list and replaced that one display sentence with centralized `live_session_notice()`. Both languages use product_name(), preserve the warning and remain under the actual original firstrun.is_live_session() condition. No other displayed CaramOS name occurs in this wizard source. About/copyright attribution remains unchanged. Catalog0.1.0~dev1 bytes/hash above remain unchanged.

Revision-4 native Linux combined suite: **18 tests PASS in8.240s**. New test executes the actual patched Live-only AST block with both Live/installed predicates and Vietnamese/English, verifies a renamed product appears twice, no CaramOS product label and no notice outside Live. Existing DPKG temp-root lifecycle test now covers the extra wizard diversion; foreign-owner preflight and newest-original restoration still pass. Build and both maintainer-script shell syntax checks PASS. Actual new-version GTK rendering remains parent validation, not an agent test claim.

New artifact `custom/app-center/build/customos-app-center-ui_0.1.1~dev1_all.deb`, Windows SHA256 independently matched `c8196fd7ef3f8cdbd6da4ac86869bff54ff79e1f70612736e8002f9c591da145`. Payload tar SHA256 `e429a9c304390ed2ea5a4f26a404b6c26222388af1fa743933479fd1be616521`. Build dir `/home/builder/customos-apps-validation/revision-4/build/ui-1`. LF hashes: build_ui.py `9a8ee913c1c33da4ea376c851f118566c8aa117a71ff46a29cee9d2da0a68d39`; src/customos_policy.py `6ba7aa540440b0b70ce7136ad5f83084bf7d546767f04038c699d041bd02d201`; tests/test_ui_policy.py `25c67320fa79c25226d4bcc31a7074bd16790ec12559c661bdc6cf9819f18433`.

Upgrade/downgrade across0.1.0/0.1.1 installed package versions is not accepted by same-version lifecycle tests. For a direct downgrade to a package that does not own the wizard diversion, use offline remove (restores all originals), then install the older adapter; normal direct-downgrade cleanup needs explicit validation before release. No private files/apps/data are modified by these UI diversions.

## NOVIRA schema 2 UI adapter — 2026-12-11

Source version `customos-app-center-ui 0.1.2~dev1` accepts centralized branding schema 1 and 2. Product names remain plain text for the actual GTK title/About/Live-warning properties; they are not HTML/Pango markup and must not be double-escaped. Malformed JSON/UTF-8, non-object roots, unsupported/non-integer schemas (including bool/float), missing/non-text/blank/overlong names and non-printable Unicode fall back to CustomOS. Privacy/catalog/install backends and upstream patch hashes are unchanged.

Executed on Windows Python 3.14: `python -m unittest discover -s custom/app-center/tests -v`: 21 discovered, **3 PASS,18 SKIPPED** in0.055s. The three platform-independent tests load the actual schema2 NOVIRA brand plus legacy schema1, exercise malformed data/missing files and literal metacharacters/Vietnamese text, and inspect actual upstream label helpers for the plain-text rendering path. Linux-only tests retain their platform guards; skips are not PASS. `git diff --check` passed for the three source/test files.

Linux exact-source/hash/DPKG lifecycle rerun, DEB build, real GTK rendering and ISO integration for0.1.2 remain NOT RUN during this check. The next step is a native build and validation in the guest. No VM/SSH/package installation or backend source edits were performed for this source fix.

## Offline UI 0.1.3~dev1 — 2026-12-12

Read the existing `customos-app-catalog_0.1.0~dev1_all.deb` data archive locally. The packaged `usr/share/customos/app-center/catalog.json` is 94,080 bytes with SHA-256 `875faa1a8497b2dc37830c4e78345eb21052b2761475221e0b4ceb86d8bb2e92`, matching the regenerated payload and the UI pin.

Windows host `python -m unittest discover -s custom/app-center/tests` ran 26 cases with 7 passing and 19 platform skips. The two new tests compile the patched entry point, exercise the reviewed catalog through the inherited parser and offline provider with POSIX path normalization for Linux AppImage paths, check ArtCraft search and inventory visibility, and reject missing, empty, truncated, extended and same-length edited data before parsing. An initial Windows run failed on the parser's Linux /opt check. Only the Windows test fixture supplies POSIX path semantics.

Linux build, DPKG lifecycle, GTK launch and ISO validation for this adapter revision remain pending. The pin does not validate remote signatures, cache recovery or application binaries.

## Preview 2 catalog update (supersedes the single-app comparison above)

0.1.1~dev1 payload 95,198 bytes, SHA-256 dd60adb6348107f54f45d68c09c6d14bc8e839ad017b51f01defff2dd7efe282. The inherited parser rejected extras as a category. Used internet with the extras picker step. Windows 10 tests passed, 19 Linux-only tests skipped. See docs/upstream/mister-download-manager.md for the signature and identity audit.

Ubuntu builder at 970c4dc ran 29/29 tests including DPKG fixtures. DEBs built and sha256sum -c passed in ~/preview2-970c4dc. Catalog 61e314d03f03a9cf33d47b4bf9ed61c37fc94237fbf1acb55780b3a6c6ea0f61, UI 1f9ea74744a131466677f2fd464ca81f80b511e18076148f8bdea765d7c1b99a. Installed graphical workflows pending.
