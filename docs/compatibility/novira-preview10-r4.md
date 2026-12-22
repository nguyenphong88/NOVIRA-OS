# NOVIRA 0.1 Preview 10 R4

Ảnh nội bộ dùng để thử giao diện và cài đặt trên máy riêng, không thay R3B hoặc bản nháp GitHub. [Rà soát bảo mật còn mở](../security/novira-release-review.md).

## Thử trên máy riêng

1. Sao lưu trước. Chỉ dùng USB trống từ 8 GB và ổ thử. Kiểm tra SHA-256 của `NOVIRA-0.1-preview10-r4-cinnamon-amd64.iso` với `89a88ca702a1ef54e8dea95d1a53049980d6ef7615e06d8c76e2f3cd41741d87`. Dùng ghi ảnh DD hoặc Ventoy trên hệ tệp hỗ trợ tệp lớn. Riêng filesystem.squashfs đã vượt 4 GiB.
2. Thử Live ngoại tuyến trước. Kiểm tra nhấp đúp ổ đĩa, ô tìm kiếm trong thư mục, nút tải lại, chuột phải Desktop → Làm mới, lịch âm trong Thông báo, tìm kiếm trên thanh tác vụ. Kiểm tra việc tắt máy và lời nhắc rút USB. Nếu có lỗi đọc đĩa, ghi lại thời điểm rút USB và thông báo.
3. Nếu cài lên ổ thử, kiểm tra kỹ tên và dung lượng ổ. Tránh lựa chọn xóa đĩa trên máy có dữ liệu. Chọn yêu cầu mật khẩu để thấy màn đăng nhập mới. Tài khoản tự đăng nhập có thể vào thẳng Cinnamon. Thử tên tiếng Việt dài, đăng nhập lại và chuyển người dùng. Không có PIN trong bản này.
4. Thử tự động và đổi qua lại 100% ↔ 125% vài lần. Quan sát biểu tượng ghim và cửa sổ đang chạy. Chế độ tự động chỉ đổi cỡ chữ và thanh tác vụ chuẩn khi có thông tin đáng tin cậy về một màn hình. Kiểm tra độ trễ và Telex trong WordCraft nếu đã có bản cài tin cậy. Ghi độ phân giải, mức thu phóng, GPU, Live hay đã cài.
5. Bridge lab12.21 nhận biết Zalo từ bộ cài đã ghim. Dùng đúng ZaloSetup 26.11.12 có SHA-256 `dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8`. Cài tương tác trong môi trường mới và chỉ thử đến màn hình đăng nhập ngoại tuyến. Thoát bằng Ctrl+Q, chờ tiến trình dừng trước lần mở tiếp theo. Không nhập tài khoản, không quét QR. Không xóa thư mục Wine cũ. Xem [xử lý môi trường từ R3B](novira-r3b-zalo-recovery.md).

## Lần cài BIOS trên dev34

VM WHPX, 2 vCPU và 4 GiB, không NIC, ổ mới NVR34INSTALL 64 GiB. Casper báo pass, danh sách sai checksum trống. Đã chạy qa-p10-live.sh, có LIVE_CHECKS_OK. Ubiquity dùng chế độ QA tự động và bỏ qua codec cần mạng. Trình cài trả 0, vda3 ext4 nhãn NOVIRA, grub.cfg 6.789 byte và machine-id 0 byte trước khi tắt. Không thấy vietnamlinuxfamily hoặc ppa.launchpad trong syslog lúc cài xong, trong khi có yêu cầu lấy chỉ mục Lotus. Cần đo lại với mạng thật.

Sau khi tắt, bật lại bằng ổ ảo không kèm CD. Đã nhập mật khẩu QA ngẫu nhiên qua giao diện NOVIRA, vào Cinnamon, App Center mở. qa-dev24-installed.py --dev34 trả 0 với 44 mục OK, dpkg --audit không in lỗi. MIME EXE và MSI trỏ tới Bridge. Chưa chạy bộ cài Windows trên R4. Xác nhận Nemo trong cấu hình dùng double-click. Gõ van ở ô tìm kiếm trong thư mục tạm có hai tệp, Nemo trả đúng Van-ban-thu.txt. Trong Giao diện NOVIRA, chuyển tự động → 125% → tự động. Đọc lại cỡ chữ 1,25 và 1,0, thanh tác vụ 50 và 40 px. Không thấy cắt biểu tượng trong lần thử. Chưa kiểm chứng WordCraft, chuyển màn hình ngoài, phần cứng thật hay nháy lúc tắt máy.

