# NOVIRA 0.1 Preview 1 — thử phiên Live

Bản phát triển cục bộ ngày 12/12/2026, dựa trên CaramOS Cinnamon. Đã cài và khởi động lại trong máy ảo UEFI. Tắt Live sau khi tháo phương tiện và tự khởi động bộ gõ còn lỗi. Không dùng thay hệ điều hành chính.

- Tệp `NOVIRA-0.1-preview1-cinnamon-amd64.iso` có 3.990.728.704 byte. SHA-256 `603d374af4234faa4b7fdd51d4186774165c80a7a056168f884eca74c598bcfd`.
- Đối chiếu bằng `Get-FileHash .\NOVIRA-0.1-preview1-cinnamon-amd64.iso -Algorithm SHA256`. Nếu sai, dừng thử.
- Ưu tiên máy ảo UEFI 2 vCPU, 4 GiB RAM. Gắn ISO làm DVD ảo. Nếu thử USB Live trên máy phụ, chỉ dùng USB trống, kiểm tra đúng thiết bị trước khi ghi vì ghi ảnh sẽ xóa dữ liệu USB. Sao lưu dữ liệu quan trọng trước khi thử.
- Chọn **Start NOVIRA 0.1 Preview Cinnamon 64-bit**. Đợi kiểm tra đĩa hoàn tất. Trên desktop có thể kiểm tra menu, Nemo, màn hình, âm thanh và bàn phím. Không mở ổ dữ liệu thật hoặc tiến hành phân vùng. Tắt từ menu, chờ yêu cầu tháo phương tiện rồi làm theo hướng dẫn.

## Bằng chứng và giới hạn

Đã đối chiếu SHA-256 với máy build, danh sách 2.077 gói và danh sách loại bỏ, mục boot BIOS/UEFI, 365 PNG Plymouth trong initrd. QEMU UEFI không mạng, 2 vCPU TCG, RAM 4 GiB, ổ ảo 64 GiB trống. Khởi động mặc định qua GRUB, hiển thị Plymouth mới, Casper báo pass, Cinnamon Live hiện thanh tác vụ bên dưới, Máy tính, Thùng rác và Cài đặt NOVIRA. Máy ảo dùng đồng hồ ảo, không dùng để đánh giá tốc độ máy thật.

- GRUB 800×600 cắt phần cuối tên mục tương thích. BIOS mới kiểm tra cấu trúc.
- Lotus server chạy ngay, số lần khởi động lại bằng 0. Sau khi Cinnamon nạp xong, Fcitx5 biến mất và có IBus. Chạy lại Fcitx5 thủ công trả về lotus. Chưa xác nhận gõ Telex/VNI tự động.
- Shortcut App Center CaramOS và Files vẫn hiện. Chưa xác nhận ArtCraft, Mister Download Manager, OTA, Timeshift hoặc bộ ứng dụng văn phòng.
- Lỗi đọc khi tắt Live tái hiện trên dev7. Xem biên bản dưới đây.

## Thoát Live USB trên máy thật
Chủ dự án ghi nhận nháy hình khi chờ tháo USB. Video 7,1 giây có sọc ngang và bóng logo lặp dọc tại giây 4,67, thông báo tháo phương tiện vẫn hiện phía dưới. Chưa xác định GPU, đường xuất hình, nguyên nhân hoặc kết quả sau Enter. Không đồng nhất với lỗi đọc sr0 trên máy ảo. Không đưa video cá nhân vào Git.

Bản sửa thử cho lần dựng kế tiếp dừng cập nhật sprite khi Plymouth hiển thị thông báo, độc lập với trạng thái hỏi mật khẩu. Bất kỳ thông báo nào cũng tạm dừng chuyển động cho tới khi được ẩn. Cần kiểm tra Casper, ẩn/hiện thông báo, khởi động bình thường và tắt máy trên VM rồi thử lại trên cùng máy thật. Chưa xác nhận hết nháy.

