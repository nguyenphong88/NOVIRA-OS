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
| GRUB và Plymouth | GRUB UEFI 800×600 PASS, mục compatibility mode hiển thị trọn vẹn (artifacts/qa/p2-grub.png). Plymouth đang chờ quan sát. |
| Cinnamon Live | NOT RUN |
| Fcitx5 và Lotus | NOT RUN. Kiểm tra tiến trình trước khi gọi fcitx5-remote. |
| Tắt Live | NOT RUN. Ghi riêng trạng thái hiển thị và lỗi đọc khi tháo đĩa. |
| Cài UEFI, boot ổ và reboot | NOT RUN |
| BIOS, Secure Boot, USB thật | NOT RUN |
