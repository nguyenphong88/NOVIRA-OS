# Update and recovery source audit

Date: 2026-12-09. Scope: user addendum on OS Update, App Catalog, Backup & Recovery; local CaramOS commit `0da43babd28467a667dfd05e55ad8fff3ac862c6` and official tool documentation. Read-only architecture review. No update, snapshot, restore, interrupted-update, or ISO runtime acceptance test was executed for this report. Earlier downloaded Cinnamon runtime-code review remains incomplete / NOT RUN; this report is not security certification.

## Reusable update source and concrete gaps

Paths below are relative to `packages/caramos-ota/usr/lib/python3/dist-packages/` unless otherwise stated.

| Owning source actually read | Present behavior | CustomOS implication |
|---|---|---|
| `caramos_ota/privilege.py`, `constants.py` | Root check; exclusive nonblocking flock on `/var/lib/caramos-ota/lock`; inherited lock descriptor checked against inode/device. | Reuse mechanism with separate identity/state path. This serializes OTA only; respect APT/DPKG locks too and coordinate App Center, snapshots and repair. Never delete lock files to override a running manager. |
| `caramos_ota/apt.py`, `constants.py` | DPKG lock wait 120s, noninteractive confdef/confold, interrupted DPKG journal detection, configure-a, fix-broken install, version-specific downgrade. | Reuse checked operations; repair is not full filesystem rollback. Audit scope of WPS maintainer-script rewriting in `package_scripts.py` before inheriting it. Preserve error statuses. |
| `caramos_ota_update/ledger.py` | Schema 1 ledger, validates records/duplicate IDs, atomic replacement, marks migration only after successful execution. Missing post-legacy ledger is rejected. | Keep durable applied IDs and explicit migration baseline. Do not rename/drop ledger while pretending migrations ran. Atomic replace is not proof of power-loss durability: no fsync is present. |
| `caramos_ota_update/runner.py`, `state.py` | Running/completed/current migration and failure recorded; pending plan skips applied IDs; time-limit stop occurs between migrations; dry-run avoids executing migrations; successful plan finalizes version and transaction. | Good basis for skip-version and restart handling, but a crash between side effects and mark_applied reruns partial work. Every CustomOS migration needs idempotence or guard and failure-injection tests. Current success means runner finished, not that boot/input/App Center health checks passed. |
| `caramos_ota/state.py`, `logging_utils.py` | Schema 2 state JSON, atomic replace, last 20 transactions, daily timestamped log at `/var/log/caramos-ota/`; corrupt state copied aside then default state created. | Retain logs and transaction linkage across reboot; distinguish interrupted/corrupt/unknown from success. Add package manifest, snapshot ID, channel, health outcomes and recovery evidence without secrets. No complete user-facing history UI is established by this audit. |
| `caramos_ota/auto_update.py`, `diskspace.py` | Low battery threshold 50%, APT/OTA busy guards, disk estimates including root/boot/archive, metered/live/overlay checks; same failed automatic update stops retrying. | Useful preflight pieces. No verified system snapshot availability gate; fixed migration disk estimate cannot include future snapshot size. Keep lock across plan, snapshot, install and validation. |
| `caramos_ota/cli.py:do_repair` | Best-effort repair prints errors but then prints repair finished. | Do not equate completion of repair command with healthy package state. Require post-repair dpkg audit/dependency checks and return accurate result. |
| `caramos_ota/cli.py:do_rollback` | Explicitly declines automatic filesystem-migration rollback. Loops package removal/downgrade; logs failures but subsequently marks transaction rolled_back unconditionally. | Cannot expose this as verified System Restore. Fix failure aggregation if reused; retain best-effort package repair separately from Timeshift restore. Old package availability is not guaranteed. |

No Timeshift or general pre-update system snapshot integration was found by text search in `caramos_ota/*.py`. A wallpaper migration has local file backups, which are not whole-system snapshots. No full post-update health-check suite is established by the runner source. No CustomOS signing key, repository, release channel, snapshot UI or recovery API has yet been implemented by this audit.

## Three update sources with separate trust