## Dev7 · cài UEFI và tắt Live
- Ubiquity GTK tự động có bước xác nhận ngôn ngữ và bỏ qua codec trực tuyến. Đã kết thúc với mã 0, vda1 EFI FAT và vda2 ext4. Tên GPT và nhãn ext4 NOVIRA. Menu GRUB cuối cùng NOVIRA 0.1 Preview Cinnamon. Boot0004 xếp đầu trỏ đến EFI/novira/shimx64.efi. Trước khi tắt, /target còn gắn, gói casper vẫn có trong cơ sở dữ liệu DPKG. Cần đối chiếu sau khi khởi động ổ đĩa.
- **FAILED khi tháo ISO**. Trước khi tắt, cdrom.mount masked nhưng active, loop0 trỏ vào /cdrom/casper/filesystem.squashfs, dmesg chưa có SQUASHFS hoặc I/O error. Khi có lời nhắc, Enter lần đầu, QMP xác nhận khay ide0-cd0 mở, ISO còn liên kết. Đã tháo ISO qua QMP và xác nhận khay trống, Enter, Esc. Console lặp lỗi sr0, loop0 và SQUASHFS. Sau khi gắn lại ISO gốc chỉ đọc qua QMP, VM đã tắt. Không suy ra thời điểm bắt đầu lỗi hoặc nguyên nhân nháy hình trên USB thật từ ca này.
- Chứng cứ cục bộ artifacts/qa/p1-eject.png và p1-console-shutdown.png. Trên đúng ảnh Preview 1, filesystem.squashfs bắt đầu tại byte 15529984. Đọc bảng inode và thư mục SquashFS 4 LZ4 cho thấy khối 0x73f69d0b trùng chính xác vị trí đầu khối thứ ba trong sáu khối của /usr/lib/x86_64-linux-gnu/libzstd.so.1.5.5 (755864 byte). Chưa xác định tiến trình đọc. Casper 1.498 cache_path loại symlink. Thử đọc trước libzstd.so.1 bằng ExecStartPre trên gói Live 0.1.4~dev1, không thay thứ tự shutdown, không ẩn thông báo. Cache có thể bị thu hồi. Phải thử lại khi khay trống, cả tắt và reboot. Chưa xác nhận khắc phục.

## Dev7 · kiểm tra ổ đã cài

- Đã tháo ISO trước khi khởi động nguội. Đăng nhập qua màn hình tiếng Việt vào Cinnamon. Trong máy ảo, `qa-installed-branding.py --novira` trả mã 0 với 22/22 kiểm tra. Root ext4 trên /dev/vda2, GPT, GRUB, nhận diện hệ điều hành và DPKG đúng theo phép thử. Casper 1.498 vẫn được cài nhưng bỏ qua kiểm tra MD5 trên hệ đã cài.
- Khởi động lại bằng systemctl và đăng nhập lần hai thành công. Boot ID đổi từ 54bfc45b-de0e-495f-afa6-d0aefa6a5b6e sang cc15c5e0-e5d5-4638-841a-15c5e43e27eb. Đã thấy Start và Nemo, cần đo lại phản hồi Super+E. Ảnh cục bộ trong artifacts/qa gồm p1-login-phase5.png, p1-reboot-desktop3.png, p1-nemo2.png và p1-nemo-visible.png.
- **FAILED tự khởi động bộ gõ.** Lần đầu Lotus server hoạt động nhưng thiếu Fcitx5. Sau khi gọi fcitx5-remote qua D-Bus, GTK nhận “tiếng việt” từ “tieengs vieetj”. Lần hai kiểm tra bằng pgrep trước khi gọi D-Bus, có ibus-daemon và thiếu Fcitx5 (p1-second-input.png). VNI chưa thử.
- Đã tắt máy bằng systemctl poweroff, giữ lại ổ dev7. Kết quả này chỉ thuộc Preview 1.
