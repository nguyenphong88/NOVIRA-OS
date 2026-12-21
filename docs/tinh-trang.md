# NOVIRA 0.1 · Tiến độ ngày 22/12/2026

**Preview 10 R7 là ISO thử nghiệm gần nhất.** Chưa có ISO công khai. Các gói thử riêng cần được kiểm tra trên đúng phiên bản trước khi đưa vào bộ cài.

| Bản dựng | Đã kiểm tra | Còn cần kiểm tra |
| --- | --- | --- |
| R7 | Cài mới và khởi động lại từ đĩa trên máy ảo BIOS và UEFI, 2 nhân, 4 GiB RAM | Phần cứng thật, độ ổn định và bảo mật |
| Field 3 cho R7 | Cài ba gói thử rồi khôi phục ba gói gốc trên R7 Live ngoại tuyến | Tải và cài qua App Center, nhập tiếng Việt trong chat, chuyển tệp và chất lượng cuộc gọi trên thiết bị thật |
| R8 | Trên bản sao R7 đã cài, APT nâng 340 gói và thêm 6 gói, gồm nhân Linux 7.0 HWE. Không gỡ gói nào | Xử lý màn hình đen khi khởi động UEFI mặc định rồi thử bộ cài mới |

## R7

Trên máy ảo BIOS, nhóm thử đã kiểm tra tìm kiếm bằng `Super + S`, tự lưu ảnh khi nhấn `Print Screen`, nhấp đúp trong Cài đặt hệ thống và bỏ nút tải báo cáo lên mạng. Tab PPA không còn mục CaramOS. Một số gói nền vẫn mang phiên bản tùy chỉnh từ dự án gốc.

## R8

Giữ Linux Mint 22.3 và Ubuntu 24.04 LTS. Đợt thử dùng 344 gói từ Ubuntu Noble Security cùng Firefox và gói ngôn ngữ từ Mint. Kiểm tra trạng thái cài đặt và phụ thuộc đã đạt. Phạm vi này chưa bao quát mọi ứng dụng và nguồn phần mềm.

Máy ảo UEFI được cấp 2 nhân và 4 GiB RAM. Lượt đầu dừng ở màn hình đen. Khi chuyển QEMU sang chế độ mô phỏng dùng đồng hồ ảo, hệ thống chạy nhân `7.0.0-44-generic` với cả hai CPU hoạt động. Chưa xác định nguyên nhân lần khởi động đầu và chưa có kết quả trên máy thật.

**Thông tin hệ thống** tách mã bản dựng NOVIRA, phiên bản Mint, nền Ubuntu và nhân Linux đang chạy. Bản sửa thử trong phiên Cinnamon đã hiện đúng Cinnamon 6.6.4, 2 nhân, 2 luồng, 4 GB RAM và phiên bản của bảy thành phần. Cách tính dung lượng ổ cứng mới chỉ được kiểm tra bằng dữ liệu mô phỏng.

**Thiết bị rời** còn lỗi trên máy ảo. Hệ thống nhận USB và CD thử nhưng báo lỗi phân quyền khi tự gắn. Chưa xác nhận trên phần cứng thật.

## Bridge

| Ứng dụng | Kết quả và giới hạn |
| --- | --- |
| Zalo PC 26.11.12 | R7 nhận diện ứng dụng đã cài. Field 3 bổ sung thẻ tải trong App Center và lựa chọn quyền theo phiên. Ở bản thử riêng dùng thiết bị âm thanh ảo, phía nhận đã thấy cả cuộc gọi thoại và video. Chưa xác nhận truyền âm thanh và hình ảnh bằng thiết bị thật. |
| HTKK 5.8.6 | Bản thử riêng đã mở hồ sơ giả, gõ tiếng Việt và xuất XML. Cần thử lại toàn bộ quy trình từ cài mới. |
| iTaxViewer 2.9.3 | Một cấu hình thử đã mở tờ khai và lưu PDF. Còn lỗi với hồ sơ mới và thao tác bàn phím trong chế độ thường. |
| UltraViewer | Chưa xác nhận điều khiển từ xa ổn định. Ưu tiên hiện tại là Zalo, HTKK và iTaxViewer. |

**Lưu ý về Zalo.** Trong Field 3, gõ có dấu đã hiện trực tiếp ở ô email thử. Phím `Ctrl + Alt + S` gọi Flameshot để chọn vùng, `Esc` để hủy. Nút chụp tích hợp của Zalo vẫn lỗi. Khi bật ổ D, ứng dụng đọc được toàn bộ thư mục Tài liệu và ghi được thư mục con Zalo. Khi cấp mạng, ứng dụng có thể truy cập cả mạng nội bộ.

Chưa bật nâng cấp tự động Zalo. Bộ cài 26.11.12 từng gọi trình gỡ 26.11.11 và hỏi xóa dữ liệu. Xem [quy trình đánh giá cập nhật](architecture/novira-bridge-updates.md).

## GridCraft

Đã tái hiện lỗi nhập số rồi nhấn nhanh hai lần phím mũi tên nhưng chỉ di chuyển một ô trong GridCraft 0.20.0. Bản vá vượt qua bài kiểm thử tự động với hai phím đến cùng một khung hình trong egui. Khi chạy ứng dụng thật vẫn có lượt chỉ đi một ô và một lần ô thử trống sau khi nhập. Bản vá chưa được tích hợp.

Nếu mở bảng mới mà ô A1 đứng yên, hãy thử nhấp vào thanh tiêu đề rồi dùng lại phím mũi tên. Cách này có tác dụng trong một lần thử trên R7. Lỗi di chuyển sau khi nhập số vẫn cần kiểm tra riêng.

[Quay lại mục lục](README.md) · [Tiến độ chi tiết](../PROGRESS.md)
