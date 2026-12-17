# CustomOS changelog

## 2026-12-17 • dev28 trên nhánh phát triển

- Điều chỉnh thời điểm tháo phương tiện Live. Giữ lời nhắc khi khởi động lại.
- Sửa kết quả máy tính NaN trong Start và phân biệt mục Bridge trùng tên.
- Thêm OFL cho Be Vietnam Pro, hộp thoại đồng ý cài phông Microsoft
  tiếng Việt và tiếng Anh. Không đưa phông Microsoft vào ISO.
- Bổ sung kiểm thử máy ảo và nhật ký hồi quy. ISO Preview 9 giữ nguyên.

## 2026-12-17 • Sau Preview 9, chưa xuất ISO

Sửa nguồn tên EFI và GRUB cho bản cài mới, tài khoản Live, banner terminal và logo neofetch. Khôi phục tên nguồn cập nhật, trình quản lý driver và các nhãn Mint bị đổi sai. Bổ sung kiểm tra trước khi đóng gói và thử nghiệm UEFI dev27. Giữ nguyên ảnh Preview 9 đã giao.

## 2026-12-11 — NOVIRA scope and owner-approved ordering

- Recorded official NOVIRA name/credit/palette and layered source/animation requirements; preserved historical identifiers/notices and unverified-material caveat.
- Restored Windows-like desktop as an explicit v0.1 acceptance gate and reconciled roadmap with dev4/dev5 evidence; dev5 full install/reboot and shutdown diagnosis remain open.
- Added local/offline default wallpaper policy with personal-choice preservation; future live wallpaper is optional App Center work.
- Authorized staged independent Windows Bridge implementation and the explicit Mister Download Manager catalog exception alongside ArtCraft; added traceable NOT RUN requirement ledger. Documentation does not claim new runtime acceptance.

## Unreleased — 2026-12-09

- Cloned CaramOS and pinned App Center submodule with complete available upstream history.
- Created development branch and read-only upstream push configuration.
- Added project scope, phase gates, task ownership, static build/application/security audits and continuation records.
- Began provisioning isolated portable Linux build VM in project artifacts; no host installation or OS configuration changes.
- No ISO produced, no baseline build success, no desktop customization or runtime acceptance claimed.
- Recorded the owner's update/catalog/backup/recovery addendum byte-for-byte and added traceable UBR requirements/acceptance tests; updated project rules, scope, roadmap, tasks and decisions. This is documentation work only.
- Added v0.1 obligations for isolated update sources, safe package/migration transactions, signed independent catalog and Timeshift/VM update/restore validation; planned v0.2 Update Center/channels/personal backup/Recovery USB and v0.3+ full recovery/image/reset work.
- Recovered builder with TCG after WHPX-session PID1/kernel panic. Logs prove baseline ISO build completed successfully before panic; runtime acceptance remains open.
- Added owner's quota stop thresholds and actual usage-limit tool polling policy.

## 2026-12-11 — development validation

- Built and independently verified CustomOS dev2/dev3 ISOs; local artifacts/checksums/logs retained.
- Executed dev2 UEFI virtual-disk installation and installed Cinnamon/Start/Nemo/SuperE/GTK Telex smoke; no physical-device acceptance.
- Fixed first-login wallpaper override in runtime0.1.3 and verified actual dev3 normal UEFI Live after first-login.
- Prepared runtime0.1.4/live0.1.1 boot/installer display adapters with24 Linux tests; not integrated or accepted in an ISO. GRUB title remains an open runtime gate.

## 2026-12-11 — installed branding regression and correction

- Built/tested dev4: installer exit0, UEFI installed boot and default reboot, CustomOS GRUB theme/title/logo and desktop. Preserved GPT label failure caused by stale kernel metadata and duplicate writers.
- Fixed installer label handling with a checked single-hook diversion and target-backup cleanup;25 Linux tests passed. Built dev5, independently hashed/verified and booted normal UEFI Live.
- Exact dev5 full install/reboot regression remains NOT RUN; quota closure occurred before any new partition write.

## 2026-12-13 Unreleased
- Built Desktop 0.1.6~dev1 and runtime 0.1.9~dev1 with list Start, local search, keyboard defaults and centered greeter. No ISO refresh.
- Tested opt-in Nemo associations with Bridge lab3. Added local VC14 selection and improved error privacy in later source. See docs/compatibility/novira-dev16.md.
- Separated Noble and ESM Apps advisory candidates for the Preview 4 inventory.

## 2026-12-13 Desktop lab follow-up
- Added opt-in Start conversion and rollback for the default Cinnamon menu instance. Stopped writing first-login overrides that hid network and volume icons.
- Verified earlier Desktop packages on dev17 and built revised Desktop 0.1.7, runtime 0.1.10 and separate Bridge lab6. No OS ISO replacement.

## Unreleased after Preview 7
- Bridge lab10 kit, progress during initialization, reversible per-user associations and stale launcher handling.
- Stage NOVIRA installer labels, MintReport logo, Windows Transfer branding and retirement of third-party URI and obsolete startup entries.

## 2026-12-16 • Bridge lab11.2 for Preview 7
Handle the large Zalo icon resource, validate both shortcuts and flush GTK progress before setup. Zalo launch remains unresolved. No new ISO.

## 2026-12-16 • Preview 8 và bản bổ sung

- UEFI dev24 đã cài, khởi động từ đĩa và vào Cinnamon. Tám ảnh 4K, tùy chọn tỷ lệ lẻ, cập nhật tên và biểu tượng, gói chuyển dữ liệu độc lập. Bridge lab12.1 là gói thử riêng. Chưa nghiệm thu phát hành.
- Sau khi xuất ISO đã thêm cấu hình trung tâm thông báo, gói bật và hoàn tác cho Preview 7/8 và sửa nền đăng nhập trong bước dựng tiếp theo. Xem docs/compatibility/novira-preview8.md.

### Unreleased • NOVIRA Desktop 0.1.10~dev1
- Grouped notifications, focus controls, optional Vietnamese lunar calendar and configurable taskbar search using Cinnamon. Added mounted drive usage cards to Nemo Computer. Optional per-user ZIP for installed Preview 8 with undo.

## 2026-12-17 • Preview 9 thử nghiệm cục bộ

Bridge lab12.4, Wine amd64/i386, desktop 0.1.10~dev1, tám nền 4K. Đã cài, đăng nhập và mở lại 7-Zip từ EXE và MSI trên dev25. Có lỗi hiển thị lúc Live, hậu tố ứng dụng trùng tên, kết quả máy tính NaN và tên EFI cũ. Quản lý thiết bị lab1 là DEB riêng ngoài ảnh. Không phải bản phát hành.
