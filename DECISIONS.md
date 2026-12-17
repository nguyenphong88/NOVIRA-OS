# Decisions

### 2026-12-17 • Tách tắt nguồn và khởi động lại Live

Casper bản đã đối chiếu vẫn xử lý snapshot. Chỉ poweroff của phiên Live tạo dấu
trong /run để tránh đẩy bộ cài khi còn đọc squashfs. Khởi động lại vẫn yêu cầu
tháo bộ cài. Generator chỉ mô tả điểm gắn ISO9660 chỉ đọc đã có của Casper
khi đối chiếu thấy /rofs và tệp squashfs. Bỏ xung đột tháo sớm với umount.target
và dùng LazyUnmount cho điểm gắn đó khi thiết bị biến mất. Không ép tháo ổ dữ
liệu. Lưu lại lỗi của từng lượt trong docs/compatibility/novira-preview9-fixes.md.

Start dùng biểu thức toán có giới hạn và chỉ phân biệt bản cài trùng tên trong
bộ nhớ. Không đổi đường dẫn thực thi, tên tệp hoặc prefix. App Center yêu cầu
xác nhận riêng cho từng lượt cài phông Microsoft, mặc định Hủy. Bảo toàn tài
liệu cấp phép Be Vietnam Pro và dừng bước dựng nếu đầu vào đã thay đổi.

### 2026-12-17 • Định danh NOVIRA cho lần cài mới

Đặt GRUB_DISTRIBUTOR từ brand.json trong cả hai tệp gốc mà bộ cài nhận được. Chỉ đổi tài khoản và tên máy Live trong cặp tham số Casper đã xác minh. Giữ ID hệ điều hành, tên gói và nhận diện chính xác của nhà cung cấp cập nhật. Khôi phục nội dung tệp Mint khớp danh mục dpkg thay vì nhận các kho gói và diễn đàn đó là của NOVIRA. Không thêm tác vụ đổi NVRAM, tên người dùng hay hostname của máy đã cài. Xem docs/compatibility/novira-efi.md.

## 2026-12-11 NOVIRA owner additions and ordering

- Later owner instruction authorizes uploading source to their own GitHub after this work, creating a public repository if absent. This is a narrow override of earlier no-push/no-public-repository rules, not permission to publish ISO/VM/artifacts/secrets or contact/push upstream. Root owns destination/auth/publication. Audit full reachable history and inherited release/scheduled/upload workflows; resolve/exclude unclear material rights from the actual published history. Preserve component licenses/attribution; free/open-source intent does not permit blanket relicensing of upstream or third-party assets. Audit: docs/security/public-source-audit.md.

- Official product name is NOVIRA, credit `A project by Dong Duong Tech`, palette navy/cyan/bronze. Extend centralized branding and reversible package adapters; retain historical notices/CustomOS identifiers until compatibility, migration and rollback effects are assessed. Branding is not authorization for blanket OS-ID/package/EFI rename.
- Windows-10-inspired Cinnamon usability is mandatory v0.1 scope: taskbar/Start/pinning/grouping/tray/Show Desktop, Nemo, native Settings, shortcuts, light/dark and Lite/Standard. Boot logo/wallpaper alone cannot satisfy the desktop gate. Windows7/11 remain future styles.
- Follow owner-approved order: exact dev5 shutdown/install/reboot/GPT validation first, desktop + NOVIRA assets together, VM visual/function/performance tests, Plymouth/installer + distinct ISO install/reboot, remaining v0.1 gates, then staged Bridge validation/integration. Do not carry dev4 PASS forward to dev5 or NOVIRA.
- Supplied `novira_materials` are source references to preserve, not verified historical vectors. Reconstruct separated drum/halo/wordmark/credit/background with documented usable Dong Son/Ngoc Lu references. Only drum rotates clockwise geometrically from one master, linear seamless; fixed text/halo/background. Static fallback/no boot wait; measure VM impact before official ISO integration.
- Owner explicitly requests small offline packaged wallpapers. Audit upstream endpoints/timers/selectors before isolation, preserve personal wallpaper choices/files. Do not presume every bundled wallpaper is remote. Optional live wallpaper via App Center is future work, no default fetch/daemon/cloud dependency.
- New App Center exception is ArtCraft plus Mister Download Manager after official source/license/release/integrity checks. This supersedes ArtCraft-only limits in older records without authorizing bulk catalog expansion.
- New Windows Bridge brief supersedes research-only Wine restriction: real independent `novira-windows-bridge.deb`, native GTK, existing EXE/MSI mechanism audit first, explicit execution confirmation, per-app prefix/shared runner where appropriate, no root Wine/no prefix-as-sandbox claim. Signed versioned allowlisted profiles cannot run arbitrary remote shell; preserve user data on uninstall. Implement staged after base stabilizes; advanced Phase2/3 must not delay first stable ISO. USB Token restrictions unchanged.
- Trace new requirements/tests in docs/architecture/novira-requirements.md, initially NOT RUN. Original update/backup/recovery and release criteria remain applicable. Quota/host/physical-disk/publishing constraints unchanged.

