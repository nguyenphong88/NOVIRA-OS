# Thiết kế giao diện NOVIRA

Một người mới dùng NOVIRA nên tìm được ứng dụng, mở ổ USB và đổi cỡ chữ ngay lần đầu. Khi xem xét một thay đổi, hãy thử làm việc đó từ màn hình chính mà không mở Terminal.

## Những vị trí người dùng có thể nhớ

| Khu vực | Cách bố trí |
| --- | --- |
| Thanh tác vụ | Start ở trái, tiếp theo là tìm kiếm và ứng dụng đã ghim. Khay hệ thống, bộ gõ, mạng, âm lượng, pin và đồng hồ ở phải. |
| Tìm kiếm | Có ba lựa chọn hiển thị gồm ô tìm kiếm, biểu tượng và ẩn. Gõ tên ứng dụng phải ưu tiên kết quả ứng dụng. |
| Thông báo và lịch | Gom thông báo theo ứng dụng. Cho phép xóa từng mục hoặc cả nhóm. Có thể thu gọn lịch và bật âm lịch. |
| Máy tính trong Nemo | Mỗi ổ có biểu tượng, tên, dung lượng trống và thanh mức sử dụng. Chỉ hiện số đo khi đọc được dữ liệu của ổ. |
| Cài đặt | Đặt lựa chọn giao diện, tỷ lệ hiển thị và ngôn ngữ gần các mục hệ thống tương ứng. |

## Khi thao tác có thể làm mất dữ liệu

Nhấp một lần để chọn tệp, nhấp đúp để mở. Đưa vào Thùng rác là lựa chọn thông thường. Nếu ổ lưu trữ không có Thùng rác, hãy giải thích trước khi xóa vĩnh viễn.

Với tệp EXE và MSI, đặt tên tệp và hành động sắp thực hiện ở nơi dễ nhìn. Cho phép hủy trước khi chạy. Khi gỡ ứng dụng, nói rõ dữ liệu nào còn lại và dữ liệu nào sẽ mất.

## Viết cho người đang dùng máy

| Tránh | Nên viết |
| --- | --- |
| Khởi tạo prefix thất bại | Không thể chuẩn bị thư mục cho ứng dụng. Hãy kiểm tra dung lượng ổ đĩa. |
| Operation completed | Đã chuyển 3 tệp vào Thùng rác. |
| Không xác định | Chưa nhận diện được thiết bị này. |

Nút bấm nên gọi tên hành động như “Cài đặt”, “Mở thư mục” hoặc “Hủy”. Giữ chi tiết kỹ thuật trong mục có thể mở rộng. Kiểm tra dấu tiếng Việt, chữ dài ở giao diện tiếng Anh và khả năng thao tác bằng bàn phím.

## Nhận diện

Biểu tượng trống đồng và hai vòng sáng là dấu hiệu nhận biết NOVIRA. Tại màn hình khởi động, mặt trống xoay theo chiều kim đồng hồ, hai viền xanh xoay ngược lại. Giữ chữ A có thanh ngang tách rời và dải lụa phía dưới. Dùng ảnh tĩnh nếu máy không đáp ứng được chuyển động. Không kéo dài thời gian khởi động để chờ hết một vòng.

Màu và thông tin thương hiệu lấy từ [cấu hình chung](custom/branding/brand.json). Xem [nguồn đồ họa](custom/branding/NOVIRA-ASSETS.md). Không dùng tài sản thương hiệu Microsoft.

## Trước khi gửi thay đổi

Thử nền sáng và tối, màn hình 1024 × 768 và 1920 × 1080, tỷ lệ chữ lớn và điều hướng bằng phím Tab. Với mỗi ảnh chụp, ghi rõ ngôn ngữ, độ phân giải và việc đang làm. Che thông tin cá nhân trước khi chia sẻ.
