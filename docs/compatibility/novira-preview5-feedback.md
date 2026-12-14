# Preview 5 · Phản hồi máy thật ngày 14/12/2026

Nguồn là chủ dự án. Máy báo lỗi tắt nguồn là Dell Latitude 7480, Core i5, RAM 8 GB, ổ 256 GB. Chưa rõ GPU, driver, chế độ khởi động và tình trạng nháy ở từng phiên Live hoặc đã cài. Không suy rộng sang máy khác. Cả 13 mục đang mở, chưa sửa, kiểm thử hồi quy chưa chạy. Giữ số gốc để đối chiếu.

## P0 · Ưu tiên an toàn dữ liệu

1. **Quay lại trong bộ cài.** Ở trang có ba lựa chọn song song Windows, cài sạch và tùy chọn, chọn cài sạch rồi quay lại một bước thì không tiếp tục được. Hiện phải lùi hai bước. Tái hiện trên bản sao đĩa ảo có bố cục tương ứng, thử chuyển cả ba lựa chọn. Kiểm tra nút Tiếp tục, đích chọn và nội dung xác nhận. Không để lựa chọn xóa đĩa cũ còn hiệu lực sau khi đổi phương án. Không thử trên phân vùng thật.
9. **Xóa nhầm.** Menu chuột phải mặc định chỉ cho chuyển vào Thùng rác, phím Delete cũng vậy. Ẩn xóa vĩnh viễn khỏi menu thường. Shift+Delete yêu cầu xác nhận rõ. Kiểm tra khôi phục, nhiều tệp, NTFS, USB, thư mục mạng và nơi không có thùng rác. Không âm thầm chuyển thành xóa vĩnh viễn.

## P1 · Các nhóm có thể triển khai song song sau khi có quota

### Desktop và Nemo

4. **Cột icon quá xa mép trái.** [Đo trên dev19](novira-preview5.md) cho thấy 96 px ở 1280×800, thử ngang 69% còn 37 px trong phiên Live. ISO chưa đổi. Kiểm tra 4:3, 16:9, 16:10, tỉ lệ hiển thị và nhiều màn hình. Tránh cắt nhãn và giữ vị trí người dùng đã lưu.
10. **Nhấp đúp để mở.** Một lần chọn, hai lần mở tệp, thư mục và biểu tượng desktop. Kiểm tra riêng Nemo, desktop và mở EXE/MSI, giữ hành vi nút Start và taskbar. Kiểm tra tài khoản mới và cũ trước khi quyết định chuyển cấu hình.
6. **Explorer.** Làm rõ biểu tượng ổ trong Máy tính, phân biệt ổ hệ thống, dữ liệu, USB và mạng. Hiển thị tên, dung lượng trống và thanh dung lượng nếu Nemo hỗ trợ. Kiểm tra ổ chưa gắn, NTFS chỉ đọc và nhãn dài.
7. **Chuột phải trong Explorer và desktop.** Đối chiếu riêng vùng trống, tệp, thư mục và ổ đĩa. Ưu tiên thứ tự quen thuộc cho Mở, Mở bằng, Cắt, Sao chép, Dán, Đổi tên, Thùng rác, Thuộc tính. Giữ các thao tác Nemo cần thiết. Tuân thủ mục 9.
8. **Chuột phải taskbar.** Tách vùng trống khỏi biểu tượng ứng dụng. Xem xét Trình quản lý tác vụ, Cài đặt thanh tác vụ, Hiện desktop, ghim, bỏ ghim và đóng cửa sổ. Kiểm tra cả nhóm cửa sổ và hai giao diện sáng/tối.

### Nhận diện, App Center và gói mặc định

2. **Dấu vết CaramOS và bộ ảnh thiếu.** Kiểm kê tên hiển thị, tìm kiếm, thông báo, công cụ “Caram audit…” (cần xác định đúng tên), thư mục Caram trong bộ chọn ảnh và mục EFI CaramOS trên dev19. Script guest-preview4-stage.sh có kiểm tra novira-vietnam.xml. Cần xác minh Cinnamon thực sự đọc danh mục, đường dẫn ảnh 4K đã duyệt và cấu hình sau cài, cả ngoại tuyến. Loại bỏ nhận diện cũ khỏi giao diện, giữ giấy phép, ghi công, dữ liệu cá nhân và định danh cần cho tương thích.
3. **Ẩn Zalo và Teams không chính hãng.** Đối chiếu ID, nhà phát hành và nguồn cài. Áp dụng cho đề xuất, danh mục, tìm kiếm và dữ liệu đệm. Giữ các lựa chọn trước đó cho ứng dụng khác. Không gỡ ứng dụng người dùng đã cài hoặc chặn tải từ trang chính thức.
13. **Codec và Phòng Máy.** Rà lại toàn bộ danh sách ứng dụng gốc, công cụ khởi động cùng hệ thống và phụ thuộc. Loại Phòng Máy khỏi mặc định, kiểm tra caramos-lab trong caramos-ota trước khi tách. Không gỡ cả gói dùng chung. Tự cài codec phù hợp khi hoàn tất cài OS, kiểm tra quyền phân phối, nguồn và điều kiện cần đồng ý. Thử có mạng, mất mạng và phát tệp mẫu. Lần cài QA dev19 đã bỏ qua codec.

### Tắt máy

5. **Nháy hình trước khi tắt.** So sánh Live USB với bản đã cài trên Latitude 7480. Đối chiếu thời điểm thoát Cinnamon, LightDM, Plymouth, chuyển chế độ đồ họa và nhắc rút USB. Chưa xác định nguyên nhân. Không vô hiệu hóa bảo mật, bỏ nhắc tháo USB hoặc thêm thời gian chờ để che lỗi. Cần kiểm tra lại trên máy thật.

### Windows Bridge và tải phần mềm

11. **Bridge cài sau trên Preview 5.** Nhấp đúp 7-Zip bị App Center Caram chặn, Mở bằng mới chạy. [Dev20](novira-dev20.md) dùng nền Preview 3 và bật liên kết thủ công. Kiểm tra ưu tiên MIME thực tế sau cài, đăng nhập lại, cập nhật và gỡ. Đề xuất chọn Bridge ngay khi thiết lập, có khôi phục, luôn xác nhận trước thực thi. Thay cửa sổ chuẩn bị Wine bằng tiến độ NOVIRA, giữ giao diện bộ cài, điều khoản và lỗi cần xử lý. Tự tạo shortcut khi xác định chắc chắn ứng dụng mới, không chọn nhầm bộ gỡ, updater hoặc portable. Với Zalo PC không tìm thấy thư mục, kiểm tra đúng prefix, AppData, lối tắt do trình cài tạo và trạng thái cài thật. Không giả định đã cài thành công. Kiểm tra 7-Zip EXE/MSI và Zalo riêng.
12. **Tải Zalo PC trên Linux.** Trang zalo.me tự nhận diện OS nên có thể không đưa nút EXE. Xác minh luồng tải Windows chính thức, chuyển hướng, chữ ký nhà phát hành và cách xử lý khi URL thay đổi. Người dùng cần tải trực tiếp trong NOVIRA, không qua USB, không dùng mirror lạ, không tự chạy. Tách khỏi mục 3.

## Khi tiếp tục

Ưu tiên tái hiện 1 và 9 trước. Chia quyền sở hữu theo bộ cài, Desktop, nhận diện, danh mục, Bridge và QA. Điều phối chung khi chạm cùng cấu hình. Giữ kiểm thử bảo mật và cập nhật đã có. Xác minh trên bản cài sạch và nâng cấp trước khi xuất bản thử tiếp theo. Chưa chạy tác vụ nền.