## Earlier decisions and evidence

- 2026-12-09: Retain original repository structure and Git history. Development branch `customos/develop`; official remote named `upstream`, push URL `DISABLED`. No origin/public fork created.
- Pin the exact inspected upstream commit `0da43babd28467a667dfd05e55ad8fff3ac862c6` (tag `ota-1.5.4.5`), with bundled App Center `2ff73bb661424c253ba75f758a4896db6b18abd5` (`v1.2.0`). This is a source pin, not a verified ISO release or signature. Latest full ISO tag seen locally is v1.5.4 at bfb5e41f3d248dddd2974432d20e976fc5288421.
- Build baseline from a fresh Linux filesystem checkout at that pin, not the Windows CRLF checkout. Windows Git has symlinks=false; symlink placeholders and executable metadata require native Linux checkout.
- Prefer portable QEMU + dedicated Ubuntu guest to changing the Windows host. WSL is absent; no Windows feature/service installation is authorized. Root is permitted only for guest build/test operations. No host /dev or physical disks are passed through.
- Preserve source unchanged for baseline; authenticate ISO outside builder, review remote installer content first, record mutable dependencies. A pinned repository alone does not make this upstream build reproducible.
- GetCraft is archived and directs users to official ArtCraft. Use the official successor, subject to actual Linux lifecycle/input/document tests. No claim of complete Office compatibility.
- CustomOS uses overlays/packages/configuration. Separate distribution/App Center update channels before any custom RC; keep Mint/Ubuntu security updates. Do not merely disable all updating.
- Retain upstream AGENTS.md content and append CustomOS rules. Owner constraints override conflicting upstream publishing/migration directions.
- 2026-12-09 addendum: preserve the exact attached [update/backup/recovery brief](docs/architecture/update-backup-recovery-addendum.md); track implementation and acceptance using [UBR requirement/test IDs](docs/architecture/update-backup-recovery-requirements.md). This supplements the original v0.1 scope and unchanged-source baseline gate. Documentation is not implementation evidence.
- Separate three update sources: Mint/Ubuntu security/base packages, independent CustomOS system packages, and application/App Center updates. Retain APT/DPKG, migration ledger and audited upstream modules; isolate identities/endpoints/timers/package names/channels/keys. Prepare signed APT/PPA/static repository architecture in v0.1; no private backend is mandatory. Development/Beta/Stable channels and automated signed package pipeline are v0.2 delivery.
- Adopt update sequence preflight â†’ verify packages â†’ system snapshot â†’ install â†’ migration â†’ health validation â†’ required reboot. High-risk changes require a successfully created and verified restore point. Define risk/snapshot/health policy from source evidence before implementation; failed space/snapshot checks stop high-risk updates. Lock package transactions, log/dry-run/resume, guard migrations, preserve personal state and suppress automatic retry of a rolled-back failing version. APT repair is distinct from full rollback.
- Separate signed/versioned/schema-validated App Center catalog from executable/OS lifecycle, retain cache/last-known-good offline behavior and allowlisted backends. Remote metadata cannot execute arbitrary commands/scripts. Hide/remove must preserve installed apps. v0.1 adds ArtCraft only and no catalog administration server.
- Audit Timeshift and actual installer/Live support first; v0.1 prefers EXT4 + RSYNC without forced filesystem migration. Integrate snapshot creation/list/delete confirmation/schedule/retention/space/pre-update/Live restore controls, exclude personal documents by default, and distinguish same-disk snapshots from independent backups. VM update/restore tests are v0.1 gates.
- Prefer Restic for v0.2 encrypted incremental/deduplicated personal backups with local/external/NAS targets, integrity verification and selected files/config/app-list restore. Database/accounting backup must be application-consistent; Wine prefix support is conditional on the future module. Do not store unnecessary plaintext secrets or choose cloud for the user.
- Recovery USB is v0.2; complete Recovery Center, Reset This PC, full images, optional recovery partition and Btrfs research are v0.3+. Evaluate Clonezilla rather than invent an image backend. No v0.1 recovery partition requirement. Every destructive restore displays source/target/capacity/overwrite scope and requires confirmation; destructive automated tests use named virtual disks only.
- Audit/remove unnecessary upstream telemetry and collect no user data by default. No claim that this is already implemented. Preserve original hardware, Cinnamon, native technology and no-private-cloud constraints.
- Recovery inspection established baseline completed successfully at 18:01:41+07:00 before the later systemd PID1/kernel panic under WHPX. Preserve panic evidence; do not attribute the cause without proof. Builder resumed through TCG using the same disk after a project-local disk copy; qemu-img check on the copy found no QCOW2 structural errors. This is not a full filesystem integrity certification.
- Owner's latest quota rule replaces original five-hour 10% threshold: use actual get_usage_limits observations and stop safely if either 5h remaining <5% or weekly <2%. Check at milestones/before long operations; account-wide usage may change from other chats. No invented percentage and no claim of continuous unattended monitoring.

