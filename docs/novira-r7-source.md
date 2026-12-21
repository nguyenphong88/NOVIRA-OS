# NOVIRA Preview 10 R7 và Zalo Field 3

R7 đã cài và khởi động từ ổ đĩa trên hai máy ảo BIOS và UEFI. Bản cập nhật mã nguồn này có các thay đổi cho Win+S, Print Screen, nhấp đúp trong Cài đặt, tải Applet và xử lý nguồn PPA cũ. Cần thử lại trên máy thật, đặc biệt là bước khởi động lại sau khi cài bằng USB.

## Zalo PC 26.11.12

Field 3 là bản thử riêng sau R7. Mã nguồn Bridge dùng để đóng gói nằm trong [field3](../custom/windows-bridge/field3). Thư mục cha vẫn chứa phiên bản cũ của dự án. Không cài đồng thời hai bản. Trong App Center, mở **Ứng dụng Windows** để tải Zalo PC. Thẻ ứng dụng đọc phiên bản đã xác minh trên máy và so với danh mục cục bộ. Chưa cho chạy đè 26.11.11 vì bộ cài 26.11.12 có bước gỡ bản cũ.

Khi thử trên R7 Live ngoại tuyến, chữ có dấu hiện trực tiếp trong ô email trước dấu cách. Ctrl+Alt+S có thể gọi Flameshot để chọn vùng và Esc để hủy. Nút chụp riêng của Zalo vẫn lỗi. Chưa xác nhận đầy đủ bộ gõ trong chat, chất lượng gọi trên thiết bị thật hoặc hiệu năng trên máy 4 GB.

Sau khi cài, thoát hẳn bằng Ctrl+Q rồi mở từ lối tắt để chọn quyền theo phiên. Khi cấp mạng, chương trình có thể truy cập cả mạng nội bộ. Nếu bật ổ D, Zalo đọc được toàn bộ thư mục Tài liệu và ghi được thư mục con Zalo. Chỉ cấp quyền với dữ liệu thử. Quyền âm thanh có thể bao gồm cả thu âm hệ thống.

## Dựng gói thử từ mã nguồn

Dùng môi trường Linux cô lập, tài khoản thường và bản sao Git sạch có submodule App Center đúng phiên bản. Các lệnh sau chạy từ gốc kho, chỉ dựng gói. Máy đích cần nền NOVIRA R7 amd64, Cinnamon X11, Wine 11.7 của NOVIRA và các thành phần desktop đi kèm. Bộ cài Zalo và runtime không có trong mã nguồn này.

```sh
set -eu
out=$(mktemp -d)
mkdir "$out/bridge"
cp custom/windows-bridge/field3/*.py custom/windows-bridge/field3/build.sh "$out/bridge/"
bash "$out/bridge/build.sh"
install -Dm755 custom/app-center/inventory/appcenter_v1.py "$out/inventory/usr/bin/novira-bridge-inventory"
install -Dm644 custom/app-center/inventory/control "$out/inventory/DEBIAN/control"
dpkg-deb --root-owner-group --build "$out/inventory" "$out/novira-bridge-inventory.deb"
python3 -B custom/app-center/build_ui.py --upstream packages/caramos-app-center --output "$out/ui"
printf '%s\n' "$out"
```

Các gói tự dựng có thể khác dấu thời gian và cách nén. Kho này không cung cấp bản ISO hoặc chứng nhận phát hành cho phần mềm bên thứ ba.
