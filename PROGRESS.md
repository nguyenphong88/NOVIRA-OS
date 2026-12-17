# NOVIRA đang ở đâu?

**Ngày 17/12/2026 · Đang kiểm tra Preview 10 R2**

[Preview 10](docs/compatibility/novira-preview10.md) đã được đóng gói. Bản đầu chứa mã máy cố định nên chúng tôi chuyển sang R2. Bản này đưa các sửa đổi về tắt Live, tên khởi động UEFI, tìm kiếm, phông chữ, trình quản lý thiết bị và Bridge vào cùng một ISO. Những kết quả trên Preview 9 dưới đây chỉ dùng để đối chiếu.

R2 đã qua kiểm tra dữ liệu và vào được phiên Live trên máy ảo UEFI. Đã ghép thử các phần tải xuống và kiểm tra lại SHA-256. Bản phát hành trên GitHub đang ở dạng nháp.

Preview 9 đã cài được trên máy ảo UEFI và vào lại Cinnamon từ ổ vừa cài. Câu hỏi còn lớn nhất với người dùng văn phòng là ứng dụng họ cần có thực sự làm việc được trên NOVIRA hay không. Đến nay, chúng tôi có thể xác nhận 7-Zip mở lại được. Với Zalo và phần mềm thuế, vẫn còn những bước chưa chạy được.

## Những gì đã thử

| Hạng mục | Kết quả quan sát được | Việc còn thiếu |
| --- | --- | --- |
| Cài đặt | Chạy Live, cài vào đĩa ảo trống, khởi động từ đĩa và đăng nhập. | Thử lại trên ISO mới và phần cứng thật. |
| Màn hình làm việc | Ô tìm kiếm mở Start. Nemo hiển thị dung lượng ổ. Đã mở lịch sử thông báo và bật âm lịch. | Kiểm tra thu phóng, chuyển ngôn ngữ và những lúc Cinnamon khởi động chậm. |
| Tiếng Việt | Hệ thống sau cài nhận Lotus. 7-Zip hiển thị được tiếng Việt. | Kiểm tra nhập văn bản liên tục trong từng ứng dụng. |
| Windows Bridge | Bản lab12.4 trên Preview 9 cài và mở lại 7-Zip từ EXE và MSI. | Thử chức năng bên trong ứng dụng, cập nhật, gỡ và giữ dữ liệu. |
| Kho ứng dụng | Mở được trên Live. Danh mục hiển thị được quản lý riêng. | Thử trọn quy trình cài và gỡ ứng dụng, kể cả lúc mất mạng. |

[Chi tiết Preview 9 và kết quả từng ứng dụng](docs/preview-9.md)

## Những thay đổi sau Preview 9

**Thoát Live.** Có lần hệ thống vẫn cần đọc bộ cài trong lúc tháo đĩa. Sau khi thay đổi thứ tự tắt, máy ảo tự tắt mà không đòi nhấn Enter. Khi chọn khởi động lại, máy vẫn nhắc rút bộ cài. Phiên thử USB giả lập cũng tự tắt. Màn hình còn hiện dòng thông báo khi tắt qua Terminal. Vẫn cần kiểm tra hiện tượng nháy màn hình trên laptop thật.

**Giao diện.** Tìm `7-zip` không còn hiện phép tính lỗi. Phép tính `2+3*4` vẫn cho kết quả 14. Tên khởi động NOVIRA đã được thử trên bản sao đĩa UEFI. Cần kiểm tra lại bằng một lần cài mới từ đầu.

**Phông chữ và thiết bị.** Đã thử nút Hủy trong hộp thoại phông Microsoft bằng cả tiếng Việt và tiếng Anh. Chưa tải hay cài phông trong lần thử này. Gói Quản lý thiết bị đã qua bước cài, cài lại cùng phiên bản và gỡ trên bản sao hệ thống. Công cụ quản lý driver của Mint vẫn còn sau khi gỡ.

Các thay đổi này được thử riêng trong máy ảo. Ảnh Preview 9 ban đầu vẫn giữ nguyên. Tài liệu có thể mô tả kết quả trên bản dựng nội bộ trước khi mã tương ứng được công bố.

## Bước tiếp theo

Nhóm Bridge tiếp tục thử ứng dụng văn phòng. Nhóm dựng ISO sẽ kiểm tra lại gói được chọn cùng các thay đổi về khởi động, giao diện và trình cài đặt trên một bản dựng mới. Chúng tôi chưa công bố ISO ổn định.

[Việc còn mở](TASKS.md) · [Nhật ký thay đổi](CHANGELOG.md) · [Điều kiện phát hành 0.1](ROADMAP.md)
