# NOVIRA Preview 7 — thử nghiệm nội bộ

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
