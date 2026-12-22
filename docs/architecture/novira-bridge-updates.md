# Cập nhật ứng dụng Windows trên NOVIRA

Preview 10 R4 dùng lab12.21. Cả bản này và lab12.25 trên nhánh Bridge đều chưa hỗ trợ cập nhật ứng dụng Windows từ App Center. Các bài nghiệm thu bên dưới bắt đầu ở trạng thái **NOT RUN**.

Người dùng phải mở được ứng dụng từ lối tắt quen thuộc sau khi nâng cấp, thấy lại dữ liệu và thiết lập cũ, biết ứng dụng có quyền truy cập mạng nào và có cách quay lại khi cập nhật lỗi.

## NOV-010 · App Center → Ứng dụng Windows

R5 chỉ đọc danh sách qua `/usr/bin/novira-bridge-inventory --json-v1`. Ba trạng thái thực tế là `unknown`, `busy` và `unsupported`. [Biên bản R5](../compatibility/novira-preview10-r5.md) ghi phạm vi đã thử. Các điều kiện cập nhật dưới đây là yêu cầu cho các bản tiếp theo. Thử nghiệm một phần ACW-01 và mô phỏng ACW-02, ACW-04 chưa đủ để xác nhận toàn bộ tình huống trên máy đã cài.

Đây là danh sách các bản cài Bridge quản lý cho tài khoản hiện tại, kể cả ứng dụng cài từ Nemo. Ẩn một mục trong danh mục tải về không làm mất bản cài ở đây. Bản cập nhật của chính gói Bridge thuộc kênh hệ thống NOVIRA.

App Center đọc danh sách từ Bridge theo yêu cầu, không chạy Wine để dò phiên bản và không gửi danh sách lên mạng. Bridge đối chiếu cục bộ với danh mục phiên bản có chữ ký. Giữ phiên bản đang dùng và thời điểm kiểm tra gần nhất khi mất mạng. Hiển thị tên, biểu tượng, phiên bản, trạng thái và lý do nếu chưa thể cập nhật.

| Điều kiện | Hiển thị | Thao tác |
| --- | --- | --- |
| Bản cài khớp bản mới nhất đã xác minh cho kênh này, thông tin còn hạn | Đang dùng bản mới nhất được hỗ trợ | Kiểm tra lại |
| Có bản mới đã xác minh và đã thử nâng cấp từ đúng phiên bản hiện tại | Có bản cập nhật, kèm phiên bản đích | Cập nhật |
| Có bản mới nhưng chưa thử đường nâng cấp, hoặc ứng dụng chưa có hồ sơ | Chưa hỗ trợ cập nhật | Xem chi tiết |
| Không đọc được phiên bản, mất mạng khi kiểm tra, dữ liệu hết hạn hoặc xác minh lỗi | Chưa xác minh được | Thử lại |
| Đang chạy, đang nâng cấp hoặc chờ xử lý lần trước | Nêu rõ việc đang làm hoặc việc cần làm | Không cho chạy thêm một lượt |

Giao tiếp cục bộ theo tài khoản, phiên bản 1. Bridge trả về mỗi dòng gồm `install_id`, `name`, `installed_version`, `target_version`, `state`, `checked_at` và `reason`. Phiên bản hoặc thời điểm chưa biết để trống (null). Trạng thái lần lượt là `current`, `available`, `unsupported`, `unknown`, `busy`. App Center chỉ gửi yêu cầu cập nhật gồm ID bản cài và phiên bản đích đã chọn. Không truyền lệnh, URL, tên tệp hay đường dẫn thư mục Wine. Bridge kiểm tra lại dưới khóa, từ chối nếu bản cài, đích hoặc điều kiện đã thay đổi. Một lần bấm không cấp quyền tự cập nhật lâu dài.

Bridge chỉ nâng cấp bản cài đã chọn. Không gọi gỡ cài đặt để thay thế, không tạo bản cài trống khi không tìm được bản cũ. Thử trên bản sao nhất quán theo quy trình dưới đây. Nếu ứng dụng tự báo bản mới, dùng cùng quy trình, tránh để hai trình cập nhật cùng ghi. App Center chỉ đổi phiên bản sau khi Bridge xác nhận và đọc lại trạng thái.

### Dữ liệu Zalo và kiểm thử

Kiểm tra riêng cấu hình, dữ liệu cục bộ và các đường dẫn lưu tệp nhận, gửi mà người dùng đã chọn. Bản sao thư mục Wine có thể chỉ chứa liên kết đến thư mục bên ngoài. Không tự lần theo liên kết, quét thư mục cá nhân hay mở thêm quyền ghi. Cô lập các đường dẫn đó khỏi trình cập nhật hoặc dừng nếu không bảo đảm được. Khi quay lui, không chép đè lên tệp người dùng vừa tạo. Mọi ca dưới đây chỉ dùng dữ liệu giả.

