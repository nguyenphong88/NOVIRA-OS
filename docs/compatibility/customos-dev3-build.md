# CustomOS dev3 build evidence — 2026-12-11

Development artifact; not release accepted.

- Source checkpoint: 40c924f (native checkout fast-forwarded before repack).
- File: artifacts/customos/CustomOS-0.1-dev3-cinnamon-amd64.iso
- Bytes: 3,977,867,264
- SHA256: eaf4abe53245500e96bcf11625bf6a63d1bdb2352e5974fcaae42750cc00d34a
- Independent Windows hash matched guest. verify-dev-iso.py PASS:2076packages, exact filesystem.manifest and filesystem.manifest-remove, metadata covered by ISO MD5 list.
- Build/log/manifest evidence: artifacts/customos/dev3-evidence/.
- Difference from dev2: runtime0.1.3 first-login script respects wallpaper defaults and explicit personal preferences, using checked reversible diversion. See custom/branding/RUNTIME-VALIDATION.md for18 Linux tests and real Live separate-profile GSettings test.
- Initramfs final content gate PASS, temporary guest mounts cleaned; initial DPKG-trigger /proc warnings were followed by successful regeneration with mounts. No baseline rootfs changed.
- Normal firmware Live boot, fresh-profile wallpaper appearance, full installation and installed reboot of this exact ISO: NOT RUN.
- Dev2 installation test is separate evidence and does not establish dev3 installation PASS.
- Known scope still open: inherited partition-label hook uses CaramOS; Plymouth visual behavior; full desktop/input/application/update/Timeshift acceptance and physical hardware validation. No v0.1 completion claim.
