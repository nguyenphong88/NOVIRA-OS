# PROJECT ADDENDUM: OS Update, App Catalog, Backup & Recovery

Bổ sung các yêu cầu sau vào kiến trúc hiện tại của CustomOS, dựa trên CaramOS Cinnamon.

Đây là phần mở rộng của Master Prompt trước đó. Không thay đổi các mục tiêu CPU Dual Core, RAM 4 GB, Cinnamon, giao diện Windows-like và App Center tinh gọn tích hợp ArtCraft Launcher.

## 1. Update Architecture

Audit cơ chế caramos-ota hiện có và tận dụng tối đa source upstream.

Thiết kế ba nguồn cập nhật độc lập:

- Linux Mint / Ubuntu upstream packages.
- CustomOS system packages.
- Application and App Center updates.

Yêu cầu:

- Đóng gói các thành phần CustomOS thành package độc lập.
- Giữ cơ chế APT/DPKG và migration ledger.
- Không yêu cầu cài lại ISO khi cập nhật bản nhỏ.
- Tách OTA identity, endpoints, timers, package names, release channels và signing keys khỏi CaramOS.
- Giữ cập nhật bảo mật chính thức từ Mint/Ubuntu.
- Audit và loại bỏ các endpoint telemetry upstream không cần thiết. Không thu thập dữ liệu người dùng mặc định.
- Hỗ trợ Development, Beta và Stable channels.
- Ưu tiên signed APT repository, Launchpad PPA hoặc static repository.
- Không yêu cầu server backend riêng trong giai đoạn đầu.
- Có update history, transaction log, dry-run và repair.
- Migration phải idempotent hoặc có guard rõ ràng.
- Có cơ chế lock để tránh nhiều tiến trình quản lý package chạy đồng thời.
- Có khả năng tiếp tục khi cập nhật bị gián đoạn.
- Kiểm tra chữ ký, tính toàn vẹn, version và compatibility trước khi cài.
- Không tự ý ghi đè thiết lập hoặc dữ liệu cá nhân.

## 2. Update Safety

Thiết kế quy trình:

Preflight → Verify packages → System snapshot → Install → Migration → Validation → Reboot nếu cần.

Preflight phải kiểm tra:

- Dung lượng ổ đĩa.
- Nguồn điện và pin nếu là laptop.
- APT/DPKG state.
- Repository authenticity.
- Package dependencies.
- Snapshot availability.
- Khả năng tương thích phiên bản.

Với cập nhật hệ thống có rủi ro cao, phải tạo và xác minh điểm khôi phục thành công trước khi tiếp tục.

Nếu không đủ dung lượng hoặc snapshot lỗi, thông báo rõ và không âm thầm tiếp tục cập nhật rủi ro cao.

Phân biệt repair APT/DPKG với full system rollback.

Không đánh dấu update thành công khi chưa hoàn thành migration và health checks.

Không tự động lặp lại bản cập nhật đã gây lỗi sau rollback.

## 3. Independent App Catalog

Giữ App Center hiện có của CaramOS làm nền tảng.

Tách App Center executable khỏi application catalog.

Catalog phải hỗ trợ:

- Add application.
- Edit application.
- Hide application.
- Category.
- Description.
- Icon.
- Architecture.
- Version.
- Official source.
- Installation backend.
- Compatibility requirements.
- Featured status.
- Deprecated status.

Sử dụng signed metadata hoặc catalog package được phân phối qua signed APT repository.

Hỗ trợ versioning, schema validation, cache và last known good catalog.

Danh mục đã cache phải sử dụng được khi offline. Không thực thi command hoặc shell script tùy ý từ remote catalog.

Catalog update không được yêu cầu cập nhật toàn bộ OS.

Ẩn hoặc xóa ứng dụng khỏi catalog không được tự động uninstall ứng dụng trên máy người dùng.

Version 0.1 chỉ cần bổ sung ArtCraft Launcher, không mở rộng hàng loạt ứng dụng và không xây dựng hệ thống quản trị web riêng.

## 4. System Snapshot

Audit khả năng tích hợp Timeshift.

Version 0.1 ưu tiên EXT4 + RSYNC mode nếu phù hợp installer upstream.

Yêu cầu:

