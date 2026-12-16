# Driver Manager trong Preview 7

Chạy `python3 -B custom/drivers/stage.py --rootfs "$ROOTFS"` trên bản sao ngoại tuyến Preview 6 sau khi cài gói branding mới. Trình dựng dừng nếu thiếu trợ giúp NOVIRA hoặc mã băm trình quản lý driver khác bản đã kiểm tra. Lặp lại trên cùng cây đã xử lý được.

## Dữ liệu và đường mở ứng dụng

- Trong nguồn `packages/caramos-ota/usr/bin`, cả `caramos-help` lẫn `caramos-driver-check` chạy các module của Driver Check. Module `caramos_driver_check/helpdesk.py` hỗ trợ gửi báo cáo, đính kèm và truy vấn trạng thái qua API VNLF. Đây là khả năng có trong mã nguồn. Chưa có bằng chứng một máy cụ thể đã gửi dữ liệu.
- Giữ mục gốc `mintdrivers.desktop` của Mint, có lệnh `driver-manager`. Ẩn mục trùng, vô hiệu hóa tự mở khi đăng nhập hoặc cắm thiết bị. Shortcut cũ chuyển đến trình quản lý Mint. Lối vào hỗ trợ mở tài liệu cục bộ. Module gửi và truy vấn ticket trả về trạng thái không khả dụng kể cả khi gọi với địa chỉ tùy chọn.
- Giữ các gói kernel, firmware, hỗ trợ máy in, dịch vụ hệ thống và helper cài đặt dùng chung. Không gỡ toàn bộ OTA bằng lệnh xóa gói. Cần kiểm tra lại sau mọi cập nhật có thể thay thế các tệp do upstream sở hữu. Bản vá này không kiểm soát ứng dụng độc lập khác.

## Hướng xây dựng bộ driver

Dùng Driver Manager và APT trên bản phân phối hiện có. Giữ firmware, module kernel tương ứng và cập nhật bảo mật từ nguồn đã xác thực. Với nhu cầu ngoại tuyến, lập danh mục theo PCI/USB ID, phiên bản kernel, kiến trúc, nguồn gói, giấy phép phân phối và SHA-256. Chỉ đóng gói lại khi có quyền. Driver bên thứ ba cần được kiểm tra riêng trên thiết bị đích. Không tải script của nhà sản xuất tự động, không bỏ xác minh gói hoặc tắt Secure Boot.

## Kiểm tra

`NOVIRA_P6_ROOT=/path/to/p6 python3 -B -m unittest discover -s custom/drivers` thử trên cây sao chép tạm với lệnh Mint giả lập. Cần thử riêng trên VM sau cài đặt với cả tiếng Anh và tiếng Việt. Xác nhận có đúng một Driver Manager, trợ giúp mở ngoại tuyến và không có hộp thoại gửi ticket. Kiểm tra lại hoạt động khi thiếu mạng, sau cập nhật và khi khởi động lại. VM không xác nhận khả năng hoạt động của driver Wi-Fi, GPU hoặc máy in thật.
