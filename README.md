<div align="center">

<img src="docs/novira.svg" alt="Biểu trưng NOVIRA OS" width="112" height="112">

# NOVIRA OS

A project by Dong Duong Tech

[English](README_EN.md) · [Tiến độ](PROGRESS.md) · [Lộ trình](ROADMAP.md) · [Đóng góp](CONTRIBUTING.md)

</div>

NOVIRA là bản phân phối Linux miễn phí, mã nguồn mở dành cho người Việt đã quen dùng Windows. Bạn có thể tìm ứng dụng ngay cạnh nút Start, mở thư mục bằng `Win + E` và gõ tiếng Việt ngay khi vào máy.

**[10 phút làm quen với NOVIRA](docs/huong-dan-su-dung.md)** · [Tra phím tắt](docs/huong-dan-su-dung.md#phím-tắt) · [Dùng ứng dụng Windows](docs/huong-dan-su-dung.md#ứng-dụng-windows) · [Tất cả tài liệu](docs/README.md)

> **Đã có bản tải về chưa?** NOVIRA 0.1 Preview 10 R8 Field 8 đang được [thử nội bộ](docs/tinh-trang.md#r8-field-8). Chúng tôi chưa phát hành ISO công khai.

[NOVIRA Office](docs/huong-dan-su-dung.md#novira-office) có bốn ứng dụng. Bạn có thể cài riêng từng ứng dụng trên Field 8 ngay cả khi máy không có mạng.

## Một vòng quanh màn hình làm việc

![Màn hình NOVIRA với Kho ứng dụng và Tệp bên trái, ô Tìm kiếm cạnh Start và biểu tượng V gần đồng hồ](docs/images/field6-man-hinh.png)

*Ảnh chụp NOVIRA R8 Field 6 trên máy ảo UEFI. Hai biểu tượng đĩa F6QA và TEST6 chỉ có trong phiên thử này.*

- **Tìm ứng dụng.** Bấm ô **Tìm kiếm** cạnh nút Start ở góc dưới bên trái hoặc nhấn `Win + S`, rồi gõ tên ứng dụng.
- **Mở thư mục cá nhân.** Nhấp đúp vào **Tệp** trên màn hình nền hoặc nhấn `Win + E`. Muốn xem các ổ đĩa, hãy mở **Máy tính**.
- **Gõ tiếng Việt.** Nhìn sang bên phải thanh tác vụ. Nếu bạn thấy chữ **A**, bấm vào đó để chuyển sang **V**. Bạn có thể [thử gõ một dòng trong Xed](docs/huong-dan-su-dung.md).
- **Xem ngày âm.** Bấm vào đồng hồ để mở lịch và bật tùy chọn âm lịch.

Thích một cảnh khác ngoài vịnh Hạ Long? Bạn có thể [đổi hình nền](docs/huong-dan-su-dung.md#tùy-chỉnh-chỗ-làm-việc) trong bộ ảnh Việt Nam có sẵn ngay cả khi máy chưa kết nối mạng.

## Làm việc với tài liệu

Khi cần đối chiếu hai bảng số liệu, hãy nhấn `Win + ←` ở cửa sổ đầu rồi `Win + →` ở cửa sổ còn lại. Muốn gửi riêng một phần bảng cho đồng nghiệp? Nhấn `Win + Shift + S`, kéo chọn vùng cần chụp rồi sao chép ảnh.

Nếu tệp nằm trên máy Windows trong cùng mạng, bạn có thể dùng **Mở thư mục Windows**. Nếu đồng nghiệp cần lấy tệp từ máy của bạn, Field 6 có tùy chọn [chia sẻ tạm thời](docs/huong-dan-su-dung.md#chia-sẻ-tài-liệu). Chúng tôi vẫn đang thử chuyển tệp giữa hai máy trên bản này.

## Phần mềm Windows có chạy được không?

Tùy ứng dụng. Khi bạn nhấp đúp vào bộ cài EXE hoặc MSI, **NOVIRA Windows Bridge** sẽ hỏi trước khi chạy qua Wine. Mặc định mỗi ứng dụng có thư mục cấu hình riêng và vẫn có thể truy cập dữ liệu cá nhân. Chỉ mở bộ cài từ nguồn bạn tin cậy.

Mở [Kho ứng dụng](docs/huong-dan-su-dung.md#lần-đầu-mở-máy), chọn **Ứng dụng Windows** ở cột trái để xem các chương trình đã cài qua Bridge. Zalo PC có thẻ tải riêng. Bạn có thể [xem kết quả thử Zalo, HTKK và iTaxViewer](docs/tinh-trang.md#bridge) trước khi cài.

**Lưu ý khi nâng cấp Zalo PC.** Khi chúng tôi [thử nâng từ 26.11.11 lên 26.11.12](docs/architecture/novira-bridge-updates.md), bộ cài tự mở trình gỡ bản cũ và hỏi có xóa dữ liệu hay không. Nếu chưa có bản sao lưu, hãy hủy thao tác. Chúng tôi chưa kiểm chứng việc giữ dữ liệu thật qua lần nâng cấp này.

## Máy nào phù hợp?

NOVIRA hướng đến máy x86-64 hai nhân, RAM 4 GB. Chúng tôi đã [cài Field 8 bằng cả BIOS và UEFI](docs/tinh-trang.md#r8-field-8) trên máy ảo hai nhân, RAM 4 GiB và vào lại Cinnamon sau khi tháo ISO. Nếu thường mở trình duyệt và tài liệu cùng lúc, cấu hình khuyến nghị là CPU bốn nhân, RAM 8 GB và SSD. Chúng tôi còn cần thử Field 8 trên máy thật.

## Cùng phát triển NOVIRA

Bạn có thể góp một bản dịch, mô tả cách tái hiện lỗi hoặc sửa một tính năng. [Danh sách công việc](TASKS.md) cho biết từng mục cần kiểm tra đến đâu. [Hướng dẫn đóng góp](CONTRIBUTING.md) chỉ cách lấy mã nguồn và gửi thay đổi về đúng kho NOVIRA.

## Nguồn gốc và giấy phép

NOVIRA kế thừa [CaramOS](https://github.com/VN-Linux-Family/CaramOS) của Vietnam Linux Family và [App Center](https://github.com/VN-Linux-Family/CaramOS-app-center). Hệ thống sử dụng Linux Mint 22.3, Ubuntu 24.04 LTS và Cinnamon. Chúng tôi lưu [phiên bản mã nguồn đã chọn](docs/upstream/customos-pin.json) để đối chiếu khi nâng cấp.

Bạn không phải trả phí bản quyền NOVIRA. Mã mới của dự án và phần đồ họa nguyên gốc được phát hành theo GPL-3.0-or-later, trừ khi tệp ghi khác. Xem [giấy phép](LICENSE) và [ghi công từng thành phần](LICENSES.md) khi sửa đổi hoặc phân phối lại.
