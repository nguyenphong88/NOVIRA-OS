# NOVIRA Preview 3 · nhật ký thử nghiệm

## So sánh trên cùng Live ISO Preview 2

QEMU dev8 UEFI, 2 vCPU TCG, 4 GiB, mạng ngắt, đồng hồ ảo, ổ vda trống 64 GiB. Đối chiếu SHA-256 cục bộ và metadata Preview 2, Casper trong guest trả pass. Các thay đổi ở mục này chỉ nằm trong RAM. Phải chạy lại trên ISO mới.

### Bộ gõ

1. Phiên mặc định tái hiện Fcitx5 PID 2261 thoát ngay sau khi nạp Lotus. Trong ~/.xsession-errors, nạp lúc 21:05:48.270848, gỡ lúc 21:05:48.846111.
2. Thử bcc82dc trong phiên đồ họa mới bằng cách thay riêng /usr/local/bin/novira-input-session trong overlay của guest rồi khởi động lại LightDM. D-Bus IsSessionRunning trả true khi desktop còn đang nạp. PID 3344 sở hữu org.fcitx.Fcitx5 và org.freedesktop.IBus trong khi Cinnamon chạy ibus-daemon PID 3399. Nạp Lotus lúc 21:11:55.331558 và gỡ lúc 21:11:56.083910. FAILED. Chưa đủ bằng chứng xác định tác nhân gửi lệnh thoát.
3. Thử dbca3df trên X-Cinnamon, tắt ibusfrontend chỉ trong tiến trình do NOVIRA khởi chạy. FAILED, PID 4309 vẫn gỡ Lotus ngay sau khi nạp lúc 21:15:29. Có tiến trình fcitx5 -d thứ hai thoáng qua, chưa xác định tác nhân gọi. Đã bỏ thay đổi tắt ibusfrontend.
4. Thử ca3967e, đợi _NET_SUPPORTING_WM_CHECK. FAILED. Cửa sổ quản lý xuất hiện từ 21:19:53, Fcitx5 gỡ Lotus lúc 21:21:26, applet mới nạp xong lúc 21:22:06. GetRunState của org.Cinnamon trả i 1 sau khi applet nạp, sau đó chuyển i 2. Đối chiếu usr/share/cinnamon/js/ui/main.js và cinnamonDBus.js trong rootfs.
5. Thử fcfa7f1 đợi GetRunState, giới hạn 40 lần trong helper autostart, không chặn tiến trình Cinnamon. Giữ lựa chọn im-config, không tắt IBus. PID 7272 do /etc/xdg/autostart/caramos-fcitx5-lotus-enable.desktop gọi theo GIO_LAUNCHED_DESKTOP_FILE dù XDG_CURRENT_DESKTOP=X-Cinnamon, GDMSESSION=cinnamon. Tiến trình thoát trước lúc Cinnamon hoàn tất khởi động. Sau đó helper NOVIRA gọi Fcitx5 PID 7815, nạp Lotus lúc 21:27:48 và giữ được tiến trình. GTK chạy với GTK_IM_MODULE và XMODIFIERS lấy từ Cinnamon, nhập qua QMP 'tieengs vieetj ' nhận 'tiếng việt ' mà không gọi fcitx5-remote.
6. Thử b54b66c, chỉ chuyển Exec của mục kế thừa sang novira-input-session --vendor. Nhánh này bỏ qua Cinnamon, gọi nguyên helper cũ trên phiên khác. Kiểm thử Linux 3/3. Hai SHA-256 trên VM khớp cây dựng offline (757acc8e… và 724b3d00…).

### Tháo phương tiện Live

Bản 09c61ee thay lệnh đọc riêng libzstd bằng script lấy danh sách thư viện qua ld-linux --list trên các tệp hệ thống cố định. Trên cây dựng thử có 43 đường dẫn gồm systemd-shutdown, libzstd.so.1 và liblzma.so.5. Script đọc cả đích của liên kết tượng trưng. Cache vẫn có thể bị thu hồi nếu thiếu RAM. Không sửa /sbin/casper-stop, không bỏ qua lời nhắc và không sửa đĩa thật.

Đối chiếu SHA-256 của script 082570822e621f23bd3077a6796bd57ba2d10719d887cc7b3d1b794bac1cffb7 ở host, máy build và VM. Kiểm tra systemctl show casper.service xác nhận ExecStartPre trỏ tới bản thử /run/novira-preload thay cấu hình Preview 2. Cấu hình tạm hết hiệu lực khi VM tắt.

### Kiểm thử gói

Builder chạy thành công test_live_diversion_restore_and_installer_consumed_backup_cleanup và 2 kiểm thử test_input. Gói customos-branding-live 0.1.5~dev1 có SHA-256 e0af1fdd690d11def7c6bdc219635c47fac8365a31e9cb793d07655c5e134e70. Log cục bộ trong ~/preview3 trên máy build.

### Kết quả thử trong RAM trên dev8

PID 9913 nạp Lotus lúc 21:34:49 sau khi NOVIRA khởi chạy. Ô GTK nhận đúng “tiếng việt” lần thứ hai. Không gọi fcitx5-remote và không bật bộ gõ bằng tay. Trong ảnh p3-ram-gtk.png có cảnh báo “App Center CaramOS hiện không phản hồi” trên TCG. Tách lỗi phản hồi khỏi tên ứng dụng. Không khẳng định phần cứng thật gặp cùng lỗi.

