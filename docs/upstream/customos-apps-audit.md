# CustomOS: audit App Center và ArtCraft

Ngày: 2026-12-09 (Asia/Saigon). Trạng thái: audit source/gói tải về; chưa cài hay chạy ứng dụng Linux. Không thay đổi upstream trước baseline.

## Nguồn và pin

| Thành phần | Nguồn | Bản đã kiểm tra |
|---|---|---|
| CaramOS App Center | https://github.com/VN-Linux-Family/CaramOS-app-center | submodule `2ff73bb661424c253ba75f758a4896db6b18abd5`, changelog `1.2.0` |
| ArtCraft Launcher | https://github.com/storytold/craft-launcher | release `v0.20.9`, commit `7d6f4558fc4e3098991646a452ab589f87cb3217` |
| GetCraft | https://github.com/mbirnbach/getcraft | archived 2026-10-10; README chỉ định ArtCraft là launcher chính thức kế nhiệm |

ArtCraft checkout audit nằm tại `artifacts/upstream-audit/craft-launcher`, detached tại tag trên. Gói và chứng cứ tải tại `artifacts/upstream-audit/artcraft-v0.20.9/`. Đây là dữ liệu audit cục bộ, không phải dependency được tích hợp vào ISO.

## CaramOS App Center

Đọc source thực tế: `README.md`, `debian/control`, `debian/changelog`, `Makefile`, `usr/share/caramos-app-center/catalog.json`, `protected.json`, `recipes/lib/common.sh`, `usr/lib/python3/dist-packages/caramos_app_center/helper_actions.py`, `updates.py`.

- Giấy phép GPL-3.0 (LICENSE). Giao diện Python, GTK4/libadwaita; web apps dùng GTK3/WebKitGTK. Không cần viết lại backend.
- 51 mục catalog: 17 Flatpak, 16 APT, 14 recipe, 3 web, 1 preinstalled. Tất cả bước hiện có `default: []`; không có suite văn phòng nào được chọn sẵn trong trình chọn. Điều này chưa chứng minh suite không nằm trong source ISO hoặc rootfs.
- Nhóm office hiện gồm ONLYOFFICE, CHITUP Office, WPS Office, LibreOffice. Phase 3 cần lược bỏ WPS/LibreOffice khỏi giao diện mặc định theo brief; không gỡ ứng dụng người dùng đã cài.
- Recipe là extension phù hợp cho ArtCraft DEB chính thức: root helper chỉ nhận ID catalog, recipe cố định trong gói; `detect.deb` có thể dùng `artcraft-launcher`. `install_deb` dùng APT để giải quyết phụ thuộc; `remove_packages` dùng apt-get remove. Phải giữ kiểm tra protected packages và mô phỏng phụ thuộc hiện có.
- Catalog không có backend GitHub-release tổng quát cho mọi recipe. `updates.py` tổng hợp APT, Flatpak và riêng Zalo. Một DEB tải trực tiếp không tự có nguồn APT cập nhật; cần thiết kế rõ nút cập nhật ArtCraft qua recipe tái cài gói đã xác minh hoặc Launcher self-update. Không tuyên bố App Center tự phát hiện bản ArtCraft mới chỉ bằng cách thêm catalog.
- App Center có bốn mục gợi ý/tìm/đã cài/cập nhật. README web cache cũ có mô tả khác; source cục bộ là căn cứ chính.
- OTA CaramOS tải và xác minh `latest.json.sig`, SHA256 rồi cài App Center mới hằng ngày. Fingerprint App Center trong README: `9326538C708A3A6533D98EAFCC6853D8DA2155B6`. Tùy biến catalog bên trong gói upstream sẽ bị bản cập nhật này ghi đè nếu không cô lập kênh/gói. Đây là điều kiện chặn release CustomOS, không phải lý do tắt cập nhật bảo mật Ubuntu/Mint.

## ArtCraft: xác minh gói chính thức

Release: https://github.com/storytold/craft-launcher/releases/tag/v0.20.9

Assets: https://github.com/storytold/craft-launcher/releases/expanded_assets/v0.20.9

Đã tải DEB từ release trên, SHA256SUMS.txt, SHA256SUMS.txt.asc và release-signing-key.asc; không chạy binary hay maintainer script.

