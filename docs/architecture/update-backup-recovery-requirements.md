# Update, catalog, backup and recovery requirement ledger

Recorded 2026-12-09 from the [original project addendum](update-backup-recovery-addendum.md), which is preserved byte-for-byte from the supplied attachment. This extends [PROJECT.md](../../PROJECT.md) and all original v0.1 acceptance criteria. Status here means requirements recorded, **not implemented or accepted**.

Baseline remains a prerequisite: unchanged-source CaramOS must build before deep customization. Recovery inspection subsequently confirmed build completed at 18:01:41+07:00 before the later WHPX guest panic; host ISO SHA256 matches the recorded build checksum. This is build/integrity evidence only. Runtime, update, snapshot and restore acceptance remain separate and NOT RUN in this ledger.

## Requirement IDs

Priority v0.1 means delivery/gating work after baseline; v0.2/v0.3 means future implementation with architectural boundaries prepared now. Tool selection remains conditional on source, license, dependency and installer audits. Timeshift, Restic, Clonezilla and Btrfs are requested candidates; listing them is not verified compatibility.

| ID | Section of the original addendum | Requirement and boundary | Priority |
| --- | --- | --- | --- |
| UBR-U01 | 1 | Reuse audited caramos-ota; independent CustomOS packages, APT/DPKG and migration ledger; minor upgrade without ISO reinstall | v0.1 architecture + VM update |
| UBR-U02 | 1 | Independent Mint/Ubuntu, CustomOS system, and application/App Center update sources; preserve official security updates; isolate identity/endpoints/timers/package names/channels/keys | v0.1 |
| UBR-U03 | 1 | Signed APT repository, PPA or static repository preferred; no private backend required; Development/Beta/Stable channels | v0.1 architecture; v0.2 channels/pipeline |
| UBR-U04 | 1 | Audit/remove unnecessary upstream telemetry; no default user-data collection | v0.1 |
| UBR-U05 | 1–2 | History/transaction logs/dry-run/repair; a shared package-management lock; interrupted update recovery; idempotent or explicitly guarded migrations | v0.1 safe transaction foundation; v0.2 UI completion |
| UBR-U06 | 1–2 | Verify signatures/integrity/version/compatibility/dependencies before install; preserve personal settings/data | v0.1 |
| UBR-U07 | 2 | Order: Preflight → Verify packages → System snapshot → Install → Migration → Validation → required Reboot. Check free space, laptop power/battery, APT/DPKG state, repository authenticity, dependencies, snapshot availability and version compatibility | v0.1 |
| UBR-U08 | 2 | High-risk updates require successfully created **and verified** restore point; insufficient space or failed snapshot stops with explicit explanation | v0.1 |
| UBR-U09 | 2 | Distinguish APT/DPKG repair from full-system rollback; success only after migrations/health checks; never automatically repeat failing release after rollback | v0.1 safety; v0.2 complete Update Center |
| UBR-C01 | 3 | Keep inherited executable/backends; separate catalog lifecycle from OS/executable updates | v0.1 |
| UBR-C02 | 3 | Catalog supports add/edit/hide, category/description/icon/architecture/version/official source/backend/compatibility/featured/deprecated fields | v0.1 schema |
| UBR-C03 | 3 | Signed metadata or catalog package through signed APT; version/schema validation; cache and last-known-good; cached catalog usable offline | v0.1 |
| UBR-C04 | 3 | No arbitrary remote catalog shell/commands; allowlisted backend data; hidden/removed catalog entry never auto-uninstalls installed app | v0.1 |
| UBR-C05 | 3, 8 | v0.1 adds ArtCraft Launcher only, no bulk expansion or separate catalog-admin web system; original Launcher compatibility gate stays | v0.1 |
| UBR-S01 | 4 | Audit Timeshift and installer; prefer EXT4 + RSYNC if suitable, no mandatory filesystem conversion; Btrfs research later | v0.1; Btrfs v0.3+ |
| UBR-S02 | 4 | Create/list/delete restore points with delete confirmation; scheduled/pre-update snapshots, configurable retention and disk monitoring | v0.1 Timeshift integration |
| UBR-S03 | 4, 6 | Restore system snapshot from Live USB; no personal documents in system snapshot defaults; same-disk snapshot is not disk-failure backup | v0.1 |
| UBR-B01 | 5 | Prefer audited Restic: encrypted/incremental/deduplicated personal backups, local disk/external USB/NAS, scheduling, integrity verification | v0.2 |
| UBR-B02 | 5 | Selected-file restore, app configuration and installed-app list backup/restore; Wine prefix only when Wine module exists | v0.2; Wine conditional future |
| UBR-B03 | 5 | Application-consistent accounting/database strategy; do not treat copying an active database as established consistency | v0.2 design/validation |
| UBR-B04 | 5 | No unnecessary plaintext passwords/PINs/tokens/secrets; no cloud destination without user selection; no mandatory private cloud service | All versions |
| UBR-R01 | 6 | Windows-like Recovery Center reuses tools; distinct System Restore, APT/DPKG Repair, Startup Repair, Previous Kernel Boot, Personal Files Restore, full-image recovery and Recovery USB; Reset This PC later | Architecture now; complete v0.3+ |
| UBR-R02 | 6 | Evaluate Timeshift Live environment; research Clonezilla for full-disk/bare-metal restore; no recovery partition required in v0.1 | v0.1 audit; v0.2 USB; v0.3+ image/optional partition |
| UBR-R03 | 6–7 | Destructive restore identifies source, target, capacity and overwrite scope, requires confirmation; no automatic physical format/repartition/overwrite; destructive QA only on explicitly named disposable virtual disk | All versions |
| UBR-Q01 | 7–8 | Evidence-based tests below; preserve baseline priority and original v0.1 criteria; failure/blocker records and no invented compatibility | All versions |

