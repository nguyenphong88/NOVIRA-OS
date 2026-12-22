# Preview 10 R3 · thử nội bộ

Mục tiêu là kiểm tra lại bộ cài, các sửa đổi sau [phản hồi R2](novira-preview10-r2-feedback.md), tỷ lệ màn hình và nền đồ họa cho Zalo. Không dùng tài khoản thật. Bản GitHub vẫn là nháp, chưa hoàn tất [kiểm tra trước phát hành](../security/novira-release-review.md).

## Thử trên máy thật

1. Sao lưu dữ liệu trước khi thử. Kiểm tra mã SHA-256 của ISO theo bảng dưới. Dùng USB trống từ 8 GB, xác nhận đúng thiết bị trước khi ghi vì thao tác sẽ xóa nội dung USB.
2. Khởi động USB qua menu khởi động một lần, chọn **Start NOVIRA**. Thử ngoại tuyến trong Live trước. Không thay đổi phân vùng chứa dữ liệu. Nếu cần thử cài mới, chỉ chọn xóa đĩa trên ổ thử riêng đã sao lưu và đối chiếu đúng tên, dung lượng. Tháo USB theo thông báo rồi khởi động lại.
3. Giữ độ phân giải gốc và tỷ lệ màn hình 100%. Trong **Giao diện NOVIRA**, thử **Chỉ đổi cỡ chữ** ở 125%. So sánh biểu tượng khi mở, thu nhỏ và ghim ứng dụng. Tránh bật tỷ lệ lẻ khi đang làm việc trên tài liệu vì còn lỗi màn hình đen trên VM.
4. Mở WordCraft từ Start và thử một tài liệu trắng khi phông đã tải xong. Nếu thấy khung chữ nổi, ghi lại phiên bản, ngôn ngữ đăng nhập, bộ gõ, cỡ chữ và ứng dụng được mở từ đâu. Không gửi nội dung tài liệu thật.
5. Bridge mặc định chưa mở được Zalo ổn định. Không dùng thông tin đăng nhập thật. Chỉ thử EXE đã kiểm tra nguồn. Không dùng lệnh dừng Wine để xử lý khi đang có dữ liệu quan trọng.

## Dựng và loại bản lỗi

Trên dev29, dùng lớp ghi riêng, khóa bộ dựng và cô lập mạng khi đóng gói. Lần đầu tạo ISO mã băm bắt đầu bằng `270b94bf`. Khi cài BIOS trên dev31, thông báo của sfdisk lọt vào luồng lệnh debconf ở bước cấu hình đích. Trình cài không tiến thêm. Không dùng bản này. Khi chuẩn bị R5 đã dọn ISO lỗi và hai đĩa thử của nó. Nhật ký và mã băm vẫn ở `artifacts/qa/p10/rejected-270b94bf/`.

Checkpoint `546f7c2` chuyển đầu ra của hook đặt tên sang stderr. Bộ thử với đĩa giả có 6 ca đạt. Dùng bản gốc của hai tệp đã được chuyển sang đuôi `.customos-upstream` trong cây nền, tạo gói Live 0.1.7~dev1 vào `live7b/`. Giữ nguyên gói runtime. Sau khi đối chiếu các gói đã ghim, chạy `guest-p10.sh smoke r3`, `guest-p10.sh iso r3` rồi `guest-p10-media.sh r3` trong namespace riêng trên dev29. Log kiểm tra nội dung kết thúc bằng `MEDIA_CHECK_OK`.

## Ảnh thử ngày 18/12/2026

`NOVIRA-0.1-preview10-r3-cinnamon-amd64.iso` có 4.841.498.624 byte. SHA-256 trên máy dựng và sau khi chép về máy trùng nhau.

```text
d0cd80c40a7fdb7ee4a598ad3346f5069903ca199a31997309b8b5870f29133d
```