| Mã | Kiểm tra tích hợp | Trạng thái |
| --- | --- | --- |
| ACW-01 | Cài hai bản cùng tên. Đổi tài khoản, ẩn mục tải về, thử thiếu thông tin, chữ ký sai, hết hạn và ngoại tuyến. Không báo nhầm mới nhất. | NOT RUN |
| ACW-02 | Chọn bản thứ hai, đổi phiên bản đích khi đang xác nhận hoặc nhận đồng thời thông báo trong ứng dụng. Từ chối yêu cầu cũ, không chạy hai lần. | NOT RUN |
| ACW-03 | Nâng Zalo giữa hai phiên bản chính thức. Đối chiếu nội dung và đường dẫn tệp nhận, gửi trong và ngoài thư mục Wine, thiết lập, lối tắt, ghim và mở lại sau reboot. Không có bước gỡ hoặc bản cài trùng. | **FAILED** trên dev26. Bộ cài 26.11.12 tự gọi gỡ 26.11.11. Giữ trạng thái chưa hỗ trợ cho cặp này. |
| ACW-04 | Từ chối sao lưu, mất điện khi nâng cấp, bản mới không mở. Thử lại bản cũ và kiểm tra cả tệp phát sinh sau thời điểm sao lưu. | NOT RUN |

### Kết quả với bộ cài Zalo ngày 19/12/2026

Trên dev26 ngoại tuyến, nhóm Bridge đã đóng 26.11.11, xác minh bản sao 2,4 GiB rồi chạy bộ cài 26.11.12 trên bản sao. Bộ cài hỏi có xóa toàn bộ tin nhắn, tệp và ảnh hay không. Nhóm thử chọn **Không**. Firefox mở trang khảo sát gỡ cài đặt trong máy ảo không có NIC. Không đưa liên kết khảo sát vào báo cáo.

Theo biên bản Bridge `4cdbc91` và `d5f7803`, tệp mẫu trong và ngoài drive_c, chương trình gốc và bản mới đều khớp băm sau khởi động lại. Thư mục ngoài không được cấp vào môi trường cài. Hai tệp .lnk giữ đường dẫn. Lệnh mở của lab12.25 cho thấy màn hình trắng rồi đến đăng nhập tiếng Việt sau khoảng 8 phút trên TCG. Chưa thử tài khoản thật, lịch sử trò chuyện, nhận gửi tệp thực hay khởi chạy bằng ghim taskbar. Kết quả này không đo hiệu năng máy thật.

Đã chạy độc lập `test_bridge_updates.py` tại `b0df9ca`. Windows đạt 13 bài gồm từ chối cặp băm này, bỏ qua 1 bài POSIX. Lab12.26 thử riêng bổ sung kiểm tra cài đè khi mở EXE từ Nemo. Đã đối chiếu băm gói với bàn giao. Nhóm Bridge đã cài gói thử trên dev26 (`b50c5d3`), còn phải kiểm tra hành vi khi cài đè. R5 vẫn dùng lab12.21, chưa có hai thay đổi đó.

Không gọi bộ cài đó ở chế độ im lặng để bỏ qua câu hỏi. Việc khớp băm bộ cài và mở được bản mới vẫn chưa đủ. Lần thử sau cần một đường nâng cấp được nhà phát hành hỗ trợ, không đi qua bước gỡ. Dùng bản sao tách biệt và đối chiếu lại toàn bộ tiêu chí ACW-03. Xem [hai bản cài đã kiểm tra](../compatibility/novira-preview10-r5.md).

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

Nhóm Bridge lưu mã, kiểm thử và báo cáo trên `codex/novira-bridge`. Ghi commit, phiên bản gói, SHA-256, Wine, môi trường, phiên bản trước và sau, từng kết quả và lỗi còn lại. Tách kết quả mô phỏng, ứng dụng thật trong VM và thiết bị thật. Nhóm ISO kiểm tra lại gói trên hệ thống đích trước khi tích hợp. Không suy rộng kết quả thử ngoại tuyến sang quyền mạng.

## P2 · Tích hợp hệ thống

Đưa quyền mạng và lựa chọn tự cập nhật vào Cài đặt. Mở mục Ứng dụng Windows trong App Center để xem phiên bản, nâng cấp và xem lịch sử. Báo bản mới, cảnh báo tương thích và kết quả qua Trung tâm thông báo. Phối hợp với [kế hoạch sao lưu](update-backup-recovery-requirements.md) để dùng Restic khi sẵn sàng. Tách cập nhật ứng dụng Windows khỏi cập nhật Bridge, Wine và hệ điều hành.
