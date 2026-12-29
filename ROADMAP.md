# Lộ trình NOVIRA OS

Chúng tôi muốn người quen dùng Windows có thể tự cài NOVIRA, làm trọn một ngày công việc và lấy lại dữ liệu khi gặp sự cố. Đó là cách chúng tôi đánh giá bản 0.1.

## Trước khi phát hành 0.1

[Field 11.3.1](docs/tinh-trang.md#r8-field-1131) là bản thử nội bộ mới nhất. Chúng tôi chưa ấn định ngày phát hành.

| Việc bạn cần làm | Chúng tôi còn phải kiểm tra |
| --- | --- |
| Cài và khởi động máy | Thử trên máy thật, kiểm tra USB và màn hình ngoài, xác nhận máy vẫn khởi động sau cập nhật. |
| Làm việc với tài liệu | Gõ tiếng Việt, chuyển ô, lưu, mở lại và in. Đối chiếu bố cục khi máy thiếu phông. |
| Chạy phần mềm Windows | Thử trọn quy trình cài đặt, sử dụng và gỡ. Đối chiếu dữ liệu còn lại và tên ứng dụng trong Kho ứng dụng. |
| Làm việc cùng đồng nghiệp | Mở thư mục do Windows chia sẻ, gửi tệp theo chiều ngược lại, thu hồi quyền và in trên máy in dùng chung. |

## Máy sẽ nhận bản cập nhật thế nào?

Hiện bạn có thể cài từng ứng dụng Office từ bộ cài có sẵn. **Làm mới** trong Kho ứng dụng chỉ đọc lại danh sách trên máy. Chưa có kênh tự tải các bản vá NOVIRA qua Internet.

- **Hệ điều hành.** Chúng tôi sẽ kiểm tra các bản vá Mint và Ubuntu riêng với các gói NOVIRA. Trước thay đổi lớn, cần kiểm tra khả năng đưa máy về trạng thái trước cập nhật.
- **Kho ứng dụng.** Danh sách phần mềm và chương trình hiển thị danh sách sẽ được cập nhật riêng. Việc một ứng dụng biến mất khỏi danh sách gợi ý sẽ không tự gỡ ứng dụng đó.
- **Từng ứng dụng.** Khi có gói mới phù hợp, bạn sẽ thấy phiên bản và chọn cập nhật ứng dụng mình cần. Mục tiêu là giữ tài liệu và thiết lập của bạn. Các ứng dụng Windows vẫn phụ thuộc vào bộ cài và điều khoản của từng nhà phát triển.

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
