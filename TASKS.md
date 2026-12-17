# Tasks

## dev28 • Sau Preview 9

- [x] Kiểm tra tắt nguồn, yêu cầu tháo bộ cài khi restart, USB giả lập
  và nhật ký đọc đĩa với bản sửa nạp vào phiên Live. Xem
  [báo cáo dev28](docs/compatibility/novira-preview9-fixes.md).
- [x] Sửa Start tính nhầm 7-zip, thử phép tính thật. Kiểm tra hộp thoại
  phông Anh, Việt và thao tác hủy. Thử cài lại và gỡ Device Manager ở chroot.
- [ ] Chạy lại từ ISO tích hợp với generator ngay từ boot. Kiểm tra
  shutdown qua Cinnamon, Plymouth, thoát sau cài đặt, reboot từ đĩa riêng,
  chữ trên console, lỗi D-Bus lúc tạo người dùng và độ trễ màn đen.
- [ ] Thử máy thật Latitude 7480, kiểm tra nháy hình. Kiểm tra lối tắt
  EXE/MSI trùng tên với Bridge thật, kiểm thử Linux còn bỏ qua, nâng cấp gói
  và hoàn tất rà soát bản cuối. Chưa công bố hoặc xác nhận tương thích.

## NV-BRIDGE-APPS — phiên Codex độc lập từ 2026-12-16

- Theo yêu cầu mới nhất, ngừng điều phối Bridge bằng sub-agent. Phiên Codex riêng chạy GPT-6.3 Astra High trên nhánh `codex/novira-bridge` từ ce10c55. Mã phiên trong `artifacts/bridge-task/status.log` cục bộ. Thay thế phân công /root/bridge_apps trước đây. Không khởi chạy thêm phiên trùng.
- Dành riêng dev23 Live (QMP 58243, serial 58225) cho Bridge đến khi xác nhận đóng VM. Task ISO giữ dev24 và builder. Không chỉnh cùng lúc mã Bridge, không dùng chung VM, không tự gộp nhánh.
- Khi nhận báo cáo, đối chiếu `git log ce10c55..codex/novira-bridge`, tài liệu `docs/compatibility/novira-bridge-independent.md` trên nhánh đó, tệp thử và mã băm. Đánh giá riêng khả năng mở lại Zalo, HTKK, iTaxViewer, MISA SME và lưu dữ liệu giả. Chỉ tích hợp sau khi kiểm thử độc lập trên nền ISO đích.

- NV-SEC release gate [security and privacy review](docs/security/novira-release-review.md). Final artifacts NOT RUN. Repeat after package changes.

## 2026-12-13 · sau Preview 3

- [Preview 4](docs/compatibility/novira-dev11.md) đã dựng 6 gói và chạy 111 kiểm thử Linux. Cần thử trên đĩa con sạch, kiểm tra wallpaper, giao diện, gói, người dùng cũ và quyền riêng tư trước khi dựng ISO. Preview 3 giữ nguyên.
- NV-08 [Windows Bridge](custom/windows-bridge/README.md) trên dev11 đã cài Wine32 và Wine64, thử hủy EXE, cài MSI và khôi phục liên kết. Zalo chưa mở được. Cần kiểm tra reboot, chẩn đoán đồ họa và vòng đời tiến trình, tiếp tục HTKK và iTaxViewer sau xác minh. Chưa tích hợp Bridge vào ISO.

## NOVIRA owner order — 2026-12-11

This table supersedes older waiting/stale wording below. Historical records remain evidence for their named artifacts only. Detailed new checks: [NOVIRA requirements](docs/architecture/novira-requirements.md).

