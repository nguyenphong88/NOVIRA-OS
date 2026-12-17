# NOVIRA Preview 10 R2 trên máy ảo UEFI

Ngày 17/12/2026. Đây là bản thử nội bộ cho máy x86-64. Giữ nguyên ISO Preview 9 để đối chiếu. Chưa có kết quả trên máy thật.

## Bản thử R2 trên dev30

**Không chia sẻ ISO đầu tiên.** Phiên Live dùng lại mã máy trong ảnh hệ thống. Bản sao ban đầu trên phân vùng đích còn cùng mã khi Ubiquity đang chép tệp. Đây chưa phải kết quả sau khi khởi động hệ thống đã cài. Không ghi lại giá trị mã máy. Đã kiểm tra thư mục SSH của root và thư mục kết nối NetworkManager trong ảnh đầu, cả hai đều không có tệp.

R2 để trống /etc/machine-id trước khi nén, giữ liên kết D-Bus chuẩn và loại bỏ lịch sử tải của máy dựng cùng nội dung các nhật ký cài gói. Tham khảo [machine-id trên Ubuntu 24.04](https://manpages.ubuntu.com/manpages/noble/man5/machine-id.5.html). Bộ kiểm tra từ chối tệp chuyển hướng, tệp có liên kết cứng và hồ sơ cá nhân ngoài dự kiến. Đã chạy 3/3 bài trên Linux.

R2 dùng Bridge lab12.13 từ `327eb5b2867f210bb5da6f6b390f61b6125ae6f8`, SHA-256 gói `a1f49c554baddbd6ff3418f405668169ed5c5c0cc986accfda50cbff85143864`. Đã kiểm tra 83/83 bài trên VM dựng, so sánh nội dung gói với bản dựng từ mã nguồn, kiểm tra trình xử lý và hủy mở EXE/MSI trên lớp thử. Bộ nhận diện HTKK kiểm tra đường dẫn, kiến trúc và mã băm. Các kết quả thử ứng dụng dưới Wine 11.7 ở máy khác không áp dụng cho Wine 9 trong ISO.

Để tái hiện bản thử cần các đầu vào riêng đã duyệt trong máy dựng, bao gồm bộ ảnh UHD, gói Bridge chính xác và lớp thư viện Wine. Thư mục custom/windows-bridge ở nhánh ISO có cả công cụ của Preview 9. Không dùng gói dựng từ phiên bản cũ đó để thay thế gói được ghim cho R2.

### Kết quả R2

- `NOVIRA-0.1-preview10-r2-cinnamon-amd64.iso` — 4.812.855.296 byte, SHA-256 `460f678bdd9817dca682cc4e28d1b49fb3aa7965a867ff5b206254f8c47e4914`. Dựng bằng dev29-builder2. Kiểm tra lại ISO và squashfs ở chế độ chỉ đọc, cấu hình Live, initrd và các tệp trạng thái. Sau khi chép về, đã đối chiếu mã băm, nội dung Casper, danh sách gói và các mục khởi động.
- Đối chiếu [2.218 gói nhị phân](../upstream/novira-p10r2-packages.tsv) của /rofs với manifest. Cả tên và phiên bản đều khớp, gồm 1.240 cặp tên và phiên bản gói nguồn do dpkg khai báo. Đây là chỉ mục, chưa chứng minh mọi gói nguồn đều tải lại được.
- dev30 dùng QEMU TCG đa luồng, q35 không HPET, UEFI, hai CPU ảo, RAM 4 GiB, không NIC, ổ ảo độc lập 64 GiB NVR30INSTALL. Phiên Live tự vào Cinnamon, mở kho ứng dụng tiếng Việt, Casper kiểm tra dữ liệu đạt. Mã máy trong /rofs dài 0 byte và trong phiên Live dài 33 byte. Đã kiểm tra sáu liên kết của Bridge, cấu hình tắt máy, tên máy và trình quản lý thiết bị.
- Dịch vụ kiểm tra OTA cũ, bộ hẹn giờ và dịch vụ cập nhật lúc khởi động đều không hoạt động trên Live. systemd báo ConditionResult=no với các tệp chặn của NOVIRA. Không có card mạng nên không thể kết luận hoạt động mạng.
- GitHub giới hạn từng tệp dưới 2 GiB. Sau khi thử chia thẳng .iso.001, 7-Zip mở nội dung bên trong. Đã chuyển sang ba phần .7z.001–003. Giải nén phần .001 khi có đủ ba phần tạo đúng một ISO có SHA-256 như trên. Đã đối chiếu năm mã băm do GitHub trả về cho ba phần, mã nguồn Bridge và SHA256SUMS. Bản nháp số 486071266, chưa công bố.

### Cài đặt và hai lần khởi động từ ổ ảo

- Cài mới ngoại tuyến bằng Ubiquity ở chế độ tự động, giữ mặc định không chọn codec bổ sung. Trình cài đặt thoát với mã 0. Đĩa ảo có phân vùng EFI 512 MiB và phân vùng ext4 63,5 GiB. Tệp `/target/etc/machine-id` dài 0 byte trước lần khởi động đầu và `/etc/machine-id` dài 33 byte sau khi khởi động. Chưa thử nút Quay lại trong bước chọn ổ.
- Tắt Live bằng `systemctl poweroff`. Máy tự tắt, không phải nhấn Enter. Các mẫu QMP đến lúc ngắt kết nối không ghi nhận khay mở sớm hoặc lượt đọc thất bại. Vẫn cần thử nút Tắt máy trong Cinnamon và quay lại màn hình trên Dell Latitude 7480.
- Tháo ISO và giữ nguyên đĩa cùng bộ nhớ UEFI của máy ảo. Cả hai lần bật máy đều chọn mục `NOVIRA` qua `\EFI\novira\shimx64.efi` và tới màn hình đăng nhập. Lần đầu đã đăng nhập Cinnamon, mở App Center, Bridge và Quản lý thiết bị bằng tiếng Việt. Công cụ liệt kê 16 thiết bị ảo. Lần hai chỉ kiểm tra đến màn hình đăng nhập. Tên người dùng CustomOS QA do kịch bản thử đặt.
- `qa-dev24-installed.py --preview10` trả về 0. Đã xác nhận Wine 9.0 cả 32 và 64 bit, liên kết EXE/MSI, tám hình nền, bảng điều khiển và không thấy tên cũ trong các mục ứng dụng, tự khởi động được kiểm tra. `fcitx5-remote -n` trả về `lotus`. `dpkg --audit` và danh sách đơn vị systemd lỗi đều trống. Chưa kiểm tra nhập tiếng Việt trong từng ứng dụng hoặc cài và mở lại ứng dụng Windows trên R2.
- Nhật ký cục bộ đã lọc ở `artifacts/customos/novira-preview10-r2-meta/dev30-installed.json`. Xem thêm `artifacts/qa/p10/r2-shutdown.log`, `r2-login.png`, `r2-login2.png`, `r2-bridge.png` và `r2-drivers.png`. [Điều kiện công bố còn thiếu](../security/novira-release-review.md).

Lệnh chạy lại sau khi VM cũ tắt. Dùng `-Boot installed` thay `-Boot live` để tháo ISO và chỉ khởi động từ ổ đã cài.

```powershell
./tools/customos/start-customos-dev-qa.ps1 -Preview10QA -Firmware uefi -Boot live -IsoName NOVIRA-0.1-preview10-r2-cinnamon-amd64.iso -DiskName customos-dev30-install.qcow2 -SerialSocket -DisableHpet
```

## Đối chiếu bản đầu trên dev29

Các kết quả bên dưới thuộc ISO đầu tiên, không chuyển kết quả khởi động hoặc cài đặt sang R2.

### Những gì thay đổi

- Phiên Live dùng tên `novira`. GRUB và trình cài đặt nhận tên NOVIRA cho lần cài mới. Không đổi tên mục khởi động của máy đã cài trước đó.
- Khi tắt máy từ Live, Casper giữ bộ cài cho đến cuối quá trình tắt. Khi khởi động lại, vẫn cần chờ lời nhắc tháo bộ cài. Xem [phép thử trên Preview 9](novira-preview9-fixes.md).
- Start phân biệt các ứng dụng trùng tên và tránh diễn giải tên như `7-zip` thành phép tính. Trình quản lý thiết bị hiển thị thông tin phần cứng. Linux Mint Driver Manager vẫn đảm nhiệm việc cài trình điều khiển.
- Giữ Be Vietnam Pro kèm giấy phép OFL. Kho ứng dụng yêu cầu người dùng xác nhận điều khoản trước khi tải Microsoft Core Fonts. ISO không cài thêm gói phông Microsoft.
- Bridge lab12.12 thay lab12.4. Vẫn dùng Wine 9.0 cho cả 32 và 64 bit. Bản Wine 11.7 đang thử trên dev23 không đi kèm ISO. Các thử nghiệm Zalo, UltraViewer, HTKK, iTaxViewer và MISA cần ghi riêng phiên bản bộ cài, thư viện và chức năng chạy được.

### Nguồn dùng để dựng

Checkpoint `df43b53` trên nhánh ISO. Trích thư mục `custom` với kết thúc dòng LF. Gói Bridge lấy riêng từ nhánh độc lập tại `4de78589c3951db209af7da5155c71808180efca`, không gộp nhánh. Gói bàn giao dùng xz, dấu thời gian Unix 0. Gói đối chiếu dựng bằng dpkg-deb của Ubuntu dùng zstd và SOURCE_DATE_EPOCH=1797206400. Đã giải cả hai bằng dpkg-deb -R và đối chiếu đệ quy. Nội dung tệp, kể cả thông tin điều khiển, trùng nhau. SHA-256 dưới đây là của các gói **đưa vào ISO**.

| Gói | SHA-256 |
| --- | --- |
| novira-windows-bridge 0.1~lab12.12 | `a49b0de9d17ba36e8a1e43dbc11d65f12d111300dc0c9b9f656063d4e1c157c6` |
| novira-device-manager 0.1~lab1 | `df84f3c9690d0624f9c39a8fbdfa389771191ed1d00abf1b9c3f8da9877d9432` |

Đĩa dựng dùng lớp ghi riêng trên bản dựng cũ. Chỉ bỏ hai bản sao Preview 6 và 7 trong lớp ghi sau khi xác minh SHA-256. Giữ các bản lưu ban đầu. Dùng lại thư viện 32 bit và các gói đã kiểm tra của Preview 9. Đây là lần đóng gói lại từ cây hệ thống có sẵn.

### Kiểm tra trước khi đóng gói

Các bài cần GTK, dpkg, dconf, liên kết tệp và cây hệ thống Linux được chạy lại trong VM sau khi gặp lỗi trên Windows. Kết quả ở đây chỉ tính những lần chạy trên Linux, trừ kiểm tra JavaScript bằng Node.

| Nhóm | Kết quả |
| --- | --- |
| Mã nguồn Bridge độc lập | 81/81 |
| Mã Bridge và kiểm tra manifest trên nhánh ISO | 64/64 |
| Giao diện và Nemo | 36/36 |
| Kho ứng dụng | 40/40 |
| Trình quản lý thiết bị | 5/5 |
| Nhận diện NOVIRA | 73/73 |
| Trình cài và tắt Live | 32/32 sau khi bổ sung tệp casper-stop đúng mã băm vào bộ thử |
| Tìm kiếm và tên trùng trong Start | Đạt trên Node |
| EXE và MSI 7-Zip 26.06 trong GTK/Xvfb | Đúng trình xử lý, tên tệp, SHA-256, mặc định Hủy, hủy được và đổi lại liên kết. Không chạy tệp Windows ở bước này. |

Chạy `guest-p10.sh smoke` rồi `guest-p10.sh iso` trong hai không gian mount và mạng riêng của dev29-builder1. Bộ thử dùng lại `guest-p9-smoke.sh` nên dòng cuối vẫn mang tên PREVIEW9_HANDLERS_OK. Kiểm tra riêng phiên bản trong manifest. Có cảnh báo cryptsetup không xác định được thiết bị gốc overlay khi tạo initramfs như Preview 9. Chưa xác nhận cài đặt có mã hóa.

### Kiểm tra ảnh đã đóng gói

- Tệp `NOVIRA-0.1-preview10-cinnamon-amd64.iso`, 4.812.855.296 byte. SHA-256 do máy dựng tính và kiểm tra lại là `dba55fdc28932b1ee1da0659234ad213939f79deb436c9554983e749a7574764`.
- Máy dựng gắn ISO và squashfs chỉ đọc. Kiểm tra `guest-p10-media.sh` đạt, gồm đối chiếu tệp Bridge với gói gốc, mã quản lý thiết bị, tám hình nền, thiết lập Nemo, bảng thông báo và liên kết EXE/MSI.
- 2.218 gói. SHA-256 manifest `a35984f13d6fe96b887d9ceff85f8ff90755d3331feaeea4c06689170e8fd8ce`. So với Preview 9 chỉ thay phiên bản Bridge và thêm Device Manager. Giữ nguyên danh sách gỡ sau khi cài. Có cả mục khởi động BIOS và UEFI trong El Torito.
- Giống Preview 9, mksquashfs cảnh báo về thuộc tính system.posix_acl_access và system.posix_acl_default. Cần kiểm tra quyền trên hệ thống sau cài. xorriso cảnh báo về tên volume dài khi dùng Joliet.
- Nhật ký và manifest trên máy dựng được lưu cục bộ trong `artifacts/customos/novira-preview10-meta/`. Không đưa đĩa máy ảo, mật khẩu QA hoặc bộ cài thử nghiệm lên GitHub.

### Khởi động UEFI

SHA-256 bản chép về máy trùng với máy dựng. Trình kiểm tra đọc ISO trên máy, đối chiếu manifest, danh sách gỡ, mã kiểm tra của các tệp Casper và tham số GRUB/ISOLINUX. Hai lần dùng tăng tốc WHPX dừng trước Live với lỗi QEMU Failed to emulate MMIO access. Bỏ tùy chọn WHPX khỏi công cụ thử Preview 10. Dùng QEMU TCG, hai CPU ảo, 4 GiB RAM, UEFI, không có mạng và đĩa ảo 64 GiB độc lập có số nhận diện NVR29INSTALL.

Đã vào Cinnamon và App Center tiếng Việt, Casper báo kiểm tra thành công. Sau splash còn vài phút màn đen trước khi vào desktop trên TCG. Ubiquity chạy ở chế độ tự động trên ổ ảo trống, để nguyên tùy chọn codec ngoại tuyến.

Lệnh từ thư mục gốc trong PowerShell, chỉ dùng trên máy thử đã chuẩn bị sẵn công cụ và tệp kiểm tra. Không chạy khi dev29 đang hoạt động.

```powershell
./tools/customos/start-customos-dev-qa.ps1 -Preview10QA -Firmware uefi -Boot live -IsoName NOVIRA-0.1-preview10-cinnamon-amd64.iso -DiskName customos-dev29-install.qcow2 -SerialSocket -VirtualClock
```

## Cách ghi nhận lỗi trên máy thử

Ghi rõ máy, GPU, USB, chế độ khởi động và thời gian chờ trước khi màn hình thay đổi. Chỉ rút USB khi máy đã tắt hẳn hoặc có lời nhắc khởi động lại. Khi báo lỗi ứng dụng, phân biệt tải, cài, mở từ Start, mở từ Desktop, mở lại sau khi khởi động máy, nhập tiếng Việt và lưu tài liệu mẫu. Không dùng hồ sơ thuế, tài khoản hoặc dữ liệu khách hàng thật.
