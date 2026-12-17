# NOVIRA sau Preview 9 · Nhận diện EFI và Live · 17/12/2026

## Nguyên nhân và phạm vi

Trên Preview 9, mục GRUB đã có tên NOVIRA nhờ 90-customos-branding.cfg. Tuy nhiên,
cả /etc/default/grub và /etc/default/grub.d/50_linuxmint.cfg vẫn gán
GRUB_DISTRIBUTOR="CaramOS". Bản cài dev25 có EFI/caramos, tên CaramOS trong
BOOTX64.CSV và mục firmware tương ứng. Nhật ký Ubiquity cho thấy grub-install
chạy không kèm tham số đặt tên. Thử nghiệm dưới đây thay cả hai đầu vào.
Chưa cô lập xem tệp nào quyết định tên khi hai tệp khác nhau.

- Sau khi đã đặt nhận diện runtime, stage_efi.py sửa mặc định cho bản cài mới,
  banner issue.net, hostname mẫu trong Live và bỏ logo ASCII CaramOS trong
  wrapper neofetch. Giữ /usr/bin/neofetch và đối số do người dùng chọn.
- apply_boot.py chỉ đổi cặp username và hostname khi có --novira-live. Đã đọc
  mã Casper trong initrd Preview 9 và kiểm tra hai tham số này ghi đè mặc định.
  Không đổi tên tài khoản hoặc hostname đã cài. Không đổi UUID, kernel, initrd,
  phương thức cài đặt hay đường dẫn của USB khởi động.
- stage_mint_ui.py khôi phục đúng nội dung của 9 tệp Python và GTK thuộc
  mintSources, mintUpdate, mintdrivers, mintchat và mintwelcome. Đã đối chiếu
  với danh mục dpkg trong ảnh rồi cố định SHA-256 của kết quả. Tên máy chủ
  gương, nguồn cập nhật và cộng đồng thuộc Linux Mint. Không thay nguồn APT,
  khóa, dịch vụ hay điều kiện xác thực. Trợ giúp NOVIRA vẫn mở tài liệu cục bộ.
- Giữ ID=caramos, DISTRIB_ID=CaramOS, tên gói, tên tệp nội bộ, ghi công và
  bản sao upstream. Một số bản dịch mintwelcome.mo, slide HTML cũ ngoài
  index.html đang dùng và tài nguyên logo của upstream vẫn nằm trong ảnh.
  Mục Trợ giúp đã trỏ sang tài liệu NOVIRA, autostart mintwelcome bị ẩn và
  index.html trỏ tới slideshow NOVIRA. Chưa kiểm thử mọi đường dẫn mở thủ công
  hoặc bản dịch. Không dùng tìm và thay trên toàn hệ thống.

## Bằng chứng dev27

ISO đối chiếu là [Preview 9](novira-preview9.md), SHA-256
b268a66a46f48559aa4447e106538ef1c0032bac645ef8a702cddcacfeac90e9.
QEMU TCG x86-64, 2 vCPU, RAM 4096 MiB. Các đường dẫn bằng chứng dưới đây nằm
trong artifacts/qa, lưu cục bộ. Không phát hành đĩa, ảnh thử hoặc log.

| Hạng mục | Kết quả đã quan sát |
| --- | --- |
| Cấu hình Live | Trên lớp ghi tạm của squashfs, 5 thay đổi, kiểm tra lại còn 0. So sánh ngược đúng từng byte 3 mục GRUB và 3 mục ISOLINUX sau khi hoàn nguyên cặp tham số. grub-script-check thành công. Không còn chuỗi caram trong các tệp cfg, txt, conf và lst đã kiểm tra dưới boot/grub và isolinux sau phép thay. |
| Nhãn công cụ Mint | 9 tệp khôi phục trên cả bản sao Live và bản đã cài. Biên dịch Python, đọc XML và thử chạy lại không tạo khác biệt. Chưa thao tác cập nhật hoặc thử từng cửa sổ. |
| Terminal | Chạy neofetch --stdout bằng UID không đặc quyền trong chroot của bản sao, thấy OS: NOVIRA 0.1 Preview x86_64. Banner issue.net là NOVIRA 0.1 Preview. |
| Cài lại GRUB | Chuyển thư mục EFI cũ ra ngoài EFI trên lớp ghi thử nghiệm. Chạy grub-install --force --target x86_64-efi /dev/vdb trong chroot của bản sao. So khớp shim, grub, mm và grub.cfg với bản cũ. CSV dự phòng ghi NOVIRA. Chạy lặp vẫn chỉ một mục NOVIRA, đứng đầu BootOrder. update-grub sinh NOVIRA GNU/Linux. Xem dev27-rehearsal.log. |
| Khởi động lại | OVMF riêng, chỉ gắn đĩa dev27, không ISO, không nạp thẳng kernel. Boot0004 "NOVIRA" chạy \EFI\novira\shimx64.efi. Đã thấy Plymouth và màn hình đăng nhập. CustomOS QA là tên tài khoản thử đã đặt trên dev25. Xem dev27-boot.json, dev27-boot.log, dev27-boot1.png và dev27-boot3.png. |
| Casper Live thử riêng | Dùng kernel và initrd Preview 9 với hai tham số mới. Sau giai đoạn màn đen dài trên TCG, tự vào Cinnamon, App Center hiện tiếng Việt, mở Terminal thấy novira@novira. Không chuyển TTY hay thay tiến trình Cinnamon. Xem dev27-live.json, dev27-live.log, dev27-live5.png và dev27-desktop.png. |

