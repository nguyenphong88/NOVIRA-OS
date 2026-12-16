# NOVIRA Preview 7 — thử nghiệm nội bộ

## Thử Live USB

Tệp `NOVIRA-0.1-preview7-cinnamon-amd64.iso` có 4.049.776.640 byte. SHA-256 trên máy dựng và máy chủ trùng nhau.

```text
3d878d98e57fd860d683398abbc7e92bd75102f36cd7d5d784e5a06dd9bdc222
```

1. Chỉ dùng máy thử đã sao lưu và một USB trống từ 8 GB. Ghi ISO sẽ xóa dữ liệu USB. Kiểm tra đúng tên và dung lượng thiết bị trước khi ghi.
2. Ghi ảnh đĩa bằng công cụ tạo USB boot, chọn chế độ DD nếu được hỏi. Dùng menu khởi động một lần để chọn USB UEFI.
3. Chọn mục khởi động NOVIRA mặc định. Dừng ở phiên Live. Không chọn cài đặt hoặc ghi phân vùng khi máy có dữ liệu cần giữ. Thay đổi của phiên Live thông thường sẽ mất khi tắt.
4. Thử các mục bên dưới, ghi lại model máy, giờ xảy ra lỗi và ảnh màn hình đã che dữ liệu cá nhân. Khi tắt, làm theo lời nhắc tháo USB. Nếu khởi động không được, tháo USB và quay lại hệ thống cũ.

Máy dựng kiểm tra hai mục El Torito BIOS và UEFI. Script guest-p7-media.sh gắn ISO và SquashFS chỉ đọc, đối chiếu manifest, initrd, mục Help, ứng dụng ẩn, tên launcher, driver và Phòng Máy. Kết quả MEDIA_CHECK_OK. Nhật ký nằm trong artifacts/customos/novira-preview7-meta/evidence-p7.tgz.

## Những thay đổi người dùng cần kiểm tra

- Trong Cài đặt hệ thống, chọn Giao diện NOVIRA. Đổi sáng/tối, thử bố cục Start và kiểm tra lại sau đăng xuất. Không còn lối mở giao diện riêng trong menu. Bản Live dùng một mục cài đặt chính.
- Đổi Ngôn ngữ sang English (US), đăng xuất rồi vào lại. Kiểm tra Start, tìm kiếm, menu chuột phải, trợ giúp, báo cáo hệ thống, sau đó đổi về tiếng Việt. Không thay các thiết lập cá nhân đã có.
- Mở Trình quản lý trình điều khiển. Lối mở cũ chuyển đến công cụ Mint. Hộp gửi ticket của CaramOS không nằm trong quy trình này. Xem [chi tiết](../../custom/drivers/README.md).
- Phòng Máy được bỏ khỏi cây đóng gói, gồm 15 tệp và một quyền PolicyKit chuyên biệt. Các thành phần chung vẫn cần thiết. Cài lại caramos-ota có thể đưa tệp trở lại.
- 40 mục duyệt ngoại tuyến. Tạm ẩn Veyon 4.7/4.11, caramos-ky-so và vgca-xeonline. Không tự gỡ app người dùng đã cài. [Phạm vi hỗ trợ và nguồn](../architecture/novira-extensions.md).

## Bằng chứng trước khi xuất ISO

Trình dựng QEMU trong mạng riêng, chroot trên overlay tạm của Preview 6. DPKG nâng 4 gói, không có kết quả từ dpkg --audit. Biên bản trong ~/p7-check/qa1.log. Xvfb với tài khoản thử thông thường tải widget GTK thật của Cinnamon Settings và Gio, dùng ba tiến trình với LANGUAGE lần lượt en_US, vi_VN, en_US. Tiêu đề đúng cả ba lần, tên trợ giúp đúng, hai shortcut ẩn và 40 mục hiển thị. Đây là kiểm tra module, chưa xác nhận chuyển ngôn ngữ của toàn phiên người dùng. Linux đạt 18 bài UI kho, 1 bài driver và 3 bài Phòng Máy. Lượt đầu thiếu fixture packages/caramos-ota, chạy lại với bản ghim. Kernel initramfs báo cryptsetup không xác định được thiết bị root overlay. Chưa kiểm chứng cài đặt có mã hóa.

## Bridge lab9.1

