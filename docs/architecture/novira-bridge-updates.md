# Cập nhật ứng dụng Windows trên NOVIRA

Ngày 17/12/2026 · Yêu cầu cho bản Bridge tiếp theo. Preview 10 R2 vẫn dùng lab12.13 ngoại tuyến. Các bài nghiệm thu bên dưới bắt đầu ở trạng thái **NOT RUN**.

Người dùng phải mở được ứng dụng từ lối tắt quen thuộc sau khi nâng cấp, thấy lại dữ liệu và thiết lập cũ, biết ứng dụng có quyền truy cập mạng nào và có cách quay lại khi cập nhật lỗi.

## P0 · Quyền mạng theo ứng dụng

- Mặc định ngoại tuyến. Khi ứng dụng cần mạng, hiển thị tên, nhà phát hành nếu xác minh được, đích và mục đích. Cho phép từ chối, cấp một lần hoặc ghi nhớ cho ứng dụng này. Quyền tự cập nhật là lựa chọn riêng. Không cấp quyền mới chỉ vì tên tệp giống nhau.
- Áp dụng giới hạn cho cả trình cài, tiến trình con và trình cập nhật. Không chia sẻ mạng máy chủ mặc định. Chặn truy cập máy chủ và mạng nội bộ ngoài phạm vi cho phép. Không mở thêm thư mục, thay đổi quyền Linux hay yêu cầu chạy Wine bằng root.
- Khi thu hồi, ngắt quyền ở phiên đang dùng và lần mở sau. Nếu cần đóng ứng dụng để áp dụng, nhắc lưu công việc và ghi rõ khi nào việc thu hồi có hiệu lực. Nếu không thực thi được chính sách thì giữ ngoại tuyến và giải thích lý do.
- Chỉ ghi sự kiện cần cho chẩn đoán, như phiên bản, quyết định cấp quyền, đích và kết quả. Không ghi thông tin đăng nhập, URL có tham số riêng tư hoặc nội dung tài liệu. Tách thử nghiệm mạng khỏi máy ảo ngoại tuyến dev23.

## P0 · Giữ đúng ứng dụng khi nâng cấp

1. **Nhận diện.** Lưu ID ứng dụng và ID từng bản cài độc lập với phiên bản, mã băm bộ cài và vị trí EXE. Ánh xạ bản lab cũ tới đúng thư mục Wine hiện có. Giữ riêng hai bản EXE và MSI khi người dùng cài song song. Không chuyển dữ liệu chỉ dựa trên tên. Khi có nhiều đích, yêu cầu chọn đúng bản hoặc hủy.
2. **Chọn cách cập nhật.** Hỗ trợ trình tự cập nhật của ứng dụng, bộ cài mới mở trong Nemo và bản nâng cấp do Bridge đề xuất từ nguồn chính thức. Xác minh nguồn, phiên bản, kiến trúc, nhà phát hành, chữ ký và SHA-256 theo hồ sơ đã duyệt. Không tự chấp nhận tệp đổi mã băm. Với ứng dụng chưa xác định, báo rõ giới hạn và không tự ghi đè bản cũ.
3. **Bảo vệ dữ liệu trước khi ghi.** Khóa theo bản cài, kiểm tra dung lượng, xử lý tiến trình đang dùng dữ liệu, tạo và kiểm tra bản sao nhất quán gồm cấu hình, dữ liệu, registry, tệp ứng dụng, liên kết và phiên bản runtime. Với cơ sở dữ liệu cần phương thức sao lưu được ứng dụng hỗ trợ. Nếu không thể bảo vệ dữ liệu, dừng trước khi sửa bản đang dùng.
4. **Thử bản mới.** Ưu tiên cập nhật trong bản sao tách biệt. Kiểm tra lại cả tệp đích khi updater đổi thư mục hoặc tạo tiến trình mới. Nếu không thể kiểm soát thời điểm updater tự thay tệp, không bật tự cập nhật cho hồ sơ đó. Nêu rõ giới hạn khi ứng dụng dùng chung kết nối cho nghiệp vụ và cập nhật.
5. **Chuyển phiên bản.** Chỉ xác nhận thành công khi mở lại được bản mới và đọc được dữ liệu mẫu. Lối tắt trỏ đến ID ổn định. Giữ tên, biểu tượng, mục Start, Desktop, ghim taskbar và liên kết tệp người dùng đã chọn. Không tạo bản trùng hoặc khôi phục shortcut đã được người dùng chủ động xóa. Không tạo shortcut cho bộ cài thư viện.
6. **Khôi phục.** Khi mất mạng, mất điện, hết chỗ hoặc cập nhật hỏng, giữ bản dùng được gần nhất. Không tự thử lại bản lỗi. Trước thao tác có thể ghi đè dữ liệu, cho biết phạm vi, giữ bản phát sinh mới và yêu cầu xác nhận. Cho xem lịch sử và lý do thất bại. Không hạ phiên bản phần mềm trên cơ sở dữ liệu đã chuyển đổi mà chưa kiểm tra tính tương thích.

