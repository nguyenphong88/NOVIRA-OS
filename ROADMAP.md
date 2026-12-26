# Lộ trình NOVIRA OS

Chúng tôi muốn người quen dùng Windows có thể tự cài NOVIRA, làm trọn một ngày công việc và lấy lại dữ liệu khi gặp sự cố. Đó là cách chúng tôi đánh giá bản 0.1.

## Từ R8 Field 5 đến bản 0.1

Chúng tôi đã đưa các bản vá từ đợt thử Field 4 vào [Field 5](docs/tinh-trang.md#r8-field-5). Các phản hồi trên máy thật giúp chúng tôi chọn việc cần làm trước trong [phạm vi ban đầu](PROJECT.md). Chưa có ngày phát hành ổn định.

| Mục tiêu của 0.1 | Việc làm trước | Bước tiếp theo |
| --- | --- | --- |
| Cài máy và cập nhật an toàn | Giữ nhấp đúp và Thông tin hệ thống sau khi nâng Mint (S1). Tiếp tục theo dõi màn hình đen UEFI và quyền USB | Thử đăng nhập Google (S2), kiểm tra thiết bị, cập nhật và phục hồi bằng Timeshift |
| Làm việc trên laptop | Đưa các tùy chọn giao diện về một nơi, tránh phóng to hai lần (D6) | Kiểm tra phím tắt (D5), hoàn tác xóa tệp (D7), Start, tìm kiếm, thông báo, lịch âm và tiếng Việt |
| Quản lý ứng dụng | Kiểm tra việc gỡ từng phần mềm khi nhiều ứng dụng dùng chung thư mục cấu hình (B4) | Hoàn thiện Bridge và App Center (B3), thử Zalo, HTKK và iTaxViewer. Kiểm tra danh mục ngoại tuyến và nguồn tải |
| [Mạng văn phòng](docs/r8-field4-plan.md#mạng-văn-phòng) | Thử mở và chia sẻ thư mục, dùng máy in chung với Windows 10/11 (N1–N3) | Đối chiếu với NOVIRA, Linux, macOS và NAS. Kiểm tra phân quyền, mất mạng và thu hồi quyền sau cập nhật |
| Công việc văn phòng | Kiểm tra lỗi bỏ bước trong GridCraft và khả năng gõ tiếng Việt | Thử mở, sửa, in và xuất PDF, kiểm tra phông tùy chọn, ArtCraft và Mister Download Manager |
| Xác nhận bản sửa | Đo kết quả trên bản cũ (Q1) | Thử nâng và quay lại từng gói (Q2), sau đó đối chiếu đúng ISO và máy đã cài (Q3) |

[Việc đang làm](TASKS.md) ghi thứ tự và các lỗi còn mở. [Kế hoạch R8](docs/r8-field4-plan.md) mô tả cách thử từng thay đổi. [Kết quả theo bản dựng](docs/tinh-trang.md) cho biết có thể dùng được gì hôm nay.

## Khi nào cần ISO mới?

Với lỗi có thể sửa bằng một gói riêng, chúng tôi ưu tiên thử trên máy đã cài, kiểm tra dữ liệu rồi thử quay về phiên bản trước. Khi thay đổi ảnh hưởng đến quá trình khởi động, trình cài đặt hoặc thiết lập của tài khoản mới, chúng tôi dựng lại ISO và thử từ đầu. Các gói đã ổn định cũng được gộp vào lần dựng kế tiếp. Chỉ bật cập nhật tự động khi đã kiểm tra nguồn, chữ ký và cách phục hồi.

Có thể xem lại [Preview 9](docs/preview-9.md), [các ưu tiên sau R3B](docs/compatibility/novira-after-r3b.md) và [yêu cầu cập nhật ứng dụng Windows](docs/architecture/novira-bridge-updates.md) để đối chiếu các quyết định trước đây.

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
