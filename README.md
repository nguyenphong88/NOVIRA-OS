<div align="center">

<img src="docs/novira.svg" alt="" width="112" height="112">

# NOVIRA OS

A project by Dong Duong Tech

[English](README_EN.md) · [Tiến độ](PROGRESS.md) · [Lộ trình](ROADMAP.md) · [Đóng góp](CONTRIBUTING.md)

</div>

NOVIRA là bản phân phối Linux miễn phí, mã nguồn mở dành cho người Việt đã quen dùng Windows. Bạn có thể dùng phím Windows để mở thư mục, đặt hai tài liệu cạnh nhau và tìm ứng dụng ngay trên thanh tác vụ. Bộ gõ tiếng Việt và hình nền Việt Nam có sẵn trên máy.

**[10 phút làm quen với NOVIRA](docs/huong-dan-su-dung.md)** · [Phím tắt](docs/huong-dan-su-dung.md#phím-tắt) · [Thử ứng dụng Windows](docs/huong-dan-su-dung.md#ứng-dụng-windows)

**NOVIRA 0.1 Preview 10 R8 Field 6 đang được thử nội bộ.** Chúng tôi đã cài bằng cả BIOS và UEFI trên máy ảo hai nhân, RAM 4 GiB và vào lại Cinnamon sau khi tháo ISO. Chưa có ISO công khai để tải về.

[Xem kết quả từng bản](docs/tinh-trang.md#r8-field-6) · [Lộ trình](ROADMAP.md) · [Mục lục tài liệu](docs/README.md)

## Một vòng quanh màn hình làm việc

- **Tìm ứng dụng** ngay cạnh nút Start. Bạn có thể để ô tìm kiếm trên thanh tác vụ, thu gọn thành biểu tượng hoặc ẩn đi.
- **Mở thư mục** bằng `Super + E` (phím có biểu tượng Windows trên nhiều bàn phím). Trong mục Máy tính, thanh dung lượng cho biết mỗi ổ còn trống bao nhiêu.
- **Xem lại thông báo** và bật âm lịch nếu cần. Bộ hình nền Việt Nam nằm sẵn trên máy, dùng được khi không có mạng.
- **Gõ tiếng Việt** với Fcitx5 và Lotus. Chúng tôi đang kiểm tra riêng từng ứng dụng vì bộ gõ có thể hoạt động khác nhau giữa trình duyệt, trình soạn thảo và ứng dụng Windows.

## Làm việc với tài liệu

Đang đối chiếu hai bảng số liệu? Mở hai cửa sổ, nhấn `Win + ←` ở cửa sổ đầu rồi `Win + →` ở cửa sổ còn lại. Nhấn `Print Screen` để lưu ảnh vào thư mục **Screenshots** bên trong thư mục ảnh. Bạn cũng có thể dán ảnh bằng `Ctrl + V`.

Nếu tài liệu nằm trên máy Windows, Field 6 có tiện ích **Mở thư mục Windows**. Khi cần chia sẻ theo chiều ngược lại, bạn có thể [bật chia sẻ tạm thời](docs/huong-dan-su-dung.md#chia-sẻ-tài-liệu). Chúng tôi đang kiểm tra tính năng này trong mạng thử riêng.

## Phần mềm Windows có chạy được không?

Tùy ứng dụng. Khi bạn nhấp đúp một tệp EXE hoặc MSI, **NOVIRA Windows Bridge** sẽ hỏi trước khi chạy. Bridge dùng Wine và mặc định dành một thư mục cấu hình riêng cho mỗi ứng dụng. Thư mục này không cách ly ứng dụng khỏi dữ liệu cá nhân.

Mở **Kho ứng dụng → Ứng dụng Windows** để xem các chương trình đã cài qua Bridge. App Center lấy tên mà chương trình đăng ký trong Wine khi có đủ thông tin. Zalo PC có thẻ tải riêng. [Xem kết quả thử từng ứng dụng](docs/tinh-trang.md#bridge).

Trong [bài thử nâng cấp từ 26.11.11 lên 26.11.12](docs/architecture/novira-bridge-updates.md), bộ cài đã tự mở trình gỡ bản cũ và hỏi xóa dữ liệu. Chúng tôi chưa xác nhận quy trình nâng cấp an toàn cho dữ liệu thật. Hãy xem [tiến độ kiểm thử](PROGRESS.md) trước khi dùng NOVIRA cho công việc hằng ngày.

## Máy nào phù hợp?

Chúng tôi đang tối ưu cho máy x86-64 hai nhân, RAM 4 GB. Nếu thường mở trình duyệt và tài liệu cùng lúc, cấu hình khuyến nghị là CPU bốn nhân, RAM 8 GB và SSD. Đây là mục tiêu thiết kế. [Nhật ký thử nghiệm](PROGRESS.md) ghi rõ cấu hình nào đã được kiểm tra.

## Cùng phát triển NOVIRA

Bạn có thể góp một bản dịch, mô tả cách tái hiện lỗi hoặc sửa một tính năng. [Danh sách công việc](TASKS.md) cho biết từng mục cần kiểm tra đến đâu. [Hướng dẫn đóng góp](CONTRIBUTING.md) chỉ cách lấy mã nguồn và gửi thay đổi về đúng kho NOVIRA.

## Nguồn gốc và giấy phép

NOVIRA kế thừa [CaramOS](https://github.com/VN-Linux-Family/CaramOS) của Vietnam Linux Family và [App Center](https://github.com/VN-Linux-Family/CaramOS-app-center). Hệ thống sử dụng Linux Mint 22.3, Ubuntu 24.04 LTS và Cinnamon. Chúng tôi lưu [phiên bản mã nguồn đã chọn](docs/upstream/customos-pin.json) để đối chiếu khi nâng cấp.

Bạn không phải trả phí bản quyền NOVIRA. Mã mới của dự án và phần đồ họa nguyên gốc được phát hành theo GPL-3.0-or-later, trừ khi tệp ghi khác. Xem [giấy phép](LICENSE) và [ghi công từng thành phần](LICENSES.md) khi sửa đổi hoặc phân phối lại.
