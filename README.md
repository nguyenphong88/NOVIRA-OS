<div align="center">

<img src="docs/novira.svg" alt="" width="112" height="112">

# NOVIRA OS

A project by Dong Duong Tech

[English](README_EN.md) · [Tiến độ](PROGRESS.md) · [Lộ trình](ROADMAP.md) · [Đóng góp](CONTRIBUTING.md)

</div>

NOVIRA là bản phân phối Linux miễn phí, mã nguồn mở dành cho người Việt đã quen dùng Windows. Chúng tôi muốn bạn có thể bật máy, gõ tiếng Việt, tìm tài liệu và cài ứng dụng mà không cần mở Terminal.

**NOVIRA 0.1 Preview 10 R8 Field 5 đang được thử nội bộ.** Chúng tôi giữ Cinnamon trên Linux Mint 22.3 và Ubuntu 24.04 LTS. Trong [lượt thử trên hệ đã cài](docs/tinh-trang.md#sau-khi-cài-field-5), chúng tôi đã kiểm tra cách Bridge và App Center nhận tên ứng dụng, xử lý khi hủy gỡ và giữ dữ liệu sau khi gỡ. Chưa có ISO công khai để tải về.

**Dùng chung tài liệu với Windows.** Trong [mạng thử riêng](docs/tinh-trang.md#mạng-văn-phòng), chúng tôi đã mở và sửa tệp trên NOVIRA từ máy Windows, rồi kiểm tra cả kết nối cũ và mới sau khi dừng chia sẻ. Các tiện ích này đang được thử riêng.

Field 5 đã có các thay đổi của **Files6.ole2** trong Bridge B4.6. Trên máy thật dùng Field 4 cài thêm Files6.ole2, chúng tôi đã kéo liên tiếp nhiều tệp từ màn hình nền vào Zalo. Vùng nhận tệp đôi lúc hiện chậm. Khi báo lỗi, bạn nhớ ghi cả phiên bản NOVIRA và phiên bản Bridge.

[Xem kết quả từng bản](docs/tinh-trang.md) · [Những việc cần làm trước bản 0.1](ROADMAP.md) · [Mục lục tài liệu](docs/README.md)

## Một vòng quanh màn hình làm việc

- **Tìm ứng dụng** ngay cạnh nút Start. Bạn có thể để ô tìm kiếm trên thanh tác vụ, thu gọn thành biểu tượng hoặc ẩn đi.
- **Mở thư mục** bằng `Super + E` (phím có biểu tượng Windows trên nhiều bàn phím). Trong mục Máy tính, thanh dung lượng cho biết mỗi ổ còn trống bao nhiêu.
- **Xem lại thông báo** và bật âm lịch nếu cần. Bộ hình nền Việt Nam nằm sẵn trên máy, dùng được khi không có mạng.
- **Gõ tiếng Việt** với Fcitx5 và Lotus. Chúng tôi đang kiểm tra riêng từng ứng dụng vì bộ gõ có thể hoạt động khác nhau giữa trình duyệt, trình soạn thảo và ứng dụng Windows.

## Phần mềm Windows có chạy được không?

Tùy ứng dụng. Khi bạn nhấp đúp một tệp EXE hoặc MSI, **NOVIRA Windows Bridge** sẽ hỏi trước khi chạy. Bridge dùng Wine và mặc định dành một thư mục cấu hình riêng cho mỗi ứng dụng. Thư mục này không cách ly ứng dụng khỏi dữ liệu cá nhân.

Mở **Kho ứng dụng → Ứng dụng Windows** để xem danh sách. Một số ứng dụng như HWiNFO và 7-Zip có thể hiện tên chung hoặc vẫn còn trong danh sách sau khi gỡ. Xem [kết quả thử từng ứng dụng](docs/tinh-trang.md#bridge).

Trong [bài thử nâng cấp từ 26.11.11 lên 26.11.12](docs/architecture/novira-bridge-updates.md), bộ cài đã tự mở trình gỡ bản cũ và hỏi xóa dữ liệu. Chúng tôi chưa xác nhận quy trình nâng cấp an toàn cho dữ liệu thật. Hãy xem [tiến độ kiểm thử](PROGRESS.md) trước khi dùng NOVIRA cho công việc hằng ngày.

## Máy nào phù hợp?

Chúng tôi đang tối ưu cho máy x86-64 hai nhân, RAM 4 GB. Nếu thường mở trình duyệt và tài liệu cùng lúc, cấu hình khuyến nghị là CPU bốn nhân, RAM 8 GB và SSD. Đây là mục tiêu thiết kế. [Nhật ký thử nghiệm](PROGRESS.md) ghi rõ cấu hình nào đã được kiểm tra.

## Cùng phát triển NOVIRA

Bạn có thể góp một bản dịch, mô tả cách tái hiện lỗi hoặc sửa một tính năng. [Danh sách công việc](TASKS.md) cho biết từng mục cần kiểm tra đến đâu. [Hướng dẫn đóng góp](CONTRIBUTING.md) chỉ cách lấy mã nguồn và gửi thay đổi về đúng kho NOVIRA.

## Nguồn gốc và giấy phép

NOVIRA kế thừa [CaramOS](https://github.com/VN-Linux-Family/CaramOS) của Vietnam Linux Family và [App Center](https://github.com/VN-Linux-Family/CaramOS-app-center). Hệ thống sử dụng Linux Mint 22.3, Ubuntu 24.04 LTS và Cinnamon. Chúng tôi lưu [phiên bản mã nguồn đã chọn](docs/upstream/customos-pin.json) để đối chiếu khi nâng cấp.

Bạn không phải trả phí bản quyền NOVIRA. Mã mới của dự án và phần đồ họa nguyên gốc được phát hành theo GPL-3.0-or-later, trừ khi tệp ghi khác. Xem [giấy phép](LICENSE) và [ghi công từng thành phần](LICENSES.md) khi sửa đổi hoặc phân phối lại.
