# Kỹ năng điều phối phản hồi máy thật NOVIRA

Đọc cùng [kế hoạch R8 Field 4](r8-field4-plan.md). Dùng quy trình này ở đầu mỗi lượt báo lỗi, khi chuyển người phụ trách và trước bàn giao.

1. **Chốt bản đang chạy.** Phân biệt ISO, máy đã cài, gói cập nhật thủ công, phiên người dùng và nguồn nâng cấp. Ghi thao tác, mong đợi, thực tế, mức lặp và phiên bản cuối hoạt động. Tách điều người thử thấy khỏi giả thuyết. Không đưa thông tin tài khoản hay tệp cá nhân vào ca thử.
2. **Gọi đúng task.** Xác minh tên, thư mục làm việc, nhánh và trạng thái theo bảng dưới. Xác nhận từng task đã nhận việc trước khi tính là đang chạy. Nếu task cần thiết không nhận được việc, dừng và báo chủ dự án khởi động lại Codex. Không tự nhận thay hoặc tạo bản trùng.
3. **Giao từng mốc.** Nêu mã việc, commit nền, tệp được sửa độc quyền, hợp đồng dữ liệu, tình huống lỗi, tiêu chí đạt và cách hoàn tác. Xác nhận task đã nhận. Khi cùng chạm App Center, chốt trước bên nào ghi bản kê, bên nào chỉ đọc. Không để hai task cùng sửa một tệp.
4. **Dựng lại lỗi trước khi vá.** Bắt đầu bằng ca thất bại trên bản cũ. Với lỗi sau cập nhật, thử từng gói, cả đợt và phiên đăng nhập mới. Với lỗi gỡ, kiểm mã thoát, trạng thái tệp, dữ liệu giữ lại và cả hai danh sách. Với UI, kiểm thao tác lặp, hủy rồi làm lại và thay đổi tiêu điểm. Dùng dữ liệu giả. Phân biệt mô phỏng, Live, máy đã cài và xác nhận máy thật.
5. **Kiểm tra tích hợp.** Đọc diff và bằng chứng. Giữ các ca thất bại dự kiến ở trạng thái chưa đạt. Thử đúng tệp cuối, nâng, hạ, chạy lại và kiểm không mất dữ liệu. Chọn gói riêng cho thay đổi có thể cô lập. Chọn ISO cho thay đổi đường cài, khởi động, mặc định mới hoặc mốc hợp nhất đã qua thử gói. Quyết định dựng thử không cấp quyền phát hành.
6. **Ghi và sao lưu.** Mỗi task giao cặp mục CHANGELOG và UPDATELOG cùng mã. Điều phối ghi vào hai nhật ký chung với tiêu đề khớp, phiên bản, kết quả, giới hạn và đường quay lại. Lưu commit cục bộ theo phạm vi. Xuất riêng từ mốc GitHub đã xác minh, kiểm từng đường dẫn, nội dung, tác giả, giấy phép và workflow. Chỉ đẩy phần được phép, không đẩy lịch sử tích hợp. Không đưa dữ liệu cá nhân, bí mật, LAN, OTA, công cụ QA, ISO, gói nhị phân hoặc ổ máy ảo lên kho công khai. Đọc lại SHA trên GitHub. Nếu chưa thành công, ghi rõ phần chỉ có ở máy.

## Phân quyền và điều phối song song

| Đầu mối | Phần được giao | Điểm bàn giao |
| --- | --- | --- |
| NOVIRA OS — Điều phối | Lộ trình, mã dùng chung, giao diện App Center, tích hợp, bản dựng, nhật ký và GitHub | Chốt phiên bản và phạm vi, tiếp nhận thay đổi theo tệp, quyết định gói hay ISO |
| NOVIRA OS — Xử lý lỗi | Lỗi hệ thống, cập nhật Cinnamon, nhấp đúp, Thông tin hệ thống, tài khoản, USB và ứng dụng văn phòng gốc | Giao bản sửa hệ thống, ca kiểm trước và sau nâng cấp, cách quay lại |
| NOVIRA Windows Bridge | EXE/MSI, Wine, nhận diện, quyền, vòng đời ứng dụng và bản kê | Giao dữ liệu có định danh ổn định, bảo toàn hồ sơ. Điều phối tích hợp phần App Center đọc bản kê |
| NOVIRA Desktop & UX | Giao diện, tỷ lệ, Start, thanh tác vụ, phím tắt và thao tác tệp của Nemo | Giao từng thay đổi có trạng thái trước và sau, kiểm xung đột và cách trả thiết lập cũ |
| NOVIRA QA & Release | Ca thử độc lập, bảng kết quả, đối chiếu gói, nâng và hạ, phục hồi và kiểm ISO | Báo đạt, lỗi, bị chặn hoặc chưa chạy. Không sửa sản phẩm đang kiểm, không ký hoặc phát hành |

1. **Khởi động lại công việc.** Điều phối kiểm tra số liệu quota tuần hiện tại và xác nhận kỳ mới trước khi giao đợt đang chờ. Không tự kích hoạt theo đồng hồ. Nếu dưới 5%, lưu tiến độ, bước dở, bằng chứng và đóng an toàn VM mình mở. Nếu thiếu số liệu, ghi rõ chưa kiểm được. Không suy diễn từ cửa sổ ngắn.
2. **Chốt nhánh trước khi ghi.** Từng task đối chiếu `git rev-parse --show-toplevel`, `git branch --show-current` và `git status --short` trong thư mục riêng. Xác nhận đúng mốc dự kiến và danh sách tệp. Nếu thiếu mã nền, báo điều phối cấp nguồn đúng mốc. Không tự đồng bộ đè nhánh có công việc riêng.
3. **Chia tệp dùng chung.** Xử lý lỗi giữ hành vi nhấp đúp. Desktop & UX giữ trang giao diện. Khi cả hai cần thay trình mở Settings, gửi yêu cầu để điều phối ghép. Áp dụng tương tự với mục tải Zalo, gói desktop và App Center. Khi lỗi xuất hiện trong QA, người viết bản sửa tiếp nhận lại, QA chỉ thêm ca kiểm.
4. **Dùng chung máy thử.** Tối đa một máy ảo nặng tại một thời điểm. Điều phối ghi ai giữ lượt, ảnh gốc, bản sao, cổng, bài thử và trạng thái trả máy. Không dùng chung đĩa ghi. Các task còn lại dùng mô phỏng hoặc soát mã. Trả lượt sau khi xác nhận máy đã tắt và cổng đã đóng.
5. **Chốt vòng.** Mỗi bên giao commit, diff, cặp nhật ký, bằng chứng và giới hạn. QA thử lại đúng băm đã nhận. Đổi gói phải kiểm lại theo phạm vi ảnh hưởng. Điều phối cập nhật nhật ký chung và tiến độ, kiểm tra mốc GitHub sau khi đẩy phần đã duyệt.

## Mẫu bàn giao ngắn dùng cho từng mục

| Mã việc và bản gốc | Người phụ trách và phạm vi | Tái hiện và bằng chứng | Thay đổi, bản mới | Cách cài và hoàn tác | Kết quả còn thiếu | Mốc cục bộ và mốc GitHub |
| --- | --- | --- | --- | --- | --- | --- |
| Điền khi nhận | Một bên ghi mỗi tệp | Chưa chạy | Chưa áp dụng | Chưa có gói | Chưa nghiệm thu | Chưa sao lưu |
