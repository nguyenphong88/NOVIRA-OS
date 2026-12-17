# NOVIRA sau Preview 9 • dev28 • 17/12/2026

## Phạm vi

Ảnh gốc NOVIRA-0.1-preview9-cinnamon-amd64.iso giữ nguyên với SHA-256
`b268a66a46f48559aa4447e106538ef1c0032bac645ef8a702cddcacfeac90e9`.
QEMU TCG 2 vCPU, 4 GiB, không NIC, không đĩa cài. Chỉ phiên builder
dùng lớp ghi QCOW2 riêng trên đĩa dựng và SSH loopback. Các sửa đổi được nạp
vào RAM của phiên Live đã khởi động hoặc bản sao squashfs của đúng ISO trên.
Chưa thử khởi động từ đầu với các sửa đổi đã đóng gói. Chưa thử máy thật.

## Tắt nguồn Live

Các tệp bằng chứng dưới đây nằm tại artifacts/qa ngoài Git.

- Đối chứng UEFI dev28-control. Kiểm tra dữ liệu Live đạt. Tại giây 35,36
  trong log QMP, khay mở. Màn hình yêu cầu tháo đĩa và nhấn Enter. Sau Enter
  máy tắt được. Lỗi nặng dev27 không xảy ra trên mọi lần chạy.
- dev28-trial. Bản sửa đầu tiên chỉ áp dụng khi poweroff. Sau xử lý snapshot
  của Casper, giữ bộ cài đến khi tắt. Không cần Enter. QMP không thấy khay
  mở hoặc số lượt đọc lỗi tăng. Xem dev28-trial-off.log.
- dev28-diagnostic. Dùng vmlinuz, initrd và tham số chẩn đoán dev27. Tắt khi
  casper-md5check còn chạy. Đã tới Power down, không có lỗi đọc SQUASHFS
  nhưng cdrom.mount vẫn FAILED, loop0 bận. Lần này không kết luận MD5 đạt.
- dev28-ordering. Khi kiểm tra dữ liệu hoàn tất, thử cấu hình lại thứ tự
  tháo đĩa bằng generator trong /usr/lib/systemd/system-generators của lớp
  ghi Live. /run được gắn noexec, giữ nguyên chính sách đó. cdrom.mount
  trước khi sửa có Conflicts=umount.target dù Casper đã mask. Chỉ tạo
  mô tả tạm cho ISO9660 chỉ đọc đang gắn tại /cdrom có squashfs khớp.
  DefaultDependencies=no giữ bộ cài khi dừng dịch vụ. Đã thấy Power down,
  không có FAILED khi tháo đĩa. Cấu hình TCG và thời điểm tắt khác lần trước.
- dev28-usb. OVMF đọc ISO làm USB chỉ đọc NVR28USB, /dev/sda1, Casper
  báo pass. dev28-usb-ordering3.png xác nhận generator dùng đúng phân vùng.
  dev28-usb-off.log không có lượt đọc lỗi, QEMU thoát không cần Enter.
- dev28-restart. Casper vẫn hỏi tháo đĩa, mở khay và đi tới Restarting
  system khi nhấn Enter trên serial. FAILED khi systemd cố tháo /cdrom
  sau khi mở khay. Lần kế tiếp thử LazyUnmount=yes cho riêng điểm gắn này.
  Không áp dụng cho ổ dữ liệu, không ép rút thiết bị hoặc dừng dịch vụ bảo mật.

## Kiểm tra lại với LazyUnmount, lượt 3

- dev28-ordering3 đã kiểm tra MD5, nạp bản sửa, tắt trực tiếp và tới Power
  down. Không có lời nhắc Enter, lỗi tháo đĩa, đọc squashfs hay loop0 bận.
  Ghi 16 mẫu QMP có thay đổi trạng thái hoặc số byte đọc. Khay đóng suốt
  các mẫu quan sát, số lượt đọc thất bại bằng 0.
- dev28-restart3 khởi động lại khi tác vụ kiểm tra MD5 còn đang chạy. Không
  chấm MD5 cho lượt này. 19 mẫu QMP, có mở khay sau lời nhắc, unmount báo
  OK. Sau Enter, Casper kết thúc, hệ thống tới Restarting system và QEMU
  thoát theo -no-reboot. Không thấy lỗi đọc hoặc tháo đĩa ở phần log này.
- Hai phiên trên nạp thẳng kernel với TCG đa luồng. Xem các tệp .log và
  -off.log tương ứng. Các kết quả chỉ áp dụng cho đúng đường thử đã nêu.
- dev28-usb3 khởi động bằng OVMF từ USB giả lập chỉ đọc, vào Cinnamon.
  dev28-usb-v3ready.png xác nhận MD5 pass, /dev/sda1, LazyUnmount=yes.
  Gọi systemctl poweroff từ Terminal. Máy tự tắt, QMP ghi 11 mẫu không mở
  khay, không tăng lượt đọc lỗi. Chỉ có log QMP cho lúc tắt, không kiểm tra
  serial ở lượt USB. dev28-usb3-off-016.png còn hiện thông báo trên console
  của caram@caram do dùng ISO gốc và lệnh terminal. Không kết luận Plymouth
  đã liền mạch từ nút Tắt máy của Cinnamon. Khoảng chụp 8 giây không thể
  xác nhận hết nháy hình. Phải quay lại trên laptop bằng ISO mới.

