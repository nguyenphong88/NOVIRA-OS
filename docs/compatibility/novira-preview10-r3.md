# Preview 10 R3 · thử nội bộ

Mục tiêu là kiểm tra lại bộ cài, các sửa đổi sau [phản hồi R2](novira-preview10-r2-feedback.md), tỷ lệ màn hình và nền đồ họa cho Zalo. Không dùng tài khoản thật. Bản GitHub vẫn là nháp, chưa hoàn tất [kiểm tra trước phát hành](../security/novira-release-review.md).

## Dựng và loại bản lỗi

Trên dev29, dùng lớp ghi riêng, khóa bộ dựng và cô lập mạng khi đóng gói. Lần đầu tạo ISO mã băm bắt đầu bằng `270b94bf`. Khi cài BIOS trên dev31, thông báo của sfdisk lọt vào luồng lệnh debconf ở bước cấu hình đích. Trình cài không tiến thêm. Không dùng bản này. Đã lưu riêng ISO, đĩa ảo và log trong `artifacts/qa/p10/rejected-270b94bf/`.

Checkpoint `546f7c2` chuyển đầu ra của hook đặt tên sang stderr. Bộ thử với đĩa giả có 6 ca đạt. Dùng bản gốc của hai tệp đã được chuyển sang đuôi `.customos-upstream` trong cây nền, tạo gói Live 0.1.7~dev1 vào `live7b/`. Giữ nguyên gói runtime. Sau khi đối chiếu các gói đã ghim, chạy `guest-p10.sh smoke r3`, `guest-p10.sh iso r3` rồi `guest-p10-media.sh r3` trong namespace riêng trên dev29. Log kiểm tra nội dung kết thúc bằng `MEDIA_CHECK_OK`.

## Ảnh thử ngày 18/12/2026

`NOVIRA-0.1-preview10-r3-cinnamon-amd64.iso` có 4.841.498.624 byte. SHA-256 trên máy dựng và sau khi chép về máy trùng nhau.

```text
d0cd80c40a7fdb7ee4a598ad3346f5069903ca199a31997309b8b5870f29133d
```

- Đối chiếu đủ 2.219 gói và danh sách gỡ khi cài. Log nằm ở `artifacts/customos/novira-preview10-r3-meta/`, ảnh màn hình ở `artifacts/qa/p10/r3-*.png`. Tệp kiểm tra metadata được tạo trước khi chạy VM nên giữ nguyên trạng thái lúc xuất.
- dev31 BIOS WHPX và dev32 UEFI TCG, mỗi máy 2 vCPU, 4 GiB, chỉ có loopback, đĩa mới 64 GiB. Cả hai vào Live, kiểm tra đĩa Live thành công, `qa-p10-live.sh` báo LIVE_CHECKS_OK. Menu UEFI không có OEM. Không đánh giá tốc độ máy thật từ thời gian TCG.
- dev31 cài tự động, bỏ qua codec cần mạng. Ubiquity thoát 0, phân vùng đích và hệ thống tệp ext4 đều có nhãn NOVIRA. Tệp machine-id dài 0 byte trước khởi động, 33 byte sau khởi động. Hai lần bật lại từ ổ ảo đã tháo ISO cài đặt đều tới màn hình đăng nhập. Lần đầu vào Cinnamon, App Center tự mở. `qa-dev24-installed.py --dev31` đạt, `dpkg --audit` không in lỗi.
- Trên Live dev31 và bản đã cài, ba unit OTA cũ có ActiveState=inactive và ConditionResult=no. APT vẫn khai báo PPA vietnamlinuxfamily/caram-os cho Lotus và các gói khác. Hai gói caramos-ota và caramos-app-center bị chặn bằng pin -1. Chưa đo lưu lượng thật và chưa xác minh hết các bản vá.

## Màn hình nhỏ

