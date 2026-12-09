# Roadmap

| Phase | Gate | State |
|---|---|---|
| 0 Research/environment | Source/submodules pinned, audit, Linux VM, project records | Initial prerequisites DONE; full license/dependency inventory remains open |
| 1 Original baseline | Build log, ISO SHA256, BIOS/UEFI live boot, installer/reboot, RAM/CPU | Build PASS 18:01:41; evidence recovered after subsequent VM panic; independent ISO checksum/boot/installer/benchmarks pending |
| 2 Desktop | Central branding, Cinnamon taskbar/menu, Nemo, shortcuts | WAITING phase 1 |
| 3 Minimal App Center | Independent signed/versioned/schema-validated catalog with offline last-known-good cache; catalog removal preserves installed apps; official Launcher lifecycle and Craft tests | Audit started; implementation WAITING; ArtCraft-only expansion |
| 4 Performance/localization | Lite/Standard, ZRAM, Vietnamese toolkit matrix, 4 GiB benchmark | Source audit only; runtime WAITING |
| 5 v0.1 RC | Custom ISO install/reboot; three update sources and CaramOS isolation; package/signed repo architecture; Timeshift integration; verified snapshot/high-risk update and VM update/restore tests; documentation/checksums | WAITING baseline and source audits |
| 6 v0.2 | Complete Update Center, Development/Beta/Stable channels, signed package release pipeline, encrypted Restic-backed personal backup where suitable, Recovery USB | PLANNED, not implemented |
| 7 v0.3+ | Full Recovery Center, Reset This PC, full images/Clonezilla evaluation, optional recovery partition, Btrfs rollback research | DEFERRED |
| Future compatibility | Wine profiles, USB tokens, accounting compatibility, other desktop styles | DEFERRED until v0.1 stable; original scope retained |

No phase is accepted solely by source inspection or fixtures. VM acceptance is separate from physical hardware validation.

The [update/backup/recovery requirement ledger](docs/architecture/update-backup-recovery-requirements.md) maps IDs to release gates. v0.1 does not require a private OTA/catalog backend or recovery partition. No expanded recovery/backup work may delay the original baseline. Full OTA infrastructure is future work, while package/repository architecture and safe isolation are v0.1 obligations.
