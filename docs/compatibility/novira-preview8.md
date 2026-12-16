# NOVIRA Preview 8 • Thử nghiệm nội bộ 16/12/2026

## Vật phẩm

- ISO tiêu chuẩn NOVIRA-0.1-preview8-cinnamon-amd64.iso, 4.049.776.640 byte, SHA-256 `3b5907994ae963ace365a095e2f65e3830725f1e6f3aca850222a4142b14287e`. Không phát hành công khai. Không có Wine hoặc Bridge cài sẵn.
- Thư mục artifacts/customos/novira-preview8-meta có repack8.log, boot-records.txt, qa8.log, manifest, danh sách gói bỏ khi cài và SHA-256 từ máy dựng. Tệp JSON kiểm tra trên host chỉ phản ánh kiểm tra tĩnh.
- Nguồn custom/ tại d072ab4, bộ đóng gói c037e01. Dùng thư mục p8-check trên VM dựng với nguồn LF. Chạy `SOURCE_DATE_EPOCH=1797206400 NOVIRA_UHD_DIR=$HOME/p7-lf/out/desktop/package-root/usr/share/novira/landscapes python3 custom/desktop/build.py --output out/uhd`. Dựng trên bản sao tạm trong mount namespace riêng bằng `sudo unshare --mount --net --propagation private bash guest-p8.sh iso` sau khi kiểm tra đủ năm DEB đúng mã trong script. Giữ nguyên cây cũ. Lần thử đầu thiếu biến UHD đã dừng trước đóng ISO. Không ghi đè ISO có sẵn.
- Kiểm tra trong VM dựng bằng `sudo unshare --mount --net --propagation private bash guest-p8-media.sh`. Xác minh độc lập sau khi xuất bằng `python -B tools/customos/verify-dev-iso.py --iso-name NOVIRA-0.1-preview8-cinnamon-amd64.iso --expected-meta artifacts/customos/novira-preview8-meta`.

## Kết quả

- SHA-256 hai bản trùng nhau. Manifest 2.078 gói. Trình kiểm tra xác nhận chính sách gỡ gói, MD5 tệp Casper và bản ghi El Torito BIOS/UEFI. Chưa thử boot BIOS.
- Đã gắn ISO và SquashFS chỉ đọc. MEDIA_CHECK_OK gồm initrd, Help cục bộ, Driver Manager, không còn giao diện Phòng Máy, logo trình cài và Thông tin hệ thống, nhãn NOVIRA trong Ubiquity, tám PNG 4K đúng SHA-256, cs_novira.py có tỷ lệ lẻ. Mục Chuyển dữ liệu dùng gói novira-windows-transfer 0.1~lab1 độc lập. Ẩn launcher cũ, giữ mã nguồn và thông báo bản quyền. Chưa thử sao chép dữ liệu.
- dev24 là VM QEMU UEFI không có NIC, 2 vCPU TCG, RAM 4 GiB, đĩa ảo mới customos-dev24-install.qcow2 64 GiB. Live mở được Cinnamon, Kho ứng dụng và Giao diện NOVIRA, ảnh artifacts/qa/dev24-appearance2.png. Dùng nút cho phép tỷ lệ lẻ rồi chọn tỷ lệ theo màn hình. Chưa đo hiệu năng hoặc thử trên laptop. Không dùng tốc độ TCG để suy ra tốc độ máy thật.
- Quét Name, GenericName, Comment, Keywords trong /usr/share/applications và /etc/xdg/autostart trên Live không thấy tên cũ với mẫu CaramOS, CustomOS, Caram kèm khoảng trắng. Tên gói, ID, thư mục caramos-ota và các chi tiết kỹ thuật vẫn còn. Không suy ra hết dấu vết hay an toàn phát hành từ kết quả đó.
- Thử cài UEFI ngoại tuyến tự động đã tạo ESP 512 MiB và phân vùng hệ thống trên đĩa thử. Đã bỏ qua codec tải trực tuyến. Không dùng dữ liệu thật. Chưa nghiệm thu hồi quy Back ở trang chia đĩa, dual boot, bảo mật, mạng hoặc tương thích máy thật.

## Dùng thử

Đối chiếu SHA-256 trước khi tạo USB thử. Sao lưu dữ liệu và ưu tiên chạy Live. Nếu thử cài hãy dùng máy riêng và đĩa thử trống. Không dùng lựa chọn xóa đĩa trên máy có dữ liệu cần giữ. Preview này chưa đạt điều kiện phát hành ổn định.
## Installation UEFI dev24

