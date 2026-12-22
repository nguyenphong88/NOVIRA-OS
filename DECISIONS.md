# Vì sao NOVIRA chọn cách làm này?

## Kho GitHub độc lập từ 19/12/2026

Chúng tôi quyết định tách [NOVIRA-OS](https://github.com/nguyenphong88/NOVIRA-OS) khỏi mạng fork của CaramOS. Trước khi tách, đã lưu bản sao Git, kiểm tra lịch sử và xác nhận không còn release, tag, issue hoặc pull request trên kho này. Sau khi tách, GitHub báo `fork: false`. Kho vẫn công khai. Nhánh mặc định `codex/novira-desktop` ở `09d0c08` và `main` ở `0684d60` giữ nguyên. Actions vẫn tắt.

Giữ lịch sử, ghi công, giấy phép và remote `upstream` chỉ để tham khảo. Quan hệ kho trên GitHub độc lập với nguồn gói APT, submodule và các kênh cập nhật trong ISO. Tách kho không giải quyết NOV-001 và không cấp quyền phát hành ISO.

## Đăng nhập và hiển thị sau R3B

Đổi cách trình bày của Slick Greeter bằng gói riêng. Giữ LightDM, PAM, tài khoản thật và quyền đọc ảnh cá nhân. Khi không đọc được ảnh, màn đăng nhập dùng hình đại diện mặc định. Chỉ hiển thị các phương thức xác thực máy đang hỗ trợ. Không thay đổi tự đăng nhập.

Trên laptop, ưu tiên điều chỉnh cỡ chữ và chiều cao thanh tác vụ cùng nhau. Nếu người dùng đã đặt tỉ lệ riêng, đang dùng HiDPI, hay không có số đo đáng tin cậy, chế độ tự động giữ nguyên. Tránh chạy thêm tiến trình nền.

## Ai phát hành bản cập nhật?

Mint và Ubuntu cung cấp hệ nền cùng trình điều khiển được hỗ trợ. App Center kiểm tra nguồn từng ứng dụng, Launcher quản lý các ứng dụng Craft. Các gói do NOVIRA duy trì đi theo kênh ký riêng. GitHub có thể lưu kho công khai, nhưng máy chỉ tin khóa đã cấp độc lập. Trước khi cho cài đặt cần có ảnh chụp đã kiểm tra, quy trình phục hồi và kiểm tra sau cập nhật. Xem [kết quả và giới hạn](docs/compatibility/novira-after-r3b.md).

## Gõ tiếng Việt trong bản thử sau R2

Giữ Lotus ở chế độ Gạch chân. Trên máy ảo, chế độ Mượt từng làm lặp hoặc mất chữ. Để chữ đang ghép dấu nằm trên dòng, bản dựng thử R3 bật nhập tại chỗ trong Fcitx5 cho ứng dụng dùng XIM và sửa tên ngôn ngữ `vi_VN` thành `vi_VN.UTF-8` khi đăng nhập X11. Tôn trọng `LC_ALL`, `LC_CTYPE` và các ngôn ngữ khác.

Đây là cấu hình cho tài khoản mới. XIM dùng chung cho nhiều ứng dụng, nên phải kiểm tra thêm ngoài WordCraft trước khi chọn làm mặc định ổn định. Không thay đổi thư mục cá nhân trong quá trình dựng. Xem [phép thử và cách hoàn tác](docs/compatibility/wordcraft-xim.md).

## Quyền mạng và cập nhật ứng dụng Windows

Người dùng có thể cần Internet để nhắn tin nhưng vẫn muốn tự chọn lúc cập nhật. Bridge sẽ quản lý hai lựa chọn riêng cho từng ứng dụng. Khi chưa giới hạn được mạng hoặc chưa bảo vệ được dữ liệu, giữ tính năng tương ứng ở trạng thái tắt.

Mã băm thay đổi khi nâng phiên bản. Bridge cần ID ổn định để tìm lại đúng bản cài và giữ lối tắt. Vẫn kiểm tra tệp mới trước khi chạy. Xem [quy trình chuyển phiên bản và phục hồi](docs/architecture/novira-bridge-updates.md). Quyết định này áp dụng cho bản Bridge tiếp theo.

## Tách thử nghiệm Wine khỏi ISO Preview 10

Preview 10 R2 dùng Wine 9 và gói Bridge lab12.13 đã đối chiếu với mã nguồn của nhóm Bridge. Khi thay đồng thời cả Wine và Bridge, rất khó biết thay đổi nào làm ứng dụng mở được hoặc ngừng chạy. Thử nghiệm Wine 11.7 dùng máy ảo khác và bản sao môi trường riêng cho từng ứng dụng. Chỉ chuyển sang bản mới sau khi kiểm tra trên hệ thống đích và có cách giữ dữ liệu của người dùng.

## Giữ một màn hình làm việc

Chúng tôi chọn Cinnamon để người dùng có một nơi thống nhất cho thanh tác vụ, cửa sổ, phím tắt và cài đặt. Nemo quản lý tệp và Muffin quản lý cửa sổ. Khi cần cải thiện mục Máy tính, chúng tôi thêm thông tin dung lượng vào Nemo để giữ các thao tác quen thuộc với ổ đĩa, thư mục mạng và Thùng rác.

## Phát triển độc lập, giữ nguồn gốc rõ ràng

NOVIRA có lộ trình, danh mục ứng dụng và quy trình kiểm thử riêng. Dự án lưu [mốc mã nền](docs/upstream/customos-pin.json) và xem xét thay đổi trước khi tiếp nhận. Các phần bổ sung tập trung trong [custom/](custom/). Tên hiển thị, dòng ghi công và màu nhận diện lấy từ [brand.json](custom/branding/brand.json).

Một số tên gói và đường dẫn giữ chữ `customos` hoặc `caramos`. Đổi hàng loạt có thể làm hỏng cập nhật hoặc khiến trình quản lý gói mất dấu tệp. Tên hiện ra cho người dùng được kiểm tra riêng ở trình cài, màn hình đăng nhập, menu và phần giới thiệu hệ thống.

## Không cần máy chủ riêng để mở máy

Hình nền mặc định, cấu hình màn hình làm việc và danh mục cơ bản được đóng gói cục bộ. Người dùng cần mạng khi tải ứng dụng hoặc bản vá. [Bảng đối chiếu dịch vụ](docs/architecture/novira-extensions.md) ghi rõ những kết nối nào đã được xem xét trong mã. Kiểm tra lưu lượng thực tế vẫn là một bước riêng trước phát hành.

## Danh mục gợi ý không giới hạn quyền cài phần mềm

Khi ẩn một ứng dụng trong Kho ứng dụng, NOVIRA chỉ bỏ mục gợi ý. Ứng dụng đã cài vẫn ở trên máy. Người dùng vẫn có thể chọn gói từ nguồn tin cậy khác. Quy tắc bảo vệ các gói hệ thống vẫn được giữ.

Chúng tôi chọn một mục ArtCraft Launcher để người dùng quản lý các ứng dụng Craft tại một nơi. Không cài sẵn nhiều bộ văn phòng cùng chức năng. Việc hiển thị một ứng dụng trong danh mục không bảo đảm mọi định dạng tệp đều hoạt động.

## Xác nhận trước khi chạy ứng dụng Windows

Bridge dùng Wine khi có yêu cầu. Mỗi ứng dụng mặc định có cấu hình riêng để việc cài thêm thư viện cho ứng dụng này ít ảnh hưởng tới ứng dụng khác. Bộ cài thư viện không cần lối tắt. Một ứng dụng thông thường cần mở lại được bằng tên và biểu tượng mà người dùng nhận ra.

Người dùng có thể hủy trước khi thực thi. Không chạy Wine bằng quyền quản trị. Việc gỡ phần mềm và xóa dữ liệu phải là hai lựa chọn riêng.

Preview 9 thử đặt Bridge làm ứng dụng mặc định cho EXE và MSI ở tài khoản mới. Cần tôn trọng lựa chọn mở tệp của tài khoản đã có. Mỗi bản Bridge mới được thử riêng trước khi nhóm quyết định đưa vào ISO. Không thay gói trong ảnh đã được kiểm tra và ghi mã băm.

## Tắt máy và khởi động lại từ USB có mục đích khác nhau

Khi tắt máy, hệ thống có thể còn đọc tệp trên USB đến cuối phiên. Khi khởi động lại sau cài đặt, người dùng cần biết lúc nào nên rút USB để máy khởi động từ ổ trong. Vì vậy bản sửa sau Preview 9 giữ lời nhắc ở lần khởi động lại và bỏ bước chờ phím khi tắt nguồn.

## Có đường lui khi cập nhật

NOVIRA giữ APT và DPKG, tách bản vá của hệ nền khỏi cập nhật riêng của dự án và ứng dụng. Mục tiêu là chặn thay đổi rủi ro cao nếu chưa có điểm phục hồi đã xác minh. Một bản chụp trên cùng ổ đĩa không bảo vệ được tài liệu khi ổ hỏng. Vì vậy [sao lưu cá nhân](docs/architecture/update-backup-recovery-requirements.md) có lộ trình riêng.