Không dùng ZIP lab9 cũ. Trên Linux script nhận đối số Python có ký tự CR thừa. Bản sửa khóa LF và kiểm tra shebang khi đóng DEB. SHA256 gói 0.1~lab9.1 là 8cb2ea6f9333f559daef7cf5df933ae86ad0c5732e7b2b707c1daecdf69f98b5.

- 20 bài kiểm tra Linux đạt. Thử GTK trên lớp tạm P6, giải nén DEB và launcher Wine, chạy bằng tài khoản thường. Bật liên kết, Gio nhận EXE và MSI 7-Zip 26.06. Chạy mã hộp thoại trong tiến trình kiểm thử, xác nhận SHA-256 rồi chọn Hủy, khôi phục liên kết. Xem ~/p7-check/lab2.log. Không chạy payload. APT mô phỏng với bộ gói QA nội bộ, 138 nâng cấp, 111 cài mới, 0 gỡ, có Wine32/64. Không dùng số này dự đoán APT trực tuyến.
- Hai ZIP tương ứng Preview 6 và 7 đã qua bash -n, --verify và kiểm tra từ chối DEB bị sửa. Chỉ thử trên máy đã cài, sao lưu trước. Giải nén ZIP đúng phiên bản vào Home, đọc THU-PREVIEW*.txt rồi chạy bash preview6.sh hoặc bash preview7.sh bằng tài khoản thường. Dừng nếu thấy thay đổi ngoài dự kiến. Không dùng dữ liệu thật. Wine dùng chung X11. Chưa thử cài thực EXE/MSI lab9.1 trong Nemo hoặc chạy Zalo, HTKK, iTaxViewer.
- Không phát hành chính thức. PPA Launchpad của upstream còn phục vụ Fcitx5 và Fastfetch. Không kết luận toàn bộ máy không gọi dịch vụ ngoài. Kiểm tra lưu lượng, cập nhật, cài đặt, reboot, phần cứng thật và phục hồi còn mở.

## VM dev22

QEMU TCG UEFI 2 vCPU, 4096 MiB, không mạng, đĩa ảo trống. Khởi động Live trực tiếp từ ISO đã đối chiếu.
Casper trả pass, không có tệp lệch. Khởi động TCG chậm, có khoảng màn hình đen, đổi Virtual-1 sang 1024×768. Kiểm tra lần đầu 31/32 do Fcitx5 chưa chạy. Sau khi tải desktop đạt 32/32, fcitx5-remote -n trả lotus. Chưa thử gõ trong từng ứng dụng. Xem artifacts/qa/dev22-live-check.log. Dịch vụ console nối tiếp chỉ bật thủ công trong VM Live để kiểm tra.

Ảnh dev22-vi1.png là desktop. dev22-en5.png là Kho ứng dụng. dev22-en7.png và dev22-vi5.png là cùng trang Cinnamon Settings mở với biến ngôn ngữ riêng. Chưa kiểm chứng đổi ngôn ngữ toàn phiên sau đăng xuất. Tài khoản và tên máy Live vẫn là caram. Không thay ID tương thích gói hoặc thông tin ghi công.

Lỗi Preview 7 khi dùng danh sách ngôn ngữ en_US:vi làm tên trợ giúp, driver và kho rơi về tiếng Việt. Chọn chỉ en_US để tránh. Đã sửa trong mã nguồn sau khi dựng ISO, kiểm tra 2 lần trên bản sao 4 tệp ngay trong dev22. Khi dùng bản sao, truy vấn Gio lần lượt en_US:vi, vi_VN:en, en_US:vi đúng tên. Xem dev22-languages.log. Bản sửa này chưa có trong ISO ghi phía trên.

Chọn Tối trong Cài đặt chuyển sang NOVIRA-Dark và Cinnamon-Delight-Dark. Giao diện đổi chậm, có một lần GetRunState quá thời gian rồi trở về i 2. Ảnh dev22-start8.png và dev22-start9.png xác nhận màu tối và menu. Tên thư mục nhà trong menu Live là caram. Đã bổ sung đổi nhãn theo ngôn ngữ trong mã nguồn sau khi dựng. Thử tạo lại trên bản sao VM hai lần và kiểm tra cú pháp JS bằng Node. Chưa kiểm tra hiển thị nhãn mới trong Cinnamon.

Trong dev22, gọi caramos-driver-check với en_US khởi động /usr/lib/linuxmint/mintdrivers/mintdrivers.py và mở Driver Manager, ảnh dev22-driver5.png. Chưa cài driver thật, chưa đo kết nối mạng.
