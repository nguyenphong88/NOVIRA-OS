# Chọn ứng dụng trong Kho ứng dụng NOVIRA

## Kết quả duyệt ngày 13/12/2026

Phiếu đợt 1 đã được đối chiếu theo ID, đủ 51/51. Danh mục 0.1.2~dev1 ẩn onlyoffice, chitup-office, wps-office, libreoffice, obsidian, caramos-business và ky-so-da-nang. Giữ 44 mục gốc cùng artcraft-launcher và misterdownloadmanager. Không gỡ ứng dụng, không bật tìm kiếm trực tuyến.

Ngoài gói, chờ xác minh nguồn, giấy phép và backend trước khi hiện fcitx5-lotus, app.drey.Dialect, app.ytmdesktop.ytmdesktop, ch.openboard.OpenBoard, ch.threema.threema-web-desktop, com.dropbox.Client và com.freerdp.FreeRDP. Giữ ẩn cn.wps.wps_365, com.abisource.AbiWord, com.collaboraoffice.Office, com.github.libresprite.LibreSprite và các mục chưa chọn.

## Bản gốc trước khi duyệt

Ngày 13/12/2026, chúng tôi lập danh sách này để xem xét từng ứng dụng trước khi thay đổi danh mục.

Mở `artifacts/qa/catalog-review/novira-apps.html` bằng trình duyệt trên máy. Bắt đầu ở **Gói gốc**, lọc theo nhóm hoặc tìm tên không dấu. Chọn **Hiện**, **Ẩn** hoặc để **Chưa chọn**. Chuyển sang **Tìm kiếm VNLF** nếu muốn đề xuất thêm ứng dụng. Nhấn **Xuất toàn bộ CSV** trước khi đóng để giữ kết quả, kể cả khi đang lọc. Trình duyệt có thể hạn chế lưu lựa chọn khi mở tệp trực tiếp. Bản `novira-apps.csv` trong cùng thư mục là phiếu trắng có thể sửa bằng bảng tính.

## Danh mục gốc đi kèm CaramOS

[CaramOS App Center v1.2.0](https://github.com/VN-Linux-Family/CaramOS-app-center/blob/2ff73bb661424c253ba75f758a4896db6b18abd5/usr/share/caramos-app-center/catalog.json) của Vietnam Linux Family có 51 mục trong 8 nhóm gợi ý. Dữ liệu còn phân loại theo 9 danh mục để tìm kiếm. Ba mục bôi đậm đang được ẩn khỏi gợi ý và tìm kiếm của NOVIRA Preview 3.

| Nhóm gợi ý | Số mục | Tên trong gói gốc |
|---|---:|---|
| Bộ ứng dụng văn phòng | 4 | ONLYOFFICE, CHITUP Office, **WPS Office**, **LibreOffice** |
| Trình duyệt web | 5 | Google Chrome, Cốc Cốc, Microsoft Edge, Brave, Firefox |
| Liên lạc và họp trực tuyến | 5 | Zalo, Telegram, Zoom, Teams for Linux, Discord |
| Tiện ích thường dùng | 7 | Microsoft Core Fonts, Thunderbird, Obsidian, RustDesk, AnyDesk, OpenConnect, Bộ gõ tiếng Trung |
| Phim, nhạc, ảnh và thiết kế | 6 | VLC, Spotify, OBS Studio, Kdenlive, GIMP, Inkscape |
| Giáo dục | 19 | GCompris, Scratch 3 (TurboWarp), GeoGebra, Tux Paint, KolourPaint, KTouch, Klavaro, Tux Typing, MiniMouse, Klickety, TheColor.com, Tangram (Polypad), KTurtle, Thonny, Stellarium, LeoCAD, eXeLearning, Veyon 4.11 (bản mới), Veyon 4.7 (bản cũ) |
| Dùng cho công ty | 2 | **CaramOS Doanh nghiệp**, Remmina |
| Chữ ký số | 3 | Ký số CaramOS, VGCA_XeOnline, Ký số đa năng |

## Phạm vi tìm kiếm trực tuyến

[Chỉ mục tìm kiếm Vietnam Linux Family](https://apps-media.vietnamlinuxfamily.net/data/v1/index.json) có 978 mục tại thời điểm tải. Dữ liệu này thay đổi độc lập với bản phát hành Git. Đã ghép 30 mục theo mã Flatpak hoặc bí danh, CHITUP Office theo slug và Zalo for Linux theo trường `app_center_id` của chỉ mục. Liên kết Zalo chỉ dùng để so sánh. Các bản cài cùng tên có thể khác nhau. Tệp giữ nguyên ID của từng nguồn và không gộp theo tên.

Phiếu có 997 dòng từ hai nguồn sau đối chiếu, cộng ArtCraft Launcher và Mister Download Manager thành **999 dòng**. Trong đó 946 mục chỉ thuộc chỉ mục bên ngoài. Đề xuất bổ sung cần đánh giá nguồn phát hành, kiến trúc, giấy phép, tính toàn vẹn và phương thức cài. Ghi chú giấy phép đi kèm do upstream cung cấp. Chưa kiểm chứng việc cài hay tương thích của từng phần mềm.

## Danh mục được lưu ở đâu?

- GitHub của NOVIRA lưu con trỏ submodule đến phiên bản CaramOS App Center gốc cùng [quy tắc tạo gói](../../custom/app-center/build.py) và [quy tắc hiển thị](../../custom/app-center/src/customos_policy.py). Tệp JSON gốc thuộc kho Git của Vietnam Linux Family.
- Preview 3 đóng gói 53 mục vào `customos-app-catalog`. Bản cài đọc `/usr/share/customos/app-center/catalog.json` qua liên kết `/usr/share/caramos-app-center/catalog.json`. Có 48 mục gốc và hai mục bổ sung được hiển thị, không chọn sẵn ứng dụng trong trình gợi ý. Ẩn một mục không gỡ ứng dụng đã cài hay chặn người dùng tự tải bên ngoài.
- Danh mục có thể duyệt ngoại tuyến. Các bản cài có thể cần mạng. Danh mục NOVIRA không tự đồng bộ khi sửa GitHub. Cần cập nhật gói và giá trị SHA-256 tương ứng của giao diện, kiểm thử rồi phân phối. Kho cập nhật danh mục ký số độc lập chưa hoạt động.
- Bảng lựa chọn và dữ liệu VNLF tải về nằm cục bộ trong thư mục bị Git bỏ qua. Phiếu không đẩy dữ liệu đi, không cập nhật hệ điều hành và không chạy lệnh cài đặt.

## Tạo lại bảng từ bản chụp

Từ gốc dự án đã lấy submodule, lưu bản chụp chỉ mục vào `artifacts/qa/catalog-review/index.json`. Chạy `python tools/customos/export-catalog-review.py --date 2026-12-13` với ngày chụp tương ứng. SHA-256 bản chụp trên là `054c369ddf4d46bd663ee774060cfea1158c239c9ce9acba288f06252fc6acae`. Lưu bản CSV đã điền bằng tên khác trước khi tạo lại phiếu trắng.