## Start và ứng dụng

- Nạp lại Cinnamenu trên Live. Ảnh dev28-search7e.png không còn kết quả
  Calculator NaN cho 7-zip. Ảnh dev28-math.png cho 2+3*4 = 14. Phiên Live
  này không cài 7-Zip. Việc đánh số các lối tắt Bridge trùng tên chỉ thử
  trong Node, chưa xác nhận lại bằng hai bản EXE và MSI thật trên Start.
- Trên USB ảo chạy riêng InstallView đã sửa, dùng đối tượng phông thử và
  chặn HelperRun. Hộp thoại Việt và Anh cùng liên kết tới
  [EULA](https://corefonts.sourceforge.net/eula.htm). Bấm Hủy ở cả hai.
  Ảnh dev28-usb-font2.png, dev28-usb-font-en2.png, dev28-usb-preoff.png.
  Chưa thử tải, cài hoặc gỡ phông có bản quyền. Không đóng gói phông Microsoft.
  Kiểm tra đủ 20 TTF của Be Vietnam Pro trước khi thêm
  [OFL của tác giả](https://github.com/bettergui/BeVietnamPro/blob/master/OFL.txt).
- Trong namespace mount và mạng riêng của builder, thử từng bước trên bản sao
  Preview 9. Hiệu chỉnh chính sách phông hai lần lần lượt đổi 4 và 0 tệp.
  Kiểm tra cú pháp recipe, hai applet và casper-stop. systemd-analyze verify
  kiểm tra unit đánh dấu tắt nguồn và casper.service. Kết quả này có trước
  việc thêm generator. Đã cài, cài lại cùng phiên bản và gỡ
  novira-device-manager 0.1~lab1 với dpkg --no-triggers. SHA-256 gói
  `df84f3c9690d0624f9c39a8fbdfa389771191ed1d00abf1b9c3f8da9877d9432`.
  Đối chiếu hai mô-đun Python và launcher. Sau gỡ, mintdrivers 1.8.7
  vẫn ở trạng thái install ok installed. Chưa thử nâng phiên bản, triggers,
  reboot giữ gói, cài driver hay thiết bị thật.

## Thử lại và hoàn tác

Trên Windows đã chạy 30 kiểm thử Python thành công, 19 kiểm thử khác của
App Center bỏ qua vì cần đường dẫn, quyền và DPKG của Linux. Bộ Node đạt.

Dùng Python trong môi trường dự án, node và QEMU đã kiểm tra. Dữ liệu thử
của một lượt không được ghi đè bằng lượt sau. Đĩa QA phụ có timestamp, phải
đối chiếu nội dung và cập nhật SHA trong qa-dev28.ps1 nếu tạo lại từ mã nguồn.
Các lệnh dưới đây chỉ dùng trên máy dựng thử đã cấu hình. Không chạy trial
trên máy người dùng.

```text
python -B custom/installer/tests/test_live_poweroff.py
python -B -m unittest discover -s custom/app-center/tests
python -B -m unittest discover -s custom/desktop/tests -p test_start_menu.py
node custom/desktop/tests/test_search.js
python -B tools/customos/qa-dev28-log.py ordering
python -B tools/customos/qa-dev28-log.py restart
python -B tools/customos/qa-dev28-log.py usb
```

Dùng qa-dev28.ps1 -Mode ordering, restart hoặc usb với -Round mới. Chỉ chạy
một VM trên mỗi cổng. Sau khi xác minh đúng Live, gắn CD QA chỉ đọc tại /mnt
(sr1 với CD boot, sr0 với USB boot), chạy python3 /mnt/trial.py hoặc
trial_usb.py bằng sudo trong guest rồi tháo /mnt. Kiểm tra log DEV28 READY,
trạng thái cdrom.mount, và theo dõi qa-dev28-watch.py với --round tương ứng
trước khi tắt. Lưu stdout làm dev28-MODEN-off.log rồi dùng qa-dev28-log.py
cùng mode và số lượt. Restart dùng -no-reboot để QEMU dừng ở lần reset đầu.
Đó không phải kiểm thử boot sau cài. Giữ riêng kiểm tra khởi động ISO, cài
vào đĩa trắng, boot lại, máy thật và kiểm tra bảo mật trước khi phát hành.

Nếu có hồi quy, quay lại nguồn trước đợt sửa và dựng lại trên bản sao sạch.
Không sửa trực tiếp đĩa người dùng, NVRAM hoặc cấu hình đã cài. Nhật ký
dev28 vẫn ghi lỗi /dev/null lúc Casper tạo người dùng trước khi nạp bản sửa.
Cần điều tra riêng thời gian màn đen trên TCG và nháy màn hình trên Latitude.