Ảnh đối chiếu trong artifacts/qa/p10 gồm r4-34-login2.png, r4-34-signedin.png, r4-34-explorer.png, r4-34-search-test.png, r4-34-scale-125.png, r4-34-auto2.png. Tệp metadata-verification.json chỉ ghi tình trạng tại lúc xuất, trước thử nghiệm VM.

## Lần cài UEFI trên dev35

WHPX lỗi MMIO trước GRUB. Lượt thực hiện dùng QEMU TCG, 2 vCPU, 4 GiB, tắt HPET, không NIC, đĩa mới NVR35INSTALL 64 GiB. Khởi động từ menu UEFI của ISO, không nạp kernel trực tiếp. Casper báo pass, danh sách sai checksum trống, qa-p10-live.sh có LIVE_CHECKS_OK. Chạy Ubiquity trong chế độ QA, bỏ qua codec cần mạng. Trình cài trả 0, vda1 là ESP FAT, vda2 ext4 nhãn NOVIRA, grub.cfg 6.811 byte và machine-id 0 byte trước lần bật đầu.

Trước khi tắt Live, không thấy vietnamlinuxfamily hoặc ppa.launchpad trong syslog. Ở /target, PPA CaramOS có Enabled: no. Bốn chỉ mục cũ vẫn còn. apt-get --print-uris update liệt kê archive.ubuntu.com, security.ubuntu.com, packages.linuxmint.com và fcitx5-lotus.pages.dev. Chưa đo lưu lượng. Xem [đối chiếu chỉ mục và gói](../security/novira-release-review.md).

Sau khi tắt hẳn, khởi động lại không gắn ISO hoặc đĩa QA. Firmware chạy Boot0004 NOVIRA từ `\EFI\novira\shimx64.efi`. Đã tới giao diện đăng nhập NOVIRA, ảnh `artifacts/qa/p10/r4-35-disk2.png`. Quy trình này không kiểm chứng Secure Boot, cài song song hoặc thao tác rút USB vật lý. Không dùng tốc độ TCG để đánh giá máy thật.

Đăng nhập bằng tài khoản thử, đã thấy Cinnamon, biểu tượng Desktop và App Center tải danh mục. Có lúc nền đen chỉ còn con trỏ giữa lúc đăng nhập và lúc hiện nền, xem r4-35-login3.png, r4-35-signedin.png và r4-35-term.png trong artifacts/qa/p10. Chưa xác định nguyên nhân hay thời lượng trên máy thật.

Đã chạy qa-dev24-installed.py --dev35 từ tài khoản QA. Đủ 44 mục OK, mã 0. dpkg --audit không in lỗi và trả 0. Hai danh sách gói đã cài của dev34 và dev35 trùng nhau sau khi chuẩn hóa tên binary:Package, dấu cách, Version, sắp xếp theo byte và kết thúc từng dòng bằng LF. SHA-256 sau chuẩn hóa là `dc9e110e204864c1521a7a32ecb018543a0815ebc49546c18f9b3f5d56a38c87`. Kết quả không bao hàm các tệp cấu hình hoặc biến EFI.

## Gói Bridge trong ảnh và nhánh thử riêng

R4 dùng lab12.21. Đối chứng về Zalo chạy trên dev33 trước khi dựng, không tính là kết quả của R4. Gói lab12.24 chưa được nhập vào nhánh ISO.

Theo biên bản nhánh codex/novira-bridge ở các mốc 217fff9, 2b22e7a, 89b8d40, dev26 được khôi phục trên lớp ghi riêng, đĩa gốc giữ nguyên băm. Sau nâng từ lab12.23 lên lab12.24, 134/134 bài kiểm tra Linux đạt. CRM mở đến trước đăng nhập, ảnh Start đúng, Desktop còn lưu ảnh cũ trong phiên. HTKK mở lại hồ sơ mẫu. iTaxViewer thoát khi mở XML, UltraViewer chưa đạt. Lần khởi động lạnh thứ hai dừng ở đăng nhập do kiểm duyệt tự động chưa cho phép công cụ nhập mật khẩu QA. Dev26 đã tắt sạch, hai lớp đĩa kiểm tra không lỗi. Chỉ nhóm Bridge tiếp tục trên lớp khôi phục.

