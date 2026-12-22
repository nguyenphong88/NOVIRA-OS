# Kỹ năng điều phối phản hồi máy thật NOVIRA

Đọc cùng [kế hoạch R8 Field 4](r8-field4-plan.md). Dùng quy trình này ở đầu mỗi lượt báo lỗi, khi chuyển người phụ trách và trước bàn giao.

1. **Chốt bản đang chạy.** Phân biệt ISO, máy đã cài, gói cập nhật thủ công, phiên người dùng và nguồn nâng cấp. Ghi thao tác, mong đợi, thực tế, mức lặp và phiên bản cuối hoạt động. Tách điều người thử thấy khỏi giả thuyết. Không đưa thông tin tài khoản hay tệp cá nhân vào ca thử.
2. **Gọi đúng task.** Xác minh tên, thư mục làm việc, nhánh và trạng thái. Chuyển lỗi hệ thống, Cinnamon, Nemo, hiển thị và ứng dụng văn phòng gốc cho NOVIRA OS — Xử lý lỗi. Chuyển ứng dụng Windows, Wine, quyền, nhận diện và gỡ cho NOVIRA Windows Bridge. Điều phối giữ giao diện chung giữa các gói, quyết định tích hợp và nhật ký. Nếu task cần thiết không nhận được việc, dừng và báo chủ dự án khởi động lại Codex. Không tự nhận thay hoặc tạo bản trùng.
3. **Giao từng mốc.** Nêu mã việc, commit nền, tệp được sửa độc quyền, hợp đồng dữ liệu, tình huống lỗi, tiêu chí đạt và cách hoàn tác. Xác nhận task đã nhận. Khi cùng chạm App Center, chốt trước bên nào ghi bản kê, bên nào chỉ đọc. Không để hai task cùng sửa một tệp.
4. **Dựng lại lỗi trước khi vá.** Bắt đầu bằng ca thất bại trên bản cũ. Với lỗi sau cập nhật, thử từng gói, cả đợt và phiên đăng nhập mới. Với lỗi gỡ, kiểm mã thoát, trạng thái tệp, dữ liệu giữ lại và cả hai danh sách. Với UI, kiểm thao tác lặp, hủy rồi làm lại và thay đổi tiêu điểm. Dùng dữ liệu giả. Phân biệt mô phỏng, Live, máy đã cài và xác nhận máy thật.
5. **Kiểm tra tích hợp.** Đọc diff và bằng chứng. Giữ các ca thất bại dự kiến ở trạng thái chưa đạt. Thử đúng tệp cuối, nâng, hạ, chạy lại và kiểm không mất dữ liệu. Chọn gói riêng cho thay đổi có thể cô lập. Chọn ISO cho thay đổi đường cài, khởi động, mặc định mới hoặc mốc hợp nhất đã qua thử gói. Quyết định dựng thử không cấp quyền phát hành.
6. **Ghi và sao lưu.** Mỗi task giao cặp mục CHANGELOG và UPDATELOG cùng mã. Điều phối ghi vào hai nhật ký chung với tiêu đề khớp, phiên bản, kết quả, giới hạn và đường quay lại. Lưu commit cục bộ theo phạm vi. Xuất riêng từ mốc GitHub đã xác minh, kiểm từng đường dẫn, nội dung, tác giả, giấy phép và workflow. Chỉ đẩy phần được phép, không đẩy lịch sử tích hợp. Không đưa dữ liệu cá nhân, bí mật, LAN, OTA, công cụ QA, ISO, gói nhị phân hoặc ổ máy ảo lên kho công khai. Đọc lại SHA trên GitHub. Nếu chưa thành công, ghi rõ phần chỉ có ở máy.

Mẫu bàn giao ngắn dùng cho từng mục

| Mã việc và bản gốc | Người phụ trách và phạm vi | Tái hiện và bằng chứng | Thay đổi, bản mới | Cách cài và hoàn tác | Kết quả còn thiếu | Mốc cục bộ và mốc GitHub |
| --- | --- | --- | --- | --- | --- | --- |
| Điền khi nhận | Một bên ghi mỗi tệp | Chưa chạy | Chưa áp dụng | Chưa có gói | Chưa nghiệm thu | Chưa sao lưu |
