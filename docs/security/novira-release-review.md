# Kiểm tra bảo mật và dữ liệu trước phát hành

## Preview 10 R4 · 18/12/2026 · BLOCKED

Ảnh thử cục bộ [R4](../compatibility/novira-preview10-r4.md) có SHA-256 bắt đầu bằng `89a88ca7`. Đã đọc lại manifest từ ISO trên builder9, sau đó chạy qa-usn.py với python-debian 1.1.1 và cùng dữ liệu USN Noble đã đối chiếu băm ở R3. Báo cáo cục bộ `artifacts/qa/p10/r4-live-usn.json` có 2.221 gói. Có 269 gói khớp quy tắc mà không dưới ngưỡng. Có 1.600 gói không khớp quy tắc, gồm cả novira-login. Danh sách 352 gói cần đối chiếu bản vá giống hệt R3B. Mức cao nhất theo từng gói là High 19, Medium 312, Low 20, chưa rõ 1. Cần ưu tiên xem lại apt, accountsservice, WebKitGTK, kmod, login, passwd và rsync. Đây là đối chiếu phiên bản ngoại tuyến, chưa xác minh khả năng ảnh hưởng, nguồn từng gói hay bản vá backport.

Trên đĩa đã cài dev34, cùng bộ dữ liệu ngày 17/12 cho 2.115 gói trong `artifacts/qa/p10/r4-dev34-usn.json`. Có 1.495 gói chưa đối chiếu được, 269 gói khớp không dưới ngưỡng và 351 gói cần kiểm tra, trong đó 19 gói có cảnh báo High. Không cộng số gói Live và sau cài. Chưa thể kết luận số lỗ hổng thực sự.

Đã xác minh trạng thái tắt của PPA CaramOS trong squashfs. Trên dev34 sau khi khởi động từ ổ cài, `apt-get --print-uris update` liệt kê Ubuntu, Mint và Lotus, không có PPA CaramOS. Năm dịch vụ và bộ hẹn giờ OTA được kiểm tra có ActiveState=inactive và ConditionResult=no. Việc này không thay thế gói cũ, không kiểm tra được kết nối khi có mạng. Chưa duyệt kênh OTA, QR thật, Bridge, cập nhật hoặc dữ liệu người dùng. Chưa công bố ISO. Thử ngoại tuyến bằng tài khoản và tệp mẫu, không dùng thông tin đăng nhập thật hay thiết bị ký số.

### NOV-001 · Chỉ mục APT trong ảnh R4

Cây `custom/apt-isolation` của mã dựng 259416e và mốc 3e2d3c8 giống nhau (Git tree 232c2bb4). Đã chạy lại [đối chiếu hai danh sách gói](../compatibility/novira-fixes.md) ở mốc b311be9 với --require-r4. Có 106 mục chỉ có trong Live. Không có mục thêm hoặc đổi phiên bản trên ổ dev34.

Lúc dev35 chạy apt-setup, tệp nguồn trên Live và /target cùng SHA-256 `fd2755db349e9b16a803752836729c47863f9d392080c2f15061f36b80e5d4fb`. Cả hai cây vẫn có bốn tệp danh sách cũ trong /var/lib/apt/lists, gồm InRelease, Packages amd64, Packages i386 và Translation-en. Trên Live, gpgv kiểm tra InRelease bằng caramos-archive-keyring.gpg đi kèm, cho chữ ký hợp lệ với khóa `FE19170D8BF3174F9AFC3249CDAC57D9EB35115D`. SHA-256 của Packages amd64 khớp InRelease (`f59ef34a2ca1cc15e53d39b8254a53fd5f4cf090e02f0dd4967d8297bd498a9b`). Chưa đối chiếu độc lập mức tin cậy của khóa.