## Kiểm tra Zalo trên R4 sau lần cài BIOS

Ngày 18/12/2026. Lần này dùng đúng dev34 R4, 2 vCPU, 4 GiB, WHPX, không NIC. Chỉ cho phép đĩa QA25 đã đối chiếu SHA-256 bda316e1…394f, chế độ chỉ đọc sau khi cài. Không đưa nội dung đĩa QA vào ISO. Từ Nemo, nhấp đúp ZaloSetup 26.11.12 trong Downloads. Đã đối chiếu băm bộ cài ở trên. Chọn Tiếp tục với Wine 11.7, Cài thông thường và Tiếng Việt. Không dùng chế độ cài ngầm. Có màn nền xanh của Wine trong lúc cài. Zalo hiện màn hình đăng nhập và báo không có mạng. Ctrl+Q, chờ cửa sổ đóng. Lúc kiểm tra không còn tiến trình Wine/Zalo trong danh sách lọc. Đã thấy hai tệp desktop cùng tên hiển thị Zalo và dấu .zalo117.

Tắt bằng menu hệ điều hành. Bật lại không ISO và không CD phụ. Nhấp đúp biểu tượng Zalo trên Desktop, chọn Mở ngoại tuyến, đã thấy màn đăng nhập. Thu nhỏ thấy hộp giữ khóa Bridge, có thể ẩn. Ctrl+Q rồi tìm Zalo trong Start và Enter, chọn Mở ngoại tuyến, đã thấy lại màn đăng nhập. Nhấp đúp Desktop khi đang mở thì hiện hộp báo bận. Sau Ctrl+Q, hộp giữ khóa vẫn hiện ở mẫu sau 13 giây, sau đó tự đóng. Không có bằng chứng đăng nhập, QR qua mạng, đồng bộ, cập nhật hay chạy ổn định dài hạn. Ảnh nằm tại artifacts/qa/p10/r4-zalo-*.png, đặc biệt cold-ready, start-ready, behind, busy, exit2 và checkstop.

**Chặn xác nhận độ ổn định.** Sau khi Zalo đã đóng và không còn tiến trình khớp bộ lọc, bước mở serial và kiểm kê ban đầu thành công. Khoảng 21 giờ 42, trước khi chạy thử APT, Linux không còn phản hồi phím, chuyển VT, serial hoặc yêu cầu tắt ACPI. Hai mẫu đếm I/O QMP cùng 1.237.881.856 byte đọc và 80.332.800 byte ghi trên ổ qa, CPU tiến trình host vẫn tăng. Chưa biết nguyên nhân. QMP đã dừng dev34. Lưu trạng thái RAM thất bại vì WHPX báo thiếu hỗ trợ di chuyển trạng thái CPU. Tệp checkpoint-58248.json chỉ ghi lỗi. Không tự chạy lại, không sửa đĩa đang bị khóa. Bước kế tiếp là xác nhận quyền đóng riêng dev34, kiểm tra lại PID/cổng rồi dùng lớp ghi mới để đọc nhật ký phiên trước.

**Nhánh Bridge riêng.** Theo kết quả thử bằng thông tin xác thực đã được phê duyệt trên dev26, lab12.24 mở từ hai lối tắt sau khi bật lại. Theo báo cáo b4a9194, lab12.25 đưa cửa sổ bị che lên trước từ Desktop và khôi phục cửa sổ thu nhỏ từ Start trên dev26 P9. PID không đổi, Ctrl+Q thoát. Nhóm ISO đã kiểm tra băm gói 41.152 byte `e397ba22f06c53dc3e474ae67410a948b21f56c602f32bf5bd4b04836bb5248a`, đối chiếu 12 tệp và xác nhận dev35 có libXRes.so.1 amd64. Cần thử lại với X11, khi không nhận diện được cửa sổ và khi có nhiều cửa sổ trên bản sao R4. Chưa nhập nhánh, chưa thay gói trên R4 hay duyệt mạng.

### Bàn giao dev26 tại 52485b2

Đã so sánh thư mục custom/windows-bridge từ b4a9194 tới 52485b2, không có thay đổi. Kiểm tra lại gói lab12.25 vẫn khớp 12 tệp. Các kết quả dưới đây do nhóm Bridge đo trên P9, 6 GiB. Chỉ thử riêng phần khôi phục cửa sổ ở bước tích hợp tiếp theo trên máy ảo 2 vCPU, 4 GiB. Chưa duyệt cài mặc định.