Trình cài tự động Ubiquity đã kết thúc với INSTALL_RESULT=0 trên dev24. Kiểm tra lsblk thấy vda1 512 MiB VFAT, vda2 63,5 GiB EXT4. Đã quan sát thư mục EFI/BOOT và EFI/novira. Ảnh dev24-inst9.png, dev24-inst17.png, dev24-inst18.png và nhật ký novira-dev24-serial.log.*.prior lưu cục bộ trong artifacts/qa. Không phát hành nhật ký thô.

### Khởi động độc lập

- dev24 đã tắt Live, khởi động lại với bootIsoAttached=false, firmware UEFI nạp EFI/novira/shimx64.efi. Đã đăng nhập bằng tài khoản QA ngẫu nhiên, thấy Cinnamon, App Center và mở menu bằng chuột. Bằng chứng dev24-reboot1.png, dev24-reboot3.png, dev24-center.png và dev24-start4.png. Chữ CustomOS QA là tên tài khoản do qa-autoinstall.py đặt.
- tools/customos/qa-dev24-installed.py trả CHECK_RC=0, 20 mục gồm phiên bản gói, EXT4, UEFI, biểu tượng và các nhãn .desktop. fcitx5-remote -n trả lotus, chưa kiểm tra nhập văn bản. Chưa kiểm thử toàn bộ phím tắt hoặc cài ứng dụng. TCG chậm, màn hình đen nhiều phút trước khi hiện Desktop. Không suy ra tốc độ trên phần cứng thật.
- FAILED về nền đăng nhập Hạ Long. Cấu hình đã cài SHA-256 735a88104a63338d0457d4c4177d85bc75f30fa2879a98e4a5b84de7b39070c1 dùng wallpaper.png dự phòng. Tệp Ha-Long.png đúng mã băm. Bổ sung bước đối chiếu khi đóng gói cho bản tiếp theo. Trên dev24 dùng thư mục tạm chứa bản sao tệp thực, chạy hai lần đều chọn đúng Ha-Long.png (STAGE_GREETER_OK). Chưa xác nhận hiển thị nền mới sau boot. Không chỉnh máy đã cài hoặc ISO Preview 8.

### Trung tâm thông báo • bản bổ sung cho Preview 7 và 8

- Giải nén NOVIRA-Notifications-Preview7-8.zip, nhấp đúp NOVIRA-Notifications.sh rồi chọn Chạy và Bật. Nếu trình giải nén bỏ quyền chạy, chọn Thuộc tính → Quyền → Cho phép thực thi tệp. Hoàn tác trong cùng hộp thoại. Thay đổi chỉ áp dụng cho tài khoản hiện tại. Giữ hai tệp cùng thư mục. Có thể chạy bằng bash NOVIRA-Notifications.sh. Không chạy sudo.
- SHA-256 của ZIP là 595de45114fe3b8663987b647ad617d204e250fd35ebd3b7776d47bcd5d1cda3. Hai tệp giải nén khớp mã băm đã thử. Nguồn custom/desktop/notifications.py và NOVIRA-Notifications.sh.
- dev23 Live Preview 7 và dev24 đã cài Preview 8 cùng dùng notifications@cinnamon.org:5 và schema SHA-256 99b2b855a25e573b97fc8ca1801fd63a036bc8afd6121c8e13aacb8a7d98e4d5. Chỉ dev24 đã chạy bản sửa. Dùng lại Cinnamon, không có daemon hoặc tập tin lưu nội dung thông báo. Mặc định giữ thông báo thường trong phiên, bỏ qua thông báo tạm thời. Ứng dụng có thể thu hồi nội dung. Không cam kết giữ qua đăng xuất hoặc khởi động lại.
- dev24 đã xác nhận bật, bật lại, hoàn tác trả đúng tệp gốc, bật lại qua hộp thoại. Đã mở bằng chuột, Windows+A và Windows+N, xem số lượng, thứ tự mới trước, xóa riêng và xóa hết. Chuông không biến mất. Có mục Cài đặt Thông báo. Ảnh artifacts/qa/dev24-notify-final.png, dev24-notify-empty-n.png và dev24-notify-side2.png. Không đổi lựa chọn phím riêng. Không kiểm tra cấu hình phím tùy chỉnh xung đột.
- Đã thử tạo cấu hình /etc/skel trên cây tạm và dconf compile trong guest, 3 kiểm thử script trên host (giả lập fchmod trên Windows), 3 kiểm thử greeter. Chưa dựng lại ISO sau thay đổi. Cần dựng lại gói desktop từ defaults mới, chạy guest-custom-repack.sh rồi kiểm tra tài khoản mới.