Sáu gói thuộc nguồn fcitx5 và gói fastfetch trùng tên và phiên bản với chỉ mục này. Không có tệp *caramos1*.deb trong cache archives của Live để khép kín đối chiếu. Không suy ra nguồn thực tế của gói hay việc APT còn sử dụng kho từ sự có mặt của danh sách cũ. Lượt dựng tiếp cần kiểm tra dọn riêng các chỉ mục này trong cây dựng sau khi lưu bằng chứng, rồi kiểm tra policy với cache sạch, nguồn thay thế và khả năng nâng cấp.

Sau khởi động nguội dev35 vẫn có bốn tệp cũ. Danh sách URI chỉ gồm Mint, Ubuntu, Ubuntu Security và Lotus. Với cache ngoại tuyến, apt-cache policy cho fcitx5 báo bản đã cài 5.1.7-1build3+caramos1 ở /var/lib/dpkg/status, bản Noble 5.1.7-1build3 thấp hơn. Fastfetch 2.71.0-0caramos1 chỉ có trong trạng thái đã cài. Cả hai ứng viên bằng bản đang có. Chưa có bằng chứng về ứng viên mới ở thời điểm kiểm tra trực tuyến.

### Thử trên bản sao các chỉ mục dev35 sau R4

Ngày 18/12, mã ea84060, tài khoản QA thường, dev35 không NIC. Đã đối chiếu SHA-256 tệp chuyển qua serial. Chạy qa-r4-apt.py trong thư mục tạm với bản sao 98 tệp chỉ mục thông thường ở cấp đầu và các nguồn, giữ chính sách ưu tiên thực tế của Mint. Không sao chép dữ liệu riêng, lock hoặc thư mục tải dở. Đầu ra chọn lọc ở `artifacts/qa/p10/apt-r4/dev35-verified.log`.

