# CaramOS baseline validation — 2026-12-09

This is the original-source baseline, not CustomOS v0.1 acceptance.

## Artifact and provenance

- Source: `0da43babd28467a667dfd05e55ad8fff3ac862c6`; App Center `2ff73bb661424c253ba75f758a4896db6b18abd5`.
- ISO: `artifacts/baseline/CaramOS-1.5.4.5-cinnamon-amd64.iso`, 3,986,829,312 bytes.
- SHA256: `dfd426c80c6e35aece37e168a04be6626c2af26ba94c1dcf54c78dac96342e91`; independently calculated on Windows after complete transfer and matched guest build checksum.
- Build completed 18:01:41+07:00, exit0, cleanup0. Full log, source pins, clean source status, download review evidence and SHA256SUMS are under `artifacts/baseline/evidence/`.
- Original staged upstream build modes, Cinnamon/CI=1. Temporary Tela download guard and APT retry/no-cache config were removed before repack; selective packed squashfs listing found neither. A prior mirror mismatch failed securely and was retried, without disabling signature/hash verification.
- The builder later suffered PID1/kernel panic under WHPX; evidence recovered after TCG restart and virtual-disk copy. ISO build completed before the panic. Root cause is not established. QCOW2 structural check passed; not a full filesystem certification.

## Reference VM and observed results

QEMU10.2, TCG, q35, qemu64, 2vCPU/4096MiB, standard VGA, network absent, no host shares/physical disks. Installation target is only `artifacts/qa/baseline-bios-install.qcow2`, 64GiB sparse virtual disk. Initial BIOS boot used normal ISO boot records. Diagnostic reruns used ISO-extracted kernel/initrd with extra serial-console kernel parameters; those reruns are not firmware-boot evidence. Later debug runs add a virtual USB tablet. Config/log/screenshot evidence under `artifacts/qa/`.

| Check | Result and limit |
|---|---|
| Build and independent checksum | PASS, artifact identity only |
| ISO El Torito records | BIOS + UEFI records present; not proof of both booting |
| BIOS boot | PASS to live Linux console and Cinnamon desktop |
| Live Cinnamon GUI | PASS smoke: Vietnamese UI, desktop, taskbar, driver-check window and App Center opened |
| App Center offline | UI opens but initial recommendations screen requires Internet; no install/update/uninstall acceptance |
| Installer launch | Wizard opened with explicit validated Xauthority; language/keyboard pages reached; full installation pending |
| Installer into disk/reboot | Installation completion PASS; identical second BIOS cold boot reached LightDM, qa login and full Cinnamon; first cold boot timer-panic retained as OPEN reliability issue |
| UEFI boot | PASS Live Cinnamon smoke from original ISO through QEMU pflash UEFI; baseline-uefi-live-02.png; no Secure Boot or UEFI installation acceptance |
| Vietnamese typing/toolkit matrix | NOT RUN |
| Idle RAM/CPU benchmark | NOT RUN; diagnostic free output with startup apps open is not an idle benchmark |
| Physical hardware | NOT RUN |

## Concrete findings

- Missing Xauthority in a sudo graphical context produced `Gtk.init_check=False`, no default display and `TypeError: constructor returned NULL` for the exact GDK cursor API. Explicit `/home/caram/.Xauthority` made the probe pass; actual installer then opened without reboot. Current Cinnamon process itself has valid Xauthority, so the first GUI-run failure's complete environment has not been proved. Do not overstate that root cause. Mint's inherited cursor-exception branch calls reboot before a window; a guarded launcher is being implemented separately. See `../upstream/customos-installer-launch-audit.md`.
- The package inventory manifest remains byte-identical to Mint and is stale: 104 installed entries missing,43 stale,10 different versions. Packed DPKG has zero installed LibreOffice packages despite 36 stale LO manifest entries. Rebuild full inventory from final DPKG while preserving installer removal policy. See `../upstream/customos-manifest-audit.md`.
- A Super+R probe did not open Run; Alt+F2 did. Windows shortcut acceptance requires dedicated tests later.
- Static runtime audit verified709 copied files, with bounded offline-smoke disposition. Calculator eval, Nemo action shell interpolation, recent-items consent, telemetry/update isolation and full license/dependency pinning remain release gates. This is not security certification.

No CustomOS release or Microsoft Office compatibility is accepted by these results.

## Resumed installation evidence

