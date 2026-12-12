# NOVIRA 0.1 · Ma trận kiểm thử và thứ tự tích hợp

Ngày 12/12/2026, mốc nguồn `6c89e2c`. Preview 1 được dựng từ `4cf3bb8`. [Biên bản ISO](novira-preview1.md) ghi tên và SHA-256. [Nhật ký](../../PROGRESS.md) ghi trạng thái VM theo thời điểm. Kết quả baseline, dev5 và bản xem trước HTML chỉ dùng đối chiếu. Tiêu chí chi tiết nằm trong [yêu cầu NOVIRA](../architecture/novira-requirements.md) và [sổ kiểm thử cập nhật, sao lưu và khôi phục](../architecture/update-backup-recovery-requirements.md).

**Chưa đủ điều kiện phát hành 0.1.** Mỗi ISO mới khởi đầu với toàn bộ kiểm thử trên ISO ở trạng thái NOT RUN. Chỉ ghi PASS cho đúng phép thử đã chạy, kèm định danh ảnh, phiên bản gói, máy, cấu hình, bước tái hiện, kết quả và log. FAILED chỉ hiện tượng đã quan sát. BLOCKED ghi rõ điều kiện còn thiếu.

## 1. QA và Core · Hoàn tất Preview 1 trước khi thay ổ thử

| Việc | Bằng chứng hiện có | Bước tiếp theo |
|---|---|---|
| Toàn vẹn và Live | Đã đối chiếu SHA-256, 2.077 gói, initrd, cấu trúc BIOS/UEFI. VM UEFI 2 vCPU, RAM 4 GiB, ngoại tuyến đã qua GRUB, Plymouth, Casper và Cinnamon. | Legacy BIOS và Secure Boot chưa kiểm thử thực tế. Không suy ra từ bản ghi boot. |
| Cài đặt | Đang cài trên dev7 64 GiB. Có EFI vfat và ext4, màn hình tiếng Việt, slideshow. | Theo dõi `/tmp/customos-qa/installer-exit-code`, kiểm tra giao diện kết thúc và log. Không chạy lại bộ cài trên ổ đã phân vùng. Tái hiện riêng lỗi dịch khi hủy phiên tương tác trên ổ ảo khác. |
| Tắt Live | FAILED trên USB theo video về sọc và bóng logo ở lời nhắc tháo thiết bị. [Lỗi đọc sr0 trên dev5](dev5-live-shutdown-investigation.md) còn mở, chưa xác lập cùng nguyên nhân. | Ghi trạng thái mount và loop, thời điểm yêu cầu tháo, Enter, lỗi SQUASHFS/I/O, kết quả tắt. Giữ video cá nhân ngoài Git. |
| Khởi động ổ đã cài | BLOCKED chờ cài xong và tắt an toàn. | Khởi động nguội không ISO, đăng nhập, kiểm tra `qa-installed-branding.py --novira` trong guest, kiểm chứng GPT, nhãn ext4, EFI, GRUB, ID tương thích, gói Live đã gỡ, DPKG, Plymouth, Lotus. Reboot lần nữa tới đăng nhập và Cinnamon. |
| Bộ gõ | FAILED trong Live. Lotus server chạy nhưng Fcitx5 thoát, IBus hiện diện. Đã can thiệp thủ công để chẩn đoán. | Quan sát phiên đăng nhập sạch trước mọi can thiệp. So sánh thứ tự autostart, XIM và D-Bus. Kiểm tra riêng server và khả năng nhập chữ. |

## 2. Bản ISO thử kế tiếp · Công việc có thể chuẩn bị song song

