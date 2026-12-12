# Dev11 · thử nghiệm ngày 13/12/2026

Máy ảo UEFI TCG, 2 vCPU, 4 GiB, chỉ có loopback. Đĩa ghi dev11 dựa trên dev9 đã cài Preview 3. Không thay đổi ISO hoặc đĩa gốc. Các kết quả dưới đây chỉ áp dụng cho thử nghiệm ngoại tuyến trên VM.

## Wine và Windows Bridge

Kiểm tra lại kế hoạch APT trước khi thực hiện. 249/249 gói cục bộ đã kiểm tra, 138 nâng cấp, 111 cài mới gồm Bridge, không gỡ gói nào. APT cảnh báo về các nguồn Ubuntu không truy cập được trong VM ngoại tuyến, kết thúc APPLY=0, dpkg --audit không in lỗi. Wine 9.0~repack-4build3 amd64 và i386, Bridge 0.1~lab1. Tài khoản qa UID 1000, X11, dùng bwrap, không cấp mạng. Chưa kiểm thử reboot sau nâng cấp.

| Phép thử | Kết quả quan sát |
|---|---|
| Bật liên kết tệp | Sáu MIME trước đó dùng caramos-app-center-windows.desktop. Bật thủ công bằng novira-bridge-associations enable trả 0. Chưa kiểm thử kích hoạt mặc định từ ISO. |
| Nhấp đúp 7-Zip 26.06 EXE x64 | Hộp xác nhận mở trong Nemo. Hủy, không có Wine và không tạo prefix. Ảnh dev11-exe-prompt.png. |
| Nhấp đúp MSI x64 | Hộp xác nhận dev11-msi-confirm2.png. Sau xác nhận, trình cài đặt đi đến Finish, kiểm tra drive_c/Program Files/7-Zip/7zFM.exe 1001472 byte. Ảnh dev11-msi-check.png. |
| Lỗi giao diện | MSI hiển thị dấu hỏi ở kiến trúc. Trang Custom Setup có chữ mẫu ở đường dẫn, xem dev11-next4.png. Log Wine báo lỗi tải ảnh WixUI. Hộp xác nhận còn chữ Cancel tiếng Anh. Chưa có chỉ báo trong lúc băm bộ cài lớn. |
| Zalo PC 26.11.12 | Bộ cài x86 tải từ trang Zalo, chữ ký VNG GROUP JSC hợp lệ. SHA-256 dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8. Lần nhấp đúp đầu chưa thấy hộp xác nhận, nhấn Enter từ Nemo mở được Bridge. Chọn tiếng Việt, xuất hiện cửa sổ cài và có cả Zalo.exe lẫn Zalo-26.11.12/Zalo.exe trong prefix riêng. Ảnh dev11-zalo-prompt2.png, dev11-zalo-stage2.png, dev11-zalo-progress.png. |

Trình khởi chạy Zalo.exe cấp ngoài được thử trong cùng cấu hình bwrap bằng hàm command của Bridge. Trả 0 nhưng không thấy cửa sổ hoặc tiến trình còn chạy sau kiểm tra. Không kết luận tương thích, không đăng nhập. Cần kiểm tra vòng đời tiến trình con, hiển thị và khởi chạy lại. HTKK và iTaxViewer chưa có bộ cài xác minh.

**FAILED khi mở Zalo trên dev11.** Chạy trực tiếp tệp chính bên trong Zalo-26.11.12 bằng cùng cấu hình Bridge. Có tiến trình nhưng không thấy cửa sổ. Sau hơn 4 phút không còn tiến trình Zalo.exe, vẫn còn tiến trình Wine. Log có lỗi tạo GL context và stack overflow. Chưa xác định nguyên nhân. Không tắt cơ chế bảo vệ để thử lại. Không suy ra kết quả cho máy thật. Không thử đăng nhập, nhắn tin hay đồng bộ.

Sau kiểm thử, novira-bridge-associations restore thành công. Lệnh đã đối chiếu các liên kết do Bridge quản lý với giá trị cũ. Log trong ~/dev11-evidence của tài khoản thử, gồm defaults11, asso.log, restore11.log, zalo-launch.log và zalo-direct.log. Không đưa các log vào Git.

## Gói dành cho Preview 4

Mã 0dba877. Hai lượt cũ gặp lỗi xuống dòng CRLF trong script Debian xuất từ Windows. Đã sửa .gitattributes và tạo bản xuất LF. Linux build4.log ghi Desktop 16/16, App Center 33/33 và branding 62/62. Bao gồm kiểm tra 8 ảnh được duyệt và bộ lọc gợi ý Windows cục bộ. Bản vá chặn gửi báo cáo từ giao diện Windows của App Center chưa được xác minh lưu lượng thực tế.

Đã tạo và kiểm tra lại SHA-256 của cả 6 gói trong artifacts/qa/preview4-0dba877/preview4-debs.tar. SHA-256 của tar là 94a7989a10b2ff174b6346ea4207552b8a89e9a9e57cc1f13ec535ca20072471. Đây là các gói thử nghiệm, chưa cài vào hệ thống và chưa dựng ISO. Không bao gồm Wine hoặc Bridge. Cần kiểm tra gói trên ổ con sạch trước khi tích hợp.
