<div align="center">

<img src="docs/novira.svg" alt="" width="112" height="112">

# NOVIRA OS

A project by Dong Duong Tech

[English](README_EN.md) · [Tiến độ](PROGRESS.md) · [Lộ trình](ROADMAP.md) · [Đóng góp](CONTRIBUTING.md)

</div>

NOVIRA là bản phân phối Linux miễn phí, mã nguồn mở dành cho người Việt đã quen dùng Windows. Chúng tôi muốn bạn có thể bật máy, gõ tiếng Việt, tìm tài liệu và cài ứng dụng mà không cần mở Terminal.

**NOVIRA 0.1 Preview 10 R7** là bản thử gần nhất. R7 đã cài đặt và khởi động lại trên hai máy ảo BIOS và UEFI. Kiểm thử máy thật và đánh giá bảo mật vẫn đang tiếp tục. Chưa có ISO công khai để tải về.

**R8 đang thử nghiệm trên bản sao R7.** Dự án giữ Linux Mint 22.3 và Ubuntu 24.04 LTS. Sau khi cập nhật các gói bảo mật, máy ảo UEFI 2 nhân, 4 GiB RAM đã chạy Linux 7.0 HWE khi dùng đồng hồ ảo. Lượt khởi động mặc định còn bị màn hình đen. Xem [kết quả theo bản dựng](docs/tinh-trang.md) và [mục lục tài liệu](docs/README.md).

R7 giữ Bridge của R6, có thể dùng cả mạng nội bộ khi mở Zalo. [Field 3](docs/novira-r7-source.md) là bộ thử riêng sau R7 cho Zalo PC và App Center. Bộ thử đưa mục tải vào **Ứng dụng Windows**, cho chọn quyền truy cập tài liệu và thiết bị theo phiên.

## Một vòng quanh màn hình làm việc

- **Tìm ứng dụng** ngay cạnh nút Start. Bạn có thể để ô tìm kiếm trên thanh tác vụ, thu gọn thành biểu tượng hoặc ẩn đi.
- **Mở thư mục** bằng `Super + E` (phím có biểu tượng Windows trên nhiều bàn phím). Trong mục Máy tính, thanh dung lượng cho biết mỗi ổ còn trống bao nhiêu.
- **Xem lại thông báo** và bật âm lịch nếu cần. Bộ hình nền Việt Nam nằm sẵn trên máy, dùng được khi không có mạng.
- **Gõ tiếng Việt** với Fcitx5 và Lotus. Chúng tôi đang kiểm tra riêng từng ứng dụng vì bộ gõ có thể hoạt động khác nhau giữa trình duyệt, trình soạn thảo và ứng dụng Windows.

## Phần mềm Windows có chạy được không?

Tùy ứng dụng. Khi bạn nhấp đúp một tệp EXE hoặc MSI, **NOVIRA Windows Bridge** sẽ hỏi trước khi chạy. Bridge dùng Wine và mặc định dành một thư mục cấu hình riêng cho mỗi ứng dụng. Thư mục này không cách ly ứng dụng khỏi dữ liệu cá nhân.

Trong R7, mở **Kho ứng dụng → Ứng dụng Windows** để xem các bản cài mà Bridge nhận diện được. [Tình trạng từng ứng dụng](docs/tinh-trang.md#bridge) phân biệt chức năng có sẵn với bản vá đang thử riêng.

Trong [bài thử nâng cấp từ 26.11.11 lên 26.11.12](docs/architecture/novira-bridge-updates.md), bộ cài đã tự mở trình gỡ bản cũ và hỏi xóa dữ liệu. Chúng tôi chưa xác nhận quy trình nâng cấp an toàn cho dữ liệu thật. Hãy xem [tiến độ kiểm thử](PROGRESS.md) trước khi dùng NOVIRA cho công việc hằng ngày.

## Máy nào phù hợp?

Chúng tôi đang tối ưu cho máy x86-64 hai nhân, RAM 4 GB. Nếu thường mở trình duyệt và tài liệu cùng lúc, cấu hình khuyến nghị là CPU bốn nhân, RAM 8 GB và SSD. Đây là mục tiêu thiết kế. [Nhật ký thử nghiệm](PROGRESS.md) ghi rõ cấu hình nào đã được kiểm tra.

## Cùng phát triển NOVIRA

Bạn có thể góp một bản dịch, mô tả cách tái hiện lỗi hoặc sửa một tính năng. [Danh sách công việc](TASKS.md) cho biết từng mục cần kiểm tra đến đâu. [Hướng dẫn đóng góp](CONTRIBUTING.md) chỉ cách lấy mã nguồn và gửi thay đổi về đúng kho NOVIRA.

## Nguồn gốc và giấy phép

NOVIRA kế thừa [CaramOS](https://github.com/VN-Linux-Family/CaramOS) của Vietnam Linux Family và [App Center](https://github.com/VN-Linux-Family/CaramOS-app-center). Hệ thống sử dụng Linux Mint 22.3, Ubuntu 24.04 LTS và Cinnamon. Chúng tôi lưu [phiên bản mã nguồn đã chọn](docs/upstream/customos-pin.json) để đối chiếu khi nâng cấp.

Bạn không phải trả phí bản quyền NOVIRA. Mã mới của dự án và phần đồ họa nguyên gốc được phát hành theo GPL-3.0-or-later, trừ khi tệp ghi khác. Xem [giấy phép](LICENSE) và [ghi công từng thành phần](LICENSES.md) khi sửa đổi hoặc phân phối lại.