Applet nhóm cửa sổ từng đặt cứng chiều cao nút và nhân kích thước biểu tượng với hệ số giao diện. R3 lấy chiều cao thật của thanh, giới hạn biểu tượng theo đơn vị logic. Không áp dụng thay đổi này cho khay hệ thống hay thanh dọc. Trên máy dựng, chạy `python3 -B qa-panel-scale.py ../src/CustomOS/build/customos/squashfs custom/desktop`. Node chạy chính hàm của applet đã sửa với đầu vào mô phỏng, gồm 160 trường hợp thanh ngang và một lần kiểm tra thanh dọc. Kết quả đúng trong các trường hợp này. Phép thử không đo độ trễ hay tái hiện trình điều khiển Intel trên Latitude.

Nếu máy chậm, có thể giữ màn hình 100% và thử **Giao diện NOVIRA → Chỉ đổi cỡ chữ → 125%**. Các ứng dụng tự vẽ nội dung có thể dùng cỡ chữ riêng. Không cộng dồn hai mức 125% khi so sánh. Cần thử đổi qua lại khi có ứng dụng đang mở, thu nhỏ, ghim và sau khi đăng nhập lại.

Đã gọi Muffin trên dev31, mức 125% được liệt kê và áp dụng. Chiều cao thanh do Cinnamon báo là 80 pixel, năm biểu tượng ứng dụng 64×64. Khi về 100%, các số tương ứng là 40 và 32×32. Hai vòng liên tiếp đúng kích thước. Vòng thứ ba truy vấn bị timeout, khi kiểm tra lại đã ở 125%. **Lỗi hiển thị vẫn còn**. Với llvmpipe và đầu ra Virtual-1, 125% đổi vùng vẽ từ 1280×800 sang 2048×1280 và ảnh QMP đen, kể cả lúc đã đóng cửa sổ Zalo và mở Nemo. Zalo còn tiến trình nền. Khôi phục 100% hiện lại desktop nhưng đã quan sát cửa sổ Zalo trắng. Khi tắt tỷ lệ lẻ và chỉ đổi cỡ chữ thành 1,25, Nemo hiển thị được, vùng vẽ vẫn 1280×800, biểu tượng ứng dụng 32×32. Đã trả về mặc định. Xem `r3-31-zalo-125b.png`, `r3-31-zalo-100b.png`, `r3-31-nemo-text125.png`.

## Bridge

ISO dùng gói lab12.16 đã đối chiếu, giữ Wine 9 và bổ sung Mesa Vulkan i386 khớp amd64. Không đưa bộ cài Zalo, Wine Devel, kênh mạng QA hay cơ chế cập nhật thử vào ISO. Biên bản `f336885` của nhóm Bridge chỉ xác nhận QR trên Live P9 có mạng giới hạn. Biên bản `787dfc7` chỉ ghi nhận MISA đến bước thỏa thuận và thử cập nhật bằng dữ liệu mô phỏng. Các kết quả này không chứng minh Zalo, MISA hoặc cập nhật qua mạng hoạt động trên R3.

Trên dev31 sau cài đặt, dùng bản nguồn `tools/customos/bridge-qa/graphics32.c` tại `787dfc7` trên nhánh Bridge, biên dịch -m32 -DPROBE_VK. EGL 1.5, GL_READBACK_OK, VK_ENUM bits=32 rc=0 devices=1. Cảnh báo DRI3, bộ dựng hình llvmpipe. Không xác nhận tăng tốc GPU thật.

Đĩa QA riêng chỉ đọc chứa ZaloSetup-26.11.12.exe và WineHQ Devel 11.7. `qa-r3-zalo.py` chạy lần lượt prepare, fonts, gdi, install, inspect, launch. Dùng mã lab12.16 đã kiểm tra băm, thay runtime trong namespace cô lập, dùng phông mở, đặt renderer=gdi trực tiếp trong registry và bỏ cờ --disable-gpu riêng cho lần mở thử. Đã xác nhận cài, thoát hẳn, nhận đúng tệp x86 và chạy lại được tới trang đăng nhập tiếng Việt báo không có mạng. Xem `r3-31-b-zalo-reopen.png`. Chưa có mã QR hoạt động, đăng nhập, nhắn tin hoặc cập nhật. Đây là thử nghiệm riêng, không thay runtime hệ thống.