| ID | Task / owner | State / evidence |
|---|---|---|
| NV-00 | Merge official name/credit, desktop/Bridge/wallpaper requirements / documentation | Recorded in PROJECT/ROADMAP/AGENTS/DECISIONS and NV requirement ledger; documentation is not implementation |
| NV-01 | Exact dev5 shutdown diagnosis/install/reboot/GPT regression / master | OPEN: build/hash/metadata/UEFI Live PASS; install/reboot/GPT runtime NOT RUN; shutdown read errors unresolved. Preserve earlier disks/failures. |
| NV-02 | Windows-like taskbar/Start/Nemo/shortcuts/Settings/light-dark and NOVIRA identity / scoped implementation | REQUIRED v0.1; existing CustomOS adapters/partial evidence reusable, new acceptance NOT RUN |
| NV-03 | Layered SVG drum/halo/wordmark/credit/background and complete asset exports / scoped branding | NOT RUN: supplied materials not historically verified; source/rights comparison required, only drum geometric clockwise rotation |
| NV-04 | Audit/detach upstream wallpaper servers/timers/default selectors; local packaged collection / scoped desktop | NOT RUN; preserve personal choices/files, no default downloads. Live wallpaper future optional App Center work |
| NV-05 |2CPU/4GiB visual/function/performance tests at1024x768,1920x1080; Plymouth/static fallback / master QA | NOT RUN; no boot-delay requirement and no NOVIRA acceptance from older ISO |
| NV-06 | Distinct NOVIRA ISO integration plus exact install/coldboot/reboot / master | NOT RUN after NV-01–05; no host/physical disk changes |
| NV-07 | ArtCraft plus official Mister Download Manager audit/lifecycle; remaining v0.1 input/update/Timeshift gates / scoped owners | OPEN; only these two catalog additions authorized, no bulk expansion |
| NV-08 | Windows Bridge Phase1 independent GTK DEB/backend/MIME/prefix/shortcuts / scoped compatibility | [Source audit](docs/compatibility/novira-windows-bridge-audit.md) complete. [7-Zip EXE/MSI x64 tested](docs/compatibility/novira-wine-7zip.md) on dev10 only. x86 blocked. GTK/Nemo integration NOT RUN. |
| NV-09 | Bridge Phase2 signed profiles/dependencies/manager/diagnostics; Phase3 backups/accounting/token research | PLANNED, NOT RUN; must not delay first stable ISO |

## Existing task/evidence history