| Nhóm | Phạm vi và điều kiện nhập bản dựng | Xác minh sau tích hợp |
|---|---|---|
| Branding NV-B01–05 | Giữ revision4 đã duyệt, SVG nguồn tách lớp, logo đủ biến thể, biểu tượng, credit, nguồn và quyền sử dụng. `7901652` rút gọn GRUB, `f25f195` dừng hoạt ảnh khi hiện thông báo. Mới có kiểm thử mã cho các sửa đổi này. | Kiểm tra GRUB 800×600, boot và shutdown 4:3, 16:9, fallback tĩnh, hiện và ẩn thông báo, mật khẩu, tốc độ và chi phí lúc boot. Xác nhận gói trong initrd thực tế. Thử lại trên máy bị nháy sau VM. |
| Desktop NV-D01–02 | Dùng [mặc định Cinnamon](../../custom/desktop/data/00-customos-desktop). Live đã hiện panel dưới và Start. Dọn shortcut mẫu Kho ứng dụng theo `7901652`, kiểm tra tên Files. | So sánh Live, tài khoản mới và tài khoản có tùy chỉnh. Pin, bỏ ghim, nhóm cửa sổ, menu chuột phải, khay, giờ, mạng, âm thanh, pin, bộ gõ, hiện desktop. Thử tìm kiếm, danh sách, mục ghim, lịch sử chỉ khi đồng ý, khóa, ngủ, đăng xuất, tắt và khởi động lại. |
| Desktop NV-D03–06 | Giữ Nemo, Muffin, Settings gốc. Cần thử thực tế cả giao diện sáng và tối, font tiếng Việt, biểu tượng và 10 nhóm cài đặt. | Thử thư mục cá nhân, máy tính, thùng rác, ổ cục bộ, USB ảo và mạng, sao chép, cắt, dán, đổi tên, thuộc tính. Thử Super+E/R/D/I/L, Super+Shift+S, Ctrl+Shift+Esc, Super+mũi tên, Alt+Tab, F2. Chỉ dùng Ctrl+Shift nếu không xung đột. |
| Nền NV-W01 | 8 cảnh được duyệt về hình ảnh. Xác minh 3840×2160, nguồn và phương pháp phóng, watermark mờ, bố cục khi cắt. [Kiểm toán nền](../upstream/novira-wallpaper-audit.md). | Thử UHD, Full HD và 4:3. Bộ mặc định nhỏ, tĩnh, cục bộ, không tải ngầm hoặc ghi đè nền riêng. Gói động tùy chọn qua App Center sau này. Đo bộ nhớ và tải thực tế. |
| Bản địa hóa | Sửa nguyên nhân Fcitx5 sau khi thu log sạch, giữ lựa chọn bộ gõ cá nhân. | Thử Telex, VNI, đổi Anh/Việt, Unicode, locale, ngày giờ và Asia/Ho_Chi_Minh trên GTK, Qt, Cinnamon, Nemo, trình duyệt, rồi Craft và Wine khi có. |
| App Center UBR-C01–05 | [Adapter kế thừa](../../custom/app-center/README.md), Polkit, backend và bảo vệ gói. Đã thấy cửa sổ Kho ứng dụng NOVIRA. Kiểm thử DEB Linux, cài, nâng cấp, gỡ, phục hồi bản gốc, loại trùng, quảng cáo và Office mặc định. | UBR-T12–15. Duyệt và tìm ngoại tuyến, thêm, sửa, ẩn mà không gỡ ứng dụng. Xác minh chữ ký, schema, phiên bản, kiến trúc, danh sách backend, cache hợp lệ gần nhất. Từ chối dữ liệu lỗi và lệnh từ xa. |

**Core trước khi đóng gói** · Chốt phiên bản và hash gói, kiểm tra mã đã ghép vào rootfs, manifest, danh sách gỡ, initrd, GRUB và quyền tệp. Dựng tên ISO riêng, lưu log, SHA256SUMS và đối chiếu sau sao chép. Dùng ổ ảo mới có tên xác định, lặp toàn bộ mục 1, kể cả báo cáo lỗi. Kiểm tra lại các phiên bản kỳ vọng của script QA theo manifest đã duyệt. Không chỉnh kỳ vọng để bỏ qua lỗi.

## 3. Điều kiện còn lại trước 0.1