- Đối chiếu đủ 2.219 gói và danh sách gỡ khi cài. Log nằm ở `artifacts/customos/novira-preview10-r3-meta/`, ảnh màn hình ở `artifacts/qa/p10/r3-*.png`. Tệp kiểm tra metadata được tạo trước khi chạy VM nên giữ nguyên trạng thái lúc xuất.
- dev31 BIOS WHPX và dev32 UEFI TCG, mỗi máy 2 vCPU, 4 GiB, chỉ có loopback, đĩa mới 64 GiB. Cả hai vào Live, kiểm tra đĩa Live thành công, `qa-p10-live.sh` báo LIVE_CHECKS_OK. Menu UEFI không có OEM. Không đánh giá tốc độ máy thật từ thời gian TCG.
- dev31 cài tự động, bỏ qua codec cần mạng. Ubiquity thoát 0, phân vùng đích và hệ thống tệp ext4 đều có nhãn NOVIRA. Tệp machine-id dài 0 byte trước khởi động, 33 byte sau khởi động. Hai lần bật lại từ ổ ảo đã tháo ISO cài đặt đều tới màn hình đăng nhập. Lần đầu vào Cinnamon, App Center tự mở. `qa-dev24-installed.py --dev31` đạt, `dpkg --audit` không in lỗi.
- Trên Live dev31 và bản đã cài, ba unit OTA cũ có ActiveState=inactive và ConditionResult=no. APT vẫn khai báo PPA vietnamlinuxfamily/caram-os và có kho riêng cho Lotus. Hai gói caramos-ota và caramos-app-center bị chặn bằng pin -1. Chưa đo lưu lượng thật và chưa xác minh hết các bản vá.
- dev32 UEFI, đĩa thử NVR32INSTALL, cài ngoại tuyến. Ubiquity trả 0. vda1 là ESP, vda2 có nhãn phân vùng và nhãn ext4 NOVIRA. Trước khi tắt Live, /target/etc/machine-id dài 0 byte, grub.cfg dài 6.811 byte. Boot0004 mang tên NOVIRA, đứng đầu BootOrder và trỏ tới `\EFI\novira\shimx64.efi`. Sau lệnh tắt máy trong Live, QEMU thoát trước khi chụp được ảnh cuối. Chưa kiểm chứng thông báo tháo USB, nháy màn hình hoặc lỗi đọc thiết bị quang trên laptop.

Trên dev32, sau khi tắt Live, máy ảo đã khởi động từ đĩa với cả ISO và đĩa phụ đều tháo. Firmware nạp Boot0004. Đăng nhập được vào Cinnamon và thấy Kho ứng dụng. Có một thời điểm thanh tác vụ đã hiện nhưng nền còn đen, sau đó hình nền hiển thị. Máy thử đã tắt. Xem `r3-32-cold-uefi.png`, `r3-32-installed.png`, `r3-32-installed-desktop.png`.

## Màn hình nhỏ

Applet nhóm cửa sổ từng đặt cứng chiều cao nút và nhân kích thước biểu tượng với hệ số giao diện. R3 lấy chiều cao thật của thanh, giới hạn biểu tượng theo đơn vị logic. Không áp dụng thay đổi này cho khay hệ thống hay thanh dọc. Trên máy dựng, chạy `python3 -B qa-panel-scale.py ../src/CustomOS/build/customos/squashfs custom/desktop`. Node chạy chính hàm của applet đã sửa với đầu vào mô phỏng, gồm 160 trường hợp thanh ngang và một lần kiểm tra thanh dọc. Kết quả đúng trong các trường hợp này. Phép thử không đo độ trễ hay tái hiện trình điều khiển Intel trên Latitude.

Nếu máy chậm, có thể giữ màn hình 100% và thử **Giao diện NOVIRA → Chỉ đổi cỡ chữ → 125%**. Các ứng dụng tự vẽ nội dung có thể dùng cỡ chữ riêng. Không cộng dồn hai mức 125% khi so sánh. Cần thử đổi qua lại khi có ứng dụng đang mở, thu nhỏ, ghim và sau khi đăng nhập lại.

Đã gọi Muffin trên dev31, mức 125% được liệt kê và áp dụng. Chiều cao thanh do Cinnamon báo là 80 pixel, năm biểu tượng ứng dụng 64×64. Khi về 100%, các số tương ứng là 40 và 32×32. Hai vòng liên tiếp đúng kích thước. Vòng thứ ba truy vấn bị timeout, khi kiểm tra lại đã ở 125%. **Lỗi hiển thị vẫn còn**. Với llvmpipe và đầu ra Virtual-1, 125% đổi vùng vẽ từ 1280×800 sang 2048×1280 và ảnh QMP đen, kể cả lúc đã đóng cửa sổ Zalo và mở Nemo. Zalo còn tiến trình nền. Khôi phục 100% hiện lại desktop nhưng đã quan sát cửa sổ Zalo trắng. Khi tắt tỷ lệ lẻ và chỉ đổi cỡ chữ thành 1,25, Nemo hiển thị được, vùng vẽ vẫn 1280×800, biểu tượng ứng dụng 32×32. Đã trả về mặc định. Xem `r3-31-zalo-125b.png`, `r3-31-zalo-100b.png`, `r3-31-nemo-text125.png`.

Trong lần khởi động thứ hai, sau khi thoát WordCraft và xác nhận không còn wineserver64, thử lại 125% và thấy cùng lỗi QMP đen. Hạ về 100% khôi phục hiển thị. Đã đặt lại cỡ chữ và tắt cờ thử nghiệm của Muffin. Xem `r3-31-clean-125.png`, `r3-31-clean-100.png`. Chưa quy được nguyên nhân cho GPU thật hay Cinnamon.

## WordCraft 0.21.0