| ID | Task / owner | State / evidence |
|---|---|---|
| P0-01 | Host inventory / master | DONE: Windows 10.0.26300, Ryzen 5700X 8C/16T, 34,284,838,912 RAM bytes, E free initially 200,480,305,152 bytes; WSL absent, Docker/QEMU absent from PATH |
| P0-02 | Clone history + submodule / master | DONE: root 0da43babd28467a667dfd05e55ad8fff3ac862c6, App Center 2ff73bb661424c253ba75f758a4896db6b18abd5 |
| P0-03 | Core build audit / core agent | DONE static: docs/upstream/customos-core-audit.md |
| P0-04 | Apps/ArtCraft audit / apps agent | DONE static: docs/upstream/customos-apps-audit.md |
| P0-05 | OTA/localization/security / security agent | DONE static: docs/security/customos-initial-audit.md |
| P0-06 | Dedicated Ubuntu 24.04 VM / master | DONE: signed image, WHPX guest boot + SSH, native ext4 source checkout and tools; no host installation |
| P0-07 | Authenticate source Mint ISO and review downloaded installers | DONE for initial build inputs: signed manifest + actual ISO hash matched; Tela reviewed; guard acceptance/rejection tests PASS |
| P1-01 | Build unchanged-source CaramOS in guest ext4 | PASS: completed 18:01:41+07:00, exit0/cleanup0; recovered evidence after later VM panic; host ISO checksum matched. Runtime limits tracked separately in P1-02/03. |
| P1-02 | Baseline BIOS/UEFI boot/live/install/reboot | BIOS/UEFI Live and BIOS install PASS; identical second cold boot reached installed Cinnamon, first timer panic remains OPEN stability issue; installed casper-md5check residual failure requires scoped fix |
| P1-03 | Consistent 4 GiB RAM/CPU baseline | Measured idle10x1s after5min warm-up: Total-Available913.17MiB, guest CPU0.0%; TCG only, raw JSON/sysfs under artifacts/qa; browser/office workload pending |
| P2-01 | Branding/desktop overlay packages | Data/adapter actual Live install + WebKit render smoke; desktop DEB6 Linux tests + actual fresh-profile values PASS; new-login layout/shortcuts NOT RUN |
| P3-01 | Minimal catalog + ArtCraft lifecycle | Catalog/UI/official pinned recipe packaged; offline Live picker works with CustomOS logo; finalUI0.1.1 notice runtime NOT RUN; ArtCraft lifecycle/signedcatalog remain OPEN |
| P4-01 | Performance profiles and input matrix | Actual GTK Telex produces Tiếng Việt; remaining input matrix and Lite/Standard controls OPEN |
| P5-01 | Isolate CaramOS OTA/App Center channel; preserve Mint/Ubuntu security updates | b72362d source +8 Linux temp-root DPKG/APT tests PASS; not integrated/runtime validated; OTA Cinnamon/Nemo triggers still BLOCK release |
| P5-02 | ISO license/source/asset inventory | OPEN; root GPL does not cover all assets |
| P1-04 | Guard installer graphical launch / master integration | Integrated; actual dev4 normal GUI launch reached populated Vietnamese page and Quit confirmation before partitioning. Scoped PASS; exact dev5 install/cleanup remains a separate gate. |
| P1-05 | Regenerate ISO full package inventory, preserve removal policy / master | Generator7 Linux tests PASS; dev5 exact2076 package metadata verified, removal policy unchanged; see exact-artifact dev5 report for hashes and pending installation. |
| UBR-00 | Record owner's addendum + traceable requirements/test IDs / core documentation agent | DONE documentation only: docs/architecture/update-backup-recovery-addendum.md and update-backup-recovery-requirements.md; no implementation/test claim |
| UBR-01 | Audit actual OTA identity/endpoints/timers/package names/keys/telemetry; preserve Mint/Ubuntu security / master assigns named component scope | OPEN v0.1; UBR-U01–U04,U06; no default telemetry |
| UBR-02 | Package/repository architecture, transaction ledger/locks/logs/dry-run/resume, high-risk verified snapshot and health gates / master assigns | WAITING baseline + source audit; v0.1 UBR-U05–U09; tests T01–T11 NOT RUN |
| UBR-03 | Separate signed catalog/schema/cache/backends and ArtCraft-only integration / master assigns | WAITING baseline + source audit; v0.1 UBR-C01–C05; tests T12–T15 NOT RUN |
| UBR-04 | Audit installer/Live Timeshift; EXT4 + RSYNC if compatible; snapshot controls/retention/space/restore / master assigns | WAITING baseline + source audit; v0.1 UBR-S01–S03; tests T16–T18 NOT RUN |
| UBR-05 | Complete Update Center and Development/Beta/Stable release pipeline / master assigns | PLANNED v0.2; UBR-U03,U05,U09; T22 NOT RUN |
| UBR-06 | Restic personal encrypted backups, targets/schedule/integrity/file/config/list restore and database consistency / master assigns | PLANNED v0.2; UBR-B01–B04; T19–T21 NOT RUN; Wine-prefix backup conditional future |
| UBR-07 | Recovery USB; distinguish repair/rollback/startup/kernel/files; destructive target confirmation / master assigns | v0.1 design/Live restore validation, v0.2 USB; UBR-R01–R03; T18,T23 NOT RUN |
| UBR-08 | Full Recovery Center/Reset/full images, Clonezilla research, optional partition/Btrfs / master assigns | DEFERRED v0.3+; UBR-R01–R03; T24 NOT RUN |

Additional audit: docs/architecture/customos-desktop-performance-audit.md identifies existing taskbar, shortcut and ZRAM configuration; runtime checks remain NOT RUN. Quota API now discovered and read: mcp__codex_app__get_usage_limits. Check at milestones/before long operations; stop safely if either 5h remaining <5% or weekly <2%, as owner most recently requested. Do not infer unavailable percentages.

Master owns project documents and tools/customos. Agents own only their named audit reports. No concurrent edits to upstream components. New assignments must name files explicitly.

Documentation exception for this assignment: core documentation agent owns AGENTS.md, PROJECT.md, ROADMAP.md, TASKS.md, DECISIONS.md, CHANGELOG.md and the two named addendum/requirement files; master retains PROGRESS.md and guest recovery. Requirements recorded do not authorize publication, real-disk restore or new host installations.

