# Preview 10 R3B · thử Bridge trên máy riêng

Đây là bản thử cục bộ tách từ [R3](novira-preview10-r3.md). Không thay bản nháp GitHub. Chưa dùng cho dữ liệu công việc hay đăng nhập thật.

## Cách thử Zalo

1. Đối chiếu SHA-256, dùng USB trống từ 8 GB. Thử Live trước. Nếu muốn kiểm tra lối tắt qua lần tắt máy, cài trên ổ thử riêng đã sao lưu. Không chọn xóa ổ đang dùng. Để màn hình 100%, tăng riêng cỡ chữ nếu cần.
2. Dùng bản chính thức ZaloSetup 26.11.12 x86 đã lưu, kiểm tra SHA-256 ở dưới. ISO không kèm bộ cài Zalo. Bridge nhận dạng theo nội dung. Bản khác, dù đổi tên giống hệt, không dùng hồ sơ này. Không tải lại từ trang lưu trữ không rõ nguồn gốc.
3. Nhấp đúp EXE từ Tệp. Chọn **Dùng phông Việt và cài**, sau đó **Cài thông thường** với Wine 11.7 và GDI. Chọn tiếng Việt. Không dùng mục Chỉ cài trong lượt đối chứng.
4. Khi đã thấy màn hình đăng nhập, dùng Alt+Tab về Bridge nếu cần và chọn **Đã cài xong · Kiểm tra và tạo lối tắt Zalo**. Quay lại Zalo, nhấn Ctrl+Q. Kiểm tra tên và biểu tượng trong Start và trên Desktop. Thử mở từng lối tắt, thoát trước khi chuyển sang lối tắt khác.
5. Chọn **Mở ngoại tuyến** trước. Nếu cần đối chứng QR, đọc cảnh báo rồi chọn **QR một lần**. Mục này chỉ xuất hiện khi mở lại đúng ứng dụng đã cài. Giới hạn thử là 180 giây, có thể lộ IP và thông tin thiết bị. Không quét mã, không gửi ảnh chứa mã thật. Vào **NOVIRA Windows Bridge → Quyền Zalo** để thu hồi. Chưa hỗ trợ trò chuyện hoặc tự cập nhật đã kiểm chứng.
6. Khi báo lỗi, ghi chế độ Live hay đã cài, bản EXE, bước xảy ra lỗi, thông báo, cách mở, phiên bản hiển thị và mức scaling. Che dữ liệu cá nhân. Không xóa thư mục Wine để thử lại.

| Tệp | SHA-256 |
| --- | --- |
| NOVIRA-0.1-preview10-r3b-cinnamon-amd64.iso | `08b2b59e851aa6e68a5a5a8ed84010670ddb5273fb675ec80112d0914ffc87de` |
| ZaloSetup-26.11.12.exe | `dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8` |

## Hồ sơ dựng

Trên dev29, ổ ghi số 6 dùng ổ số 5 làm nền chỉ đọc. Tạo p10-r3b-check từ thư mục gói app, custom, live7b, scaled, gói quản lý thiết bị, Mesa i386 và guest-p9-smoke.sh của R3. Cập nhật các script dựng, kiểm tra và custom/windows-bridge/check_iso.py. Chép đúng bốn gói đã ghim trong guest-r3b-wine.sh rồi chạy script đó dưới tài khoản builder. Không chạy trình cài đặt của WineHQ trên máy chủ.

Bridge lab12.20 từ commit `e758ce1`, SHA-256 `1a02a4c1ef6020e7c08f37b15d21ac3be70ac80f1fbbffb6a5f2559c46d78cde`, đối chiếu 11 tệp với nguồn. Gói novira-wine-zalo-lab cài riêng hai kiến trúc WineHQ Devel 11.7 dưới /opt/novira, giữ tài liệu bản quyền và băm đầu vào. Wine mặc định vẫn là 9.0. Không nhập nhánh Bridge hay đóng gói công cụ mạng QA dev26.

Trong namespace mount và mạng riêng, chạy guest-p10.sh smoke r3b, guest-p10.sh iso r3b, guest-p10-media.sh r3b. Kiểm tra ảnh kết thúc bằng MEDIA_CHECK_OK. Manifest có 2.220 gói, chỉ thêm runtime và thay phiên bản Bridge. Trên Windows, bộ kiểm thử nhánh ISO có 57 đạt, 8 bỏ qua. Bộ thử Bridge riêng có 104 đạt, 13 bỏ qua sau khi chạy lại bằng thư mục tạm Windows mặc định. Các lần đầu gặp lỗi quyền đổi tên tệp tạm trong sandbox và một lần lỗi đổi tên thư mục iTax trên ổ E.
