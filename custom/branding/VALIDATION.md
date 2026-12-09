# Branding validation

2026-12-09. No package was installed into a live system or baseline rootfs by this module task. No ISO was changed. Builder commands ran as unprivileged `builder` only inside `/home/builder/customos-branding-validation/`; no packages or host components were installed.

| Check | Actual result |
|---|---|
| Windows Python unit suite | 5 generator checks PASS; 3 Linux-only diversion checks SKIPPED |
| Ubuntu24.04 final source suite | All8 tests PASS during `dpkg-buildpackage`; no skipped tests |
| Data package build | `customos-branding_0.1.0~dev1_all.deb`, Architecture all, PASS build |
| Adapter package build | `customos-branding-ubiquity_0.1.0~dev1_all.deb`, Architecture all, exact data-version dependency and `ubiquity-slideshow-mint` dependency, PASS build |
| Offline content/CSP | Tests verified6 sections, no external resource/link/event-handler attributes, exact script/style CSP hashes, no `unsafe-inline`, no promotional URLs or absolute security/Office claims |
| Central rebrand/escaping | Changed name/version and XML/HTML metacharacters correctly escaped; no old displayed product name in generated slideshow |
| Real dpkg-divert temporary-root lifecycle | Install/upgrade/abort-upgrade/remove/purge, restoration of updated upstream content, aborted fresh install, foreign-diversion refusal PASS |
| SVG assets | XML parse PASS; generated logo and wallpaper rasterized with existing Inkscape CLI using project-local profile and visually inspected for clipping/geometry |
| Actual APT/DPKG installation and WebKit/installer UI | NOT RUN; must be tested in a disposable VM before integration |
| App Center UI/boot/login/OS identity branding | NOT IMPLEMENTED by this data module |
| OTA isolation, release licensing inventory | NOT established by this module |

Real dpkg-divert tests used a user-owned temporary root/database and a PATH wrapper pointing to `/usr/bin/dpkg-divert --root <temporary-root>`. They never changed the builder's actual `/var/lib/dpkg` or installed slideshow. The tests emulate dpkg removing the adapter-owned link before postrm; they are not a substitute for full package-manager interruption/rollback tests.

Final build log and DEBs copied to ignored `custom/branding/build/validation/`; previews under ignored `custom/branding/build/preview/`. Independently recomputed Windows SHA256 matches builder:

```text
c5170f91abfa6105d546d4a08385503a18614d95c777479df1adeca0a2296c80  customos-branding_0.1.0~dev1_all.deb
78deb9195094aa12b573b5aaf03550ab3d1eafbec574dfd293291a49a5c1ac37  customos-branding-ubiquity_0.1.0~dev1_all.deb
```

For the repository's eventual native Linux checkout, preserve executable mode on `debian/rules`, `debian/*.preinst`, and `debian/*.postrm`; the validation copy explicitly chmodded these files after SCP. This subtask did not modify Git index/modes. No push, publication, upstream messages or rootfs installation occurred.