| Nhóm | Kiểm thử bắt buộc đang mở |
|---|---|
| Ứng dụng | Chỉ mở thử trực tuyến sau kiểm tra cô lập OTA. [Audit ArtCraft](../upstream/customos-apps-audit.md) là mốc cũ. Xác minh lại bản phát hành, giấy phép, nguồn chính thức, phụ thuộc, chữ ký hoặc checksum, kiến trúc và phiên bản cho ArtCraft và Mister Download Manager. BLOCKED với gói chưa rõ nguồn. Thử cài, mở, cập nhật, gỡ, lỗi mạng, menu, MIME và không tự chạy nền. |
| Craft | Qua Launcher thử WordCraft, GridCraft, DeckCraft, PdfCraft, PhotoCraft. Ghi từng phiên bản, RAM/CPU, Lotus, phông chữ, mở và lưu bản sao DOCX/XLSX/PPTX, so nội dung và bố cục, đọc và xuất PDF, in. Chưa kết luận tương thích Office. |
| Hiệu năng | Đổi Lite/Standard trong Settings, kiểm tra hiệu ứng, thumbnail, preview, ZRAM, dịch vụ tùy chọn. Giữ bảo mật, driver, ghi log, trợ năng và bộ gõ. Đo cùng cấu hình và thời gian chờ, MemAvailable, swap, ZRAM, CPU idle và trình duyệt cùng ứng dụng văn phòng. Mục tiêu idle dưới 1 GiB. Tách số đo TCG đồng hồ ảo khỏi máy tham chiếu. |
| Security và cập nhật | UBR-T01–11. Tách nguồn Mint/Ubuntu, NOVIRA và ứng dụng. Xác minh khóa, kênh, timer, endpoint, không thu thập mặc định. Kiểm tra khóa giao dịch, dry-run, dung lượng, nguồn điện, chữ ký, phiên bản, phụ thuộc, snapshot đã xác minh trước cập nhật rủi ro, migration theo thứ tự, kiểm tra sức khỏe rồi reboot. Thử gián đoạn, phục hồi và chặn tự lặp bản lỗi. |
| Khôi phục | UBR-T16–18. Xác nhận Timeshift RSYNC trên ext4, lịch, tạo, liệt kê, lưu giữ, xác nhận xóa, kiểm tra snapshot và khôi phục ngoại tuyến từ Live. Chỉ dùng ổ ảo thử đã định danh, xác nhận nguồn, đích, dung lượng và phạm vi ghi. Không gom tài liệu cá nhân mặc định. Thử boot và kiểm tra dữ liệu sau khôi phục. |
| Phát hành | Yêu cầu không còn lỗi nghiêm trọng trong phạm vi thử. Cập nhật hướng dẫn cài, giới hạn, bằng chứng, giấy phép, attribution và khác biệt upstream. Công bố mã nguồn và phát hành ISO là hai quyết định riêng. |

## 4. Tách lộ trình mở rộng

- Sau khi nền ổn định, NV-X01–04 và X09–10 cho Bridge giai đoạn 1. Audit nhận diện EXE/MSI hiện có, GTK xác nhận, Wine theo yêu cầu không root, prefix riêng, phân quyền, shortcut, ứng dụng portable và 32/64 bit. Thử DEB độc lập trước khi ghép ISO. Prefix không bảo đảm cách ly.
- NV-X05–08 cho profile ký số, phụ thuộc, quản lý, sửa, gỡ giữ dữ liệu và sao lưu. Kiểm thử nghiệp vụ Zalo PC, HTKK, iTaxViewer, 7-Zip rồi MISA SME. USB Token chỉ nghiên cứu, không ghi thiết bị, lưu PIN, xuất khóa riêng hay ký thật.
- 0.2 theo UBR-T19–23 cho Restic mã hóa, dữ liệu nhất quán, Update Center, kênh ký và Recovery USB. 0.3+ theo UBR-T24 cho Recovery Center, Reset, ảnh toàn đĩa và nghiên cứu Btrfs. Kiểu Windows 7/11 để sau.
