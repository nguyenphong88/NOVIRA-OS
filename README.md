<div align="center">

<img src="docs/novira.svg" alt="Biểu trưng NOVIRA OS" width="112" height="112">

# NOVIRA OS

A project by Dong Duong Tech

[English](README_EN.md) · [Tiến độ](PROGRESS.md) · [Lộ trình](ROADMAP.md) · [Đóng góp](CONTRIBUTING.md)

</div>

NOVIRA là hệ điều hành Linux miễn phí dành cho người Việt đã quen dùng Windows. Bạn vẫn có thể nhấn `Win + E` để tìm tài liệu, `Win + S` để mở ứng dụng và `Win + I` để chỉnh máy. Muốn gõ tiếng Việt, bấm chữ **A** cạnh đồng hồ để chuyển sang **V**.

**[Từ Windows sang NOVIRA](docs/tu-windows-sang-novira.md)** · [Thử dùng trong 10 phút](docs/huong-dan-su-dung.md) · [Tra phím tắt](docs/huong-dan-su-dung.md#phím-tắt) · [Tất cả tài liệu](docs/README.md)

> **Có thể tải NOVIRA ở đâu?** Chúng tôi đang thử nội bộ [NOVIRA 0.1 Preview 10 · R8 Field 9.1](docs/tinh-trang.md#r8-field-91). Hiện chưa có ISO công khai.

## Mới chuyển từ Windows?

| Bạn đang tìm | Trên NOVIRA |
| --- | --- |
| Desktop | **Màn hình nền**. Nhấn `Win + D` để xem. |
| File Explorer | **Tệp** (Nemo). Nhấn `Win + E` để mở. |
| This PC | **Máy tính** trên màn hình nền. |
| Word, Excel, PowerPoint | Thử **Văn bản**, **Bảng tính** và **Trình chiếu** trong [Văn phòng NOVIRA](docs/huong-dan-su-dung.md#novira-office). |

**Điểm mới trong Field 9.1** · Bạn có thể [cài cả thư mục phông chữ](docs/huong-dan-su-dung.md#cài-phông-chữ) bằng chuột. Bảng tính đã hiển thị chữ tiếng Việt ngay trong ô khi gõ. Nếu nhập nhanh, hãy kiểm tra ô đã chuyển sau khi nhấn Enter.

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

Nếu tài liệu nằm trên máy Windows của đồng nghiệp, mở **Mạng** trong Tệp. Khi đã biết đường dẫn thư mục chia sẻ, bạn có thể [kết nối trực tiếp](docs/huong-dan-su-dung.md#chia-sẻ-tài-liệu).

## Phần mềm Windows có chạy được không?

Tùy ứng dụng. Khi bạn nhấp đúp vào bộ cài EXE hoặc MSI, **NOVIRA Windows Bridge** sẽ hỏi trước khi chạy qua Wine. Mặc định mỗi ứng dụng có thư mục cấu hình riêng và vẫn có thể truy cập dữ liệu cá nhân. Chỉ mở bộ cài từ nguồn bạn tin cậy.

Mở [Kho ứng dụng](docs/huong-dan-su-dung.md#lần-đầu-mở-máy), chọn **Ứng dụng Windows** ở cột trái để xem các chương trình đã cài qua Bridge. Zalo PC có thẻ tải riêng. Bạn có thể [xem kết quả thử Zalo, HTKK và iTaxViewer](docs/tinh-trang.md#bridge) trước khi cài.

**Lưu ý khi nâng cấp Zalo PC.** Khi chúng tôi [thử nâng từ 26.11.11 lên 26.11.12](docs/architecture/novira-bridge-updates.md), bộ cài tự mở trình gỡ bản cũ và hỏi có xóa dữ liệu hay không. Nếu chưa có bản sao lưu, hãy hủy thao tác. Chúng tôi chưa kiểm chứng việc giữ dữ liệu thật qua lần nâng cấp này.

## Máy nào phù hợp?

Chúng tôi đã [cài và khởi động lại Field 9.1](docs/tinh-trang.md#r8-field-91) trên hai máy ảo x86-64, mỗi máy hai nhân và 4 GiB RAM. Nếu thường mở trình duyệt và nhiều tài liệu cùng lúc, chúng tôi khuyên dùng máy bốn nhân, RAM 8 GB và SSD. Còn cần kiểm tra trên máy thật.

## Cùng phát triển NOVIRA

Bạn có thể góp một bản dịch, mô tả cách tái hiện lỗi hoặc sửa một tính năng. [Danh sách công việc](TASKS.md) cho biết từng mục cần kiểm tra đến đâu. [Hướng dẫn đóng góp](CONTRIBUTING.md) chỉ cách lấy mã nguồn và gửi thay đổi về đúng kho NOVIRA.

## Nguồn gốc và giấy phép

NOVIRA kế thừa [CaramOS](https://github.com/VN-Linux-Family/CaramOS) của Vietnam Linux Family và [App Center](https://github.com/VN-Linux-Family/CaramOS-app-center). Hệ thống sử dụng Linux Mint 22.3, Ubuntu 24.04 LTS và Cinnamon. Chúng tôi lưu [phiên bản mã nguồn đã chọn](docs/upstream/customos-pin.json) để đối chiếu khi nâng cấp.

Bạn không phải trả phí bản quyền NOVIRA. Mã mới của dự án và phần đồ họa nguyên gốc được phát hành theo GPL-3.0-or-later, trừ khi tệp ghi khác. Xem [giấy phép](LICENSE) và [ghi công từng thành phần](LICENSES.md) khi sửa đổi hoặc phân phối lại.
