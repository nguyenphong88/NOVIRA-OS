# Phản hồi trên Latitude 7480 và kết quả thử sau R2

Ngày 17/12/2026. Máy ảo dev30 dùng UEFI, 2 CPU ảo, RAM 4 GiB, màn hình 1280 × 800, không có mạng. Đã sửa trực tiếp bản cài thử của R2 để kiểm tra từng thành phần rồi tắt máy ảo. ISO R2 và các tệp trên bản nháp GitHub giữ nguyên. Không dùng bản cài dev30 đã sửa để chứng nhận an toàn cho R2 nguyên bản.

## Đã thử trong phiên Cinnamon

| Khu vực | Kết quả | Bằng chứng cục bộ |
| --- | --- | --- |
| Đăng nhập | Trước khi sửa, LightDM liệt kê ba phiên. Sau khi giới hạn thư mục phiên và khởi động lại LightDM, thư viện chỉ trả về `cinnamon` loại `x`. Đã đăng nhập lại. Hai tệp phiên dự phòng của hệ thống vẫn còn. | `custom/branding/tests/check_login_session.py`, `postr2-greeter.png` |
| Máy tính | Một thẻ dung lượng ở đầu trang. Bấm một lần chỉ chọn, bấm đúp mở cửa sổ thư mục gốc. Kiểm tra GTK có chuyển qua lại với danh sách gắn và tháo ổ của Nemo. Chưa thử USB thật. | `single32.png`, `double32.png`, danh sách cửa sổ trong log |
| Lịch | Bấm đồng hồ và bấm chuông mở cùng bảng. Bật âm lịch hiển thị ngày âm trên lưới. | `clock32.png`, `bell32.png`, `lunar32.png` |
| Start | Gõ firefox trên thanh tác vụ cho kết quả Firefox. Mở bằng logo hiện ô nhập phía trên và ba nhãn Khóa, Đăng xuất, Nguồn. Chưa thử kích hoạt từng lệnh kết thúc phiên. | `p11-find.png`, `start30.png` |
| Thông tin hệ thống | `mintreport --info` trong môi trường Cinnamon hiển thị biểu tượng trống đồng, NOVIRA 0.1 Preview và Cinnamon. Chưa tái hiện việc thay gói MintReport sau cập nhật trên Latitude. | `report32.png` |
| Tiến trình | Ba dòng chứa `/usr/share/caramos-ota/sound/caramos-sound-level` là các tiến trình của công cụ âm thanh. Sau thay đổi, cả ba chạy từ `/usr/libexec/novira/sound-level`. Nhắc lịch dùng `/usr/libexec/novira/evolution-alarm-notify`. | `ps` và `systemctl` trong log |

Tên gói, tên unit âm thanh và một số lệnh tương thích như `/usr/bin/caramos-app-center --first-run` vẫn còn. Các tác vụ kiểm tra OTA được xem ở thời điểm thử đều không hoạt động. Máy ảo ngoại tuyến không kiểm chứng được lưu lượng đi hoặc trạng thái máy thật. Không dừng cập nhật Mint và Ubuntu. Cần thử lại chuyển âm thanh HDMI và USB.

Ảnh nằm trong `artifacts/qa/p10/`, log trong `artifacts/qa/novira-dev30-serial.log`. Không đưa ảnh thử, log hoặc ổ ảo vào Git. Có 7 bài kiểm thử đăng nhập và 6 bài kiểm thử ổ đĩa đạt trên Linux. Hình Start và kết quả tìm kiếm được chụp trước lần sửa tiếp theo dành cho nút đồng hồ.

## Chưa thể kết luận trên máy thật

- **WordCraft.** Đã [thử từ đầu tiên sau khi đăng nhập lại trên dev30](wordcraft-xim.md). Khi phông đã tải xong, “ăn cơm ăn uống” hiện ngay trên dòng. Cần thử trên máy thật. Đã thử tạo sáu hàng GTK và lọc theo danh mục. Lệnh gọi Launcher được mô phỏng. Xem [cách thử bộ gõ và danh sách ứng dụng](novira-craft-r2.md).
- **Tắt máy và rút USB.** Với Live, Casper chỉ chuyển sang VT 63 khi Plymouth chưa có VT hoạt động hoặc phép kiểm tra không được hỗ trợ. Vẫn giữ thông báo rút USB, chờ phím và đường dự phòng. Đã kiểm tra biến đổi trên tệp Casper đã ghim. Chưa thử khởi động lại từ ISO mới. Tắt máy sau khi cài dùng đường khác, còn phải đo riêng.
- **Đen màn hình khi vào phiên.** Đã tắt hiệu ứng mở phiên trong mặc định mới. VM vẫn có đoạn đen khi chuyển sang Cinnamon. Cần tách thời gian nạp hình nền, phiên X11 và hiệu ứng của trình quản lý cửa sổ.
- **OEM.** [Cài đặt cho nhà sản xuất](https://linuxmint-installation-guide.readthedocs.io/en/latest/oem.html) dành cho máy bàn giao. Đã đọc 13 tệp cấu hình GRUB và ISOLINUX của R2. Chỉ hai tệp có mục OEM. Thử biến đổi trong bộ nhớ giữ cả Live và chế độ tương thích. Chưa thử khởi động từ ảnh mới. Muốn hiện lại thì bỏ cờ `--hide-oem` ở cả hai lệnh trong `guest-custom-repack.sh` rồi dựng từ cây ISO gốc. Công cụ cũng lưu bản trước khi sửa bên ngoài cây ISO.

## Lần dựng kế tiếp

1. Từ thư mục dự án chạy `node custom/desktop/tests/test_panel_search.js` và `python -B -m unittest discover -s custom/branding/tests -p test_oem_menu.py`.
2. Trong máy dựng Linux, kiểm tra tham số bằng `python3 custom/desktop/build.py --help` và `python3 custom/app-center/build_ui.py --help`. Dựng lại hai gói phiên bản 0.1.11~dev1 và 0.1.7~dev1. Ghim mã băm mới trong quy trình dựng riêng. Không dùng bộ mã băm R2 trong `guest-p10.sh` cho bản mới. Không đổi tên hay ghi đè R2.
3. Dựng ảnh thử, xác minh SHA-256, thử cả hai menu khởi động, Live, cài và khởi động lại trên ổ ảo mới. Kiểm tra lại [điều kiện phát hành](../security/novira-release-review.md) trên đúng ảnh cuối.

Đã dọn bốn ISO cũ (Preview 5, 6, 8 và Preview 10 đầu tiên), bốn ổ cài dev19, dev20, dev24, dev29 và lớp dựng dev29-builder1. Dung lượng trống ổ E tăng từ 72.041.869.312 lên 145.133.219.840 byte ở thời điểm dọn. Giữ Preview 7, 9, 10 R2 và các ổ còn dùng.