1. Mint/Ubuntu: retain official sources/keyrings and security update mechanisms. Their packages remain managed by APT/DPKG; CustomOS must not mask all updates to prevent branding changes.
2. CustomOS system: proposed separately named packages for branding, desktop defaults, localization, profile controller, update policy and migration payloads. Publish via signed APT metadata (Launchpad or static repository); no application backend server is required. Dedicated keyring under `/usr/share/keyrings`, source scoped with Signed-By, explicit repository origin/priority and package ownership. Development/Beta/Stable are architecture requirements now; operational channel UI and automated release pipeline remain v0.2. Never silently mix candidates from channels.
3. Applications/App Center: executable package and catalog package independently versioned. Reuse present backend; catalog accepts declarative identifiers/approved installer types, official URLs, architecture and compatibility metadata, never arbitrary remote shell. Signed catalog package/metadata, schema validation, atomic cache promotion and last known good offline cache. Hiding/removing catalog entry never removes installed application. ArtCraft Launcher is the only planned v0.1 addition; its own app lifecycle is separate from system migration version.

Source evidence: current upstream feed `packages/caramos-ota/etc/apt/sources.list.d/caramos-ppa.sources` points at Launchpad `vietnamlinuxfamily/caram-os`, noble, scoped keyring. `caramos_ota/app_center.py` downloads signed latest.json from upstream GitHub releases, validates manifest fields and SHA256 and only installs newer versions. Keep equivalent trust checks while replacing distribution-specific identity/endpoints/package names/timers/keys in CustomOS, and test upstream package updates cannot overwrite CustomOS files. Signed metadata authenticity, dependency resolution, architecture and version compatibility are separate checks. Pin and verify selected package artifacts; do not treat HTTPS alone as package signing.

No private release key belongs in source or ISO. Use a temporary test repository and ephemeral test key in isolated VM to test valid/invalid signatures before any real release. Keep published stable keys under the control of the designated release authority; no public publish was authorized.

## Privacy / endpoint inventory

`caramos_ota/stats.py` sends daily POST to `https://caramos.vietnamlinuxfamily.net/api/active`, defaults ON if `/etc/caramos-ota/stats.conf` is missing/unreadable. Payload includes daily hash from machine-id, OS version/edition, home/school/business role/org grouping and pending-update reason. Daily rotation is not equivalent to no data collection. CustomOS requirement is no default collection: remove upstream call path or make disabled fail-closed policy and test installed as well as live sessions. An off switch alone with default-on fallback is insufficient.

`caramos_ota/notices.py` fetches `https://caramos.vietnamlinuxfamily.net/api/thong-bao`; `caramos_daily_wallpaper/core.py` uses `/wallpapers/photos.json`. These are external features rather than necessary package security feeds. Disable/remove unnecessary upstream contact in CustomOS and inventory first-login/help/driver submission endpoints separately before RC. Do not equate optional user-initiated support submission with authorization for automatic telemetry. Verify with network capture using dummy VM identities; retain no personal data in logs.

## Timeshift for v0.1

Official maintained project is Linux Mint's Xapp Timeshift, rather than the original Tony George repository. It supports rsync/hardlink snapshots, retention schedules and restore from a live system. Personal home contents are excluded by default. Use existing UI first; do not invent a Recovery Center API. [Official Timeshift repository and documentation](https://github.com/linuxmint/timeshift).

