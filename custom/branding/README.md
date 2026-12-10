# CustomOS branding data and Ubiquity adapter

2026-12-10 extension: persistent runtime/Live/boot activation is documented in
RUNTIME-README.md and RUNTIME-VALIDATION.md. The original data/slideshow package
description below remains its narrower scope; runtime integration is separate.

Status: source prepared; not integrated into the baseline or CustomOS ISO. See VALIDATION.md for executed checks. This module does not implement App Center UI branding, boot splash, login screen or OS identification.

`brand.json` is the single display-name/version/tagline/palette source. Stable technical package names and `/usr/share/customos` paths are intentionally not changed when the displayed product name changes. Debian package version remains in debian/changelog. Original vector artwork is generated in code; no Microsoft or ArtCraft assets/fonts are copied. Slideshow fonts use existing Noto/DejaVu/sans-serif fallback, not bundled fonts.

```sh
python3 generate.py --output build/preview
python3 -m unittest discover -s tests -v
chmod +x debian/rules debian/*.preinst debian/*.postrm
dpkg-buildpackage -b -us -uc
```

Outputs: `/usr/share/customos/branding/{brand.json,logo.svg,wallpaper.svg,NOTICE.txt}` and `slideshow/slides/index.html`. The slideshow is self-contained Vietnamese HTML with inline SVG, hash-based CSP, no external subresources/links, no iframe and no remote API calls. Six factual pages cover the local desktop, Vietnamese input, applications, documents, updates/backups and first checks. It makes no complete Office compatibility or absolute security claims. Keyboard left/right and a 12-second timer navigate; heavy animation is absent. SVG/HTML require actual desktop/WebKit rendering QA before visual acceptance.

## Actual inspected integration seam

At the pinned CaramOS baseline, `/usr/lib/ubiquity/ubiquity/frontend/gtk_ui.py` lines978–1024 builds `file:///usr/share/ubiquity-slideshow/slides/index.html#locale=...`. Lines1111–1130 choose that fixed directory for normal (non-OEM) installation and read `width`/`height` config keys, with752x442 fallback. Baseline config instead uses `slideshow_width`/`slideshow_height`, so it falls back. This adapter leaves config and frontend unchanged; HTML is responsive. The source's separate `/usr/share/oem-config-slideshow` branch is not modified. Actual owner of the normal index is `ubiquity-slideshow-mint` (queried against completed rootfs DPKG).

Two packages keep data and integration separate:

- `customos-branding`: data in its own namespace only; does not overwrite upstream files or user settings, change OS ID or activate desktop defaults.
- `customos-branding-ubiquity`: optional integration. Preinst uses package-owned `dpkg-divert` for the single fixed index, retaining upstream data as `index.html.customos-upstream`. Package owns a relative symlink at the fixed index to the self-contained CustomOS page. No relative asset URLs depend on the old base URI. An upstream package update retains its new page at the diversion path; removal restores that newest upstream page. Another package's diversion causes failure, not takeover.

Install/remove/upgrade must be tested in a disposable VM before ISO inclusion. The source tests use the real dpkg-divert in a user-owned temporary root/database; they do not constitute an APT/DPKG package installation acceptance test. Do not use blanket `Replaces`, direct file overwrites or `cp` into a live upstream package. Do not remove upstream asset/license files wholesale. Keep source notices and the full distribution license inventory separately.

The diversion covers package-manager file placement, not arbitrary root scripts. CaramOS OTA migrations or overlay hooks using direct writes could replace/follow this link. CustomOS update-channel/telemetry isolation and correct final-overlay ordering are prerequisites for activation; this module alone does not prove update isolation. The preserved upstream page must not be removed as part of branding cleanup.

Master integration should include both packages for the live installer, verify the symlink and retained upstream page, test update/remove/abort recovery, and decide whether to remove only the Ubiquity adapter from the installed target (branding data is still useful to desktop consumers). Package removal does not modify documents or uninstall applications. The App Center executable/catalog must consume this data or use its own reviewed adapter later; no claim that those promotional strings were replaced by this module alone.