| Ứng dụng | Giới hạn của lần thử |
| --- | --- |
| Zalo 26.11.12 | Mở sau tắt hẳn với lab12.24. Lab12.25 mới xác nhận gọi lại cửa sổ đã mở trong phiên. Cần thử khởi động nguội với lab12.25. |
| TCSOFT CRM 5.0.8 | Đúng biểu tượng sau khởi động và tới màn đăng nhập, DEMO chưa kết nối được SQL. |
| HTKK 5.8.6 | Đã mở hồ sơ mẫu và xuất XML ở lượt trước, còn cảnh báo OCX. Chưa xác nhận in, cập nhật và gỡ giữ dữ liệu. |
| iTaxViewer 2.9.3 | Trang chào hiển thị nhưng ứng dụng thoát khi đọc XML sau transformNode. |
| UltraViewer 6.6.133 | Chưa mở ổn định. RegAsm xuất TLB trả 100, thành phần .NET 2.0 trong lần thử 3.5 SP1 báo 1603, chưa có CLR 2. |
| MISA SME 2026 R8.1 | Hai điều kiện NCryptoki Online chưa được đáp ứng. |

Dev26 cũng từng mất phản hồi với WHPX. Theo báo cáo, lượt cuối TCG đã tắt bình thường và các lớp đĩa qua kiểm tra. Cần đối chứng riêng lỗi dev34, chưa suy ra nguyên nhân chung. Không đưa .NET, ứng dụng thử, quyền mạng hay cập nhật tự động vào R4.

## Đầu vào và kiểm chứng

Mốc mã 259416e. Builder9 dùng đĩa mới dựa trên chuỗi đĩa dựng của R3B. Lượt chuẩn bị đầu thiếu novira-input-session trong gói nguồn thử. Đã bổ sung tệp không có phần mở rộng và chạy lại bước thử từ lớp ghi mới. Chỉ đóng gói sau khi thử đạt. Hai nhánh chọn greeter đã được kiểm tra bằng cách in đường dẫn trong chroot. Gói novira-login 0.1~qa2 dùng đúng tệp thực thi giao diện đã thử trước đó. Nếu Slick Greeter khác bản 2.2.6+zena thì chọn trình đăng nhập của hệ nền. Cần thử nâng cấp thật trên đĩa dùng một lần.

Lệnh dựng gói với `SOURCE_DATE_EPOCH=1797599523` từ binary fb2579e4 đã tạo lại đúng DEB 9f871a3d từng byte. Gói thử cục bộ ở artifacts/customos/after-r3b-internal. Đối chiếu 12 DEB trước khi cài vào cây dựng. So với R3B, thêm novira-login, nâng desktop-defaults 0.1.12, app-catalog 0.1.4, app-center-ui 0.1.8, update-isolation 0.1.2 (đều ~dev1) và Bridge lab12.21. Không có cache Mono hoặc gói CRM thử của nhánh Bridge. Không thay kernel. PPA CaramOS có Enabled: no. Các gói đầu vào tiếng Việt hiện có vẫn cần phương án cập nhật.

Log và manifest ở `artifacts/customos/novira-preview10-r4-meta/`. Trên builder đã xác minh SHA-256, các tệp trong squashfs, greeter, extension Nemo, chính sách PPA, Bridge, Wine 11.7, initrd và trạng thái ảnh. Có cảnh báo cryptsetup không xác định được root overlay trong cây dựng và xorriso về nhãn đĩa. Chưa thử cài mã hóa. Có hai mục El Torito BIOS và UEFI. Cần phân biệt mục boot với kết quả khởi động thật.

Khi tắt máy dựng Ubuntu sau khi xuất và đối chiếu ảnh, builder9 đã ghi lỗi systemd và kernel panic. Đã đóng VM qua QMP. Giữ `artifacts/qa/dev29-builder9.log` để điều tra. Không dùng đĩa này làm nền cho lượt dựng sau. Sự cố ở máy dựng tách biệt với các phép thử ISO trên dev34 và dev35.

Đối chiếu lại ảnh trên máy chủ bằng `python -B tools/customos/verify-dev-iso.py --iso-name NOVIRA-0.1-preview10-r4-cinnamon-amd64.iso --expected-meta artifacts/customos/novira-preview10-r4-meta`.