### 2026-12-11 dev2 validation

- Dev2 build, independent SHA256 and ISO metadata checks: PASS; normal UEFI Live smoke: PASS.
- Named64GiB virtual-disk installation: RUNNING; installed reboot: NOT RUN.
- Wallpaper first-login writer: FAILED in dev2; runtime0.1.3 source fix prepared, Linux validation pending. Cinnamenu logo instance config verified CustomOS.
- See docs/compatibility/customos-dev2-vm-validation.md; these results do not close v0.1 release criteria.

- 2026-12-11 dev2 installation to named64GiB virtual disk, UEFI boot from disk without ISO, graphical login/Cinnamon/Start/Nemo/SuperE: PASS smoke with disclosed diagnostic console args. GTK Telex sample: PASS. Installed integrity/OTA guard smoke: PASS scoped. Full stability/performance/input/update/recovery acceptance remains open; see docs/compatibility/customos-dev2-vm-validation.md.
- Dev3 build/hash/metadata: PASS; exact ISO boot/install/reboot NOT RUN until separately executed.
- Branding completion agent owns only named branding files; remaining GRUB title/root-label/TTY and final wallpaper visual checks OPEN.

- Exact dev3 normal UEFI DVD Live boot on separate blank64GiB disk/NVRAM: PASS smoke. Wallpaper persists CustomOS after first-login; zero failedunits. Dev3 installation/reboot remains NOT RUN. Nameddev2 installed disk preserved.

## 2026-12-11 latest acceptance override

- Dev4 exact ISO build/Live/install exit0/UEFI diskboot/defaultreboot/GRUB visual: PASS scopedVM. GPTpartitionname: FAILED, preserved unchanged. No fullbranding/releasePASS.
- Live0.1.2 GPT-cache fix:25Linux tests PASS, DEB+stage+dev5ISO built/hash/metadata PASS; exact dev5normalUEFI Live PASS.
- Exact dev5 fullinstallation/installedboot/GPTlabelregression andliveadaptercleanup: NOT RUN. New64GiBdev5disk blank, preinstallcredentialpromptcanceledwithoutinstallerstart atlowquota.
- No physicalhardware/SecureBoot/EFI migration or v0.1releaseacceptance. Resume details in PROGRESS.md and docs/compatibility/customos-dev5-vm-validation.md.

## NOVIRA package milestone

Source/publication: checkpoint6216d5e is public on the owner fork; no ISO release.
Desktop0.1.3 and six candidate DEBs built with matching guest/host hashes. Linux
schema/DPKG/style tests8PASS; branding49discovered43PASS6NodeSKIPPED then7Node
adaptertestsPASS; AppCenter21PASS; nativeexport3PASS; finalfirstloginregression1PASS.
Actual NOVIRA desktop/Plymouth VM validation and ISO integration remain NOT RUN.
Do not install old runtime0.1.5; use0.1.6 candidate for reviewed integration.
Dev5 is configuring hardware, labels observed CustomOS/CustomOS; full exit0,
coldboot and cleanup checks still open. See latest PROGRESS and NOVIRA validation.

## 2026-12-12 approval and integration checkpoint

Owner-approvedcleanedrevision4 replacesrejectedtraceidentity. Productionmodule,
centralpalette,exporters andanimated/staticPlymouthsourceintegrated. Newpackage
versions/sourcepresent butLinuxbuild/VMacceptanceNOTRUN. ISOstillblockedbybootQA
investigation andnewnativepackagechecks. Exactnextcommands/stateinPROGRESS.md.

## 2026-12-12
- Dev5 overlay UEFI reboot, Cinnamon panel and 18 installed checks completed. Lotus early ACL race observed. Validate retry policy on the new ISO.
- Preview 1 dev7 UEFI installed, cold booted and rebooted. Live eject and autonomous Fcitx5 FAILED. Keep dev7 for regression. See docs/compatibility/novira-preview1.md.
- Retest GRUB at 800×600 and desktop template from 7901652 on the next ISO. Preview 1 predates these changes.

