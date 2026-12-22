# Lộ trình NOVIRA OS

**23/12/2026** · [Kế hoạch sau R8 Field 4](docs/r8-field4-plan.md) chia việc 0.1 thành bốn phần chạy song song dưới một đầu mối điều phối. Ưu tiên giữ tùy chỉnh sau nâng Mint, gỡ ứng dụng Windows an toàn, hợp nhất tỷ lệ hiển thị và kiểm thử độc lập từ bản cũ. Kiểm từng gói trên máy đã cài trước khi hợp nhất vào ISO.

Điều chúng tôi muốn biết trước khi phát hành 0.1 là liệu một người quen dùng Windows có thể tự cài NOVIRA, làm xong một ngày công việc và lấy lại dữ liệu khi gặp sự cố hay không.

Sau R3B, ưu tiên [đăng nhập, quản lý tệp và hiển thị trên laptop](docs/compatibility/novira-after-r3b.md). Thử Bridge độc lập song song. Tiếp theo đo lại hiệu năng, xử lý lỗi, kiểm tra nguồn cập nhật, sao lưu và khôi phục. Chỉ bật cài OTA khi có đường quay lui đã thử.

[Preview 9](docs/preview-9.md) đã đi qua bước cài và khởi động từ đĩa trên máy ảo. Việc tiếp theo là kiểm tra những tình huống dễ gặp khi dùng máy hằng ngày. Chưa có ngày phát hành ổn định.

## Bản thử kế tiếp

1. **Cài xong, khởi động lại và tắt máy.** Đưa các thay đổi về EFI, màn hình khởi động và cách thoát USB Live vào cùng một ảnh cài đặt. Thử từ lúc bật máy đến khi tháo USB, sau đó khởi động từ ổ vừa cài. Đối chiếu riêng hiện tượng nháy màn hình trên laptop.
2. **Ứng dụng Windows trong App Center.** [NOV-010](docs/architecture/novira-bridge-updates.md) bắt đầu bằng danh sách bản cài và trạng thái phiên bản. Bridge phụ trách quyền mạng, nâng cấp và khôi phục. Thử Zalo PC với tệp nhận và gửi mẫu, kiểm tra lối tắt sau khi khởi động lại. Dùng 7-Zip đối chiếu EXE và MSI, sau đó kiểm tra HTKK, iTaxViewer và UltraViewer.
3. **Hoàn thiện màn hình làm việc.** Kiểm tra Start, tìm kiếm, thông báo, lịch âm, thẻ ổ đĩa, phím tắt và tỷ lệ hiển thị trên màn hình nhỏ. Chuyển qua lại giữa tiếng Việt và tiếng Anh để phát hiện chỗ còn lẫn ngôn ngữ.
4. **Kiểm tra phần mềm đi kèm.** Xác minh nguồn tải, quyền truy cập và kết nối mạng của từng thành phần. Thử quản lý thiết bị trên máy có phần cứng khác nhau và kiểm tra lựa chọn cài phông chữ.

## Khi nào 0.1 đủ dùng?

| Công việc | Kết quả cần có |
| --- | --- |
| Cài đặt | Có ISO kèm SHA-256 và nhật ký dựng. Thử Live, cài mới, tháo bộ cài, khởi động lại từ đĩa và kiểm tra phiên làm việc trên đúng bản đó. |
| Soạn thảo | Gõ Telex và VNI trong ứng dụng thực tế. Kiểm tra mở, sửa, lưu bản sao, in và xuất PDF. Công bố rõ những định dạng còn lỗi. |
| Quản lý ứng dụng | Kiểm tra cài, mở, cập nhật, gỡ và giữ dữ liệu. Danh mục phải dùng được khi mất mạng và từ chối bản cập nhật sai chữ ký. |
| Ứng dụng Windows | Bridge hỏi trước khi chạy và hỗ trợ gỡ an toàn. Chỉ công bố hỗ trợ cập nhật cho phiên bản đã thử quyền mạng, nâng cấp, mở lại từ lối tắt và phục hồi dữ liệu khi có lỗi. |
| Máy 4 GB | Đo CPU, bộ nhớ và khả năng phản hồi của chế độ Nhẹ và Tiêu chuẩn trên cùng một tác vụ. |
| Cập nhật và phục hồi | Duy trì bản vá của hệ nền, kiểm tra cập nhật không ghi đè tùy chỉnh NOVIRA. Thử tạo và khôi phục bản chụp Timeshift trên đĩa ảo. |
| Quyền riêng tư | Rà soát ảnh cài đặt, hệ thống sau cài và các ứng dụng đi kèm. Hoàn thành hướng dẫn cài, danh sách lỗi đã biết và hồ sơ giấy phép. |

## Sau 0.1

**0.2** tập trung vào trình cập nhật, các kênh phát hành, sao lưu tệp cá nhân có mã hóa và USB cứu hộ. Người dùng quyết định nơi lưu bản sao.

**Từ 0.3** dự kiến có công cụ đặt lại máy và phục hồi từ ảnh toàn ổ. Phân vùng cứu hộ và khả năng quay lại trạng thái trước đó bằng Btrfs vẫn đang được cân nhắc.

Hỗ trợ MISA SME, USB Token và chữ ký số cần các đợt kiểm thử riêng. Chưa có cam kết về phiên bản hỗ trợ. Hình nền động sẽ là lựa chọn cài thêm qua Kho ứng dụng.

[Việc đang làm](TASKS.md) · [Kết quả thực tế](PROGRESS.md) · [Yêu cầu sao lưu và phục hồi](docs/architecture/update-backup-recovery-requirements.md)