| Kiểm tra | Kết quả |
|---|---|
| SHA256 DEB x86_64 | `e286e90bb27712c6897630bf9f29cc41e7d708d9965152f3ca8cb6353d606678`, khớp checksum xuất bản |
| Chữ ký checksum | GPG báo Good signature; keyring riêng dưới artifacts, không sửa keyring người dùng |
| Primary fingerprint | `2B76741B414AAD6CD33E631213A005C0B9D7C3ED` |
| Signing subkey | `568DC1F68F8FAECC797F3C7B006DAF6BB0EF334E` |
| Đối chiếu key | primary fingerprint khớp `crates/native/src/nightly_trust.rs` tại tag đã pin; key tải cùng release không tự tạo chuỗi tin cậy độc lập |
| DEB control thực tế | Package `artcraft-launcher`, Version `0.20.9-1`, Architecture `amd64`, Installed-Size `55155` KiB |
| Runtime | libc6 >= 2.35, libgcc-s1, xkbcommon/X11/Wayland/XCB/Xcursor/Xi, Vulkan hoặc EGL; khuyến nghị Mesa và desktop portal |
| Desktop entry | `usr/share/applications/ai.storyteller.artcraft-launcher.desktop`, Exec `artcraft-launcher` |
| Autostart/service trong DEB | không có file autostart hoặc systemd trong payload |

Control/data tar được đọc bằng Python, không giải nén vào hệ thống. Postinst/postrm chỉ cập nhật cache desktop/icon nếu công cụ có sẵn. Source packaging: `packaging/linux/nfpm.yaml`, `postinst.sh`, `ai.storyteller.artcraft-launcher.desktop`.

ArtCraft là Rust/egui/eframe native; không Electron. `Cargo.toml` tại tag yêu cầu Rust 1.95 (README nói 1.90 là thấp hơn source thực tế). Phát triển đang hoạt động nhưng README vẫn gắn early alpha. Giấy phép code MIT OR Apache-2.0; phải giữ notices và kiểm tra giấy phép từng Craft app trước khi phân phối kèm.

Tên/logo ArtCraft có giấy phép trademark riêng `docs/brand/LICENSE-brand.txt`; không được xem logo như asset MIT tự do để đưa vào nhận diện hoặc app-store listing sản phẩm khác. Tích hợp catalog nên dùng tên plain text và icon theme chung cho tới khi xác minh quyền dùng icon. Giữ nguyên launcher chính thức; không cần fork mỗi Craft app.

### Background và cập nhật

`crates/ui-egui/src/settings.rs` tại tag: `close_to_tray: true`, `check_every: Hour`, `auto_update: false`. Đóng cửa sổ có thể giữ tiến trình chạy trong tray. Không có autostart trong gói không đồng nghĩa đóng cửa sổ sẽ thoát.

Phase 3 cần xác minh cơ chế lưu cấu hình của shell rồi cấu hình `close_to_tray=false` cho user mới qua cơ chế được hỗ trợ, hoặc hướng dẫn cài đặt có lựa chọn rõ ràng. Không tự sửa source Launcher trước baseline. Kiểm thử đóng cửa sổ phải kiểm tra tiến trình thực tế và lần đăng nhập tiếp theo.

Launcher dùng gói chính thức của từng Craft app và checksum release; DEB/APT được ưu tiên trên Mint, với polkit khi cần. Launcher có self-update. Không tạo hai luồng tự cập nhật cạnh tranh hoặc tắt cập nhật mà không cung cấp đường cập nhật thay thế. Việc gỡ Launcher không được mặc nhiên đồng nghĩa xóa tài liệu hoặc mọi Craft app.

## Công việc sau baseline

1. Thử `make test` và build DEB App Center trong Linux, giữ mọi test bảo vệ package; chạy UI với fake helper trước install thật.
2. Thiết kế package/overlay CustomOS để lọc giao diện mặc định và thêm recipe ArtCraft đã pin version, URL, SHA256, signature identity; kiểm tra `dpkg-deb -f` trước cài để từ chối sai package/architecture/version.
3. Cô lập OTA App Center và package CustomOS; giữ cập nhật Ubuntu/Mint. Kiểm tra update không khôi phục catalog upstream hoặc ghi đè branding.
4. Trong VM baseline: cài/mở/update/remove Launcher; kiểm tra menu, shutdown/background, quyền, rollback, mạng lỗi và checksum sai.
5. Cài WordCraft, GridCraft, DeckCraft, PdfCraft, PhotoCraft bằng Launcher. Đo RAM/CPU, gõ Lotus, Vietnamese rendering, roundtrip DOCX/XLSX/PPTX trên bản sao tài liệu, PDF, in và associations. Không biến mọi app thành backend App Center riêng.

## Kết quả chưa được kiểm thử

Tất cả kiểm thử chạy Linux, GUI, Lotus, DOCX/XLSX/PPTX roundtrip, PDF export/print, MIME associations, cập nhật/gỡ thực tế và benchmark đều **NOT RUN**. Chưa có căn cứ công bố tương thích Microsoft Office. Không có thay đổi source App Center/ArtCraft, không push/publish, không ký dữ liệu thật.
