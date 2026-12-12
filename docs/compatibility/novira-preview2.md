# NOVIRA 0.1 Preview 2 · nhật ký kiểm thử

Bản phát triển cục bộ, chưa nghiệm thu v0.1. Không dùng cài lên ổ thật.

- Nguồn 618d62f, dựng từ cây thử nghiệm Preview 1 với bước guest-preview2-stage.sh và repack. Đây là bản dựng tăng dần.
- NOVIRA-0.1-preview2-cinnamon-amd64.iso, 3.990.728.704 byte. SHA-256 máy build `91fea2bed5b50a7d21b452d451f7b0e30e9fc2c448a62644a3fc03d0f6ae66ca`.
- Log máy build nằm trong artifacts/customos/novira-preview2-meta. Cấu trúc El Torito gồm BIOS và UEFI. Cảnh báo cryptsetup không xác định được root khi tạo initrd trong chroot, chưa kiểm thử mã hóa ổ.
- Gói catalog 0.1.1~dev1 và UI 0.1.3~dev1 trên CaramOS App Center 1.2.0. Kiểm thử Linux App Center 29/29, desktop 12/12, cấu hình input 2/2, Live 1/1. Chưa thử vòng đời ArtCraft và Mister bằng giao diện.
- Plymouth 0.1.0~dev3 tạm ngừng chuyển động trong lúc hiện thông báo. Live 0.1.4~dev1 đọc trước libzstd. Hai thay đổi cần kiểm tra riêng. Lỗi nháy hình trên USB thật vẫn mở.

## Kiểm thử dev8

Dùng ổ ảo mới customos-dev8-install.qcow2. Giữ nguyên dev7. QEMU TCG UEFI 2 vCPU, RAM 4 GiB, ngoại tuyến, đồng hồ ảo. Không dùng thời gian này để đánh giá hiệu năng.

| Hạng mục | Trạng thái |
|---|---|
| ISO cục bộ | PASS. SHA-256 khớp máy build, 2.077 gói, manifest, manifest-remove và mục MD5 metadata khớp. |
| GRUB và Plymouth | GRUB UEFI 800×600 PASS, mục compatibility mode hiển thị trọn vẹn. Plymouth hiện logo thu nhỏ trên 1280×800. Xem p2-grub.png và p2-boot2.png trong artifacts/qa. |
| Cinnamon Live | PASS khởi động mặc định, Casper trả pass. Có nền cục bộ và thanh dưới (p2-live3.png). Tiện ích driver báo không phản hồi rồi tự phục hồi trên TCG. Kho ứng dụng mở ngoại tuyến, không chọn sẵn mục nào (p2-catalog3.png). Catalog chứa ArtCraft và Mister, chưa xác nhận mở rộng nhóm văn phòng hay cài ứng dụng. |
| Fcitx5 và Lotus | FAILED tự chạy. Lotus server có mặt, Fcitx5 nạp Lotus lúc 20:39:58 rồi gỡ trong cùng giây. Không thấy fcitx5 qua pgrep trước truy vấn D-Bus. Gọi lại novira-input-session thủ công khi IsSessionRunning trả true, PID 3651 giữ ổn định và fcitx5-remote trả lotus. |
| Tắt Live | FAILED trên dev8 chưa cài. Trước tắt không thấy lỗi I/O, systemd đã nạp ExecStartPre đọc libzstd. Hai ảnh p2-off3.png và p2-off4.png giống hệt ở bước tháo phương tiện. QMP báo khay mở, đã tháo ISO, xác minh trống rồi nhấn Enter. ESC hiện lỗi sr0 sector 3339892, loop0 sector 3309562 và SQUASHFS 0x64fff6da (p2-off6.png). Gắn lại cùng ISO chỉ đọc, QEMU thoát. Chưa xác nhận nguyên nhân nháy hình USB thật. |
| Cài UEFI, boot ổ và reboot | NOT RUN |
| BIOS, Secure Boot, USB thật | NOT RUN |

Bản thử sau ISO chờ IsSessionRunning của Cinnamon có giới hạn trước khi kiểm tra tiến trình. Đã đối chiếu SHA-256 ba tệp trong /tmp/customos-qa, chạy 2/2 unittest thành công trên dev8. Chạy thử script trong phiên sẵn sàng thấy đúng trạng thái D-Bus và không khởi động trùng. Chưa kiểm chứng đăng nhập mới. Không sửa rootfs của phiên Live.
