# Kiểm tra bảo mật và dữ liệu trước phát hành

Trạng thái phát hành **BLOCKED**. Phải kiểm tra lại trên đúng SHA-256 bản cuối, cả Live và sau cài, trước khi kết luận. Giữ bằng chứng cục bộ đã lọc bí mật. Không gửi tệp người dùng hay nhật ký thô tới dịch vụ quét.

## Đối chiếu ngày 13/12/2026

Preview 3 eb58716429e99148259afb54625cb3e535ab7f8a6a9574d682eabb02f37a46d7. Chạy python tools/customos/qa-inventory.py artifacts/customos/novira-preview3-meta artifacts/customos/NOVIRA-0.1-preview3-cinnamon-amd64.iso. So danh sách với dpkg-query trạng thái ii của dev11, trước giao dịch APT Wine32. Bản truyền qua serial đã kiểm tra SHA-256, chuẩn hóa hậu tố :amd64.

- 2.077 gói Live, trừ 111 trong danh sách gỡ. Đủ 1.966 gói dự kiến cùng phiên bản. Máy đã cài có 1.971 gói. Năm gói bổ sung gồm firefox-locale-en, wbritish, grub-efi-amd64-bin, grub-efi-amd64-signed và shim-signed. Kiểm tra nguồn và chữ ký cả năm khi đánh giá ISO cuối.
- Bằng chứng artifacts/qa/dev11-inventory.json và dev11-before.txt. Đây là kiểm kê, chưa đối chiếu CVE hay xác nhận hành vi mạng.

## Các điều kiện chưa hoàn thành

| Phạm vi | Bằng chứng cần lưu | Trạng thái |
|---|---|---|
| Chuỗi cung ứng | Đối chiếu Git, submodule, kho APT, keyring, chữ ký và checksum. Kiểm kê cả Flatpak, AppImage, script, tiện ích trình duyệt, phần mềm nhúng và ứng dụng tải thêm | NOT RUN trên bản cuối |
| Lỗ hổng đã công bố | Đối chiếu gói nguồn, phiên bản Ubuntu/Mint và bản vá backport với dữ liệu nhà cung cấp có ngày cập nhật. Tách gói ngoài phạm vi quét, ghi cách khắc phục, quét lại | NOT RUN |
| CaramOS | Kiểm tra OTA, máy chủ cũ, lịch tự chạy, trình báo lỗi, App Center, gợi ý Windows, wallpaper và dữ liệu gửi đi. Đối chiếu [audit ban đầu](customos-initial-audit.md) và [luồng EXE](../compatibility/novira-windows-bridge-audit.md) | Cần kiểm chứng sau cài |
| Dữ liệu cá nhân | Kiểm tra quyền truy cập tài liệu, bộ gõ, clipboard, camera, micro, nhật ký, thư mục cá nhân, sao lưu và việc thu hồi quyền. Chỉ dùng hồ sơ giả, không nhập mật khẩu thật hoặc PIN | NOT RUN |
| Ứng dụng | Tách ứng dụng cài sẵn, chỉ được liệt kê và cài tùy chọn. Kiểm tra nguồn, quyền, cập nhật, gỡ, tự khởi động và dữ liệu còn lại từng ứng dụng. Bridge cần đánh giá X11 dùng chung, prefix, tệp tạm và từ chối chạy khi thiếu cơ chế giới hạn | NOT RUN |
| Lưu lượng | VM riêng qua mạng thử có kiểm soát. So sánh lúc khởi động, nghỉ, mở tệp giả, từ chối và đồng ý gửi báo cáo, cập nhật và gỡ. Ghi tiến trình, đích, mục đích, thời điểm, dữ liệu quan sát được và phần mã hóa chưa xác định. Máy không NIC không chứng minh không có gửi dữ liệu | NOT RUN |

Không phát hành khi còn lỗi nghiêm trọng chưa xử lý, thu thập dữ liệu cá nhân ngoài ý muốn, nguồn gói chưa xác minh hoặc hạng mục bắt buộc chưa kiểm tra. Ghi riêng sai số, giới hạn và kết quả kiểm tra lại. Không kết luận đánh cắp dữ liệu chỉ từ một URL, cũng không cam kết không còn lỗ hổng.
