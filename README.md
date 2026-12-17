<div align="center">

<img src="docs/novira.svg" alt="" width="112" height="112">

# NOVIRA OS

A project by Dong Duong Tech

[English](README_EN.md) · [Tiến độ](PROGRESS.md) · [Lộ trình](ROADMAP.md) · [Đóng góp](CONTRIBUTING.md)

</div>

NOVIRA là bản phân phối Linux miễn phí, mã nguồn mở dành cho người Việt đã quen dùng Windows. Chúng tôi muốn bạn có thể bật máy, gõ tiếng Việt, tìm tài liệu và cài ứng dụng mà không cần mở Terminal.

**NOVIRA 0.1 đang được phát triển.** [Preview 10 R2](docs/compatibility/novira-preview10.md) đang được kiểm tra. Kho này chia sẻ mã nguồn và tài liệu. Hiện chưa có ISO công khai để tải về.

## Một vòng quanh màn hình làm việc

- **Tìm ứng dụng** ngay cạnh nút Start. Bạn có thể để ô tìm kiếm trên thanh tác vụ, thu gọn thành biểu tượng hoặc ẩn đi.
- **Mở thư mục** bằng `Super + E` (phím có biểu tượng Windows trên nhiều bàn phím). Trong mục Máy tính, thanh dung lượng cho biết mỗi ổ còn trống bao nhiêu.
- **Xem lại thông báo** và bật âm lịch nếu cần. Bộ hình nền Việt Nam nằm sẵn trên máy, dùng được khi không có mạng.
- **Gõ tiếng Việt** với Fcitx5 và Lotus. Chúng tôi đang kiểm tra riêng từng ứng dụng vì bộ gõ có thể hoạt động khác nhau giữa trình duyệt, trình soạn thảo và ứng dụng Windows.

## Phần mềm Windows có chạy được không?

Tùy ứng dụng. Khi bạn nhấp đúp một tệp EXE hoặc MSI, **NOVIRA Windows Bridge** sẽ hỏi trước khi chạy. Bridge dùng Wine và mặc định dành một thư mục cấu hình riêng cho mỗi ứng dụng. Thư mục này không cách ly ứng dụng khỏi dữ liệu cá nhân.

Trên máy ảo cài Preview 9, chúng tôi đã cài và mở lại 7-Zip bằng cả hai loại bộ cài. Nếu bạn cần Zalo PC, HTKK, iTaxViewer, UltraViewer hoặc MISA SME để làm việc hằng ngày, hãy xem [kết quả theo ứng dụng](docs/preview-9.md) trước khi quyết định chuyển máy.

## Máy nào phù hợp?

Chúng tôi đang tối ưu cho máy x86-64 hai nhân, RAM 4 GB. Nếu thường mở trình duyệt và tài liệu cùng lúc, cấu hình khuyến nghị là CPU bốn nhân, RAM 8 GB và SSD. Đây là mục tiêu thiết kế. [Nhật ký thử nghiệm](PROGRESS.md) ghi rõ cấu hình nào đã được kiểm tra.

## Cùng phát triển NOVIRA

Bạn có thể góp một bản dịch, mô tả cách tái hiện lỗi hoặc sửa một tính năng. [Danh sách công việc](TASKS.md) cho biết từng mục cần kiểm tra đến đâu. [Hướng dẫn đóng góp](CONTRIBUTING.md) chỉ cách lấy mã nguồn và gửi thay đổi về đúng kho NOVIRA.

## Nguồn gốc và giấy phép

NOVIRA kế thừa [CaramOS](https://github.com/VN-Linux-Family/CaramOS) của Vietnam Linux Family và [App Center](https://github.com/VN-Linux-Family/CaramOS-app-center). Hệ thống sử dụng Linux Mint 22.3, Ubuntu 24.04 LTS và Cinnamon. Chúng tôi lưu [phiên bản mã nguồn đã chọn](docs/upstream/customos-pin.json) để đối chiếu khi nâng cấp.

Bạn không phải trả phí bản quyền NOVIRA. Mã mới của dự án và phần đồ họa nguyên gốc được phát hành theo GPL-3.0-or-later, trừ khi tệp ghi khác. Xem [giấy phép](LICENSE) và [ghi công từng thành phần](LICENSES.md) khi sửa đổi hoặc phân phối lại.