Trong lần thử Live, lúc Casper thêm tài khoản có lỗi mở /dev/null khi chạy
dbus-daemon, giống baseline-bios-serial.log dòng 531. Dịch vụ D-Bus hệ thống
sau đó khởi động thành công. Chưa xác định nguyên nhân màn đen. Khoảng 10 phút
từ lúc mở QEMU tới khi quan sát được giao diện là thời gian trên máy giả lập
TCG có icount, không dùng làm benchmark. Không kết luận đã sửa lỗi ổn định Live.
Máy thử này vẫn dùng squashfs Preview 9 gốc, chỉ kiểm chứng thay đổi tham số
Casper. Không dùng ảnh chụp Live này làm bằng chứng cho giao diện Mint đã sửa.

**FAILED khi thoát Live thử riêng.** Sau lời nhắc tháo đĩa, console ghi
I/O error dev sr0 và loop0, SQUASHFS không đọc được trang, rồi Failed
unmounting cdrom.mount. Bằng chứng dev27-exit4.png và dev27-exit5.png.
Phần cuối được quan sát qua bộ đệm nối tiếp QEMU sau khi chuyển đầu ra khỏi
dev27-live.log. Lần thử này nạp thẳng kernel với console nối tiếp và dùng CD
ảo Preview 9 chỉ đọc. Sau hơn hai phút máy ảo vẫn chưa tự thoát. Đã xác nhận
lại qua QMP máy novira-casper-dev27 chỉ có ổ CD tháo rời, không có đĩa ghi
rồi kết thúc bằng QMP quit. Không tính là tắt nguồn thành công.
Chưa suy ra nguyên nhân trên USB thật hoặc máy Latitude.
Kiểm tra lại khi thoát từ menu UEFI tiêu chuẩn trên ISO tiếp theo, ghi lại
thứ tự dừng dịch vụ, tháo squashfs, eject CD và tắt nguồn.

Đã chạy 7 kiểm thử trong test_efi.py và 3 trong test_efi_identity.py, tất cả
đều đạt. Đã chạy bộ đọc nhật ký với dev27-boot.json và dev27-boot.log, cả
label_matches và loader_matches đều đúng.

## Quy trình kiểm tra lại

1. Chạy các lệnh sau ở thư mục dự án. Hai bộ unit test dùng dữ liệu thử.
   Lệnh thứ ba cần nhật ký OVMF thật và cấu hình cùng lần khởi động.

   ```text
   python -B custom/branding/tests/test_efi.py
   python -B tools/customos/test_efi_identity.py
   python -B tools/customos/qa-efi-identity.py artifacts/qa/dev27-boot.json artifacts/qa/dev27-boot.log
   ```

2. Để dựng lại môi trường thử riêng, tools/customos/qa-dev27.ps1 -Mode stage
   yêu cầu đĩa cơ sở đã tắt, đúng ảnh dev25 và chưa có các tệp dev27. Giữ
   nguyên bản thử cũ khi còn cần làm bằng chứng. Dùng tên mới cho lần thử khác.
   Trong guest builder, đặt brand.json, generate.py, apply_boot.py, stage_efi.py,
   stage_mint_ui.py và guest-dev27-efi.sh vào /home/builder/dev27. Chỉ ở VM
   có hai lớp ghi tạm và OVMF riêng, chạy lệnh unshare ghi đầu script.
   Script xác nhận serial, UUID và nhãn. Không chạy lệnh cài GRUB trên host.
   Tắt builder bình thường rồi chạy -Mode boot để chỉ gắn bản sao đã cài.
3. Chế độ -Mode live dùng prepare-customos-boot.py --iso-name
   NOVIRA-0.1-preview9-cinnamon-amd64.iso trước. Chỉ thử riêng tham số Casper
   bằng kernel và initrd lấy từ ISO đã xác minh. Không mạng, không đĩa cài đặt.
4. Trên ảnh mới, chạy python3 custom/branding/check_media.py ISO_TREE ROOTFS
   với hai thư mục đã mở chỉ đọc. Chạy lại Ubiquity từ ISO mới vào đĩa trắng
   riêng rồi kiểm tra đường dẫn bằng qa-efi-identity.py trên log mới.

## Giới hạn và hoàn tác

Chưa dựng ISO mới trong đợt sửa này. Cài mới từ đầu, Secure Boot, máy hai hệ
điều hành, đường dự phòng khi mất biến firmware, nâng cấp GRUB và máy thật
đều chưa thử với thay đổi này. Tạm bỏ os-prober trong namespace của lần thử
để không thêm đĩa builder vào menu. Không thay chính sách đó trong ISO.
Không dùng kết quả dev27 thay cho kiểm thử bản phát hành.

Nếu dừng dựng ảnh, bỏ lớp ghi tạm sau khi đã tháo các điểm gắn, giữ bản sao
cấu hình boot và quay lại đầu vào đã xác minh. Không thay NVRAM, xóa mục EFI
hoặc di chuyển thư mục EFI trên máy người dùng. Nâng cấp từ bản đã cài cần
một quy trình riêng có bản sao ESP và đường khởi động dự phòng.
