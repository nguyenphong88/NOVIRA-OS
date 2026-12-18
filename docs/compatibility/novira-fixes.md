# NOV-001 · PPA kế thừa ở bước finish-install

**Còn chặn phát hành.** Đã đối chiếu dòng lúc 13:14:48 ngày 18/12 trong
[log UEFI dev32 được dẫn tại đây](../security/novira-release-review.md).
Trình cài đặt thử lấy noble InRelease. VM không có NIC, DNS thất bại.
Không có bằng chứng truyền dữ liệu cá nhân hay bằng chứng lỗi chỉ xảy ra với UEFI.

## Đường đưa nguồn vào ảnh tại 16bf1a7

1. Trong [customize.sh](../../scripts/customize.sh#L52), overlay chạy trước
   bước OTA ở dòng 71. Không tìm thấy khai báo PPA này trong overlay.
   [Bootstrap](../../scripts/ota_bootstrap.sh#L72) cài hai deb cục bộ rồi chạy migration.
2. [debian/install](../../packages/caramos-ota/debian/install#L31) của caramos-ota
   đóng gói [nguồn đang bật](../../packages/caramos-ota/etc/apt/sources.list.d/caramos-ppa.sources)
   cho noble/main với keyring riêng. [Chính sách hiện tại](../../custom/update-isolation/build.py#L44)
   ghim caramos-ota và caramos-app-center ở -1. APT vẫn đọc nguồn khi làm mới
   chỉ mục, kể cả khi CLI và timer OTA bị chặn. Không cần giả định OTA đã chạy lúc cài.
3. Trong caramos_ota, repo.py kiểm tra sự hiện diện của PPA và apt.py có nhánh
   cập nhật riêng nguồn này khi nguồn khác lỗi. Cần kiểm tra lại cấu hình sau
   cài mới, nâng cấp, cài lại gói và chạy migration. Chưa thử hành vi conffile của dpkg.

## Điều kiện trước khi thay nguồn

[Migration khay bộ gõ](../../packages/caramos-ota/usr/lib/python3/dist-packages/caramos_ota_update/migrations/20261125090000_fcitx5_tray_shows_input_method/migration.py)
cần bản vá fcitx5. [Danh sách R2](../upstream/novira-p10r2-packages.tsv) có
fcitx5, fcitx5-data, fcitx5-modules, libfcitx5config6, libfcitx5core7 và
libfcitx5utils2 phiên bản 5.1.7-1build3+caramos1 cùng fastfetch 2.71.0-0caramos1.
[Lotus có kho riêng](../../config/hooks/live/0150-fcitx5-lotus.hook.chroot#L24).
R2 chỉ gợi ý nhóm cần kiểm tra. Chưa xác minh đầy đủ xuất xứ, phiên bản và
ứng viên cập nhật trên đúng R3 hoặc kho thay thế có chữ ký.

Điều phối cần đối chiếu manifest, dpkg-query và apt-cache policy từng kiến trúc
trên ảnh đích với chỉ mục đã xác thực. Thử cài lại và nâng cấp mô phỏng rồi
thử thật trên VM có snapshot. Kiểm tra phụ thuộc, bản vá bảo mật Mint/Ubuntu,
gõ Telex và biểu tượng Lotus sau đăng nhập. Giữ nguyên nguồn quản trị viên.
Chỉ chuyển nguồn do dự án sở hữu khi có đường cập nhật đã kiểm chứng cho mọi gói.

## Kiểm tra chỉ đọc

Chạy từ gốc mã nguồn trong môi trường thử cô lập.

```sh
python3 -B custom/apt-isolation/test_check.py -v
python3 -B custom/apt-isolation/check.py packages/caramos-ota
```

Lệnh thứ hai dự kiến trả 1 với nguồn kế thừa. Đề xuất điều phối chạy
`python3 -B custom/apt-isolation/check.py "$stage"` sau image_state.py,
trước nhánh smoke và step_repack trong tools/customos/guest-custom-repack.sh.
Kiểm tra lại trên cây giải nén từ ISO cuối và bản sao hệ đã cài sau từng lần nâng cấp.

- 1 phát hiện PPA đang bật. 2 thiếu dữ liệu hoặc không đọc được theo định dạng hỗ trợ.
  Cả hai đều cần dừng xét phát hành.
- 0 chỉ cho biết không khớp hai tên miền Launchpad tại sources.list và
  sources.list.d/*.{list,sources} chuẩn. Công cụ không mô phỏng toàn bộ APT,
  cấu hình Dir tùy biến, mirror, redirect hoặc nguồn tạm do trình cài sinh ra.
  Cần đối chiếu cấu hình APT thực tế và ghi nhận DNS/HTTP(S) trong mạng QA
  khi cài UEFI/BIOS, khởi động lại và cập nhật. Các bước này chưa chạy.

## NOV-001 · Cô lập có thể hoàn tác trên staging dev33

Log nối tiếp dev33 dòng 237 xác nhận tên caramos-ppa.sources, fcitx5-lotus.list
và official-package-repositories.list. Danh sách này chưa chứng minh hash của
tệp đã cài. [stage.py](../../custom/apt-isolation/stage.py) chỉ chấp nhận đúng
`etc/apt/sources.list.d/caramos-ppa.sources` từ blob Git của caramos-ota
tại 16bf1a7, SHA-256
`6e1fb316ac4129dbc55da4cdb2397f05dca00481d8eae95e4ec8cd3eed7e7af3`
(LF), hoặc chính blob đó với đúng một dòng `Enabled: no` và LF ở đầu.
Không chuẩn hóa CRLF, không di chuyển keyring và không xóa tệp do dpkg quản lý.

Điều phối chạy sau bước cài gói, migration và OTA cuối cùng, trước smoke và
step_repack. Dùng duy nhất cây build offline trong Linux cô lập, một tiến trình
ghi, không có mount con. Giữ kiểm tra VM, overlay và mount của script dựng.

```sh
set -e
stage="${WORK_DIR:?}/squashfs"
python3 -B custom/apt-isolation/stage.py apply "$stage"
python3 -B custom/apt-isolation/stage.py verify "$stage"
python3 -B custom/apt-isolation/check.py "$stage"
```

- Apply và restore cần đường dẫn tuyệt đối đã phân giải kết thúc bằng
  `build/customos/squashfs`, có tệp thường `build/customos/INTEGRATED`.
  Tệp nguồn phải là tệp thường một liên kết, trên Linux có mode 0644 và
  UID/GID trùng tiến trình dựng. Không chạy trên hệ đang dùng.
- Apply và verify yêu cầu còn nguồn khác đang bật, chặn PPA trùng và dữ liệu
  không đọc được. Apply so sánh SHA-256 từng tệp nguồn APT chuẩn còn lại
  trước và sau thay thế nguyên tử. Nếu hậu kiểm lỗi, công cụ thử hoàn tác
  khi đích vẫn đúng bytes vừa ghi. Khi gặp lỗi, dừng dựng và kiểm tra lại cây.
  Mã 0 là đạt bước được gọi, 2 là bị chặn. Chạy lại cùng trạng thái không ghi.
- Verify chỉ đọc, dùng được cả trên cây ISO giải nén có cùng quyền sở hữu.
  Để hoàn tác staging, chạy `python3 -B custom/apt-isolation/stage.py restore "$stage"`.
  Lệnh này khôi phục nguồn có PPA bật nên check.py phải trả 1 nếu các nguồn
  khác hợp lệ. Không dùng restore cho bản dự định phát hành.
- Chạy `python3 -B -m unittest discover -s custom/apt-isolation -v` trên fixture.
  Đã thử round trip, hard link, thay đổi lạ, tái xuất hiện và lỗi hậu kiểm.
  Không gọi apt hay dpkg trong fixture.

**Chưa đạt điều kiện phát hành.** Hash các tệp khác không xác nhận sẵn có
đủ kho Mint, Ubuntu, Lotus hay ứng viên thay thế. Cô lập có thể làm mất
đường cập nhật các bản vá riêng của PPA. Điều phối phải xác minh nguồn
thay thế, cache APT, hành vi conffile sau nâng cấp, OTA và lưu lượng cài đặt
trên đúng ảnh. Chưa chạy bước này trên VM, ISO hoặc phần cứng.

## NOV-003 · Thanh công cụ Nemo và menu nền Desktop

Đối chiếu [Nemo 6.6.3](https://github.com/linuxmint/nemo/tree/6.6.3/src)
và [nemo-python 6.6.0](https://github.com/linuxmint/nemo-extensions/blob/6.6.0/nemo-python/src/nemo-python-object.c).
Trong nemo-toolbar.c, Reload đã ở bên trái GtkStack chứa địa chỉ.
Mặc định show-reload-icon-toolbar là false. Override chỉ thay mặc định,
giữ lựa chọn dconf cá nhân. nemo-window.c gắn F5 với tín hiệu reload.
Menu nền chỉ phát tín hiệu đó cho NemoDesktopWindow.

nemo-window-menus.c truyền cửa sổ và thư mục hiện hành cho get_background_items
khi đổi vị trí hoặc tab. Extension tìm GtkToggleButton mang action Search,
thêm GtkSearchEntry phía phải và giữ nút tìm kiếm nâng cao. Enter mở trình
tìm kiếm gốc, chỉ chuyển chuỗi vào file_search_entry đang có focus và đợi
NemoQueryEditor kiểm tra mẫu trước khi kích hoạt. Khi trình gốc mở, ô nhanh
ẩn đi. Không tạo phím tắt, tiến trình tìm kiếm hay cấu hình màu riêng.
Đây là cấu trúc GTK nội bộ, cần đối chiếu lại khi nâng Nemo.

### Tích hợp dành cho điều phối

Đưa cả nemo_explorer.py và sync_nemo.py vào cây nguồn guest. Thêm
`--explorer` vào lệnh sync_nemo hiện có trong guest-custom-repack.sh.
Ví dụ dùng trong Linux cô lập với cây staging đã kiểm chứng.

```sh
python3 custom/desktop/sync_nemo.py --rootfs "$stage" --explorer
glib-compile-schemas --strict "$stage/usr/share/glib-2.0/schemas"
python3 custom/desktop/sync_nemo.py --rootfs "$stage" --verify-explorer
```

API riêng `stage_explorer(root, verify=False)` chỉ xử lý hai tệp bên dưới.
Chế độ verify đối chiếu nội dung, không xác minh cache schema đã biên dịch.
Nếu đóng gói bằng build.py thì dùng cùng nội dung và đường dẫn trong gói
desktop, kiểm tra trigger GLib sau cài. Chỉ chọn một bên sở hữu tệp.

- `usr/share/nemo-python/extensions/nemo_explorer.py`
- `usr/share/glib-2.0/schemas/99_novira_nemo.gschema.override`

Kiểm thử Python dùng mock và cây tạm. **Chưa thử GTK/VM/ISO**.
Điều phối cần kiểm tra giá trị mặc định qua gsettings với hồ sơ mới,
F5 và menu trên từng màn hình, thư mục thường, USB, mạng, vị trí ảo,
đổi tab, chia đôi, tên dài, Telex, mẫu sai, Ctrl+F và cửa sổ hẹp ở cả
hai ngôn ngữ và giao diện sáng/tối. Phạm vi tìm do Nemo quyết định.
Quay lui bằng cách dựng lại từ cây sạch không có hai tệp trên và tạo lại
cache schema. Không đặt lại dconf người dùng.
