# NOVIRA Windows Bridge · kiểm tra trước tích hợp

Ngày 13/12/2026. Phạm vi gồm [NV-X01 đến NV-X10](../architecture/novira-requirements.md), mã ghim của App Center và manifest ISO Preview 3. Các phép thử chạy chương trình Windows phải ghi riêng theo từng bản dựng, kiến trúc và ứng dụng.

## Đường đi của tệp trong App Center gốc

Đã đối chiếu submodule `packages/caramos-app-center` với [v1.2.0 tại 2ff73bb](https://github.com/VN-Linux-Family/CaramOS-app-center/tree/2ff73bb661424c253ba75f758a4896db6b18abd5). Theo `debian/copyright`, mã của Vietnam Linux Family dùng GPL-3.0-or-later. Biểu tượng và thương hiệu có điều khoản riêng. `debian/control` liệt kê Python, GTK, libadwaita, APT, Flatpak, WebKit và pkexec, không phụ thuộc Wine.

1. [Desktop entry](https://github.com/VN-Linux-Family/CaramOS-app-center/blob/2ff73bb661424c253ba75f758a4896db6b18abd5/usr/share/applications/caramos-app-center-windows.desktop) chạy `/usr/bin/caramos-app-center --windows-file %f`. `NoDisplay=true` ẩn mục menu. Danh sách MIME chứa các dạng PE, DOS, MSI, MSIX, APPX và bundle. Muốn biết Nemo chọn chương trình nào phải kiểm tra trong chính phiên người dùng.
2. Trong `usr/lib/python3/dist-packages/caramos_app_center`, `ui/app.py` chuyển đường dẫn tới cửa sổ hiện hành qua action `open-windows-file` hoặc lưu chờ lần mở đầu. `ui/window.py` dòng 965–1004 tạo luồng đọc tệp, tìm gợi ý và có thể gửi báo cáo. `ui/windowspage.py` dựng trang gợi ý.
3. [windows_files.py](https://github.com/VN-Linux-Family/CaramOS-app-center/blob/2ff73bb661424c253ba75f758a4896db6b18abd5/usr/lib/python3/dist-packages/caramos_app_center/windows_files.py) nhận sáu đuôi tệp. `inspect_file` đọc version resource PE, lấy ProductName, FileDescription và CompanyName. Với MSI thông thường chỉ còn tên tệp. Các trường do tệp tự khai không chứng minh danh tính nhà phát hành. Đường này chưa phân biệt chắc chắn chương trình portable với bộ cài, không chạy EXE hay MSI.
4. `load_alternatives` dùng bản sao kèm gói, cache 24 giờ và có thể GET `apps-api.vietnamlinuxfamily.net/api/alternatives/export`. `send_report` có thể POST tới `/api/installers/report` khi yêu cầu hoặc bật tự gửi. Nội dung có tên tệp, tên sản phẩm, nhà cung cấp, mã phần mềm và mô tả nếu có. Bản vá [build_ui.py](../../custom/app-center/build_ui.py) thay dữ liệu duyệt catalog, chưa cô lập đường mạng của tính năng gợi ý Windows. Bridge cần tách đường này, chỉ đọc metadata cục bộ. Không chuyển tệp qua App Center để khởi chạy Wine.

## Đối chiếu thành phần

| Nguồn | Kết quả và quyết định |
|---|---|
| [Wine](https://github.com/wine-mirror/wine/blob/master/LICENSE) | LGPL-2.1-or-later. Trang WineHQ không truy cập được trong lượt này. [Ubuntu Noble](https://packages.ubuntu.com/noble/wine) liệt kê 9.0~repack-4build3 trong universe, phụ thuộc wine64 hoặc wine32 theo phiên bản. Đây là mốc đối chiếu, phải ghi ứng viên APT đã xác thực, libwine và kiến trúc thực tế trước thử nghiệm. [msiexec của Noble](https://manpages.ubuntu.com/manpages/noble/man1/msiexec-stable.1.html) hỗ trợ cài /i và gỡ /x. |
| [Winetricks 20260125](https://github.com/Winetricks/winetricks/releases/tag/20260125) | [Mã và giấy phép](https://github.com/Winetricks/winetricks/blob/20260125/src/winetricks) LGPL-2.1-or-later. Tùy verb có thể cần cabextract, unzip hoặc 7z và tải thêm thành phần. Không dùng trong thử nghiệm cơ bản, không tự chạy script từ mạng. |
| [Bottles 67.11](https://github.com/bottlesdevs/Bottles/releases/tag/67.11) | [Kho nguồn](https://github.com/bottlesdevs/Bottles) ghi GPL-3.0, công nghệ GTK4, Python, libadwaita và runner Wine. Tham khảo [cơ chế Flatpak và portal](https://docs.usebottles.com/flatpak/expose-directories) để người dùng chọn tệp. Không phụ thuộc Bottles trong thử nghiệm đầu. |
| [Zorin Windows App Support](https://help.zorin.com/docs/apps-games/windows-app-support/) | Tham khảo quy trình nhấp đúp, giới thiệu ứng dụng Linux trước rồi hỗ trợ Wine theo nhu cầu. Không nhập mã hoặc tài sản. |
| Freedesktop | [Shared MIME-info 0.21](https://specifications.freedesktop.org/shared-mime-info/latest/), [MIME Apps 1.0.1](https://specifications.freedesktop.org/mime-apps-spec/latest/default.html), [Desktop Entry 1.5](https://specifications.freedesktop.org/desktop-entry-spec/latest/exec-variables.html). Đo `xdg-mime query filetype`, `gio info` và `xdg-mime query default` trên mẫu thật trước và sau cài. Dùng %f làm đối số riêng, không đi qua shell. Tôn trọng lựa chọn hiện có trong mimeapps.list. Không chiếm liên kết của MSIX, APPX hoặc mọi tệp OLE. |

Các phiên bản trên là những mốc đã đọc. Hai dự án Winetricks và Bottles có bản phát hành công khai tại thời điểm tra cứu. Chưa xác minh mọi bản tải xuống hay quyền đóng gói lại ứng dụng Windows.

## Kết quả có thể tái hiện

- Manifest `artifacts/customos/novira-preview3-meta/filesystem.manifest` không có Wine hay Winetricks. Có shared-mime-info 2.4-4, bubblewrap 0.9.0-1ubuntu0.1 và cabextract 1.11-2. Việc có bubblewrap trong manifest chưa chứng minh tiến trình chạy được cô lập.
- Ngày 13/12 chạy `tests/test_windows_files.py` của submodule bằng unittest trên Windows, chặn socket.create_connection. Lần nguyên bản có 19/28 đạt, 9 lỗi do `catalog.py` dòng 338 kiểm tra đường dẫn AppImage /opt bằng os.path.normpath của Windows. Lần chẩn đoán chỉ thay tham chiếu `catalog.os` trong bộ nhớ bằng `types.SimpleNamespace(path=posixpath)` cho kết quả 28/28. Không sửa submodule. Cần chạy nguyên bản trên Linux. Các bài này kiểm tra đọc metadata, gợi ý và dữ liệu báo cáo. Chưa xác nhận chạy chương trình Windows.

## Thứ tự kiểm tra ngoại tuyến

1. Dùng bản sao ổ ảo NOVIRA riêng, không mạng, không thư mục chia sẻ, không ổ thật, không tài khoản hoặc chứng thư thật. Lưu trạng thái gốc. Chỉ dùng Wine với người dùng thường, mỗi ứng dụng một prefix. Prefix không cách ly quyền truy cập. Khi chưa kiểm chứng giới hạn quyền đọc và ghi, chỉ dùng mẫu tự xây dựng hoặc nguồn tin cậy trong VM.
2. Chuẩn bị EXE x64 và x86 tự xây dựng cùng MSI tối giản không có custom action. Mẫu chỉ ghi chuỗi kiểm tra vào vùng dữ liệu thử riêng. Ghi SHA-256 và nguồn. Mở qua Nemo, thử hủy trước, xác nhận không có thay đổi prefix hay tiến trình Windows mới. Kiểm tra tệp rỗng, đổi đuôi, đường dẫn có dấu và khoảng trắng.
3. Xác nhận chạy từng mẫu, kiểm tra đúng đầu ra, đúng prefix và không có dữ liệu từ mẫu khác. Với MSI, kiểm tra cài, mở ứng dụng, chạy lại sau reboot, gỡ rồi kiểm tra dữ liệu người dùng còn nguyên. Kiểm tra riêng thao tác từ Start, pin và mở tệp, không suy diễn từ dòng lệnh.
4. Thử ứng dụng chính thức theo thứ tự Zalo PC, HTKK, iTaxViewer, 7-Zip và MISA SME giai đoạn sau. Với từng bản ghi rõ nguồn, hash, kiến trúc, runner, khả năng nhập tiếng Việt, lưu/mở lại, in thử, cập nhật, gỡ và tác vụ nghiệp vụ bằng dữ liệu giả. Chức năng cần mạng hoặc tài khoản chưa thử phải ghi BLOCKED. Không ký hoặc nộp dữ liệu thật.
