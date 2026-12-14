# NOVIRA sau Preview 5 · 14/12/2026

Chưa có ISO Preview 6. Không nâng cấp trực tiếp máy người dùng. Các bước dưới đây chỉ là kiểm tra từng thành phần.

## Mục 2, 3, 4, 9, 10 và một phần 13

Builder Linux, nguồn 3d0dbc5, 24 kiểm thử desktop và 35 App Center đạt. Gói ở ~/p6-3d0dbc5/out và bản sao đã đối chiếu SHA-256 tại artifacts/qa/p6-3d0dbc5. Mã kiểm tra tools/customos/guest-p6-overlay-check.sh ghim cả ba SHA-256. Chạy trong builder bằng `sudo -n unshare --mount --net --propagation private bash guest-p6-overlay-check.sh` tại ~/p6-3d0dbc5. Chỉ dùng cây gốc đã kiểm tra, lớp ghi tmpfs riêng, không dùng ổ thật.

Nâng gói desktop 0.1.8~dev1, catalog 0.1.3~dev1, UI 0.1.5~dev1 bằng DPKG trên lớp tạm của Preview 5 thành công. DPKG audit không báo lỗi. Sau khi tháo lớp tạm, danh mục hình nền gốc còn nguyên.

- Cinnamon đọc cinnamon-background-properties thay vì chỉ mục GNOME trước đây. Đã đọc XML mới với tám tệp cục bộ tồn tại. Tên dự kiến trong bộ chọn là Novira. Đã thử cấu hình hai lần và khôi phục đủ sáu tệp trên bản sao riêng. Ẩn chỉ mục Caram, Audit, Phòng Máy, Help, Restore Look và CaramOS Update Center. Giữ mintupdate, mã gốc và giấy phép. Chưa loại backend Phòng Máy, chưa kiểm toán hết chuỗi CaramOS hay codec.
- Trình duyệt ứng dụng trả 44 mục, gồm 42/51 gốc và ArtCraft, Mister Download Manager. Zalo bên thứ ba và Teams for Linux bị ẩn. Dữ liệu quản lý vẫn còn. Chưa chạy GTK trong bản mới.
- Đã đọc lại click-policy double, enable-delete false, swap-trash-delete false và confirm-trash true trong chroot. Lưới 69/100 cho màn 0 qua sync_nemo.py trên bản sao skel, chạy hai lần. Chưa đo lại sau đăng nhập, chưa thử Shift+Delete, khôi phục từ thùng rác, NTFS, USB hoặc nhiều màn hình. Không ép thay đổi tài khoản cũ.

## Mục 11 và 12

Bridge 74e18f9, lab9 amd64. 20 kiểm thử Linux đạt. Dựng hai lần với SOURCE_DATE_EPOCH=1797206400 cho cùng SHA-256 dd0276786ba2af26bce1069461d6aaa09403b680120fbdb90e5b7857c17c525f. ZIP artifacts/customos/NOVIRA-Bridge-lab9-Preview5.zip có SHA-256 9142dcd0a9d21fbecad75fdfe42555df4d47fd0163df71b650740a8899cb31aa. Trên Linux đã giải nén lại, kiểm tra cú pháp, chạy bash preview5.sh --verify và xác nhận từ chối bản sao DEB bị sửa. Đĩa QA lab9 chỉ dùng nội bộ, không phân phối.

Trình cài thử đề nghị bật nhấp đúp trong phiên người dùng. Bộ dò lối tắt chỉ chọn một EXE khớp quy tắc, giữ xác nhận trước chạy. Chưa chạy lab9 trong Nemo, chưa xác nhận thư mục Zalo thực tế, chưa ẩn cửa sổ chuẩn bị Wine. [Dev11](novira-dev11.md) từng không mở được Zalo. Không dùng dữ liệu thật.

Nút tải ở [trang Zalo](https://zalo.me/pc) đi qua /download/zalo-pc. Khi yêu cầu bản Windows, máy chủ chuyển đến [ZaloSetup-26.11.12.exe](https://res-download-pc.zadn.vn/win/ZaloSetup-26.11.12.exe). HEAD với nhận diện Linux trên URL phiên bản trả HTTP 200 sau chuyển hướng, 213516168 byte. Bản lưu QA cùng kích thước có chữ ký Authenticode Valid, VNG GROUP JSC và SHA-256 dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8. Chưa tải lại toàn bộ trong NOVIRA. Đường dẫn có thể hết hạn. Không ghim máy chủ biên hoặc tự chạy EXE.

## Các mục mở

1. Chưa tái hiện trên VM. Đối chiếu đúng hai tệp của Preview 5. Phân biệt Quay lại từ trang chọn ổ phụ với Quay lại từ xác nhận ghi thay đổi. Nhánh thứ hai có UNDO của partman. Không ép bật nút hay bỏ kiểm tra dung lượng.
5. Nháy khi tắt Latitude 7480 chưa xác định nguyên nhân.
6–8. Biểu tượng ổ đĩa, menu chuột phải tệp và taskbar vẫn cần kiểm tra giao diện.
13. Chưa thay đổi codec. Cần rà giấy phép, gói, cơ chế cài và phụ thuộc.

## Kiểm tra bổ sung trên Preview 5 nguyên trạng

- Đã khởi động dev19 từ đĩa UEFI không gắn ISO, không mạng, 2 vCPU và 4096 MiB. Thấy Plymouth và màn đăng nhập trên nền Hạ Long. Bằng chứng trong artifacts/qa gồm dev19-disk-config.json, dev19-disk-uefi.log, dev19-disk-progress1.png và dev19-disk-progress5.png. Chưa đăng nhập vào Cinnamon, kiểm tra DNS sau cài hoặc thử nâng gói trong phiên người dùng.
- **FAILED** nhận diện EFI. Chạy `python -B tools/customos/qa-efi-identity.py artifacts/qa/dev19-disk-config.json artifacts/qa/dev19-disk-uefi.log` trả 1. Boot0004 dùng CaramOS và EFI/caramos/shimx64.efi. p4-dev19-bootcheck.log cho thấy GRUB_DISTRIBUTOR trong /etc/default/grub là CaramOS, menu đã hiện NOVIRA. dev14-postinstall.log trước đây ghi EFI/novira. Không tự sửa NVRAM. Ba bài kiểm tra bộ đọc log đạt.
- Mục 1 vẫn mở. `python -B tools/customos/qa-p5-partman-back.py` chạy ba kiểm tra logic đạt với hai bản sao mã trình cài từ builder đã đối chiếu SHA-256 trên cây Preview 5. Dùng đối tượng mô phỏng GTK và đĩa. Khi chỉ có một ổ và cài sạch không mã hóa, có thể đi thẳng tới xác nhận. Quay lại từ xác nhận yêu cầu UNDO. Với nhiều ổ, quay lại từ trang chọn ổ bật lại nút và cho đổi phương án. Chưa tái hiện sự kiện GTK, trạng thái debconf hoặc hành vi trên ổ có Windows. Tiếp theo thử từng nhánh trên đĩa ảo dùng riêng có bố cục tương ứng, dừng trước khi ghi đĩa.

Trước khi tích hợp cần kiểm tra tài khoản mới, tài khoản có tùy chỉnh và nâng cấp. Không dùng kết quả chroot thay cho kiểm thử Live, cài đặt, bảo mật hay phần cứng.
