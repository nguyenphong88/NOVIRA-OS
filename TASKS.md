# Tasks

| ID | Task / owner | State / evidence |
|---|---|---|
| P0-01 | Host inventory / master | DONE: Windows 10.0.26300, Ryzen 5700X 8C/16T, 34,284,838,912 RAM bytes, E free initially 200,480,305,152 bytes; WSL absent, Docker/QEMU absent from PATH |
| P0-02 | Clone history + submodule / master | DONE: root 0da43babd28467a667dfd05e55ad8fff3ac862c6, App Center 2ff73bb661424c253ba75f758a4896db6b18abd5 |
| P0-03 | Core build audit / core agent | DONE static: docs/upstream/customos-core-audit.md |
| P0-04 | Apps/ArtCraft audit / apps agent | DONE static: docs/upstream/customos-apps-audit.md |
| P0-05 | OTA/localization/security / security agent | DONE static: docs/security/customos-initial-audit.md |
| P0-06 | Dedicated Ubuntu 24.04 VM / master | DONE: signed image, WHPX guest boot + SSH, native ext4 source checkout and tools; no host installation |
| P0-07 | Authenticate source Mint ISO and review downloaded installers | Signed Mint manifest verified; ISO download running. Tela installer reviewed and checksum guard prepared |
| P1-01 | Build unchanged-source CaramOS in guest ext4 | QUEUED waiting verified ISO; staged original build modes with temporary download guard |
| P1-02 | Baseline BIOS/UEFI boot/live/install/reboot | NOT RUN |
| P1-03 | Consistent 4 GiB RAM/CPU baseline | NOT RUN |
| P2-01 | Branding/desktop overlay packages | WAITING baseline |
| P3-01 | Minimal catalog + ArtCraft lifecycle | WAITING baseline |
| P4-01 | Performance profiles and input matrix | WAITING baseline |
| P5-01 | Isolate CaramOS OTA/App Center channel; preserve Mint/Ubuntu security updates | REQUIRED before custom RC, not implemented |
| P5-02 | ISO license/source/asset inventory | OPEN; root GPL does not cover all assets |

Additional audit: docs/architecture/customos-desktop-performance-audit.md identifies existing taskbar, shortcut and ZRAM configuration; runtime checks remain NOT RUN. Initial local checkpoint dc3564b. No quota API or automatic quota estimate is used.

Master owns project documents and tools/customos. Agents own only their named audit reports. No concurrent edits to upstream components. New assignments must name files explicitly.