- Tách đúng bốn chỉ mục đã nêu. Kiểm tra 94 tệp còn lại, chạy lại không thay đổi, danh sách URI vẫn có Ubuntu, Ubuntu Security, Mint và Lotus. Khôi phục đủ 98 tệp khớp băm. Không sửa cache của hệ đã cài.
- Hai lượt đầu yêu cầu cả --no-download khi chưa có kho DEB trong máy nên mô phỏng trả 100. Lượt đầu còn thiếu đường dẫn preferences.d, đã thu hẹp cấu hình sang sourcelist và sourceparts. Lượt cuối dùng apt-get --simulate upgrade trên VM ngoại tuyến, trả 0, 404 tên gói được lên lịch và không có Remv. Không gói nào trong nhóm sáu gói fcitx5, fastfetch và Lotus được nâng trong phương án đó. Chưa giải quyết nguồn cập nhật của bảy gói mang phiên bản CaramOS.
- Đối chiếu 19 gói High bằng ngưỡng của từng binary từ báo cáo USN ngày 17/12. Không áp ngưỡng chung theo mã nguồn vì telnet và inetutils-telnet khác cách đánh số phiên bản. Công cụ kiểm tra InRelease qua gpgv và keyring Ubuntu của guest, chỉ xử lý nội dung đã xác thực. Kiểm tra SHA-256 và kích thước của bốn chỉ mục amd64 Noble Security ngày 09/12. **16/19** có bản trong chỉ mục đạt ngưỡng. login và passwd thiếu trong chỉ mục này, cũng không được lên lịch. rsync được lên lịch nhưng bản security trong cache chỉ tới 3.2.8-0ubuntu0.24.04.1, cần đối chiếu lại mức 3.2.8-0ubuntu0.24.04.2. Chưa tải, xác minh hay cài DEB. Không suy ra hệ đã được vá hoặc keyring và cache hiện thời là mới nhất.
- Đối chiếu bổ sung các thông báo Ubuntu cho [AccountsService](https://ubuntu.com/security/notices/USN-8580-1), [kmod](https://ubuntu.com/security/notices/USN-8226-1) và [Inetutils](https://ubuntu.com/security/notices/USN-8387-1). Với các nhóm khác vẫn cần đối chiếu nguồn hiện hành trước phát hành.

Tái lập với tên đích chưa tồn tại trên máy dựng. Sau đó chuyển tệp r4-high.txt cùng qa-r4-security.py, qa-r4-apt.py và ba tệp check.py, stage.py, cache.py từ custom/apt-isolation tới cùng thư mục tạm riêng của QA trên dev34 hoặc dev35 đã cài, không NIC. Chạy hai lệnh cuối trong thư mục đó.

    python -B tools/customos/qa-r4-security.py --prepare artifacts/qa/p10/r4-dev34-usn.json artifacts/qa/p10/apt-r4/r4-high.txt
    python3 -B qa-r4-security.py r4-high.txt
    python3 -B qa-r4-apt.py

Đường dựng nội bộ r5 dùng nhánh đĩa từ builder6, không dựa vào builder9. Sau khi tắt PPA, cache.py apply lưu bốn tệp và SHA256SUMS ở build/customos/novira-apt-dev35-backup ngoài squashfs. Bước verify chạy trước đóng gói và khi kiểm tra ảnh. Nếu cần quay lui cây dựng, chạy cache.py restore trước mọi thao tác phục hồi nguồn. Không bật PPA trên hệ người dùng. Chưa chạy thử trên overlay dựng ISO hoặc trên ISO mới. Cần làm mới chỉ mục trong môi trường kiểm soát, xác minh nguồn, mô phỏng lại, xác nhận snapshot dùng được trước khi nâng cấp, kiểm tra Telex, khay, khởi động lại và khôi phục.

## Preview 10 R3B · 18/12/2026 · BLOCKED

Chúng tôi kiểm tra [ảnh thử Bridge riêng](../compatibility/novira-preview10-r3b.md). SHA-256 bắt đầu bằng `08b2b59e`. Đối chiếu 2.220 gói với cùng dữ liệu USN như R3. Danh sách 352 gói dưới ngưỡng khớp hoàn toàn, trong đó có 19 gói mức High. 1.599 gói không khớp quy tắc. Không dùng số liệu này để chứng nhận Bridge, WineHQ hoặc ứng dụng tải sau. Tệp cục bộ `artifacts/qa/p10/r3b-live-usn.json`.

Phiên thử dev33 không có card mạng. Lab12.20 có lựa chọn riêng cho QR Zalo qua TLS 443 đến wpa.zaloapp.com, stc-chat.zdn.vn và qr-id.zaloapp.com. Giữ mặc định ngoại tuyến. Chưa xác nhận lưu lượng thật, thu hồi khi đang kết nối, cập nhật cùng tên miền, quyền truy cập trong phiên X11 hay tính an toàn của EXE. Không cấp quyền ký, tải tài liệu hoặc tự cập nhật. Kiểm tra lại đang dùng đúng runtime và nguồn cập nhật trước khi phân phối. Không xuất bản ảnh này.

## Preview 10 R3 · 18/12/2026 · BLOCKED

Chỉ thử nội bộ [R3 d0cd80c4](../compatibility/novira-preview10-r3.md). Dùng `tools/customos/qa-usn.py` và python-debian 1.1.1, đối chiếu băm wheel với PyPI. Dữ liệu [USN OVAL của Canonical](https://security-metadata.canonical.com/oval/com.ubuntu.noble.usn.oval.xml.bz2) tạo 2026-12-17T11:45:24, SHA-256 `20e1337c5f4478ec65b32a82375cf95e9fa30813519611ad45fdc9bb6727a341`. Lưu hai tệp `r3-live-usn.json` và `r3-installed-usn.json` ở `artifacts/qa/p10/`.

| Phạm vi | Số gói | Dưới ngưỡng phiên bản | Trong đó có cảnh báo High | Không khớp quy tắc |
| --- | ---: | ---: | ---: | ---: |
| Manifest Live R3 | 2.219 | 352 | 19 | 1.598 |
| dev31 sau khi cài thêm WordCraft | 2.114 | 351 | 19 | 1.494 |

**APT trên dev32 khi cài UEFI.** Lúc 13:14:48 ngày 18/12, bước finish-install thử lấy InRelease từ `https://ppa.launchpadcontent.net/vietnamlinuxfamily/caram-os/ubuntu` cho noble. Các tên miền Mint, Ubuntu, Launchpad và fcitx5-lotus.pages.dev đều không phân giải được trong máy ảo không có NIC. Xem bản ghi cục bộ `artifacts/qa/novira-dev32-serial.log.20261218T132249.prior` và [nguồn PPA kế thừa](../../packages/caramos-ota/etc/apt/sources.list.d/caramos-ppa.sources). Không suy ra đã gửi dữ liệu người dùng. Pin -1 của hai gói OTA và App Center không ngăn APT lấy chỉ mục. Trước khi bỏ PPA, xác định gói nào còn cần nguồn đó, chuẩn bị đường cập nhật có chữ ký, kiểm tra cài lại và thử lưu lượng trong mạng QA. Giữ kho bảo mật Mint và Ubuntu.

Ưu tiên đối chiếu nguồn và bản vá của accountsservice, apt, inetutils, kmod, rsync, shadow và webkit2gtk. Số gói không phải số CVE. Trình lọc so sánh phiên bản, bỏ qua 301 tham chiếu và chưa đánh giá đầy đủ điều kiện OVAL, bản vá chuyển ngược, ESM hay kernel HWE. Chưa rà hết ứng dụng, giấy phép và mạng. Cả hai máy thử không có NIC. Giữ bản nháp R2, không công bố R3.

## Preview 10 R2 · 17/12/2026 · BLOCKED

Giữ bản phát hành GitHub số 486071266 ở chế độ nháp cho đến khi hoàn tất kiểm tra. Phạm vi là [ISO R2 và hệ thống cài từ ISO đó](../compatibility/novira-preview10.md), SHA-256 `460f678bdd9817dca682cc4e28d1b49fb3aa7965a867ff5b206254f8c47e4914`. Bản đầu có sẵn mã máy nên đã loại khỏi bộ tải xuống.

- Đã khớp 2.218 gói của ảnh Live với danh sách trong ISO. Tệp mã máy trống trong ảnh và trên phân vùng đích trước khi khởi động. Tệp có dữ liệu trong phiên Live và hệ thống đã khởi động. Không ghi giá trị định danh vào báo cáo.
- Trên cả hai hệ thống, systemd báo `inactive` và `ConditionResult=no` cho `caramos-ota-check.timer`, `caramos-ota-check.service` và `caramos-ota-boot-update.service`. Máy thử không có card mạng. Chưa quan sát lưu lượng khi kết nối mạng.
- Còn phải kiểm tra các bản vá của hệ thống và ứng dụng, đối chiếu nguồn và quyền phân phối, kiểm tra dữ liệu cá nhân, quyền truy cập, cài, cập nhật và gỡ theo bảng bên dưới. Dùng dữ liệu giả và mạng thử có kiểm soát cho cả Live và sau cài đặt. Giữ nhật ký thô ở máy thử. Kết quả của Preview 6 không áp dụng cho R2.

## Preview 6 · 14/12/2026 · BLOCKED

Đã chạy qa-usn.py với python-debian 1.1.1 và [USN OVAL Noble của Canonical](https://security-metadata.canonical.com/oval/com.ubuntu.noble.usn.oval.xml.bz2) tạo 2026-12-14T00:07:07. SHA-256 dữ liệu 8a469c848e360700fa401d62865c0d7f19228c4f1a67efb9d421d5c633947a0e. Manifest Preview 6 c8bce3b7e9f1e540e7610952087c8c81efa4f5b390a1aa7f307987b0204133ee. Báo cáo cục bộ artifacts/qa/p6-live-usn.json và p5-compare-p6-usn.json.

Hai manifest có cùng danh sách cần rà khi dùng cùng dữ liệu. Trong 2.077 gói, 453 dưới ít nhất một ngưỡng phiên bản (33 High, 387 Medium, 33 Low theo cảnh báo cao nhất), 89 có quy tắc nhưng không có kết quả dưới ngưỡng và 1.535 chưa khớp quy tắc. Kiểm tra ưu tiên APT, D-Bus, libc, WebKit và tài khoản. Phải xác minh bản vá ngược, HWE, ESM, nguồn Mint, ứng dụng đi kèm, máy đã cài và lưu lượng riêng. Không thể dùng các số này làm số CVE xác nhận hay phê duyệt phát hành.

Công cụ tải Zalo chỉ chạy khi người dùng mở và đồng ý. Đã kiểm tra yêu cầu riêng tới zalo.me, chuyển hướng HTTPS đến nhóm tên máy chủ tải đã duyệt, kích thước và SHA-256. Chưa xác minh hành vi mạng của toàn hệ thống. Không dùng dữ liệu thật trong Preview.

Trạng thái phát hành **BLOCKED**. Phải kiểm tra lại trên đúng SHA-256 bản cuối, cả Live và sau cài, trước khi kết luận. Giữ bằng chứng cục bộ đã lọc bí mật. Không gửi tệp người dùng hay nhật ký thô tới dịch vụ quét.

## Đối chiếu ngày 13/12/2026

Preview 3 eb58716429e99148259afb54625cb3e535ab7f8a6a9574d682eabb02f37a46d7. Chạy python tools/customos/qa-inventory.py artifacts/customos/novira-preview3-meta artifacts/customos/NOVIRA-0.1-preview3-cinnamon-amd64.iso. So danh sách với dpkg-query trạng thái ii của dev11, trước giao dịch APT Wine32. Bản truyền qua serial đã kiểm tra SHA-256, chuẩn hóa hậu tố :amd64.

- 2.077 gói Live, trừ 111 trong danh sách gỡ. Đủ 1.966 gói dự kiến cùng phiên bản. Máy đã cài có 1.971 gói. Năm gói bổ sung gồm firefox-locale-en, wbritish, grub-efi-amd64-bin, grub-efi-amd64-signed và shim-signed. Kiểm tra nguồn và chữ ký cả năm khi đánh giá ISO cuối.
- Bằng chứng artifacts/qa/dev11-inventory.json và dev11-before.txt. Đây là kiểm kê, chưa đối chiếu CVE hay xác nhận hành vi mạng.

## Preview 4 ngày 13/12/2026 · BLOCKED

ISO b53a96f27a04d3d510f7f14802ee00df0fafd76e474d542c8b796b46564c21a7. Sàng lọc ngoại tuyến với [USN OVAL Noble của Canonical](https://security-metadata.canonical.com/oval/com.ubuntu.noble.usn.oval.xml.bz2) tạo 2026-12-11T09:11:34, SHA-256 0555d21a7964e6351a0ec67735f704ecbbe2942399df5e4868448065c9fa3a18. Dùng python-debian 1.1.1 và `python tools/customos/qa-usn.py FEED INVENTORY`. Lưu kết quả trong artifacts/qa/p4-{installed,live}-usn.json.

| Danh sách | Gói | Dưới ít nhất một ngưỡng USN | Không có quy tắc phù hợp |
|---|---:|---:|---:|
| novira-preview4-meta/filesystem.manifest | 2077 | 432 | 1556 |
| dev14-installed.txt | 1971 | 431 | 1451 |

Đây là so sánh phiên bản gói nhị phân, chưa đánh giá đầy đủ logic OVAL, kernel đang chạy, ESM, nguồn Mint/PPA, bản vá backport hoặc các gói ngoài DPKG. 301 tham chiếu ngoài phạm vi. Không dùng số gói làm số CVE hoặc chứng nhận an toàn. Ưu tiên cập nhật bản nền qua kho đã xác minh trong VM có snapshot và kiểm thử lại trước khi phát hành. Không áp trực tiếp từng ngưỡng cũ.

Đã xác nhận bằng dpkg trên dev14 trong p4-patch-check.log rằng APT 2.8.3 thấp hơn [2.8.4ubuntu0.1](https://ubuntu.com/security/notices/USN-8996-1), sudo 1.9.15p5-3ubuntu5.24.04.1 thấp hơn [1.9.15p5-3ubuntu5.24.04.4](https://ubuntu.com/security/notices/USN-8895-1), OpenSSL 3.0.13-0ubuntu3.6 thấp hơn [3.0.13-0ubuntu3.9](https://ubuntu.com/security/notices/USN-8155-1). Còn các mốc mới hơn trong báo cáo.

Hai lệnh OTA gốc trả 78. Timer kiểm tra OTA, thông báo và ảnh nền không hoạt động. apt-daily và apt-daily-upgrade vẫn hoạt động. Xem p4-policy.log và p4-ota.log. Chưa đo lưu lượng mạng vì VM không có NIC.

## Các điều kiện chưa hoàn thành

| Phạm vi | Bằng chứng cần lưu | Trạng thái |
|---|---|---|
| Chuỗi cung ứng | Đối chiếu Git, submodule, kho APT, keyring, chữ ký và checksum. Kiểm kê cả Flatpak, AppImage, script, tiện ích trình duyệt, phần mềm nhúng và ứng dụng tải thêm | NOT RUN trên bản cuối |
| Lỗ hổng đã công bố | Đối chiếu gói nguồn, phiên bản Ubuntu/Mint và bản vá backport với dữ liệu nhà cung cấp có ngày cập nhật. Tách gói ngoài phạm vi quét, ghi cách khắc phục, quét lại | NOT RUN |
| CaramOS | Kiểm tra OTA, máy chủ cũ, lịch tự chạy, trình báo lỗi, App Center, gợi ý Windows, wallpaper và dữ liệu gửi đi. Đối chiếu [audit ban đầu](customos-initial-audit.md) và [luồng EXE](../compatibility/novira-windows-bridge-audit.md) | Cần kiểm chứng sau cài |
| Dữ liệu cá nhân | Kiểm tra quyền truy cập tài liệu, bộ gõ, clipboard, camera, micro, nhật ký, thư mục cá nhân, sao lưu và việc thu hồi quyền. Chỉ dùng hồ sơ giả, không nhập mật khẩu thật hoặc PIN | NOT RUN |
| Ứng dụng | Tách ứng dụng cài sẵn, chỉ được liệt kê và cài tùy chọn. Kiểm tra nguồn, quyền, cập nhật, gỡ, tự khởi động và dữ liệu còn lại từng ứng dụng. Bridge cần đánh giá X11 dùng chung, prefix, tệp tạm và từ chối chạy khi thiếu cơ chế giới hạn | NOT RUN |
| Lưu lượng | VM riêng qua mạng thử có kiểm soát. So sánh lúc khởi động, nghỉ, mở tệp giả, từ chối và đồng ý gửi báo cáo, cập nhật và gỡ. Ghi tiến trình, đích, mục đích, thời điểm, dữ liệu quan sát được và phần mã hóa chưa xác định. Máy không NIC không chứng minh không có gửi dữ liệu | NOT RUN |

Không phát hành khi còn lỗi nghiêm trọng chưa xử lý, thu thập dữ liệu cá nhân ngoài ý muốn, nguồn gói chưa xác minh hoặc hạng mục bắt buộc chưa kiểm tra. Ghi riêng sai số, giới hạn và kết quả kiểm tra lại. Không kết luận đánh cắp dữ liệu chỉ từ một URL, cũng không cam kết không còn lỗ hổng.
