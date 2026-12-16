# Chuyển dữ liệu từ Windows

Giữ công cụ GTK 4/libadwaita của Vietnam Linux Family theo [GPL-3+](../../packages/caramos-ota/debian/copyright). Chạy `python3 custom/transfer/stage.py --rootfs "$WORK_DIR/squashfs"` sau khi cài tài nguyên nhận diện. Chỉ áp dụng cho bản sao rootfs ngoại tuyến. Kiểm thử bằng `python3 -m unittest discover -s custom/transfer`.

Trong Preview 7, biểu tượng trình đơn là `drive-harddisk`. Logo cũ trong cửa sổ do [app.py](../../packages/caramos-ota/usr/share/caramos-ota/windows-transfer/caramos_transfer/app.py) trực tiếp đọc PNG ở pixmaps. Bản vá dùng PNG chung của NOVIRA và thay hướng dẫn BitLocker bằng thông báo Anh/Việt giữ nguyên mã hóa, đề xuất sao chép các tệp cần chuyển từ Windows. Tệp ngoài hai SHA đã duyệt làm dừng bước dựng. Giữ ID, lệnh khởi chạy, tên gói và thông báo bản quyền để bảo toàn liên kết hệ thống.

## Phạm vi kiểm tra

Mã trong `caramos_transfer` dùng lsblk, udisksctl để nhận diện và gắn phân vùng ở chế độ chỉ đọc khi cần. Công cụ sao chép theo lựa chọn, gồm tài liệu, ảnh, tệp Zalo, dấu trang, thư Outlook, phông chữ. Các công cụ hỗ trợ gồm xdg-user-dir, readpst nếu có và fc-cache. Có tùy chọn Telex/VNI qua Fcitx5. Trong quá trình đọc mã không thấy lời gọi trực tiếp tới máy chủ CaramOS trong mô-đun này. Chưa đo kết nối khi chạy, chưa thử chuyển dữ liệu qua giao diện. Chỉ kiểm thử với tệp giả lập.

Phụ thuộc còn lại là `caramos_ota.i18n` và bản dịch, `adw_style`, `gtk_renderer`. Để tách gói OTA, đề xuất đóng gói lại từ mã nguồn đã ghim cùng ba thành phần cục bộ và bản dịch riêng, giữ giấy phép tác giả. Trước khi chuyển quyền sở hữu đường dẫn cho gói mới, kiểm tra nâng cấp, gỡ cài đặt, mở qua menu và chuyển dữ liệu mẫu ở cả hai ngôn ngữ. Bản vá rootfs hiện tại cần kiểm tra lại sau mỗi lần thay phiên bản gói.

## Gói thử độc lập

Dựng trên Linux bằng tài khoản thường từ cây nguồn với `SOURCE_DATE_EPOCH=1797206400 python3 custom/transfer/build.py novira-windows-transfer.deb`. Cần dpkg-deb và gettext. Chế độ --preview7-source dùng riêng trong Live P7, kiểm tra cùng dấu vân tay 9 tệp rồi tách bản dịch bằng msgunfmt, xgettext, msgmerge và msgfmt. Không sao chép daemon OTA. Còn dùng logo hệ thống NOVIRA.

dev23 đã dựng DEB bằng nguồn trong Live và đối chiếu SHA-256 sau xuất về artifacts/qa/novira-windows-transfer-lab1.deb, 1fbd5774255fead9903b20fd07fc9f46ab13f1bb0bed3dbd0fc53617fffe5d4e. Mở launcher từ DEB giải nén với hai thư mục caramos_ota và /usr/share/caramos-ota được thay bằng thư mục trống riêng cho tiến trình. Ảnh dev23-transfer-independent.png cho thấy giao diện tiếng Việt cùng logo mới. Chưa thử chuyển dữ liệu, cài hoặc gỡ gói. Không cài song song hai launcher trong ISO. Giữ overlay cho đến khi kiểm thử việc thay thế.