- 2026-12-11: QA virtual disks use explicit restricted project basenames and independent UEFI vars. A reused persisted HD boot entry can override a CD boot preference; verify actual firmware and /proc/cmdline, not the launch request alone. Preserve the installed dev2 evidence disk for subsequent read-only audit.
- 2026-12-11: Preserve compatibility OS IDs and the existing dev2 EFI/caramos evidence disk. Actual fresh dev4 installation selected EFI/customos with a CustomOS firmware entry and booted successfully. No migration/update/restore across these EFI names was tested. Trace actual GRUB generation before changing core scripts; dev4 visual title/theme passed, while its GPT-name regression requires the separate Live0.1.2/dev5 retest.

- 2026-12-12: Owner approves cleanedrevision4. Use productioncanonicalmodule and
  exactpreviewgeometry/colors. KeepPlymouthassetsinindependentdata-onlypackage,
  stablecustomosalternativealiastonewtheme; validateactualinitrdcopybeforeISO.
  VMvisualapprovaldoesnotfollowfromownerdesignapproval. Preserveoriginaldev5
  disk, useoverlayforbootdiagnostics; nofalseRAMsnapshotclaimafterpflashfailure.

### 2026-12-13 Desktop and application boundaries
- Keep the local installed search and exclude unfiltered App Center suggestions from Cinnamenu. The App Center remains responsible for the curated catalog.
- Reuse Slick Greeter authentication. Center the account prompt without changing PAM or enabling automatic login by default. Large avatar remains open.
- Require user-selected local VC14 and original app installer to select a per-app prefix. Validate runtime by digest because both reviewed Microsoft bootstrappers have x86 headers. No redistribution. Never loosen permission checks for legacy lab1 prefixes.

### 2026-12-13 Handling existing Cinnamon accounts
- Do not reset user profiles. Cinnamon updates schema defaults while preserving saved values. Offer explicit Start layout changes and undo in Appearance. Only known legacy defaults on menu instance 0 are eligible. Reject conflicting undo. Preserve other user settings and pins.
- Test Desktop and Wine on separate read-only review CDs. The VC14 media stays local and excluded from the OS, Git and publishing.

- 16 Dec 2026. Keep MintReport, Ubiquity and Windows Transfer with pinned presentation patches. Preserve original package identity and upstream copyrights. Do not relabel a Linux Mint distribution upgrade as NOVIRA. Retire vendor app URI and redundant autostarts. Prefer separate packaging of local transfer components before removing shared OTA code.
- Bridge is limited to a dedicated development output. Do not merge 138 upgrades into the standard image implicitly. Treat the live APT plan and builder APT plan separately.

## 2026-12-16 • Keep Bridge optional
A valid desktop entry and icon do not establish application compatibility. Keep lab11.2 separate while the Wine 9 launch failure is unresolved. Keep fractional scaling opt-in with Cinnamon handling mode application and rollback.

### 2026-12-16 • Calendar, search and Nemo
Reuse the installed calendar calculation when present, the notification applet's live list and Cinnamenu's search field. Keep the original calendar and full notifications available. A Nemo location widget preserves native mount and context actions. Show the filesystem root and mounted volumes without auto-mounting or inventing Windows drive letters. Scope the Preview 8 overlay to one account and keep its undo separate from the optional v1 tray. New images use the desktop defaults package.

### 2026-12-17 • Preview 9 Bridge trial

Owner now prioritizes an integrated local Bridge test image. Use the distro runtime and lab12.4 with confirmation before execution and the original handler available for undo. Make this the default only in the new account template, never overwrite existing user preferences. Keep the WineHQ Devel comparison on a separate private QA disc. This overrides the earlier separate-kit preference for the test image only. It does not establish Zalo support or public release acceptance.

### 2026-12-17 • Phân tách gói thử khỏi bản ISO đã xác minh

Giữ nguyên Preview 9 đã băm. Gói Bridge trong ảnh là lab12.4, không tự động merge lab12.5/6/7. Duy trì trình quản lý và kho APT Mint/Ubuntu đã có. Cây thiết bị NOVIRA lab1 chỉ giúp xem thiết bị cục bộ, không tự động cài driver và không gửi yêu cầu hỗ trợ. Microsoft Core Fonts chỉ là mục tùy chọn, cần sửa preseed EULA trước khi phát hành. Không chép font Microsoft vào ISO.
