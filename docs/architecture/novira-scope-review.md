# Đối chiếu phạm vi NOVIRA ngày 13/12/2026

So sánh yêu cầu đầu tiên với các bổ sung đến b9a5527. Đối chiếu mã bằng git diff --shortstat 0da43bab b9a5527. Có 216 tệp thay đổi, 111 trong custom/ và 38 trong docs/. Trong scripts/, packages/ và config/ chỉ scripts/repack.sh và một tệp cấu hình thử lại dịch vụ Lotus thay đổi. Số tệp không đo được khối lượng kiểm thử hoặc các thay đổi do gói thực hiện khi cài.

| Phần | Ban đầu | Hiện tại và ảnh hưởng |
|---|---|---|
| Hệ thống | CaramOS Cinnamon, Mint, Ubuntu LTS, Nemo, Muffin, APT | Giữ nền tảng và lịch sử Git. Không đổi nhân, không thêm môi trường desktop. |
| Desktop | Quen thuộc như Windows 10, sáng/tối, tiếng Việt, máy 4 GB | Giữ mục tiêu. Thêm nhận diện NOVIRA, Plymouth động, ảnh địa danh 4K cục bộ. Cần đo thời gian khởi động, dung lượng và kiểm thử nhiều độ phân giải. |
| App Center | Kế thừa, thêm ArtCraft | Thêm Mister, lọc theo phiếu, thay icon, tách gói danh mục. Kiểm thử cài, cập nhật, gỡ và ngôn ngữ riêng. |
| EXE/MSI | Nghiên cứu sau khi ổn định v0.1 | Đã đưa Bridge giai đoạn 1 lên trước để thử. Thêm Wine32, kiến trúc kép, xác nhận, MIME, prefix và kiểm thử từng ứng dụng. Đây là thay đổi lớn nhất cho vòng tích hợp hiện tại. |
| Cập nhật và phục hồi | Cô lập OTA, giữ cập nhật bảo mật, chuẩn bị rollback | Thêm kiểm thử Timeshift và thiết kế danh mục ký số. Restic, USB phục hồi và reset đầy đủ thuộc các mốc sau. |
| Phát hành | Không công khai | Được công khai mã nguồn đã kiểm tra trong kho GitHub của NOVIRA. ISO, khóa, ảnh đĩa, bộ cài thử và tài nguyên chưa rõ quyền vẫn giữ riêng. |

## Thứ tự kiểm chứng

1. Dùng đĩa con riêng thử Wine32. Ghi riêng mức hỗ trợ cài, mở, dữ liệu và gỡ. Không suy từ kết quả Wine dòng lệnh sang nhấp đúp trong Nemo.
2. Kiểm tra Desktop, App Center và hình nền trong gói mới. So sánh với Preview 3, giữ đường quay lại, không tự ghi đè hồ sơ cá nhân.
3. Chỉ ghép Bridge khi kiểm thử giai đoạn 1 đạt. Nếu còn lỗi thì giữ gói thử riêng và ghi rõ hạn chế trong ISO thử nghiệm.
4. Mỗi ISO mới cần xác minh lại boot, cài đặt, reboot, tắt Live, bộ gõ, cập nhật và hiệu năng. Chưa đóng tiêu chí phần cứng thật bằng kết quả VM.
