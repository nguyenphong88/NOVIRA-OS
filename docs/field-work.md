# Từ phản hồi đến bản sửa

Khi bạn báo một lỗi, điều chúng tôi cần nhất là biết **bạn dùng bản nào, đã làm gì và thấy điều gì khác với mong đợi**. Một bản vá cài riêng có thể khiến hai máy cùng dùng R8 Field 4 cho kết quả khác nhau.

## Báo lỗi thế nào để chúng tôi thử lại được?

- Ghi [phiên bản NOVIRA và Bridge](tinh-trang.md), tên ứng dụng và gói đã cài thêm. Nếu lỗi xuất hiện sau cập nhật, cho biết lần cuối tính năng còn hoạt động.
- Mô tả các bước ngắn nhất. Ví dụ, kéo một tệp từ màn hình nền vào ô soạn, hủy xem trước rồi kéo tệp khác. Nếu lần thứ hai không hiện vùng nhận tệp, chi tiết này quan trọng hơn mô tả chung “kéo thả bị lỗi”.
- Với lỗi hiển thị, ghi kích thước màn hình, độ phân giải, tỷ lệ phóng và tình trạng kết nối màn hình ngoài.
- Dùng tệp mẫu. Không gửi mật khẩu, mã QR, URL đăng nhập, tin nhắn riêng hay tài liệu có dữ liệu cá nhân.

## Ai xử lý phản hồi?

| Hạng mục | Việc chúng tôi kiểm tra |
| --- | --- |
| Hệ thống | Khởi động, USB, ứng dụng văn phòng, cập nhật Cinnamon, tài khoản và Thông tin hệ thống |
| Windows Bridge | Cài đặt, nhận diện ứng dụng, quyền truy cập, lối tắt, cập nhật và gỡ ứng dụng Windows |
| Desktop & UX | Giao diện, tỷ lệ hiển thị, Start, phím tắt và thao tác tệp trong Nemo |
| QA & Release | Tái hiện lỗi trên bản cũ, kiểm tra độc lập bản sửa, nâng cấp và quay lại bản trước |
| Điều phối | Kết nối các thay đổi giữa ứng dụng, đối chiếu phiên bản và quyết định khi nào cần gói riêng hay ISO mới |

Một lỗi có thể liên quan đến nhiều thành phần. Chẳng hạn, Bridge xác định ứng dụng còn được cài hay đã gỡ. App Center dùng thông tin đó để hiển thị danh sách. Chúng tôi kiểm tra cả hai nơi và thử lại sau khi khởi động máy.

## Chúng tôi kiểm tra bản sửa như thế nào?

1. **Thử trên bản cũ.** Ghi cấu hình, các bước thử và kết quả. Nếu chưa tái hiện được, giữ nguyên trạng thái này trong [danh sách công việc](../TASKS.md).
2. **So sánh cùng điều kiện.** Dùng cùng bộ dữ liệu mẫu trên hai bản. Kiểm tra cả thao tác lặp, hủy giữa chừng và mở lại ứng dụng. Với lỗi sau cập nhật, thử từng gói rồi thử cả đợt.
3. **Kiểm tra độc lập.** Nhóm kiểm thử đối chiếu phiên bản và mã SHA-256. Mỗi lượt dùng một bản sao riêng. Kết quả mô phỏng, phiên Live, máy đã cài và máy thật được ghi riêng.
4. **Kiểm tra đường quay lại.** Với gói cập nhật, kiểm tra nâng cấp, phục hồi và dữ liệu giữ lại. Với ISO mới, thử cài, tháo bộ cài và khởi động từ đĩa. Khi thay gói, chúng tôi kiểm tra lại những phần bị ảnh hưởng.
5. **Công bố kết quả theo phiên bản.** [Nhật ký thay đổi](../CHANGELOG.md) ghi điều người dùng có thể nhận thấy. [Nhật ký cập nhật](../UPDATELOG.md) ghi cách áp dụng và quay lại bản trước. Chúng tôi chỉ công bố hỗ trợ cho cấu hình và phiên bản đã xác minh.

## Chúng tôi chia việc thế nào?

Trước mỗi lượt, nhóm điều phối kiểm tra hạn mức dùng chung và dành đủ thời gian để kiểm tra kết quả, lưu thay đổi và quay lại bản cũ nếu cần. Khi nguồn lực có hạn, chúng tôi ưu tiên lỗi có thể làm mất dữ liệu, sau đó đến lỗi khiến bạn không thể tiếp tục công việc.

Chẳng hạn, khi kiểm tra lỗi gỡ ứng dụng, một nhóm có thể thử bản cũ trong lúc nhóm khác rà cách nhận diện ứng dụng. Nếu chưa đủ thời gian cho cả lượt nâng cấp và phục hồi, chúng tôi lưu kết quả của từng nhóm, ghi rõ bước còn thiếu và hoãn nâng cấp. Trước khi tiếp tục, chúng tôi đối chiếu lại phiên bản và hạn mức hiện có.

## Cách viết tài liệu NOVIRA

Dùng “chúng tôi” khi kể lại việc đã làm và “bạn” khi hướng dẫn thao tác. Khi cần ghi tên tập thể, dùng **Novira team**. Ưu tiên mô tả một tình huống cụ thể, cách kiểm tra và giới hạn còn lại. Giữ nguyên tên tác giả, giấy phép, định danh kỹ thuật và nguồn trích dẫn. Ghi rõ mốc thời gian để người đọc phân biệt kết quả cũ với tình trạng hiện tại.

[Trở lại kế hoạch R8](r8-field4-plan.md) · [Cách đóng góp](../CONTRIBUTING.md)