Cài gói đã đối chiếu ở [báo cáo XIM](wordcraft-xim.md) từ đĩa thử riêng trong dev31. Sau cài, dpkg không báo lỗi. Cả hai lần dùng Lotus, XIM nhập tại chỗ, màn hình 100%, cỡ chữ 125%. Mở bằng gtk-launch từ phiên serial có LANG=vi_VN, WordCraft báo `invalid chg range`. Chưa thấy “ăn” trước dấu cách. Khi tìm WordCraft từ Start, tiến trình có LANG=vi_VN.UTF-8. Chuỗi Telex `awn` hiện “ăn”, sau đó ` cowm awn uoongs` hiện đủ “ăn cơm ăn uống” trên dòng với từ cuối đang ghép dấu. Xem `r3-31-wc-cin1.png`, `r3-31-wc-cin2.png`. Đóng cả hai trang trắng thử và chọn Không lưu. Chưa đo độ trễ trên máy thật.

## Bridge

ISO dùng gói lab12.16 đã đối chiếu, giữ Wine 9 và bổ sung Mesa Vulkan i386 khớp amd64. Không đưa bộ cài Zalo, Wine Devel, kênh mạng QA hay cơ chế cập nhật thử vào ISO. Biên bản `f336885` của nhóm Bridge chỉ xác nhận QR trên Live P9 có mạng giới hạn. Biên bản `787dfc7` chỉ ghi nhận MISA đến bước thỏa thuận và thử cập nhật bằng dữ liệu mô phỏng. Các kết quả này không chứng minh Zalo, MISA hoặc cập nhật qua mạng hoạt động trên R3.

Trên dev31 sau cài đặt, dùng bản nguồn `tools/customos/bridge-qa/graphics32.c` tại `787dfc7` trên nhánh Bridge, biên dịch -m32 -DPROBE_VK. EGL 1.5, GL_READBACK_OK, VK_ENUM bits=32 rc=0 devices=1. Cảnh báo DRI3, bộ dựng hình llvmpipe. Không xác nhận tăng tốc GPU thật.

Đĩa QA riêng chỉ đọc chứa ZaloSetup-26.11.12.exe và WineHQ Devel 11.7. `qa-r3-zalo.py` chạy lần lượt prepare, fonts, gdi, install, inspect, launch. Dùng mã lab12.16 đã kiểm tra băm, thay runtime trong namespace cô lập, dùng phông mở, đặt renderer=gdi trực tiếp trong registry và bỏ cờ --disable-gpu riêng cho lần mở thử. Đã xác nhận cài, thoát hẳn, nhận đúng tệp x86 và chạy lại được tới trang đăng nhập tiếng Việt báo không có mạng. Xem `r3-31-b-zalo-reopen.png`. Chưa có mã QR hoạt động, đăng nhập, nhắn tin hoặc cập nhật. Đây là thử nghiệm riêng, không thay runtime hệ thống.

**Cấu hình mặc định của ISO · FAILED.** Sau khi bật máy lần hai, nhấp đúp trong Nemo, chọn Dùng phông Việt và cài, chọn tiếng Việt. Có tệp chính ở thư mục Zalo-26.11.12, nhưng CrBrowserMain ở trạng thái Z, CrGpuMain còn chạy, wineserver64 -w vẫn chờ. Không thấy trang đăng nhập. Trong VM trống, sau khi đối chiếu PID và namespace, thử dừng riêng tiến trình GPU còn sót, rồi wineserver64 của đúng phiên bị kẹt. Chỉ lúc đó Bridge mới tự tạo lối tắt Desktop và Start, tên Zalo và biểu tượng riêng. Nhấp đúp lối tắt Desktop, xác nhận mở, tái hiện lỗi tiến trình chính thoát. Đã dừng phiên thử này và gửi chi tiết cho nhóm Bridge. Không đưa thao tác cưỡng bức dừng vào sản phẩm. Xem `r3-31-stock-double.png`, `r3-31-stock-shortcut.png`, `r3-31-stock-shortcut-open.png`. Không thể tách riêng tác động của từng thay đổi giữa hai thử nghiệm.

### Đối chứng trên bản cài mới với lab12.18

Giữ riêng đĩa kết quả mặc định trong `artifacts/qa/p10/dev31-stock/`. Cài lại chính ISO trên một ổ ảo trống khác của dev31 BIOS WHPX. Ubiquity trả 0. Máy khởi động từ ổ cài với đĩa phụ chỉ đọc, không có card mạng. Kiểm tra bản gốc là lab12.16 trước khi đổi gói.