## 2026-12-12 · NOVIRA v0.1
Follow [the ordered QA matrix](docs/compatibility/novira-v01-matrix.md) and [Preview 3 evidence](docs/compatibility/novira-preview3.md). Preview 3 dev9 UEFI Live boot, default GTK Telex and eject/Enter shutdown passed. Dev9 installed Cinnamon and reboot passed in UEFI VM. Preserve dev9 as the offline Wine lab backing disk. Keep hardware flicker, VNI/Qt/browser, desktop, App Center lifecycle, performance and recovery gates open. No ISO publication.

## 2026-12-13 · Preview 4
- DONE on dev12 (installed Preview 3 child only) — five-package upgrade, 32 installed checks, GTK theme switch both ways, local scenery, Lotus engine selected. Evidence in PROGRESS.md.
- OPEN — transient App Center unresponsive prompt during first run on TCG. Recheck startup latency and legacy name on a clean install. Check catalog choices, install/update/remove and English locale separately.
- IN PROGRESS — Preview 4 repack. Require host checksum, metadata, Live, UEFI install/reboot, shutdown, privacy/security review, restore tests. No public ISO.
- Separate lab — dev11 reboot after Wine32 passed. Zalo launch failed. Test additional graphics packages on a child only. HTKK and iTaxViewer still open.

## Preview 4 · dev14 supersedes IN PROGRESS above
- DONE local repack, host metadata, UEFI Live, assisted offline install, eject, disk-only boot, credentials and installed checks 32/32. No real hardware claim.
- NEXT allow first installed Cinnamon desktop to finish loading, check App Center, GTK input, reboot and system health. Continue security review and restore tests. Do not publish ISO.

## 2026-12-13 · dev14 installed and dev15 login
- DONE second dev14 boot, installed Cinnamon desktop, GTK Telex, 46 visible entries, 7 hidden, OTA command/timer checks. Dev15 English App Center UI, centered login, opt-in automatic login, Super+L and password unlock, opt-out confirmed. See docs/compatibility/novira-login.md.
- BLOCKED release pending package updates and audit in docs/security/novira-release-review.md. Slow startup, high VM CPU, App Center transient unresponsive, logind LockedHint, avatar layout and user-facing login settings flow need follow-up.
- NEXT use isolated builder for fresh branding runtime package and Linux test suite. Keep Preview 4 immutable. Test Bridge lab2 on separate Wine lab child, signed application lifecycle and backup/restore separately. No public ISO.

### 2026-12-13 P5 laboratory
- DONE Linux package tests and six DEBs. Run python -B tools/customos/qa-p5-payload.py for archived payload verification with Windows bsdtar and Python 3.14.
- NEXT dev17 prepared and OFF. Use docs/compatibility/novira-dev16.md for the exact boot command, installed checks and Windows-like UI matrix. Validate both existing and fresh Cinnamon accounts. Keep dev14 unchanged.
- PARTIAL lab3 Nemo routes, cancel and MSI wizard on dev16. lab6 needs a Linux build and fresh EXE/MSI, shortcuts, VC14, associations settings and migration tests. Check DirectX and .NET compatibility separately. No application compatibility approval.
- BLOCKED security. Resolve docs/security/preview4-patch-review.md findings, then repeat on exact ISO and installed system. No public release.

### 2026-12-13 dev17 checkpoint
- DONE dev17 two-package upgrade and reboot, 33 checks before and after. Opt-in Start apply, undo, reapply, local search aliases, dark mode and shortcut evidence in docs/compatibility/novira-dev17.md.
- NEXT dev18 prepared and off. Test P5 delta CD with new and existing accounts using the recorded command. Test lab6 separately, no Microsoft installers on OS media.
- OPEN fwupd-refresh activation timeout, lock screen LockedHint, transient tray size, Super+D key repetition, pin/unpin, remaining UI, Windows application lifecycle, security fixes, updates and rollback. Release blocked.

### 2026-12-14 Bridge lab8
- DONE dev20 offline 7-Zip x64 EXE/MSI clean installs, MSI launcher, EXE removal and data retention, MIME restore. See docs/compatibility/novira-dev20.md.
- OPEN handle maintenance status and stale entries, show initialization progress, test GTK associations, VC14 and x86, Zalo, HTKK, iTaxViewer, installed Preview 5 and release security gates. Do not ship QA media or Microsoft binaries.

