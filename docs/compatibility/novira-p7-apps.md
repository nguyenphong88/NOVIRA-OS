# Rà soát ứng dụng cài sẵn sau Preview 7

Ngày 16/12/2026. Khi thử trên máy thật, chúng tôi nhận thấy nhãn cài đặt, logo Thông tin hệ thống và Chuyển dữ liệu hiển thị sai. ISO Preview 7 hiện hành vẫn còn các lỗi này.

## Bằng chứng

dev23, Preview 7 Live UEFI ngoại tuyến. Công cụ tools/customos/qa-p7-apps.py đọc 1.585 tệp trong các thư mục được liệt kê ở mã nguồn, gồm 216 tệp desktop. Đây là mẫu kiểm kê tệp văn bản trong phiên Live đang cài thử Wine. Một ứng dụng có thể có nhiều mục. Chưa bao phủ mọi tệp nhị phân, bản dịch, AppImage, Flatpak hoặc thiết lập phát sinh sau lần đăng nhập đầu. Không suy ra kết nối mạng từ tên miền có trong mã. Không thu thập dữ liệu tài khoản hoặc tài liệu cá nhân.

| Thành phần | Hiện trạng và xử lý | Kiểm tra còn lại |
|---|---|---|
| Cài đặt | Ubiquity bị hook ép tên CaramOS và phiên bản 1.0.1. Overlay sửa ReleaseInfo, tên, 8 vị trí trong thông báo phân vùng, 2 nhóm RST/BitLocker trong templates và debconf, với 52 dòng mỗi nhóm ở từng nơi, cùng mintubiquity.png. Không thay thuật toán chia đĩa. | Tiêu đề, cảnh báo, quay lại, cài mới, reboot. |
| Thông tin hệ thống | Giữ MintReport. Sửa GtkImage dùng novira-system, PNG dùng chung. Khôi phục khóa gettext Linux Mint của 5 mô-đun để mô tả đúng nguồn, gồm cập nhật và EOL. Không gắn nhãn cập nhật NOVIRA cho nâng cấp Mint. | Xác nhận trang chính, biểu tượng khay, chính sách nâng cấp bản phân phối và dịch vi/en. |
| Chuyển dữ liệu Windows | Sửa logo nội bộ và thông báo BitLocker. Ưu tiên tách gói GTK từ mã GPL hiện có thay vì bỏ chức năng. [Chi tiết](../../custom/transfer/README.md). | Thử trên thư mục mẫu, sao chép, hủy và giữ nguyên nguồn. |
| Kho ứng dụng 1.2.0 | Giữ APT và backend đã có. Ngừng đăng ký trình mở liên kết caramos-app từ trang nhà cung cấp, cập nhật cache desktop. Không thay các trình mở tệp mà người dùng đã chọn. | Cài, mở, cập nhật và gỡ từ kho đã duyệt. Kiểm tra sau nâng cấp gói. |
| Giao diện | Loại 2 autostart chỉ dành Xfce, bỏ trường hợp đặc biệt cho thư viện ảnh CaramOS trong Cinnamon. Giữ lệnh thiết lập giao diện lần đầu đã tùy biến và đổi nhãn. Tệp trợ giúp Xfce trong cây OTA chưa dùng trong Cinnamon. | Kiểm tra phiên mới và ảnh do người dùng đặt. |
| Driver, in | Driver Manager của Mint đã thay launcher. Mã hwprobe cũ vẫn có tên miền vietnamlinuxfamily.net. Giữ hàng đợi CUPS và CAPT cục bộ cho đến khi xác minh phần cứng. | Tách công cụ in, bỏ mã gửi ticket khỏi ảnh sau khi tách phụ thuộc OTA, kiểm tra nguồn APT và driver thật. |
| Cập nhật | Bỏ autostart thông báo OTA. Có active marker, wrapper thoát khi --autostart, drop-in chặn check và boot-update dù systemctl list-unit-files vẫn ghi enabled. notices.py và stats.py còn chứa caramos.vietnamlinuxfamily.net. | Tách các module cần thiết khỏi caramos-ota 1.5.4.5-0caramos1, kiểm tra timer, phiên người dùng, dịch vụ và nâng cấp không phục hồi entry. Giữ cập nhật bảo mật Mint/Ubuntu. |
| Bộ gõ và tiện ích | Giữ Lotus, Unicode Nemo, phím chụp ảnh và bộ chọn ứng dụng văn phòng. Tên gói, tên lệnh, giấy phép và ghi công không phải nhãn quảng bá. | Kiểm tra nguồn thay PPA cho Fcitx5 và Fastfetch, thử Telex/VNI. Đối chiếu các lựa chọn mở tài liệu với ArtCraft. |
| EXE và MSI | Hai bộ cài 7-Zip trên Preview 7 mặc định mở caramos-app-center-windows.desktop. | Thử thay và hoàn tác trong Bridge. Không mở EXE tự động. |

## Kiểm chứng và hoàn tác

Chạy tools/customos/qa-p7-branding.sh trên bản sao tạm của tệp trong Live sau khi chuyển các script tương ứng và brand.json vào /tmp/customos-qa. Hai lần cho cùng SHA từng tệp, QA_COPIES_OK. Đã xác nhận logo khớp, GTK nạp novira-system 150 px với cache hicolor tạm. stage_session.py chạy trên bản sao riêng cho kết quả 2 thay đổi và 3 mục loại, lần sau 0 và 0. Kiểm tra máy dựng gồm 3 ca installer, 4 ca transfer, 3 ca đồng bộ App Center đạt, một ca bỏ qua. Chưa xem ba cửa sổ từ ISO đã sửa.

Sau đó mở hai cửa sổ trong VM với bản sao UI và app.py gắn chỉ đọc theo tiến trình. dev23-mintreport3.png hiện logo đúng và NOVIRA 0.1 Preview. Khi chạy từ TTY trong lúc locales đang tạo, xuất hiện ngôn ngữ trộn và Cinnamon None. Cần kiểm tra lại trong phiên Cinnamon đầy đủ. dev23-transfer4.png hiện trống đồng và giao diện tiếng Việt. Không chọn nguồn hay sao chép dữ liệu. Ubiquity chưa mở với bản sửa.

Thay đổi được áp dụng vào bản sao dựng ISO. Khi thay upstream phải kiểm tra lại SHA đầu vào. Nếu thất bại, dựng lại từ cây sạch hoặc quay về overlay trước. Không gỡ toàn bộ caramos-ota trên máy người dùng vì còn thành phần dùng chung. Chưa chứng minh độc lập mạng, chưa nghiệm thu phát hành.
