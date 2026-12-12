# NOVIRA Preview 3 · nhật ký thử nghiệm

## So sánh trên cùng Live ISO Preview 2

QEMU dev8 UEFI, 2 vCPU TCG, 4 GiB, mạng ngắt, đồng hồ ảo, ổ vda trống 64 GiB. Đối chiếu SHA-256 cục bộ và metadata Preview 2, Casper trong guest trả pass. Các thay đổi ở mục này chỉ nằm trong RAM. Phải chạy lại trên ISO mới.

### Bộ gõ

1. Phiên mặc định tái hiện Fcitx5 PID 2261 thoát ngay sau khi nạp Lotus. Trong ~/.xsession-errors, nạp lúc 21:05:48.270848, gỡ lúc 21:05:48.846111.
2. Thử bcc82dc trong phiên đồ họa mới bằng cách thay riêng /usr/local/bin/novira-input-session trong overlay của guest rồi khởi động lại LightDM. D-Bus IsSessionRunning trả true khi desktop còn đang nạp. PID 3344 sở hữu org.fcitx.Fcitx5 và org.freedesktop.IBus trong khi Cinnamon chạy ibus-daemon PID 3399. Nạp Lotus lúc 21:11:55.331558 và gỡ lúc 21:11:56.083910. FAILED. Chưa đủ bằng chứng xác định tác nhân gửi lệnh thoát.
3. Thử dbca3df trên X-Cinnamon, tắt ibusfrontend chỉ trong tiến trình do NOVIRA khởi chạy. FAILED, PID 4309 vẫn gỡ Lotus ngay sau khi nạp lúc 21:15:29. Có tiến trình fcitx5 -d thứ hai thoáng qua, chưa xác định tác nhân gọi. Đã bỏ thay đổi tắt ibusfrontend.
4. Thử ca3967e, đợi _NET_SUPPORTING_WM_CHECK. FAILED. Cửa sổ quản lý xuất hiện từ 21:19:53, Fcitx5 gỡ Lotus lúc 21:21:26, applet mới nạp xong lúc 21:22:06. GetRunState của org.Cinnamon trả i 1 sau khi applet nạp, sau đó chuyển i 2. Đối chiếu usr/share/cinnamon/js/ui/main.js và cinnamonDBus.js trong rootfs.
5. Thử fcfa7f1 đợi GetRunState, giới hạn 40 lần trong helper autostart, không chặn tiến trình Cinnamon. Giữ lựa chọn im-config, không tắt IBus.

### Tháo phương tiện Live

Bản 09c61ee thay lệnh đọc riêng libzstd bằng script lấy danh sách thư viện qua ld-linux --list trên các tệp hệ thống cố định. Trên cây dựng thử có 43 đường dẫn gồm systemd-shutdown, libzstd.so.1 và liblzma.so.5. Script đọc cả đích của liên kết tượng trưng. Cache vẫn có thể bị thu hồi nếu thiếu RAM. Không sửa /sbin/casper-stop, không bỏ qua lời nhắc và không sửa đĩa thật.

Đối chiếu SHA-256 của script 082570822e621f23bd3077a6796bd57ba2d10719d887cc7b3d1b794bac1cffb7 ở host, máy build và VM. Kiểm tra systemctl show casper.service xác nhận ExecStartPre trỏ tới bản thử /run/novira-preload thay cấu hình Preview 2. Cấu hình tạm hết hiệu lực khi VM tắt.

### Kiểm thử gói

Builder chạy thành công test_live_diversion_restore_and_installer_consumed_backup_cleanup và 2 kiểm thử test_input. Gói customos-branding-live 0.1.5~dev1 có SHA-256 e0af1fdd690d11def7c6bdc219635c47fac8365a31e9cb793d07655c5e134e70. Log cục bộ trong ~/preview3 trên máy build.