## Acceptance tests

All tests below are **NOT RUN** as of this ledger's creation. Source inspection may inform their implementation but cannot change that status. An executed test must record requirement IDs, source/package/catalog versions and trust key fingerprint, VM configuration and virtual-disk identity, starting snapshot, exact action/fault injection, expected/actual result, exit status/logs, and resulting application/data/ledger/package state. Never use original personal documents or a physical disk for destructive cases.

| Test ID | Requirements | Required observable outcome | Release gate |
| --- | --- | --- | --- |
| UBR-T01 | U01–U03,U06 | Upgrade an installed older CustomOS VM without ISO reinstall; preserve official security sources and personal configuration; record each source/channel/package identity and ledger | v0.1 |
| UBR-T02 | U01,U05,U06 | Skip multiple intermediate versions; apply each necessary migration in order once with compatible final state; rerun does not duplicate effects | v0.1 |
| UBR-T03 | U05,U09 | Lose network during update; transaction remains recoverable, no false success; resume/repair reaches validated state | v0.1 |
| UBR-T04 | U07,U08,S02 | Low disk space or failed snapshot blocks high-risk install before mutation and shows actionable reason; no silent bypass | v0.1 |
| UBR-T05 | U05,U09 | Interrupt VM update on a named disposable disk; recovery identifies transaction, repairs package state separately from rollback, finishes safe resumption | v0.1 |
| UBR-T06 | U05,U09 | Inject migration failure; failure is visible and ledger not falsely successful; guarded rerun completes once; health failure prevents success | v0.1 |
| UBR-T07 | U06 | Invalid package signature, corrupted package, incompatible version/dependency or untrusted repository rejected before installation | v0.1 |
| UBR-T08 | U05 | Start two package-management transactions; lock prevents overlap and stale/interrupted lock recovery cannot corrupt APT/DPKG | v0.1 |
| UBR-T09 | U07,U08 | Preflight records all required checks; battery/power edge cases follow documented risk policy; verified restore point exists before high-risk mutation | v0.1 |
| UBR-T10 | U09 | Roll back a known failing release; failure is recorded and automatic update does not reinstall it; repair does not claim rollback | v0.1 |
| UBR-T11 | U02,U04 | Trigger update/timers in installed CustomOS VM; no CaramOS override path or unnecessary telemetry; official Mint/Ubuntu security updates remain usable | v0.1 |
| UBR-T12 | C01,C02 | Valid catalog-only update changes supported fields/add/edit/hide without full OS/executable update; schema/backend allowlist prevents injected command execution | v0.1 |
| UBR-T13 | C03,C04 | Invalid signature, malformed catalog, unsupported schema/version/architecture rejected; last-known-good remains available; no arbitrary command execution | v0.1 |
| UBR-T14 | C03 | Disable network and browse usable cached catalog with explicit offline/install limits; no dependency on private service | v0.1 |
| UBR-T15 | C04,C05 | Remove/hide a catalog entry for an installed app; app/data/shortcut remain installed; v0.1 scope still only adds official ArtCraft | v0.1 |
| UBR-T16 | S01,S02 | On actually supported EXT4 installation create/list/pre-update and scheduled snapshots; verify restore point; retention/space checks work; delete requires confirmation | v0.1 |
| UBR-T17 | S03,R03 | Modify disposable installed system, restore verified snapshot to identified virtual target, reboot and validate; user-document exclusion verified | v0.1 |
| UBR-T18 | S03,R02,R03 | Restore OS from Live USB without Internet on the named virtual disk; display source/target/capacity/overwrite scope and require confirmation; boot/health validate | v0.1 |
| UBR-T19 | B01,B02,B04 | Restore selected personal files offline from encrypted backup; content/metadata verified; app config/list restoration respects scope; no secret leakage | v0.2 |
| UBR-T20 | B01,B04 | Local/USB/NAS scheduled incremental backup, dedup/retention behavior and repository integrity check; encryption and destination choice verified, no unsolicited cloud upload | v0.2 |
| UBR-T21 | B02,B03 | Use application-consistent database backup/restore fixture with integrity validation; Wine prefix case only after module exists | v0.2 / conditional Wine |
| UBR-T22 | U03 | Development/Beta/Stable selection, signed release pipeline and promotion/rejection behave as documented with test signing keys isolated from production | v0.2 |
| UBR-T23 | R01,R02,R03 | Recovery USB operates on named VM disks; system/package/startup/previous-kernel/file actions clearly distinguished and separately validated | v0.2 USB; full Center v0.3+ |
| UBR-T24 | R01–R03 | Full system image/bare-metal fixture restore and future Reset/optional partition workflow require destructive confirmation and independent restore verification; Btrfs claims only after real audit/tests | v0.3+ |

Original live desktop, installed boot, Cinnamon, Vietnamese input, ArtCraft lifecycle/Craft format tests, memory/CPU benchmark, ISO log/checksum, documentation and no-critical-error criteria continue to apply. VM results cannot be relabeled physical-hardware validation.

## Open decisions and blockers

- Recover the failed builder guest and establish the actual baseline outcome before assigning runtime results.
- Audit current OTA identity/key/channel/timer/telemetry ownership, App Center catalog/backend schema, installer/Live Timeshift capabilities and signed metadata flow before choosing changes.
- Define concrete high-risk update classification and snapshot verification/health-check criteria from source/VM evidence; no bypass is presumed.
- Define package lock boundaries across App Center, APT, unattended/security updates and CustomOS migrations without disabling official security updates.
- Choose catalog trust/key rotation and repository hosting from supported existing mechanisms; no private server or production key is assumed available.
- Personal backup and image restore designs require destination/encryption/recovery-key/consistency decisions and later source audits; they are not v0.1 implementation shortcuts.
