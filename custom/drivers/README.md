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

## Quản lý thiết bị thử nghiệm • 17/12/2026

Trình cài /usr/bin/driver-manager do Mint cung cấp vẫn xử lý cài đặt và xác thực. Preview 9 có mintdrivers 1.8.7 và ubuntu-drivers-common 1:0.9.7.6ubuntu3.5, kernel, firmware và tiện ích từ bản phân phối. Không cần kho riêng của Caram. Không giới thiệu kho nhị phân tự tải hoặc tự cài mô-đun.

Cây thiết bị là tiện ích GTK3 cục bộ riêng, nằm ngoài ISO Preview 9 đã đóng. Trên Linux, tài khoản thường chạy python3 custom/drivers/build_device_manager.py từ thư mục xuất trống. Mở DEB qua trình cài gói, tìm Quản lý thiết bị trong Settings. Có thể gỡ riêng novira-device-manager. Không sửa gói, driver hoặc cấu hình phần cứng khi xem. Nút cài driver bổ sung mở Mint Driver Manager riêng. Không gửi ticket. Kiểm tra bằng python3 -B -m unittest discover -s custom/drivers -p test_inventory.py.

PCI, giao diện USB, ổ đĩa và thiết bị nhập lấy từ pyudev. Đang dùng nghĩa là có liên kết đến driver kernel, chưa chứng minh phần cứng hoạt động đầy đủ. Tìm mô-đun cục bộ qua modprobe --resolve-alias chỉ đọc, không nạp. Thiếu kết quả tra cứu không đồng nghĩa phải cài thêm. Chưa xác định khi thiếu thông tin hoặc không thể tra cứu. Không xuất serial, MAC hay báo cáo lên mạng. Chưa liệt kê đủ CPU, màn hình, hàng đợi máy in, thiết bị ảo, lỗi firmware hoặc mọi loại thiết bị chuyên dụng.

4 phép thử mô hình đã chạy trên host. Phiên Live dev25 (không mạng) trả 17 dòng, 16 gắn driver và cầu nối PCI 00:00.0 không khớp mô-đun, bộ điều khiển đồ họa bochs-drm. Cửa sổ Quản lý thiết bị có trạng thái IsViewable. Việc này không xác nhận ảnh hiển thị hoặc bấm nút. DEB thử SHA-256 df84f3c9690d0624f9c39a8fbdfa389771191ed1d00abf1b9c3f8da9877d9432. Cần thử cài/gỡ gói và xác minh UI trên hệ đã cài. Không dùng thử nghiệm này để chứng nhận máy thật.

Cập nhật dev25 Live. Đã quan sát giao diện thực tế ở 1280×800 và chọn Cần kiểm tra. Kết quả thu từ 17 mục về 1. Hai ảnh artifacts/qa/dev25-device-manager.png, artifacts/qa/dev25-dev-filter.png. Mã chạy từ /tmp/customos-qa, chưa cài DEB lên máy thật.
