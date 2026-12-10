# CustomOS dev2 VM validation — 2026-12-11

Development artifact, not v0.1 release acceptance.

- Source checkpoint: 6f1a1a1; native Linux checkout fast-forwarded before build.
- ISO: artifacts/customos/CustomOS-0.1-dev2-cinnamon-amd64.iso
- Bytes: 3,977,867,264
- SHA256: ca5e4f8c4dac1c4d33420228514bccd646bdab33feb815497438d399a48b8806
- Repack completed; host hash and verify-dev-iso.py exact metadata/MD5 coverage checks PASS (2076 packages). Evidence: artifacts/customos/dev2-evidence/.
- Normal UEFI firmware boot to Live Cinnamon PASS smoke. Boot menu CustomOS artwork observed. Plymouth visual NOT ACCEPTED: black graphical interval observed, no logo confirmed.
- VM: QEMU TCG, 2 vCPU, 4096 MiB, offline, no shares or physical disks. Only writable install target: artifacts/qa/customos-dev-install.qcow2, 64 GiB, /dev/vda. Initial lsblk showed no partitions; root overlay and /rofs squashfs verified.
- Kernel serial arguments were appended after the GRUB `--` separator during diagnostic editing; they did not provide a usable boot console. Serial getty was started manually in the disposable Live session. This is QA instrumentation, not an ISO change or kernel-console test PASS.
- QA helper upload gzip round trip PASS: host and guest SHA256 1fa3ddadf3fdc64d891687d2306d241700e5c4efc765ce2ead3815e0c3f6c815.
- Ubiquity automatic backend started after blank-target guards. The codec page required GUI continuation; this is a mixed automated/manual backend test, not fully unattended or guarded-launcher end-to-end acceptance. Random QA credential is persisted only in host DPAPI ciphertext; no debug mode/password argument/seed file.
- Install completion and installed reboot: IN PROGRESS / NOT RUN until evidence is appended below.

## Branding findings

Driver Check displays CustomOS text and App Center uses CustomOS content/logo. Systemd failed-unit query returned zero units in Live. These are smoke observations, not complete lifecycle/security tests.

Live wallpaper remains upstream: FAILED visual acceptance. Initial suspicion about Start was corrected after reading its actual instance JSON: menu-icon value and default both point to /usr/share/customos/branding/runtime/logo.png, menu-icon-custom is true, matching the displayed CustomOS artwork. Both queried background picture-uri values point to /usr/share/backgrounds/caramos/default.png despite customos-desktop-defaults 0.1.1 and profile user/customos/local. Source audit located an active first-login writer in config/includes.chroot/usr/bin/caramos-theme-apply that explicitly sets both background URIs and writes caramos-theme-applied. Do not fix this by blindly rewriting an existing user's preferences. A source-checked, reversible first-login adapter still needs implementation and a fresh-profile test. Start instance configuration verified in the Live session; pin/unpin and full menu behavior remain separate tests. dev2 remains a useful installation test artifact but cannot be called branding-complete.

### First-login fix validation

Runtime0.1.3 built with SHA256 893c55092f20223f9b2bfa2f3041b63566530734e9e85acba82e88fdb2d8d4c7. Linux18 tests PASS. Separate temporary profile in actual dev2 Live passed real GSettings/dconf default and explicit-personal wallpaper preservation, marker FIRSTLOGIN_DEFAULT_AND_PERSONAL_PREFERENCE_PASS. This tests the adapted script, not a newly booted ISO. No DEB installed into Live/target. dev2 install still in progress.
