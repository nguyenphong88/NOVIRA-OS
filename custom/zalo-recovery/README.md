# Zalo không hiện cửa sổ trên NOVIRA Preview 10 R3B

Bản thử nội bộ cho máy đã cài R3B. Không cần cài lại hệ điều hành. Chỉ dùng với bộ cài chính thức ZaloSetup 26.11.12 đã thử. Không đăng nhập tài khoản thật.

## Thao tác trên máy thử

1. Lưu công việc, khởi động lại và **chưa mở Zalo**. Giữ bộ cài EXE gốc trong Downloads, ngoài thư mục dữ liệu Bridge.
2. Giải nén gói thử. Cài **novira-windows-bridge_0.1~lab12.21_amd64.deb** trước, rồi **novira-zalo-recovery_0.1~lab1_amd64.deb**. Mở Start và tìm **Kiểm tra Zalo** (NOVIRA Zalo Check).
3. Xem kết quả. Chỉ tiếp tục bước 4 khi có chữ **archive**.
   - **busy** có nghĩa là đang có thao tác giữ khóa. Kiểm tra Alt+Tab. Chỉ dùng Ctrl+Q khi thấy Zalo và đã lưu công việc. Nếu vẫn bận sau khi khởi động lại mà chưa mở ứng dụng, dừng và báo lại.
   - **modern** nghĩa là tệp Zalo và dấu Wine 11.7 khớp. Không cài đè. Thử mở từ Start một lần, chọn Mở ngoại tuyến. Nếu lỗi, gửi ảnh hộp thoại đầu tiên và kết quả kiểm tra. Che thông tin tài khoản và mã QR.
   - **version**, **missing**, **unknown**, **conflict** hoặc **changed** thì dừng và gửi trạng thái cùng phiên bản. Công cụ không hỗ trợ tự chuyển môi trường khác.
4. Bấm Downloads ở cột trái, bấm vào tệp EXE gốc rồi bấm Chọn. Nếu thấy “setup”, chưa có thay đổi. Chọn lại bằng chuột, không gõ đường dẫn. Nếu vẫn không khớp thì dừng. Đọc xác nhận và chọn **Kiểm tra và giữ riêng** nếu muốn thử một bản cài trống. Công cụ kiểm tra SHA-256, khóa và thư mục lần nữa. Khi thấy **saved**, thư mục cũ đã được đổi tên trên cùng ổ. Không có thao tác xóa, tự chạy EXE hay nhập dữ liệu vào bản mới.
5. Nếu muốn hoàn tác, mở lại Kiểm tra Zalo **trước khi cài mới**, chọn **Hoàn tác** rồi **Đặt lại**. Sau khi tạo môi trường mới, công cụ từ chối ghi đè. Đừng xóa thủ công thư mục nào. Vị trí giữ dữ liệu cũ là <code>~/.local/share/novira/bridge/.zalo-26.11.12-before-117</code>. Đây không phải bản sao lưu ở ổ khác.
6. Để cài mới, nhấp đúp EXE đã kiểm tra. Chọn **Tiếp tục với Wine 11.7** rồi **Cài thông thường**. Nếu không có lựa chọn Wine 11.7, hủy. Bộ cài có thể mở Zalo ngay. Lối tắt cũ được giữ lại. Đợi cửa sổ đăng nhập, nhấn Ctrl+Q trong Zalo và chờ Wine thoát trước khi mở lại từ Start hoặc Desktop. Chọn **Mở ngoại tuyến**.

Nếu không mở được DEB bằng giao diện, trong thư mục đã giải nén chọn Mở trong Terminal. Lệnh dưới đây chỉ dành cho máy thử R3B và hai tệp trong bộ này.

    sha256sum -c SHA256SUMS && sudo dpkg -i ./novira-windows-bridge_0.1~lab12.21_amd64.deb ./novira-zalo-recovery_0.1~lab1_amd64.deb

SHA-256 của bộ cài Zalo đã thử là dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8. Bộ này không chứa EXE, tài khoản, thư viện Wine hoặc kênh mạng QA.
