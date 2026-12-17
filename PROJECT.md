# NOVIRA OS phục vụ ai?

Một người quen dùng Windows có thể sẵn sàng đổi hệ điều hành, nhưng họ vẫn cần mở tài liệu đồng nghiệp gửi, gõ tiếng Việt trong biểu mẫu và in báo cáo đúng hạn. Đó là những công việc chúng tôi dùng để đánh giá NOVIRA.

NOVIRA là dự án Linux miễn phí, mã nguồn mở của Dong Duong Tech. Người dùng có thể làm việc trên máy cá nhân mà không phải tạo tài khoản NOVIRA hay kết nối với máy chủ riêng của dự án.

## Những lựa chọn cho bản 0.1

| Người dùng cần | Cách NOVIRA đáp ứng |
| --- | --- |
| Tìm lại công cụ quen thuộc | Dùng Cinnamon, thanh tác vụ phía dưới, Start, tìm kiếm, Nemo và các phím tắt quen thuộc. Hỗ trợ giao diện sáng, tối và tỷ lệ hiển thị phù hợp màn hình nhỏ. |
| Dùng tiếng Việt ngay sau cài đặt | Tích hợp Fcitx5 và Lotus. Kiểm tra Telex, VNI, chuyển Anh/Việt, phông chữ và định dạng ngày giờ. Ngôn ngữ giao diện và bộ gõ là hai lựa chọn riêng. |
| Cài phần mềm | Ưu tiên ứng dụng Linux và danh mục chọn lọc. Tìm từng ứng dụng ArtCraft trong Văn phòng hoặc Đồ họa, cài và quản lý qua ArtCraft Launcher. Mister Download Manager vẫn nằm trong kế hoạch 0.1. |
| Dùng một ứng dụng chỉ có bản Windows | Bridge mở bộ cài sau khi người dùng xác nhận. Chỉ đề xuất thư viện đã thử với từng ứng dụng. Không tự chạy tệp vừa tải về. |
| Biết máy còn thiếu gì | Hiển thị thiết bị, trình điều khiển đang dùng và những trường hợp chưa xác định. Ưu tiên nguồn gói có sẵn của hệ điều hành. |
| Cập nhật mà vẫn có đường quay lại | Giữ cập nhật bảo mật của hệ nền. Kiểm tra bản chụp hệ thống và thử phục hồi trước khi đưa thay đổi rủi ro cao tới người dùng. |

Bridge cần cho người dùng quyết định riêng quyền Internet và quyền tự cập nhật của từng ứng dụng. Khi nâng cấp, ứng dụng phải giữ được dữ liệu, thiết lập và lối tắt. Xem [điều kiện kiểm thử](docs/architecture/novira-bridge-updates.md) và [tiến độ](PROGRESS.md) để biết phần nào đã chạy được trên máy thử.

## Cấu hình và giới hạn

Máy tham chiếu có hai nhân x86-64 và RAM 4 GB. Mục tiêu là dùng dưới 1 GB RAM lúc nghỉ và giữ giao diện phản hồi tốt khi mở trình duyệt cùng ứng dụng văn phòng. Mỗi lần đo cần ghi rõ cấu hình, thời điểm, tác vụ, CPU, MemAvailable, swap và ZRAM.

Bản 0.1 tập trung vào một môi trường Cinnamon. Khả năng đọc và lưu tài liệu Office phải được thử với bản sao tệp. Khả năng ký số, hỗ trợ phần mềm kế toán và tương thích phần cứng cần có kết quả riêng trước khi giới thiệu cho người dùng.

## Cách dự án được tổ chức

- [Quyết định kỹ thuật](DECISIONS.md) giải thích những phần giữ lại từ hệ nền và những phần NOVIRA tự quản lý.
- [Nguyên tắc giao diện](DESIGN.md) mô tả cách thiết kế một tính năng mới.
- [Lộ trình](ROADMAP.md) phân biệt công việc của 0.1 với sao lưu cá nhân và phục hồi toàn máy ở các phiên bản sau.
- [Điều kiện phát hành](docs/security/novira-release-review.md) áp dụng cho đúng ISO sẽ được cung cấp cho người dùng.
