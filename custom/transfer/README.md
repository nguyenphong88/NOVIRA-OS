# Chuyển dữ liệu từ Windows

Giữ công cụ GTK 4/libadwaita của Vietnam Linux Family theo [GPL-3+](../../packages/caramos-ota/debian/copyright). Chạy `python3 custom/transfer/stage.py --rootfs "$WORK_DIR/squashfs"` sau khi cài tài nguyên nhận diện. Chỉ áp dụng cho bản sao rootfs ngoại tuyến. Kiểm thử bằng `python3 -m unittest discover -s custom/transfer`.

Trong Preview 7, biểu tượng trình đơn là `drive-harddisk`. Logo cũ trong cửa sổ do [app.py](../../packages/caramos-ota/usr/share/caramos-ota/windows-transfer/caramos_transfer/app.py) trực tiếp đọc PNG ở pixmaps. Bản vá dùng PNG chung của NOVIRA và thay hướng dẫn BitLocker bằng thông báo Anh/Việt giữ nguyên mã hóa, đề xuất sao chép các tệp cần chuyển từ Windows. Tệp ngoài hai SHA đã duyệt làm dừng bước dựng. Giữ ID, lệnh khởi chạy, tên gói và thông báo bản quyền để bảo toàn liên kết hệ thống.

## Phạm vi kiểm tra

Mã trong `caramos_transfer` dùng lsblk, udisksctl để nhận diện và gắn phân vùng ở chế độ chỉ đọc khi cần. Công cụ sao chép theo lựa chọn, gồm tài liệu, ảnh, tệp Zalo, dấu trang, thư Outlook, phông chữ. Các công cụ hỗ trợ gồm xdg-user-dir, readpst nếu có và fc-cache. Có tùy chọn Telex/VNI qua Fcitx5. Trong quá trình đọc mã không thấy lời gọi trực tiếp tới máy chủ CaramOS trong mô-đun này. Chưa đo kết nối khi chạy, chưa thử chuyển dữ liệu qua giao diện. Chỉ kiểm thử với tệp giả lập.

Phụ thuộc còn lại là `caramos_ota.i18n` và bản dịch, `adw_style`, `gtk_renderer`. Để tách gói OTA, đề xuất đóng gói lại từ mã nguồn đã ghim cùng ba thành phần cục bộ và bản dịch riêng, giữ giấy phép tác giả. Trước khi chuyển quyền sở hữu đường dẫn cho gói mới, kiểm tra nâng cấp, gỡ cài đặt, mở qua menu và chuyển dữ liệu mẫu ở cả hai ngôn ngữ. Bản vá rootfs hiện tại cần kiểm tra lại sau mỗi lần thay phiên bản gói.
