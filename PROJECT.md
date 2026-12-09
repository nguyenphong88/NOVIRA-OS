# CustomOS

Started 2026-12-09. Owner brief in this chat is authoritative. Version 0.1 is an installable, Windows-10-inspired Vietnamese Cinnamon distribution based on CaramOS / Linux Mint / Ubuntu LTS. It must work without a private cloud service for basic desktop tasks.

Preserve Cinnamon, Muffin, Nemo, APT/DPKG, Fcitx5 and Lotus. Target x86-64 dual-core / 4 GiB; recommended quad-core / 8 GiB / SSD. Idle RAM below 1 GiB is a target requiring measurement, not an achieved result. Lite and Standard modes must preserve updates, security, drivers, input, logging and accessibility.

v0.1 includes centralized replaceable branding, familiar taskbar/menu/shortcuts, minimal inherited App Center, official ArtCraft Launcher if compatible, Vietnamese input, measured performance, ISO and installation QA. Do not rewrite stable system components or use Electron for system UI. Craft document compatibility must be tested with copies and reported per application/format.

Wine/EXE/MSI and USB tokens are documentation/architecture only until v0.1 stabilizes. No real token modification, PIN storage, private-key export or signing real documents. No physical disk, host bootloader/partition/BIOS changes. No push, public repository, ISO publishing or messages to upstream without owner authorization.

Baseline CaramOS must build successfully before deep customization. Preserve all upstream history, licenses and notices. Current static audits do not establish redistribution compliance or application acceptance.

The [owner's update/backup/recovery addendum](docs/architecture/update-backup-recovery-addendum.md) extends this scope. [Traceable requirements and acceptance tests](docs/architecture/update-backup-recovery-requirements.md) are authoritative companion records; their addition is not implementation or acceptance evidence.

Three independent update sources are required: Mint/Ubuntu packages including official security updates, CustomOS system packages, and application/App Center updates. Reuse inspected upstream OTA code, APT/DPKG and migration ledger; isolate all CustomOS update identities, endpoints, timers, package names, channels and keys. Prefer signed APT/PPA/static distribution without a private backend. Support logged, locked, resumable, dry-run transactions and compatible small upgrades without ISO reinstall. Collect no user data by default and audit/remove unnecessary upstream telemetry.

System update safety follows preflight, package verification, a verified restore point for high-risk changes, install, migration, health validation and required reboot. APT/DPKG repair and system rollback are separate operations. Failed snapshots/space checks must block high-risk updates; rollback must suppress automatic retry of the failed release. Preserve personal data/settings.

v0.1 additionally separates and validates signed App Center catalog metadata with an offline last-known-good cache, keeps the ArtCraft-only expansion limit, integrates Timeshift subject to actual installer/source audit (prefer EXT4 + RSYNC), and tests update/restore in VM. Catalog removal never silently uninstalls apps and catalog metadata cannot run arbitrary commands. Snapshot controls cover creation/list/deletion confirmation, schedule/retention, space monitoring, pre-update snapshots and Live USB restore; system snapshots exclude personal documents by default and do not substitute for independent backups.

v0.2 completes Update Center, Development/Beta/Stable release channels, automated package release, encrypted personal backups using Restic where suitable, and Recovery USB. Backup design includes local/external/NAS targets, scheduling, incremental deduplicated backups, integrity verification and selected file/application-configuration/application-list restore; accounting/database consistency and optional future Wine prefixes require explicit handling. No cloud upload without user selection, unnecessary plaintext secrets or mandatory private cloud.

v0.3+ delivers the complete Recovery Center, Reset This PC, full system images, optional recovery partition and Btrfs rollback research. Recovery design distinguishes System Restore, package repair, startup repair, previous-kernel boot, personal-file restore and full-image restore; research Clonezilla for full disk/bare-metal recovery. No recovery partition is required for v0.1. Every destructive restore must identify source/target/capacity/overwrite scope and require confirmation; automated destructive tests use named virtual disks only.

Entry point for continuation: [PROGRESS.md](PROGRESS.md), [TASKS.md](TASKS.md), [ROADMAP.md](ROADMAP.md), [DECISIONS.md](DECISIONS.md).