### 2026-12-14 · Phản hồi Preview 5 trên máy thật
- OPEN [13 mục và tiêu chí kiểm tra](docs/compatibility/novira-preview5-feedback.md). [Preview 6 Live đã thử dev21](docs/compatibility/novira-preview6.md). Tiếp theo tái hiện mục 1, cài và reboot đĩa ảo, kiểm tra EFI, Lotus, shutdown, khôi phục Thùng rác, Bridge, codec và bảo mật. Không ghi đĩa vật lý.

### 2026-12-16 · Sau Preview 6
- DONE gói thử Bridge lab9 riêng cho P6. OPEN cài trên VM P6, nhấp đúp EXE/MSI, xác nhận và shortcut, gỡ giữ dữ liệu.
- DONE mã và thử gói Settings, Start, trợ giúp offline, nhãn. OPEN dựng ISO mới trên bản sao, thử Live và cài lại, đăng nhập vi → en_US → vi, kiểm tra F1, menu, tìm kiếm, Settings, Nemo, báo cáo, lối tắt cũ và các ứng dụng còn sót. Không đổi thư viện nền hoặc khoảng cách icon đã duyệt.

### 2026-12-16 · Preview 7
- DONE UEFI Live, local media verification, remove lab, isolate ticket, Driver Manager launch, EN/VI settings, dark mode and App Center browsing. See docs/compatibility/novira-preview7.md.
- OPEN installed VM and reboot, user language change and re-login, preview label fixes on next media, PPA alternatives for Fcitx and Fastfetch, network observations, offline driver inventory, app links and signed middleware, Bridge lab9.1 full installation QA. No public release.

- Preview 7 owner feedback, 16 Dec. Installer and branding patches staged in code. Verify on the next built ISO in both languages. Recheck MintReport locale and Cinnamon version, desktop and app handlers, OOBE, no legacy app URI, printer and input dependencies. See docs/compatibility/novira-p7-apps.md.
- Bridge lab10 dev23 in progress. Require clean DPKG, both handlers, confirmation, cancel, install, Start, remove and restore on actual target. Fresh builder overlay needs space and separate runtime review. Standard Preview 7 remains unchanged.

## 2026-12-16 • dev23 follow-up
- FAILED Zalo 26.11.12 launch. Compare a reviewed maintained runner with 32-bit graphics against Wine 9 in a disposable offline guest, verify software rendering and visible UI. No accounts or weakened sandbox.
- NOT RUN lab9.1 upgrade on installed Preview 7, lab11.2 fresh install and launch, native laptop scaling and multi-monitor regression. Check builder free space and Wine runtime prerequisites before opt-in staging.

## 2026-12-16 • NV-BRIDGE-APPS — IN PROGRESS

- Task chuyên trách `/root/bridge_apps`, GPT-6.3 Astra High, từ 770ac23. Phụ trách custom/windows-bridge/, tools/customos/bridge-qa/, docs/compatibility/novira-bridge-next.md. Chỉ dùng dev23 Live ngoại tuyến. Root giữ dev24, tài liệu chung, kiểm tra gói và quyết định tích hợp ISO.
- Ưu tiên mở lại Zalo từ Desktop và Start sau cài đặt, tiếp đến HTKK, iTaxViewer và MISA SME. Kiểm tra EXE/MSI, mở lại, Lotus, lưu/mở dữ liệu giả, in, cập nhật, gỡ giữ dữ liệu, luồng nghiệp vụ. Không dùng tài khoản thật, không nộp tờ khai hoặc ký thật. Tách kết quả theo phiên bản, VM và phần cứng.
- Không tạo lối tắt .NET Framework, Visual C++ hoặc DirectX. Ứng dụng khác giữ tên và icon gốc khi xác định được. Giữ bước xác nhận, prefix riêng, kiểm tra nguồn thư viện. Không bỏ cơ chế cách ly để đạt tương thích.
- Bàn giao cho root bản vá, phiên bản DEB và SHA-256 nếu có, bằng chứng các lượt chạy, giới hạn và hướng kiểm thử lại. Chỉ đưa vào ISO mới sau kiểm tra độc lập trên nền đích. Giữ nguyên ISO Preview 8 chuẩn.

