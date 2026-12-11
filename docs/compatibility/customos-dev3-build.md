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

## Normal UEFI Live validation — executed

An initial attempt using dev2's existing disk/NVRAM booted the installed system because firmware preferred its persisted HD entry; NOT counted as a dev3 Live test. That second installed boot supplied matching GRUB script hashes and title context for audit, then shut down cleanly. Evidence dev2-grub-audit-second-boot-serial.log.

The QA launcher now accepts only named customos-dev[number]-install.qcow2 files, rejects reparse points and checks20GiB host free space before creating a new64GiB virtual disk. Each named disk gets separate UEFI vars; no old disk overwritten. PowerShell AST syntax check PASS and actual fresh-disk launch executed.

Actual dev3 test: customos-dev3-install.qcow2 blank64GiB, independent customos-dev3-uefi-vars.fd,2CPU/4GiB TCG, no NIC/shares/physical disks. Firmware log proves DVD-ROM Boot0001. CustomOS UEFI menu observed. Booted default menu with no kernel command edits. Live root /cow overlay, /rofs squashfs, normal boot=casper username=caram/hostname=caram quiet splash --; no diagnostic console/noapic/timer bypass arguments. Serial-getty manually started only in the Live session after TTY login for read-only checks/shutdown.

PASS smoke: normal UEFI Live Cinnamon desktop; first-login marker present and BOTH GNOME/Cinnamon picture-uri remain file:///usr/share/customos/branding/wallpaper.svg with runtime0.1.3. Actual GUI displays CustomOS wallpaper after first-login. systemd --failed returned zero units. lsblk shows sole64GiB vda without partitions; no installer started.

Evidence artifacts/qa/dev3-fresh-uefi-menu.png, dev3-live-desktop-final.png, dev3-live-serial.log (saved after shutdown), config/serial archive. Plymouth visual behavior remains OPEN; exact dev3 full install/reboot NOT RUN. Dev2 successful installed-boot evidence remains separate.