Trước tắt không có thông báo I/O hay SQUASHFS trong dmesg. Tắt bằng systemctl poweroff. Khi có lời nhắc p3-ram-eject.png, QMP xác nhận khay mở. Đã tháo đúng ISO trên ide0-cd0, xác minh không còn phương tiện và nhấn Enter. QEMU PID 25328 kết thúc trong lần kiểm tra sau 12 giây, không gắn lại ISO. Không có nhật ký kernel liên tục sau tháo, chưa kết luận mọi lỗi đọc đều hết.

## ISO Preview 3 · nguồn b54b66c

- Dựng tăng dần trên cây Preview 2, giữ nguyên hai ISO trước. Script guest-preview3-stage.sh đã kết thúc, dpkg --audit không báo lỗi, đã tháo các mount tạm. Gói cũ và bản lưu ba tệp đầu vào còn trong máy build.
- NOVIRA-0.1-preview3-cinnamon-amd64.iso, 3.990.728.704 byte, SHA-256 `eb58716429e99148259afb54625cb3e535ab7f8a6a9574d682eabb02f37a46d7`. Đã kiểm tra lại trên host, 2.077 gói, manifest và manifest-remove khớp byte. Log và El Torito trong artifacts/customos/novira-preview3-meta.
- Dev9 UEFI, 2 vCPU TCG, RAM 4 GiB, ổ mới 64 GiB, ngoại tuyến. Menu 800×600 hiện đủ mục (p3-grub.png). Chưa nghiệm thu v0.1.

## Dev9 · lần khởi động Live đầu tiên từ ISO nguyên trạng

- PASS boot UEFI et Cinnamon Live. Casper trả kết quả pass. Lotus nạp lúc 21:51:10, PID Fcitx5 2608 vẫn hoạt động sau khi desktop và Kho ứng dụng mở. Không gọi fcitx5-remote trước thử nghiệm, không thay cấu hình hay khởi động lại LightDM.
- PASS Telex trong GTK 3. Lấy GTK_IM_MODULE và XMODIFIERS từ phiên Cinnamon, kiểm tra cửa sổ đang nhận phím rồi gõ `tieengs vieetj ` bằng QMP. Đọc lại “tiếng việt” trong tệp thử và ảnh p3-gtk.png. Desktop p3-desktop-clean.png. VNI, Qt và trình duyệt chưa nghiệm thu.
- PASS tắt Live bằng systemctl poweroff, ổ vda trống. systemctl show xác nhận ExecStartPre=/usr/lib/customos/preload-live-shutdown. Trước khi tắt, dmesg không có lỗi đọc I/O hoặc SQUASHFS. p3-eject.png và p3-eject2.png có cùng SHA-256 sau hơn 6 giây. Đã kiểm tra đúng ổ dev9, khay mở, tháo ISO bằng QMP, xác nhận ổ quang trống và nhấn Enter. QEMU PID 1808 tự thoát trong thời gian chờ 18 giây. Không phải gắn lại ISO. Không ghi liên tục kernel sau tháo và chưa xác nhận lỗi nháy trên USB thật.
- Lần mở đầu có Kho ứng dụng và Kiểm tra driver. Lần đóng đầu tiên vẫn có hướng dẫn “App Center”. Bản thay nhãn 1f3d911 dành cho lần dựng sau, 4/4 kiểm thử sync_skel trên Linux. Chưa khẳng định xử lý xong cảnh báo phản hồi.

### Thử Live cục bộ

Chỉ dùng bản này để thử Live hoặc trên VM. So sánh SHA-256 với giá trị ở trên trước khi dùng. Nếu thử USB, chọn đúng USB trống vì ghi ISO sẽ xóa dữ liệu trên USB. Không cài hoặc phân vùng ổ thật. Chọn Start NOVIRA, thử gõ Telex. Khi tắt, đợi thông báo tháo USB, tháo rồi nhấn Enter. Nếu gặp lỗi, ghi lại thông báo và model GPU. Chưa kiểm thử BIOS hoặc Secure Boot trên bản này.

## Dev9 · cài đặt và khởi động từ ổ đã cài

Lần đầu dừng trước khi phân vùng vì lỗi truyền mật khẩu QA, mã 143. Đã xác minh ổ vẫn trống, sửa kiểm tra định dạng và chạy lại. Ubiquity GTK tiếng Việt ngoại tuyến trả 0. EFI FAT 512 MiB, ext4 63,5 GiB, GPT và nhãn ext4 NOVIRA. Boot0004 đứng đầu, EFI/novira/shimx64.efi. Gói Live đã gỡ helper. Sau cài, tháo ISO và Enter tắt máy thành công lần nữa. QMP xác nhận không còn ISO. Khởi động nguội tới màn hình đăng nhập tiếng Việt (p3-coldboot.png).

Ngày 13/12/2026, VM UEFI 2 vCPU, 4 GiB, ngoại tuyến. PASS đăng nhập Cinnamon từ ổ đã cài (p3-installed-ready.png). Fcitx5 PID 2430 nạp Lotus trước D-Bus. Chạy qa-installed-branding.py --preview3 trong khách, 27/27 kiểm tra đạt, gồm hai mã băm cấu hình bộ gõ, dịch vụ Lotus và loại bỏ helper tắt Live.

PASS systemctl reboot từ phiên đã cài, không có ISO. Boot0004 (p3-reboot2.png), Plymouth (p3-reboot4.png), đăng nhập (p3-greet7.png), Cinnamon và cửa sổ App Center đang kiểm tra ứng dụng (p3-reboot-cinnamon2.png), Fcitx5 PID 2227 (p3-reboot-id.png). Tắt bằng systemctl poweroff, QEMU thoát. Chưa xác nhận gõ tiếng Việt sau cài, vòng đời ứng dụng, BIOS hay máy thật. Giữ nguyên dev9 vì đây là ổ nền của dev10.
