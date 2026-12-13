# NOVIRA dev17 · 13/12/2026

Đĩa con dev14 Preview 4, UEFI QEMU TCG, 2 vCPU, 4096 MiB, không card mạng. Nâng cấp tài khoản qa đã đăng nhập trước đây. Chưa thử tài khoản mới hoặc phần cứng thật. Ảnh và log bên dưới thuộc artifacts/qa, không gửi lên GitHub.

## Nâng cấp và reboot

Đĩa NOVIRA_P5_LAB chỉ đọc. Kiểm tra SHA256SUMS thành công. APT mô phỏng 2 nâng cấp, 0 thêm, 0 gỡ. DPKG nâng Desktop từ 0.1.5 lên 0.1.6 và runtime 0.1.8 lên 0.1.9, đều có hậu tố ~dev1. Đã tạo lại initramfs. installed.py --p5-lab đạt 33/33 trước và sau reboot trong p4-dev17-before.log và p4-dev17-after.log. Đã gỡ liên kết khởi động serial-getty dùng riêng cho QA trước khi tắt VM.

| Thao tác | Kết quả thực tế | Bằng chứng |
|---|---|---|
| Đăng nhập | Nền Hạ Long, căn giữa, ẩn hostname. Vẫn dùng Slick Greeter với avatar nhỏ | dev17-login.png |
| Super | Mở Start dạng lưới theo lựa chọn còn lưu của tài khoản cũ | dev17-menu-before2.png |
| Super+E, Super+trái | Nemo mở Home, cửa sổ chiếm nửa trái | dev17-nemo.png, dev17-task3.png |
| Ctrl+Shift+Esc | Mở GNOME System Monitor. Cửa sổ được đưa lên trước bằng wmctrl để chụp ảnh. Có nhãn tiếng Anh | dev17-task3.png |
| Super+D | Có hiện Desktop nhưng còn ô tìm kiếm chứa ký tự d lặp, cần thử lại | dev17-show.png |
| Super+R, Super+I | Hộp chạy lệnh và Cài đặt hệ thống | dev17-run3.png, dev17-settings2.png |
| Super+Shift+S | Mở vùng chụp Flameshot. Hướng dẫn tiếng Anh. Chưa kiểm tra lưu hoặc clipboard | dev17-shot2.png |
| Alt+Tab, F2 | Chuyển từ Cài đặt về Nemo, hiện ô đổi tên. Hủy, giữ nguyên tên Desktop | dev17-switch.png, dev17-rename.png |
| Super+L | Hiện màn khóa, cinnamon-screensaver hoạt động. logind LockedHint=no trên c2. Chưa duyệt bảo mật mở khóa | dev17-lock3.png, dev17-locked.png |

## Start và giao diện

Cinnamenu cập nhật schema nhưng giữ các giá trị cũ. Thử riêng script Giao diện sinh từ mã Desktop 0.1.7 trong /tmp/customos-qa, không thay gói hệ thống. Chọn Start rồi xác nhận để chuyển các giá trị còn giống mặc định cũ. Không chỉnh danh sách ghim. Chọn lại để hoàn tác. Chỉ hỗ trợ instance 0, không áp dụng tự động. Giá trị người dùng đã chọn trùng mặc định cũ không thể phân biệt được nên cần xác nhận.

- Áp dụng lần đầu, đủ 8/8 điều kiện menu trong p4-dev17-menutest.log. Start dạng danh sách và thanh ghim bên trái ở dev17-menu-after.png. Tìm task manager và file explorer trả về đúng ứng dụng trong dev17-search-task.png và dev17-search-nemo.png. Chưa đo lưu lượng ra ngoài.
- Chỉnh lời nhắc đăng nhập lại có điều kiện. Bản sau đã thử khôi phục và áp dụng lại. dev17-undo2.png và dev17-undo.json cho thấy cài đặt trước đây đã trở lại. Bản script cuối khớp byte với /usr/bin/novira-appearance trong DEB 0.1.7.
- Đổi sáng sang tối thành công. Nemo, Start và thanh tác vụ dùng nền tối, hình Hội An. Khay hệ thống bị cắt biểu tượng trong lúc chuyển, về bình thường sau khi tải xong. Xem dev17-dark-menu.png và dev17-settings2.png. Cần đo thời gian chuyển và thử chiều ngược lại. TCG phản hồi chậm, không suy ra hiệu năng máy thật.
- So với 46 mục dconf, hai mục network-icon-visible và volumes-visible bị ghi false ở lần đăng nhập đầu. Đã xác nhận lệnh trong /usr/bin/caramos-theme-apply. Runtime 0.1.10 bỏ hai lệnh khi tạo gói, giữ thiết lập tài khoản cũ. Cần thử tài khoản mới. Chưa nghiệm thu pin/unpin, nhiều màn hình và UI tài khoản mới.

## Gói sửa đổi và bước kế tiếp

Nguồn 21ac183. Chạy tools/customos/guest-p5-delta.sh với thư mục đầu ra mới và thư mục UHD đã xác minh trên customos-builder. Cần custom/desktop, custom/branding, custom/windows-bridge, config/includes.chroot/etc/skel/Desktop và packages/caramos-ota/tests/test_iso_root_label.py. Nhật ký delta.log có 14 kiểm thử Bridge, 20 Desktop, 7 test_runtime, 8 hình nền đúng hash. Gói mới chưa cài lên dev17. SHA-256 p5-delta.tar là b2fb61ac6369be53b84fe1b5f2e651f6ab2874b3c604396a72bd0c5e2cd587a5.

Sau kiểm tra quota và git status, dùng dev18 đã tạo, đĩa con dev14 chưa boot. Chỉ chạy khi QMP 58243 trống.

```powershell
./tools/customos/start-customos-dev-qa.ps1 -Firmware uefi -Boot installed -IsoName NOVIRA-0.1-preview4-cinnamon-amd64.iso -DiskName customos-dev18-install.qcow2 -SerialSocket -VirtualClock -ReviewMedia customos-packages-p5delta.iso -ReviewSHA256 c8854de49e555f1b125a7edcb9a939a9efa9a2e87daf85e329495f289271eafc
```

Kiểm tra NOVIRA_P5_DELTA, gắn CD chỉ đọc, xác minh checksum và mô phỏng ngoại tuyến. Chỉ nâng Desktop 0.1.7 và runtime 0.1.10. Chạy installed.py --p5-delta trước và sau reboot, session.py với tài khoản mới và cũ. Nếu lỗi giữ bằng chứng và quay về bản sao mới từ đĩa cha. Không viết lên đĩa cha.

Đĩa customos-packages-lab6.iso riêng cho VM Wine ngoại tuyến, SHA-256 be06f7f643fe5b6aef918b7b7776c638db533d4c8a0e09d0325fda8a21ec6d77. Không phát hành. Tạo đĩa con mới từ dev13 và tài khoản QA mới không có prefix cũ. Thử nâng Bridge, xác nhận/hủy, cài mới EXE/MSI, lối tắt, VC14 đúng prefix và gỡ an toàn. Không dùng số liệu dev16 để duyệt lab6.
