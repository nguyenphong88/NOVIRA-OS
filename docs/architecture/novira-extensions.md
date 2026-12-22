# Phần mở rộng NOVIRA và các dịch vụ ngoài máy

Đối chiếu mã nguồn ngày 2026-12-16. Phạm vi là bản ghim trong `packages/caramos-app-center`, `packages/caramos-ota` và bộ điều chỉnh trong `custom`. Đây là kiểm tra tĩnh và kiểm thử hàm. Chưa đo lưu lượng mạng trên máy đã cài.

## Thay đổi cho Preview 7

Gói `customos-app-center-ui 0.1.6~dev1` giữ nguyên catalog 0.1.3~dev1 và helper đặc quyền. 51 mục gốc cộng ArtCraft và Mister Download Manager. Chúng tôi ẩn 9 mục theo lựa chọn danh mục. Bốn mục khác tạm ẩn vì còn thiếu gói phụ thuộc hoặc cần kiểm chứng. Còn 40 mục để duyệt. Giữ nguyên dữ liệu, thông tin gỡ và khả năng quản lý phần mềm đã cài. Đây là chính sách hiển thị. Metadata, recipe gốc và các launcher khác cần được tính riêng khi kiểm thử đường cài bằng danh sách hoặc liên kết trực tiếp.

| Thành phần | Bằng chứng trong mã gốc | Xử lý |
|---|---|---|
| Tra cứu | `apps_api.py` dùng apps-api và apps-media trên vietnamlinuxfamily.net | Giữ LocalCatalog, kiểm tra kích thước và SHA-256 của catalog đóng gói, không dùng máy chủ tìm kiếm đó |
| Tệp Windows | `windows_files.py` có API hỏi cộng đồng. `ui/windowspage.py` có liên kết hướng dẫn gõ tiếng Việt | Giữ đối chiếu alternatives.json cục bộ, loại liên kết và phần gửi báo cáo |
| Lỗi cài đặt | `problem.py` từng ghi log và gọi caramos-help với nội dung lỗi | Gói UI vô hiệu cả kiểm tra khả dụng và lệnh gửi. Giữ thông báo lỗi, không tạo bản log gửi ticket |
| Phòng máy | `recipes/lib/veyon_versions.py` mô tả bản 4.11 từ PPA CaramOS và bản 4.7 ghim Ubuntu, liên kết trợ giúp về CaramOS | Tạm ẩn cả hai phiên bản. Việc gỡ ứng dụng đi kèm ISO là bước riêng |
| Dịch vụ khác | `caramos_daily_wallpaper/core.py`, `driver-check/caramos_driver_check/{helpdesk,hwprobe}.py`, các unit OTA | Kiểm tra mask trong custom/update-isolation và kiểm tra riêng driver, trợ giúp, khởi động phiên mới. Một thay đổi UI không đủ để chứng minh độc lập toàn hệ thống |

## Chữ ký số

* `caramos-ky-so` dùng APT cùng tên và trang hướng dẫn CaramOS. Tạm ẩn cho đến khi xác định nguồn, giấy phép, middleware và bản dựng có thể kiểm chứng độc lập.
* `vgca-xeonline` lấy release GitHub qua API và kiểm tra digest trong recipe, liên kết cảnh báo dẫn về CaramOS. [Kho của tác giả](https://github.com/TranManhHungDNO/VGCA_XeOnline) mô tả hỗ trợ bit4id và SafeNet. Chưa có xác nhận tương thích của cơ quan nhà nước. Tạm ẩn để kiểm tra giấy phép bản phát hành và các thư viện đi kèm.
* `ky-so-da-nang` đã ẩn theo lựa chọn. [Trang nhà cung cấp](https://signer.flygo.vn/) mô tả mô hình dùng token từ xa. Chưa đối chiếu phiên bản Linux hiện tại với recipe. Không cài extension, chứng chỉ gốc hay dịch vụ ký tự động.

Đề xuất module tùy chọn từ kho Ubuntu đã xác minh. Dùng [CCID](https://github.com/LudovicRousseau/CCID) cho đầu đọc phù hợp, [PCSC-Lite](https://github.com/LudovicRousseau/PCSC) làm giao diện PC/SC và [OpenSC](https://github.com/OpenSC/OpenSC) cho PKCS#11 nếu đúng model. Tách middleware chính hãng theo nhà cung cấp và kiến trúc. Chỉ mở danh mục sau khi kiểm tra chữ ký, quyền phân phối, điều khoản, quyền truy cập dữ liệu, cập nhật và gỡ. Không đưa lệnh shell vào metadata. Không triển khai ký trong Preview 7.

## Điều kiện kiểm tra tiếp theo

1. VM mới và sau cài đặt, chạy ngoại tuyến rồi mạng kiểm soát. Theo dõi đích kết nối khi đăng nhập, mở kho, tìm, mở EXE, lỗi cài giả lập, báo cáo, driver và kiểm tra cập nhật. Không ghi nội dung cá nhân. Chặn phát hành nếu còn yêu cầu tới máy chủ CaramOS trong các luồng này.
2. Kiểm tra cả nhập danh sách app, URL, phần mềm đã cài và lối tắt cũ. Xác nhận 40 mục, hai ngôn ngữ và không gửi ticket. Đối chiếu nguồn APT, Flatpak và trình cập nhật từng ứng dụng riêng biệt.
3. Thiết bị thử nghiệm có chứng thư thử, kiểm tra nhận diện và tháo lắp theo model Viettel-CA, VNPT-CA, FPT-CA, MISA và BKAV. Tách kiểm thử eTax, meInvoice và BHXH khỏi nhận diện token. Không lưu PIN, xuất khóa, chỉnh firmware hay ký dữ liệu thật.
