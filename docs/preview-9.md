# Preview 9 chạy được những gì?

Ngày đối chiếu 17/12/2026. Preview 9 là bản thử nội bộ của NOVIRA 0.1. Các kết quả dưới đây giúp người thử biết cần kiểm tra gì tiếp theo.

## Trên hệ thống đã cài

Máy ảo UEFI dùng hai CPU ảo và 4 GB RAM. Trong phiên Live, màn hình bị đen sau khi chuyển qua lại giữa hai màn hình điều khiển. Chúng tôi phải khởi động lại Cinnamon để tiếp tục cài lên ổ ảo trống. Lần khởi động từ ổ vừa cài cũng phải chờ vài phút ở màn hình đen, sau đó Cinnamon tự hiện ra và đăng nhập được. Vẫn cần tìm nguyên nhân.

Preview 9 dùng **Bridge lab12.4** với Wine 9.0 cho cả ứng dụng 32 và 64 bit. Phiên thử được cách ly mạng. Không thể dùng kết quả này để kết luận về đăng nhập, cập nhật trực tuyến hay giao dịch thật.

Với 7-Zip 26.06 x64, nhấp đúp cả EXE và MSI trong Nemo đều mở hộp thoại xác nhận. Đã thử hủy MSI. Sau khi cài, bản EXE mở lại từ Desktop và bản MSI mở lại qua mục ứng dụng trong Start. Hai bản dùng thư mục cấu hình riêng. Tên lối tắt có thể gây nhầm lẫn khi cài cả hai. Việc nén, giải nén và giữ dữ liệu sau khi gỡ vẫn cần thử.

## Thử nghiệm riêng của Windows Bridge

Các kết quả này đến từ nhiều phiên thử riêng. Chúng không xác nhận những tính năng đó đã có sẵn trong Preview 9.

| Ứng dụng | Đã quan sát được | Điều còn vướng |
| --- | --- | --- |
| Zalo PC | Trình cài có thể chạy. Có trường hợp đã tạo lối tắt nhưng mở lại không thấy cửa sổ. | Cần mở lại ổn định, hiển thị đúng chữ, đăng nhập và kiểm tra nhắn tin. |
| HTKK | Một lần thử dừng tại yêu cầu .NET Framework 3.5. | Cần kiểm tra lại bộ cài và thử nhập, lưu, mở, in tờ khai mẫu. |
| iTaxViewer 2.9.3 | Trong một cấu hình có Java riêng đã mở được giao diện và thử gỡ. | Chưa đọc đúng nội dung XML mẫu. Nhập Telex còn lỗi. |
| UltraViewer 6.6.133 | Đã kiểm tra hiển thị tiếng Việt trong trình cài. | Chưa vượt qua bước phụ thuộc .NET 2.0 và SP2. Chưa thử kết nối từ xa. |
| MISA SME | Chưa có kết quả đủ để đánh giá. | Cần môi trường thử riêng và dữ liệu kế toán giả. |

Nếu một trong các ứng dụng này là công cụ làm việc bắt buộc, bạn nên giữ máy đang dùng cho đến khi xác minh được toàn bộ quy trình của mình.

## Cách đọc kết quả

Đã mở được một cửa sổ là bước đầu. Ví dụ, để đánh giá trình đọc tờ khai, chúng tôi còn phải kiểm tra số liệu trên màn hình, dấu tiếng Việt và bản in. Chỉ dùng tệp giả, không đăng thông tin đăng nhập, tờ khai thật hay dữ liệu khách hàng.

[Tiến độ](../PROGRESS.md) · [Việc cần thử](../TASKS.md) · [Cách góp kết quả](../CONTRIBUTING.md)
