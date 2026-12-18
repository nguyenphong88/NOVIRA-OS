# Preview 10 R3B · thử Bridge trên máy riêng

**Máy đã cài Zalo nhưng không thấy cửa sổ** — xem [chẩn đoán và bản thử lab12.21](novira-r3b-zalo-recovery.md). Các bước bên dưới chỉ áp dụng với lab12.20 gốc. Nút Tiếp tục trong lab12.20 có thể tạo môi trường Wine 9 bị kẹt.

Đây là bản thử cục bộ tách từ [R3](novira-preview10-r3.md). Không thay bản nháp GitHub. Chưa dùng cho dữ liệu công việc hay đăng nhập thật.

## Cách thử Zalo

1. Đối chiếu SHA-256, dùng USB trống từ 8 GB. Thử Live trước. Nếu muốn kiểm tra lối tắt qua lần tắt máy, cài trên ổ thử riêng đã sao lưu. Không chọn xóa ổ đang dùng. Để màn hình 100%, tăng riêng cỡ chữ nếu cần.
2. Dùng bản chính thức ZaloSetup 26.11.12 x86 đã lưu, kiểm tra SHA-256 ở dưới. ISO không kèm bộ cài Zalo. Bridge nhận dạng theo nội dung. Bản khác, dù đổi tên giống hệt, không dùng hồ sơ này. Không tải lại từ trang lưu trữ không rõ nguồn gốc.
3. Nhấp đúp EXE từ Tệp. Chọn **Dùng phông Việt và cài**, sau đó **Cài thông thường** với Wine 11.7 và GDI. Chọn tiếng Việt. Không dùng mục Chỉ cài trong lượt đối chứng.
4. Khi đã thấy màn hình đăng nhập, dùng Alt+Tab. Nếu thấy thư mục Downloads, bấm biểu tượng **NOVIRA Windows Bridge** trên thanh tác vụ. Chọn **Đã cài xong · Kiểm tra và tạo lối tắt Zalo**. Quay lại Zalo, nhấn Ctrl+Q và chờ nền xanh đóng hẳn. Kiểm tra tên và biểu tượng trong Start và trên Desktop. Thử mở từng lối tắt, thoát trước khi chuyển sang lối tắt khác.
5. Chọn **Mở ngoại tuyến** trước. Nếu cần đối chứng QR, đọc cảnh báo rồi chọn **QR một lần**. Mục này chỉ xuất hiện khi mở lại đúng ứng dụng đã cài. Giới hạn thử là 180 giây, có thể lộ IP và thông tin thiết bị. Không quét mã, không gửi ảnh chứa mã thật. Vào **NOVIRA Windows Bridge → Quyền Zalo** để thu hồi. Chưa hỗ trợ trò chuyện hoặc tự cập nhật đã kiểm chứng.
6. Nếu Bridge báo môi trường đang được dùng, kiểm tra xem Zalo có còn trong khay không. Sau Ctrl+Q, đợi khoảng 30–45 giây rồi thử lại. Đây là gợi ý dựa trên máy thử. Không ép dừng Wine hay xóa thư mục dữ liệu.
7. Khi báo lỗi, ghi chế độ Live hay đã cài, bản EXE, bước xảy ra lỗi, thông báo, cách mở, phiên bản hiển thị và mức scaling. Che dữ liệu cá nhân.

| Tệp | SHA-256 |
| --- | --- |
| NOVIRA-0.1-preview10-r3b-cinnamon-amd64.iso | `08b2b59e851aa6e68a5a5a8ed84010670ddb5273fb675ec80112d0914ffc87de` |
| ZaloSetup-26.11.12.exe | `dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8` |

## Thử trên ISO đã xuất

Ngày 18/12/2026, dev33 BIOS WHPX, 2 vCPU, RAM 4 GiB, ổ trống NVR33INSTALL 64 GiB, không có card mạng. Thử đúng ISO ở bảng trên. Ảnh nằm trong `artifacts/qa/p10/`, tiền tố `r3-33-`.