### NV-BRIDGE-APPS • checkpoint lab12.2
- Zalo 26.11.12 x86 mở lại FAILED trên dev23 Live ngoại tuyến. 0/53 mẫu có cửa sổ hiển thị. HTKK, iTaxViewer chờ bộ cài đã xác minh, MISA SME chưa thử. Không tích hợp. Kiểm tra lỗi X11 và ngoại lệ trong cùng môi trường với ứng dụng đối chứng trước khi đổi runner. Xem docs/compatibility/novira-bridge-next.md.
- Preview 8 đã cài và reboot dev24. Kiểm tra lại nền đăng nhập và khay thông báo trên bản dựng tiếp theo. Gói thông báo tùy chọn đã thử trên dev24. Tách lỗi tháo CD của dev23 nhiều đĩa khỏi phản hồi nháy màn hình trên laptop.

### NOVIRA Desktop • bổ sung cho Preview 8
- Đã thử trên dev24 với gói người dùng. Chi tiết và giới hạn trong docs/compatibility/novira-preview8.md.
- Chờ kiểm tra đăng nhập mới, nhiều ổ, 2 ngôn ngữ, tiêu điểm lúc hết giờ, màn hình nhỏ và nâng cấp từ bản thử. Dựng lại với UHD, thử DEB và ISO mới trước khi nghiệm thu. Không gộp nhánh Bridge đang thử riêng.

### Preview 9 • desktop + Bridge
- 63 Bridge and 36 desktop tests executed on Linux. Check APT completion, installed MIME and Cancel in the staging VM, exact ISO contents, dev25 Live, install, reboot and real application launch. See docs/compatibility/novira-preview9.md. No automatic Windows execution or user sign-in.

### 2026-12-17 • Sau Preview 9

- DONE riêng build, SHA-256, Casper, UEFI, cài và boot đĩa dev25, 34 kiểm tra, 7-Zip 26.06 x64 EXE/MSI mở lại. Xem docs/compatibility/novira-preview9.md.
- FAILED độ ổn định Live, thử lại không chuyển TTY. Sửa kết quả Calculator NaN, phân biệt ứng dụng trùng, nhãn EFI mà không phá đường dẫn boot. Kiểm tra consent Core Fonts và thông báo OFL. Kiểm thử cài/gỡ quản lý thiết bị và độ bền qua cập nhật. Chưa xác nhận bảo mật, máy thật hoặc phát hành.
- IN PROGRESS nhiệm vụ độc lập Bridge. Không merge tự động. Kiểm chứng Zalo, UltraViewer, HTKK và iTaxViewer trước khi nâng bản trong ISO. Không dùng dữ liệu thật hoặc kết nối điều khiển từ xa.

### 2026-12-17 • Bản sửa nhận diện sau Preview 9

- DONE trên bản sao dev27 cho nhãn UEFI, shim, CSV, tên menu GRUB và banner terminal. Đã khởi động đến LightDM khi tháo ISO. Xem [bằng chứng](docs/compatibility/novira-efi.md).
- DONE kiểm tra cấu hình 6 mục Live và khôi phục 9 tệp Mint. Giữ ghi công, nguồn gói và mã định danh kỹ thuật.
- FAILED thoát Live chẩn đoán dev27 với Preview 9. Lỗi đọc sr0, loop0, squashfs và tháo /cdrom sau yêu cầu lấy đĩa ra. Kiểm tra lại với UEFI tiêu chuẩn trước khi kết luận về USB thật.
- NOT RUN trên ISO tiếp theo. Kiểm tra check_media.py với ảnh đã đóng gói, khởi động Live không chuyển TTY, kiểm tra tài khoản novira, cài mới vào đĩa trắng, tháo ISO, chạy qa-efi-identity.py và kiểm tra lại sau cập nhật GRUB. Kiểm tra trực quan các công cụ Mint bằng tiếng Anh và tiếng Việt. Không di chuyển mục EFI của máy đã cài.
