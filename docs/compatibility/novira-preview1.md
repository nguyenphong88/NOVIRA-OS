# NOVIRA 0.1 Preview 1 — thử phiên Live

Bản phát triển cục bộ ngày 12/12/2026, dựa trên CaramOS Cinnamon. Chỉ thử Live. Chưa xác nhận quy trình cài đặt, khởi động lại từ ổ đã cài hoặc phần cứng thật cho ISO này. Không dùng thay hệ điều hành chính.

- Tệp `NOVIRA-0.1-preview1-cinnamon-amd64.iso` có 3.990.728.704 byte. SHA-256 `603d374af4234faa4b7fdd51d4186774165c80a7a056168f884eca74c598bcfd`.
- Đối chiếu bằng `Get-FileHash .\NOVIRA-0.1-preview1-cinnamon-amd64.iso -Algorithm SHA256`. Nếu sai, dừng thử.
- Ưu tiên máy ảo UEFI 2 vCPU, 4 GiB RAM. Gắn ISO làm DVD ảo. Nếu thử USB Live trên máy phụ, chỉ dùng USB trống, kiểm tra đúng thiết bị trước khi ghi vì ghi ảnh sẽ xóa dữ liệu USB. Sao lưu dữ liệu quan trọng trước khi thử.
- Chọn **Start NOVIRA 0.1 Preview Cinnamon 64-bit**. Đợi kiểm tra đĩa hoàn tất. Trên desktop có thể kiểm tra menu, Nemo, màn hình, âm thanh và bàn phím. Không mở ổ dữ liệu thật hoặc tiến hành phân vùng. Tắt từ menu, chờ yêu cầu tháo phương tiện rồi làm theo hướng dẫn.

## Bằng chứng và giới hạn

Đã đối chiếu SHA-256 với máy build, danh sách 2.077 gói và danh sách loại bỏ, mục boot BIOS/UEFI, 365 PNG Plymouth trong initrd. QEMU UEFI không mạng, 2 vCPU TCG, RAM 4 GiB, ổ ảo 64 GiB trống. Khởi động mặc định qua GRUB, hiển thị Plymouth mới, Casper báo pass, Cinnamon Live hiện thanh tác vụ bên dưới, Máy tính, Thùng rác và Cài đặt NOVIRA. Máy ảo dùng đồng hồ ảo, không dùng để đánh giá tốc độ máy thật.

- GRUB 800×600 cắt phần cuối tên mục tương thích. BIOS mới kiểm tra cấu trúc.
- Lotus server chạy ngay, số lần khởi động lại bằng 0. Sau khi Cinnamon nạp xong, Fcitx5 biến mất và có IBus. Chạy lại Fcitx5 thủ công trả về lotus. Chưa xác nhận gõ Telex/VNI tự động.
- Shortcut App Center CaramOS và Files vẫn hiện. Chưa xác nhận ArtCraft, Mister Download Manager, OTA, Timeshift hoặc bộ ứng dụng văn phòng.
- Cần kiểm tra lại lỗi đọc đĩa lúc tắt Live từng xuất hiện trên dev5. Kiểm tra cài đặt dev5 không chứng minh NOVIRA Preview 1 cài đặt thành công.

## Thoát Live USB trên máy thật
Chủ dự án ghi nhận nháy hình khi chờ tháo USB. Video 7,1 giây có sọc ngang và bóng logo lặp dọc tại giây 4,67, thông báo tháo phương tiện vẫn hiện phía dưới. Chưa xác định GPU, đường xuất hình, nguyên nhân hoặc kết quả sau Enter. Không đồng nhất với lỗi đọc sr0 trên máy ảo. Không đưa video cá nhân vào Git.

Bản sửa thử cho lần dựng kế tiếp dừng cập nhật sprite khi Plymouth hiển thị thông báo, độc lập với trạng thái hỏi mật khẩu. Bất kỳ thông báo nào cũng tạm dừng chuyển động cho tới khi được ẩn. Cần kiểm tra Casper, ẩn/hiện thông báo, khởi động bình thường và tắt máy trên VM rồi thử lại trên cùng máy thật. Chưa xác nhận hết nháy.