Lấy lab12.18 theo biên bản Bridge `4ed0f46`, SHA-256 `200d1da8da1020024a6973523cb59d0b4f61bf53975f971a9f534badd1b9f87e`. Công cụ `qa-r3-lab-media.py` tạo đĩa QA cục bộ. Trong máy ảo dùng `qa-r3-lab-stage.sh` kiểm tra băm, giải nén riêng WineHQ Devel 11.7 cho hai kiến trúc dưới /opt và cài gói Bridge thử. Wine hệ thống vẫn là 9.0. dpkg không báo lỗi. Hai công cụ chỉ dành cho máy thử. Cài một mình DEB không cung cấp bộ Wine 11.7.

Từ Nemo, nhấp đúp ZaloSetup 26.11.12, chọn phông Việt, xác nhận Wine 11.7 và GDI rồi chọn tiếng Việt. Đã thấy trang đăng nhập ngoại tuyến. Khi Zalo còn mở, chuyển về Bridge và chọn kiểm tra, tạo lối tắt. Cả hai tệp Start và Desktop có tên hiển thị Zalo và cùng SHA-256 `46072f1d996f23c5d4edb4a5c003ae9dc798c947e33f309a9e2ef1791ae0e1da`. Tệp tùy chọn .zalo117 có quyền 0600. Đóng cửa sổ Zalo bằng nút X, Wine thoát mà không phải dừng cưỡng bức trong lần này. Nhấp đúp lối tắt Desktop và xác nhận, thấy lại trang đăng nhập. Ctrl+Q thoát được. Xem `r3-31-lab-early.png` và `r3-31-lab-desk-open.png`.

### Mở lại sau khi tắt hẳn máy thử

WHPX kẹt trước đăng nhập ở các lần bật lại bản cài thứ hai, kể cả khi tắt HPET hoặc gắn đĩa WordCraft chỉ đọc. QMP vẫn phản hồi nhưng bộ đếm đọc ổ đĩa không tăng. Dùng TCG và tắt HPET, cùng ổ đĩa vào được Cinnamon khi đã tháo hết đĩa phụ. Mở từ Start, xác nhận đúng đường dẫn và phiên bản Wine. Biểu tượng Zalo xuất hiện trong khay, CrBrowserMain đổi PID từ 3060 sang 3413. Không thấy trang đăng nhập sau hơn 20 phút. App Center cũng từng báo không phản hồi rồi mở được khi chọn Chờ. Máy đang mô phỏng CPU, không dùng thời gian này để đánh giá phần cứng.

Thử lại WHPX sau khi tắt máy. Một vCPU vẫn kẹt. Khi dùng hai vCPU và thêm đầu ra serial cho một lần khởi động, nhân 6.14.0-37 dừng ở `check_timer` tại 0,008 giây, trước phiên người dùng. Log `artifacts/qa/novira-dev31-serial.log.20261218T114829.prior` ghi `IO-APIC + timer doesn't work!`. Không kết luận tất cả lần màn hình đen có cùng nguyên nhân. Lần tiếp theo, chỉ thêm `noapic console=tty0 console=ttyS0,115200` tại GRUB của máy ảo, vào được Cinnamon. Không thay GRUB trên đĩa, ISO hay máy thật.

**WHPX, hai vCPU, 4 GiB, đã tháo cả hai đĩa quang.** Tìm “zal” trong Start, chọn Zalo và xác nhận. Trang đăng nhập tiếng Việt xuất hiện với thông báo không có mạng. Thoát bằng Ctrl+Q. Nhấp đúp biểu tượng Zalo trên Desktop, xác nhận, thấy lại trang đăng nhập. Sau Ctrl+Q lần cuối, `nproc` trả 2, chỉ có lo và không còn tên tiến trình khớp Zalo, Wine, Bridge, CrBrowser hay CrRenderer. Tắt dev31 bình thường. Ảnh trong `artifacts/qa/p10/` có tiền tố `r3-31-lab-apic-`, gồm `start.png`, `start-reopened.png`, `desk-reopened.png`, `check.png`.

Kết quả giới hạn ở bản cài thử đã bổ sung runtime và lab12.18. Chưa kiểm tra đăng nhập thực, gửi tin, tự cập nhật hay giữ dữ liệu sau cập nhật. Không đưa cấu hình thử vào bản phân phối.

### Bàn giao sau khi dựng ISO

Đã đọc biên bản `2e7999e` và đối chiếu thay đổi từ `4ed0f46` của nhánh Bridge. Lab12.19 bổ sung lựa chọn cài riêng, chưa thử chế độ /S. Trên Preview 9 đã cài, nhóm Bridge báo mở được Zalo 26.11.12 sau khi bật lại và thấy hai mẫu QR liên tiếp qua kết nối QA giới hạn ba đích. Chưa đăng nhập. UltraViewer 6.6.133 cài được nhưng mở rồi thoát. iTaxViewer 2.9.3 hiển thị trang chào, hai tệp XML thử chưa mở được. MISA SME 2026 R8.1 còn thiếu phụ thuộc NCryptoki. Không áp các kết quả này cho R3.