- Live khởi động mặc định, không có mục OEM, vào Cinnamon. Casper báo pass, không có tệp sai checksum. `qa-p10-live.sh` trả LIVE_CHECKS_OK.
- Bỏ qua codec cần mạng. Ubiquity trả 0. vda3 có nhãn NOVIRA, /target/etc/machine-id trống. Vẫn thấy yêu cầu lấy chỉ mục PPA vietnamlinuxfamily/caram-os ở finish-install. Xem [giới hạn bảo mật](../security/novira-release-review.md).
- Tắt máy, tháo ISO. Khởi động từ ổ ảo, đĩa phụ chỉ đọc để lấy bộ cài Windows. Đăng nhập Cinnamon, `qa-dev24-installed.py --dev33` trả 0, dpkg không báo lỗi kiểm toán. Wine 9.0 và 11.7 cùng có mặt. Không cài thêm DEB sau khi khởi động.
- Đã kiểm tra băm EXE trên đĩa phụ rồi chép vào Downloads. Nhấp đúp trong Nemo, chọn phông Việt, cài thông thường, tiếng Việt. Trang đăng nhập hiện dòng báo không có mạng. Cửa sổ nền xanh che nút tạo lối tắt. Dùng Alt+Tab rồi chọn Bridge trên thanh tác vụ. Hai lối tắt có cùng SHA-256 `46072f1d996f23c5d4edb4a5c003ae9dc798c947e33f309a9e2ef1791ae0e1da`. Sau Ctrl+Q, kiểm tra lại không còn Wine hoặc Zalo, không cần cưỡng bức dừng.
- Tắt hẳn, tháo cả đĩa phụ, bật lại với cấu hình mặc định, vào Cinnamon. Mở Zalo từ Start, chọn ngoại tuyến. Trang đăng nhập tiếng Việt hiện lên. Sau Ctrl+Q khoảng 12 giây, nhấp đúp Desktop bị báo môi trường còn được dùng. Đợi thêm và thử lại thì mở được tới cùng trang. Sau lần Ctrl+Q tiếp theo, đợi 42 giây, mở lại và chọn QR một lần. Khi không có mạng, Bridge báo kênh không khả dụng, không tự chạy lại.
- Bằng chứng gồm `z-install.png`, `z-early2.png`, `z-link.png`, `z-cold.png`, `z-start-login.png`, `z-desktop-consent.png`, `z-desktop-login.png` và `z-qr-offline.png`. Chưa thử UEFI của R3B, máy thật, QR trực tuyến, đăng nhập tài khoản, nhắn tin, tự cập nhật, MSI hoặc các phần mềm kế toán trên R3B.

## Hồ sơ dựng

Tệp xuất ra ổ E có 5.603.514.368 byte. SHA-256 khớp bản dựng. Công cụ kiểm tra trên máy chủ xác nhận manifest, chính sách gỡ gói khi cài và checksum metadata. Biên bản của task Bridge `f237267` xác nhận đúng mã băm DEB. Kiểm tra kết nối dùng đầu nhận giả trên dev26 không chứng minh QR Internet hoạt động qua gói này.

Trên dev29, ổ ghi số 6 dùng ổ số 5 làm nền chỉ đọc. Tạo p10-r3b-check từ thư mục gói app, custom, live7b, scaled, gói quản lý thiết bị, Mesa i386 và guest-p9-smoke.sh của R3. Cập nhật các script dựng, kiểm tra và custom/windows-bridge/check_iso.py. Chép đúng bốn gói đã ghim trong guest-r3b-wine.sh rồi chạy script đó dưới tài khoản builder. Không chạy trình cài đặt của WineHQ trên máy chủ.

Bridge lab12.20 từ commit `e758ce1`, SHA-256 `1a02a4c1ef6020e7c08f37b15d21ac3be70ac80f1fbbffb6a5f2559c46d78cde`, đối chiếu 11 tệp với nguồn. Gói novira-wine-zalo-lab cài riêng hai kiến trúc WineHQ Devel 11.7 dưới /opt/novira, giữ tài liệu bản quyền và băm đầu vào. Wine mặc định vẫn là 9.0. Không nhập nhánh Bridge hay đóng gói công cụ mạng QA dev26.

Trong namespace mount và mạng riêng, chạy guest-p10.sh smoke r3b, guest-p10.sh iso r3b, guest-p10-media.sh r3b. Kiểm tra ảnh kết thúc bằng MEDIA_CHECK_OK. Manifest có 2.220 gói, chỉ thêm runtime và thay phiên bản Bridge. Trên Windows, bộ kiểm thử nhánh ISO có 57 đạt, 8 bỏ qua. Bộ thử Bridge riêng có 104 đạt, 13 bỏ qua sau khi chạy lại bằng thư mục tạm Windows mặc định. Các lần đầu gặp lỗi quyền đổi tên tệp tạm trong sandbox và một lần lỗi đổi tên thư mục iTax trên ổ E.
