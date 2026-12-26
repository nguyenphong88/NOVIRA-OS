<div align="center">

<img src="docs/novira.svg" alt="Biểu trưng NOVIRA OS" width="112" height="112">

# NOVIRA OS

A project by Dong Duong Tech

[English](README_EN.md) · [Tiến độ](PROGRESS.md) · [Lộ trình](ROADMAP.md) · [Đóng góp](CONTRIBUTING.md)

</div>

NOVIRA là bản phân phối Linux miễn phí, mã nguồn mở dành cho người Việt đã quen dùng Windows. Bạn có thể tìm ứng dụng ngay cạnh nút Start, mở thư mục bằng `Win + E` và gõ tiếng Việt ngay khi vào máy.

**[10 phút làm quen với NOVIRA](docs/huong-dan-su-dung.md)** · [Tra phím tắt](docs/huong-dan-su-dung.md#phím-tắt) · [Dùng ứng dụng Windows](docs/huong-dan-su-dung.md#ứng-dụng-windows) · [Tất cả tài liệu](docs/README.md)

> **Đã có bản tải về chưa?** NOVIRA 0.1 Preview 10 R8 Field 6 đang được [thử nội bộ](docs/tinh-trang.md#r8-field-6). Chúng tôi chưa phát hành ISO công khai.

## Một vòng quanh màn hình làm việc

![Minh họa thanh tác vụ NOVIRA với ô tìm kiếm bên trái, nút V để bật tắt bộ gõ và đồng hồ mở lịch bên phải](docs/images/thanh-tac-vu.svg)

- **Tìm ứng dụng.** Nhấn `Win + S` rồi gõ tên ứng dụng. Nếu cần thêm chỗ trên thanh tác vụ, bạn có thể thu gọn ô tìm kiếm thành biểu tượng hoặc ẩn đi.
- **Gõ tiếng Việt.** Nếu biểu tượng bộ gõ đang là **A**, bấm vào đó để chuyển sang **V**. [Thử gõ một dòng trong Xed](docs/huong-dan-su-dung.md) trước khi mở tài liệu của bạn.
- **Xem ngày âm.** Bấm vào đồng hồ để mở lịch. Bạn có thể bật thêm ngày âm nếu thường xuyên cần tra cứu.

Bạn cũng có thể [đổi hình nền](docs/huong-dan-su-dung.md#tùy-chỉnh-chỗ-làm-việc) từ bộ ảnh Việt Nam có sẵn, kể cả khi máy chưa kết nối mạng.

## Làm việc với tài liệu

Khi cần đối chiếu hai bảng số liệu, hãy nhấn `Win + ←` ở cửa sổ đầu rồi `Win + →` ở cửa sổ còn lại. Muốn gửi riêng một phần bảng cho đồng nghiệp? Nhấn `Win + Shift + S`, kéo chọn vùng cần chụp rồi sao chép ảnh.

Nếu tệp nằm trên máy Windows trong cùng mạng, bạn có thể dùng **Mở thư mục Windows**. Nếu đồng nghiệp cần lấy tệp từ máy của bạn, Field 6 có tùy chọn [chia sẻ tạm thời](docs/huong-dan-su-dung.md#chia-sẻ-tài-liệu). Chúng tôi vẫn đang thử chuyển tệp giữa hai máy trên bản này.

## Phần mềm Windows có chạy được không?

Tùy ứng dụng. Khi bạn nhấp đúp vào bộ cài EXE hoặc MSI, **NOVIRA Windows Bridge** sẽ hỏi trước khi chạy qua Wine. Mặc định mỗi ứng dụng có thư mục cấu hình riêng và vẫn có thể truy cập dữ liệu cá nhân. Chỉ mở bộ cài từ nguồn bạn tin cậy.

Vào **Kho ứng dụng → Ứng dụng Windows** để xem các chương trình đã cài qua Bridge. Zalo PC có thẻ tải riêng. Bạn có thể [xem kết quả thử Zalo, HTKK và iTaxViewer](docs/tinh-trang.md#bridge) trước khi cài.

**Lưu ý khi nâng cấp Zalo PC.** Khi chúng tôi [thử nâng từ 26.11.11 lên 26.11.12](docs/architecture/novira-bridge-updates.md), bộ cài tự mở trình gỡ bản cũ và hỏi có xóa dữ liệu hay không. Nếu chưa có bản sao lưu, hãy hủy thao tác. Chúng tôi chưa kiểm chứng việc giữ dữ liệu thật qua lần nâng cấp này.

## Máy nào phù hợp?

NOVIRA hướng đến máy x86-64 hai nhân, RAM 4 GB. Chúng tôi đã [cài Field 6 bằng cả BIOS và UEFI](docs/tinh-trang.md#r8-field-6) trên máy ảo hai nhân, RAM 4 GiB và vào lại Cinnamon sau khi tháo ISO. Nếu thường mở trình duyệt và tài liệu cùng lúc, cấu hình khuyến nghị là CPU bốn nhân, RAM 8 GB và SSD. Chúng tôi còn cần thử Field 6 trên máy thật.

## Cùng phát triển NOVIRA

Bạn có thể góp một bản dịch, mô tả cách tái hiện lỗi hoặc sửa một tính năng. [Danh sách công việc](TASKS.md) cho biết từng mục cần kiểm tra đến đâu. [Hướng dẫn đóng góp](CONTRIBUTING.md) chỉ cách lấy mã nguồn và gửi thay đổi về đúng kho NOVIRA.

## Nguồn gốc và giấy phép

NOVIRA kế thừa [CaramOS](https://github.com/VN-Linux-Family/CaramOS) của Vietnam Linux Family và [App Center](https://github.com/VN-Linux-Family/CaramOS-app-center). Hệ thống sử dụng Linux Mint 22.3, Ubuntu 24.04 LTS và Cinnamon. Chúng tôi lưu [phiên bản mã nguồn đã chọn](docs/upstream/customos-pin.json) để đối chiếu khi nâng cấp.

Bạn không phải trả phí bản quyền NOVIRA. Mã mới của dự án và phần đồ họa nguyên gốc được phát hành theo GPL-3.0-or-later, trừ khi tệp ghi khác. Xem [giấy phép](LICENSE) và [ghi công từng thành phần](LICENSES.md) khi sửa đổi hoặc phân phối lại.
