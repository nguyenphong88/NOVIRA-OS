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
| Installer into disk/reboot | NOT RUN to completion |
| UEFI boot | NOT RUN |
| Vietnamese typing/toolkit matrix | NOT RUN |
| Idle RAM/CPU benchmark | NOT RUN; diagnostic free output with startup apps open is not an idle benchmark |
| Physical hardware | NOT RUN |

## Concrete findings

- Missing Xauthority in a sudo graphical context produced `Gtk.init_check=False`, no default display and `TypeError: constructor returned NULL` for the exact GDK cursor API. Explicit `/home/caram/.Xauthority` made the probe pass; actual installer then opened without reboot. Current Cinnamon process itself has valid Xauthority, so the first GUI-run failure's complete environment has not been proved. Do not overstate that root cause. Mint's inherited cursor-exception branch calls reboot before a window; a guarded launcher is being implemented separately. See `../upstream/customos-installer-launch-audit.md`.
- The package inventory manifest remains byte-identical to Mint and is stale: 104 installed entries missing,43 stale,10 different versions. Packed DPKG has zero installed LibreOffice packages despite 36 stale LO manifest entries. Rebuild full inventory from final DPKG while preserving installer removal policy. See `../upstream/customos-manifest-audit.md`.
- A Super+R probe did not open Run; Alt+F2 did. Windows shortcut acceptance requires dedicated tests later.
- Static runtime audit verified709 copied files, with bounded offline-smoke disposition. Calculator eval, Nemo action shell interpolation, recent-items consent, telemetry/update isolation and full license/dependency pinning remain release gates. This is not security certification.

No CustomOS release or Microsoft Office compatibility is accepted by these results.