- Create restore point.
- List restore points.
- Delete restore point với xác nhận.
- Scheduled snapshots.
- Pre-update snapshots.
- Configurable retention.
- Disk space monitoring.
- Restore from Live USB.

Không coi snapshot cùng ổ đĩa là backup chống hỏng ổ đĩa.

Không bao gồm tài liệu cá nhân trong system snapshot mặc định.

Chuẩn bị nghiên cứu Btrfs snapshot cho các phiên bản tiếp theo nhưng chưa bắt buộc chuyển filesystem.

## 5. Personal Data Backup

Ưu tiên Restic làm backend.

Hỗ trợ thiết kế:

- Encrypted backups.
- Incremental backup.
- Deduplication.
- Local disk.
- External USB drive.
- NAS.
- Scheduled backup.
- Restore selected files.
- Verify backup integrity.
- Restore application configuration.
- Backup installed application list.
- Backup Wine Prefix nếu module Wine tồn tại.

Dữ liệu kế toán/database phải có application-consistent backup strategy.

Không sao lưu plaintext password, PIN, token hoặc secret không cần thiết.

Không gửi dữ liệu lên cloud nếu chưa được người dùng lựa chọn.

Không yêu cầu dịch vụ cloud riêng.

## 6. Recovery Architecture

Thiết kế Recovery Center theo hướng Windows-like, tận dụng công cụ Linux sẵn có.

Các chức năng mục tiêu:

- System Restore.
- APT/DPKG Repair.
- Startup Repair.
- Previous Kernel Boot.
- Restore Personal Files.
- Full System Image Recovery.
- Create Recovery USB.
- Reset This PC trong phiên bản tương lai.

Tích hợp Timeshift trong môi trường Live USB nếu khả thi.

Nghiên cứu Clonezilla cho full disk image backup và bare-metal recovery.

Version 0.1 không bắt buộc có recovery partition riêng.

Không tự động format, repartition hoặc ghi đè ổ đĩa thật.

Mọi chức năng destructive restore phải hiển thị rõ source, target, dung lượng và phạm vi dữ liệu bị ghi đè, yêu cầu xác nhận trước khi thực hiện.

## 7. Testing

Bổ sung các bài kiểm thử:

- Update từ version cũ lên version mới.
- Bỏ qua nhiều version trung gian.
- Update khi mất mạng.
- Update khi dung lượng thấp.
- Update bị gián đoạn trong VM.
- Migration thất bại và chạy lại.
- Invalid package signature.
- Invalid catalog signature.
- Catalog malformed hoặc không tương thích schema.
- Offline catalog.
- Application removed from catalog but remains installed.
- Timeshift snapshot creation.
- Restore OS from snapshot.
- Recovery from Live USB.
- Restore personal files.
- Restore khi không có Internet.

Các bài kiểm thử phá hủy dữ liệu chỉ được thực hiện trên virtual disk hoặc môi trường VM được xác định rõ.

## 8. Implementation Priority

Không để các tính năng mở rộng làm trì hoãn baseline ISO.

Version 0.1:

- Hoàn thành ISO cơ bản.
- Xác minh và tách cơ chế OTA upstream.
- Chuẩn bị package và signed repository architecture.
- Tách App Center catalog.
- Tích hợp ArtCraft Launcher.
- Tích hợp Timeshift.
- Kiểm thử update và restore trong VM.

Version 0.2:

- Hoàn thiện Update Center.
- Release channels.
- Automated package release pipeline.
- Personal Data Backup.
- Recovery USB.

Version 0.3 trở lên:

- Recovery Center hoàn chỉnh.
- Reset This PC.
- Full System Image.
- Recovery partition tùy chọn.
- Nghiên cứu Btrfs rollback.

Cập nhật AGENTS.md, PROJECT.md, ROADMAP.md, TASKS.md và DECISIONS.md với các yêu cầu trên.

Giữ nguyên kiến trúc upstream khi phù hợp. Không viết lại những module đang hoạt động tốt.

Kiểm tra source code và documentation thực tế trước khi quyết định phương pháp triển khai.

Ghi rõ các blocker, giới hạn và kết quả kiểm thử. Không đánh dấu tính năng hoàn thành nếu chưa có bằng chứng kiểm thử.