## P1 · Thử theo ứng dụng

| Ứng dụng | Yêu cầu trước khi bật cho người dùng |
| --- | --- |
| Zalo PC | Ưu tiên thử kết nối, thông báo, tự cập nhật khi đã cho phép và mở lại từ Start sau khi khởi động máy. Cửa sổ trắng vẫn là lỗi. |
| 7-Zip | Dùng hai phiên bản chính thức làm đối chứng nâng cấp thủ công EXE và MSI. Nén và giải nén tệp mẫu, xác nhận bản cài còn lại không đổi. |
| HTKK, iTaxViewer | Hỏi trước khi nâng cấp. Dùng dữ liệu giả để thử mở lại, lưu, đọc XML và in. Kiểm tra khôi phục sau lỗi. |
| UltraViewer | Xác minh nguồn và phiên bản, yêu cầu xác nhận. Không tạo phiên điều khiển từ xa. |
| MISA SME | Chỉ thử nâng cấp khi có bản sao cơ sở dữ liệu nhất quán và đã thử phục hồi. Giữ riêng cho đợt kiểm tra nghiệp vụ. |

## Bằng chứng cần bàn giao

| Mã | Ca thử bắt buộc | Trạng thái |
| --- | --- | --- |
| NET-01 | Từ chối, cho một lần, ghi nhớ, thu hồi, mở lại sau reboot. Ứng dụng thứ hai không kế thừa quyền. | NOT RUN |
| NET-02 | Dịch vụ thử được phép và bị chặn, kể cả tiến trình con và updater. Khi thiếu cơ chế giới hạn, ứng dụng vẫn ngoại tuyến. | NOT RUN |
| UPD-01 | Chuyển từ bản cũ, nâng cấp EXE và MSI, tự cập nhật đổi đường dẫn EXE. Không tạo trùng, dữ liệu và thiết lập còn nguyên. | NOT RUN |
| UPD-02 | Tệp bị thay ngoài quy trình, sai nhà phát hành, bản không hỗ trợ hoặc từ chối cập nhật. Bản cũ vẫn mở đúng. | NOT RUN |
| UPD-03 | Mất mạng, hết dung lượng, dừng giữa chừng, hai cập nhật đồng thời, bản mới không mở. Thử phục hồi và đối chiếu dữ liệu. | NOT RUN |
| UPD-04 | Sau reboot, mở từ Start, Desktop, taskbar và tệp liên kết. Gỡ một bản không mất dữ liệu của bản còn lại. | NOT RUN |

Task Bridge lưu mã, kiểm thử và báo cáo trên `codex/novira-bridge`. Ghi commit, phiên bản gói, SHA-256, Wine, môi trường, phiên bản trước và sau, từng kết quả và lỗi còn lại. Tách kết quả mô phỏng, ứng dụng thật trong VM và thiết bị thật. Nhóm ISO kiểm tra lại gói trên hệ thống đích trước khi tích hợp. Không suy rộng kết quả thử ngoại tuyến sang quyền mạng.

## P2 · Tích hợp hệ thống

Đưa quyền mạng, phiên bản, thao tác cập nhật và lịch sử vào Cài đặt. Báo bản mới, cảnh báo tương thích và kết quả qua Trung tâm thông báo. Phối hợp với [kế hoạch sao lưu](update-backup-recovery-requirements.md) để dùng Restic khi sẵn sàng. Tách cập nhật ứng dụng Windows khỏi cập nhật Bridge, Wine và hệ điều hành.