GPL-2+ is declared by upstream Debian copyright; keep notices and source compliance. [Timeshift copyright](https://raw.githubusercontent.com/linuxmint/timeshift/master/debian/copyright). Tags page was fetched but is cached and not sufficient to assert latest package version; resolve the Mint/Ubuntu APT candidate and its dependencies in the actual ISO, record version and source. [Timeshift tags](https://github.com/linuxmint/timeshift/tags).

v0.1 target: installer EXT4 plus RSYNC, preserve current filesystem unless actual installer tests show incompatibility. Snapshot destination must be Linux filesystem supporting metadata/hardlinks; confirm mounted UUID/device, space and permissions. Include root system files, dpkg database, CustomOS packages and migration ledger in recovery scope; exclude personal documents and backup destination. Audit `/boot`, ESP and bootloader recovery per actual partition layout. Do not assume snapshot restores firmware/partition tables or proves bootability. Snapshot on the same disk cannot protect against disk failure.

Proposed update flow after baseline:

- Preflight read-only plan: disk and snapshot capacity, AC/battery, dpkg state/locks, trusted repository metadata, dependency simulation, architecture/version/channel compatibility and required recovery tool availability.
- Download/verify planned immutable package versions, retain logs, reserve working/snapshot room; revalidate plan while holding transaction lock.
- For a high-risk update, require successfully completed and listed Timeshift restore point on the expected device, with capture log and snapshot identity linked to transaction. Existing snapshot listing alone does not prove restore health: VM restore rehearsal is a release gate. Snapshot failure, unavailable destination or insufficient space blocks the high-risk install with an explicit reason.
- Install, run guarded migrations, then health-check DPKG/dependencies, Cinnamon/input/App Center and required services. Defer full success until required checks complete; mark reboot-required accurately and finalize boot health after reboot.
- Recovery uses Timeshift UI from running system or Live ISO. Destructive restore must show exact source snapshot and target virtual disk/partitions, overwritten scope and confirmation; no unattended physical disk operations. Restore OS and ledger consistently. Keep an external recovery journal/failed-update fingerprint so restoring old snapshot does not erase the quarantine and immediately reinstall the failed update. A post-restore guard must be tested before automatic updates are enabled.

Timeshift upstream documents restore hooks under `/etc/timeshift/restore-hooks.d`; current source and installed CLI must be checked before creating any adapter. No hook was installed here. Avoid parsing translated UI text to decide snapshot success. Inspect exact installed CLI help/exit behavior and metadata before implementation.

## Restic personal backup for v0.2

Restic is maintained, BSD-2-Clause, with official latest release resolving to 0.20.0 during this review. Actual distro candidate is still unverified. [Repository](https://github.com/restic/restic), [official release](https://github.com/restic/restic/releases/tag/v0.20.0). Official documentation covers local/SFTP storage, encryption, backup, JSON scripting and scheduling. Local disk, USB and an appropriately mounted NAS or SFTP destination require no custom cloud. [Restic documentation](https://restic.readthedocs.io/en/stable/).

Use encrypted repositories with explicit destination consent, incremental deduplication, user-selected files/configuration and application list manifest. Default excludes keys/PINs/secrets and unneeded credential stores; Wine prefix backup only when Wine exists and apps are stopped. Database/accounting backups require application export or consistent database dump, never assume a file copy of an active database is valid. No hardcoded passwords or credentials in process arguments/logs; decide credential storage and recovery separately.

Supported verification includes metadata check and full data check; test restores into a staging directory and compare fixture hashes. [Restic quickstart](https://restic.readthedocs.io/en/stable/010_introduction.html). Selected-file restore uses include/exclude; path selects snapshot, not necessarily restored subset. [Restore documentation](https://restic.readthedocs.io/en/stable/050_restore.html). Retention removes snapshot references via forget and unused data via prune; prune locks repository and needs scheduling/space, then integrity check. [Retention documentation](https://restic.readthedocs.io/en/stable/060_forget.html). No personal backup feature was implemented or tested here.

## Clonezilla research for v0.3+

Clonezilla GPL v2 provides offline partition/full-disk imaging; mounted source imaging and incremental backup are not supported. It is a future bare-metal recovery option, separate from Timeshift system restore and Restic personal files. [Official Clonezilla overview](https://clonezilla.org/). Current download page lists stable 3.3.5-7, signed checksum links and DRBL verification fingerprint; actual downloaded ISO still requires independent key verification and hash check. [Official downloads](https://clonezilla.org/downloads.php). No Clonezilla integration or disk image test occurred. Do not create a broad destructive recovery wrapper for v0.1.

## Required VM evidence before acceptance

All below are NOT RUN for CustomOS:

- Update old to new and skip intermediate versions; retained settings/documents; ledger IDs exactly once after successful migrations.
- Network loss/download corruption/invalid package signature; dependency incompatibility; low root/boot/snapshot space; absent/failed Timeshift snapshot; concurrent APT/App Center/OTA.
- Interrupt before snapshot, during package install and mid-migration on a named disposable virtual disk; repair then resume without falsely marking success; rerun migration guard.
- Malformed/invalid-signature/incompatible-schema catalog, offline last known good catalog; removed catalog entry leaves installed app.
- Create/list/delete-confirm/schedule/retention snapshots; restore installed OS and ledger, reboot; restore from CustomOS Live USB with network disconnected. Verify personal fixture hashes unchanged and failed update quarantined after rollback.
- Later Restic encrypted backup, verify, selected-file offline restore and application-consistent database recovery; Clonezilla only in future scope.

Retain package plans, signed fixture metadata, SHA256, transaction/snapshot IDs, build and boot logs, screenshots and target VM disk identity. Do not label any of these features complete from source review alone.