The named BIOS QA snapshot quota-1796817552 restored successfully and file copy completed. Ubiquity reported installation completed at restored guest19:33:59; screenshot baseline-install-result.png records the completion dialog. Final target dpkg --audit returned no findings; qa account, Asia/Ho_Chi_Minh, kernel6.14.0-37-generic and nonempty GRUB configuration were present (baseline-postinstall-health.txt). Installed-disk boot is still pending. Nonfatal installer log warnings include absent efivars on BIOS, non-LVM volume probing, AppArmor init usage and final /target/etc/resolv.conf write; installed runtime/DNS need separate validation before dismissing those warnings. Restored guest time is behind host time. Only the WebKit slideshow renderer was reniced to10 during software-emulated copy; this is lab instrumentation, not a product configuration or benchmark optimization. No network, physical disks or host shares were attached.

## Installed-disk boot (2026-12-10)

Removed ISO from VM configuration, normal SeaBIOS/GRUB boot from the same virtual disk. First attempt panicked with IO-APIC timer failure (baseline-installed-boot-02.png). Identical cold retry passed kernel, LightDM and password login; full desktop observed in baseline-installed-desktop-03.png and baseline-idle-warmup.png. No noapic/no_timer_check parameter or kernel change. This is one successful smoke run, not stability acceptance. Root is /dev/vda3 EXT4, installed kernel6.14.0-37-generic, normal root UUID boot arguments. DPKG audit empty. Resolver stub symlink resolves and systemd-resolved is active; no NIC means real DNS is NOT TESTED.

Completed pristine install checkpoint quota-1796835748 verified in QEMU snapshot list (3.83GiB RAM). Save exceeded55s client timeout but finished after several minutes; timeout was an unknown outcome, not failed save. Only afterwards enabled serial-getty@ttyS0 in target as lab instrumentation. VM credentials remain DPAPI-encrypted on host; serial/GUI password login passed without printing plaintext.

One failed installed service: casper-md5check lacks Live-only conditions and tries /cdrom/md5sum.txt with ISO absent. This requires a scoped condition fix preserving Live integrity checks. Lab serial login also logs missing pam_lastlog.so and keyring warnings remain; not suppressed. GUI startup is slow in TCG; first-run driver/App Center windows were closed by observed controls, last around00:16:29. First-run recommendations cannot complete offline; app lifecycle NOT RUN. Fcitx5 and per-user Lotus server processes present, which does not prove typing works.

## Measured baseline and safe stop (2026-12-10)

After first-run windows closed at00:16:29, read-only10x1s measurements started00:21:36 (over5min warm-up), no application windows except desktop, QA offline2vCPU/4GiB TCG. MemTotal4,010,464KiB, MemAvailable3,075,380–3,075,384KiB; Total-Available913.16–913.17MiB. Report this definition, not summed process RSS or physical-machine acceptance. Guest CPU busy averaged0.0%, iowait0.101%; short guest-counter sample under software emulation, not a hardware performance guarantee. Swap used0. ZRAM2,053,111,808bytes, zstd, priority100; /swapfile3,991,548KiB priority-2. zramctl --json unsupported; raw sysfs supplement preserved. Raw data: artifacts/qa/baseline-idle.json, baseline-idle-serial.txt, baseline-zram-shutdown.txt. Browser/office workload NOT RUN.

Quota reached5% remaining five-hour /18% weekly at closing observation. No new implementation started; finishing records and safe shutdown before exhaustion. QA systemctl poweroff authenticated at observed password prompt; builder guest sudo poweroff requested. Verify both QEMU processes are absent before next boot. Installed disk can be cold-booted using commands above; do not restore old pristine snapshot unless intentionally reverting QA instrumentation/state. No Timeshift restore claim.

Installer0.1.1 source now includes independent persistent customos-live-integrity-policy binary package, only ConditionKernelCommandLine=boot=casper; no missing-file bypass/mask/ExecStart change.24 tests/build PASS; real non-Live condition evaluation passed rejection; actual Live/installed service runtime and lifecycle NOT RUN. Both DEBs/hashes under artifacts/packages/ and custom/installer/VALIDATION.md. Root reviewed narrow package/scripts; not integrated. Agent finished/stopped. Next session: verify current quota; start builder/installed QA, assess repeat boot reliability, validate policy runtime and complete Vietnamese/input/module integration gates.
