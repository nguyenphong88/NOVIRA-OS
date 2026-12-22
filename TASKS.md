# Việc đang làm

## 23/12/2026 · [Đợt sau R8 Field 4](docs/r8-field4-plan.md)

- [x] Chủ dự án xác nhận Files6.ole2 kéo được nhiều tệp và hai lối vào thư mục hoạt động. Chưa đóng vấn đề đôi lúc hiển thị chậm.
- [x] Tách Desktop & UX và QA & Release sang hai nhánh riêng. Cả hai đã nhận phạm vi và đang chờ điều phối sau khi quota tuần làm mới.
- [ ] Xử lý lỗi · S1 giữ nhấp đúp và Thông tin hệ thống sau nâng Mint, S2 đăng nhập Google. Bàn giao bằng chứng trước và sau nâng cấp.
- [ ] Bridge · B4 đối soát tên và gỡ ứng dụng, tiếp theo B3 giao diện, mục tải Zalo và hồi quy HTKK → iTaxViewer.
- [ ] Desktop & UX · D6 thống nhất giao diện và tỷ lệ, D5 phím tắt theo tiêu điểm, D7 hoàn tác trong Nemo.
- [ ] QA & Release · Q1 lập bảng thử và ghi kết quả bản cũ, Q2 thử nâng/hạ và phục hồi, Q3 kiểm ISO khi có ứng viên.
- [ ] Điều phối · Chốt điểm tích hợp App Center, xếp lượt máy ảo, đối chiếu kết quả QA, chọn gói hoặc ISO và sao lưu phần đã duyệt. Dùng [quy trình điều phối](docs/field-work.md).

## Ưu tiên ngày 22/12/2026

- [x] R8 · Cập nhật các gói đã chọn trên bản sao R7 và xác nhận nhân 7.0 HWE nhận đủ hai CPU trên máy ảo 4 GiB RAM dùng đồng hồ ảo.
- [ ] Tìm nguyên nhân màn hình đen khi khởi động UEFI ở cấu hình mặc định. Thử lại khởi động nguội và nhân dự phòng.
- [ ] Đối chiếu lỗi UDisks khi gắn thiết bị rời trên R7 và R8. Kiểm tra lại Thông tin hệ thống trên bản cài mới.
- [ ] Chạy lại các bước Live, cài mới, khởi động lại, kiểm tra máy thật và bảo mật trên đúng ISO mới.
- [ ] Zalo · Kiểm tra gõ trong chat, chuyển tệp, thiết bị âm thanh và hình ảnh trên Field 3. Hoàn tất quy trình cài mới HTKK và iTaxViewer.
- [ ] GridCraft · Tách lỗi tiêu điểm khi mở bảng mới và lỗi phím mũi tên sau nhập số. Kiểm tra địa chỉ ô, nội dung và hoàn tác trên ứng dụng thật.

Theo dõi [kết quả theo bản dựng](docs/tinh-trang.md).

## Ghi chép từ các mốc trước

Các mục bên dưới phản ánh tình trạng tại ngày ghi. Xem danh sách ưu tiên ở đầu trang để chọn việc đang cần làm.

Cập nhật ngày 19/12/2026. Các mục dưới đây còn mở. Khi hoàn tất một mục, hãy ghi rõ phiên bản và kết quả vào [tiến độ](PROGRESS.md), rồi cập nhật [nhật ký thay đổi](CHANGELOG.md) nếu người dùng thấy được sự khác biệt.

## Tiếp nhận lỗi từ người thử

Chủ dự án báo lỗi trong chat điều phối. Điều phối ghi mã lỗi, bản thử, bước tái hiện, kết quả mong đợi và tác động nếu đã biết. Chỉ chuyển thông tin cần thiết, loại bỏ mật khẩu, mã QR và dữ liệu cá nhân. Ưu tiên nguy cơ mất dữ liệu, bảo mật và lỗi chặn cài đặt hoặc khởi động trước các chỉnh sửa giao diện.

- **NOVIRA OS — Xử lý lỗi** nhận lỗi hệ điều hành, tìm nguyên nhân và thử bản sửa trên nhánh riêng. Với lỗi liên quan đến ứng dụng Windows, chat này chỉ xử lý phần hệ điều hành đã được phân công.
- **NOVIRA Windows Bridge** phụ trách EXE/MSI, Wine, môi trường từng ứng dụng, lối tắt và cập nhật ứng dụng Windows.
- **Điều phối** nhận lại commit, bằng chứng, giới hạn và cách quay lui. Điều phối rà soát mã, kiểm tra tích hợp trên VM và theo dõi bản ISO chứa thay đổi. Lỗi chỉ gặp trên phần cứng vẫn chờ kiểm tra trên thiết bị tương ứng. Bản sửa trên nhánh riêng chưa được tính là đã có trong ISO.

| Mã | Hiện tượng | Phụ trách | Trạng thái |
| --- | --- | --- | --- |
| NOV-001 | [Trình cài UEFI R3 truy vấn PPA CaramOS](docs/security/novira-release-review.md) | Xử lý lỗi và điều phối | Dev35 đã thử dọn và khôi phục trên bản sao. Đã thử trên overlay và kiểm tra nguồn cùng chỉ mục trên ảnh R5. Cần thay nguồn bảy gói và kiểm tra lưu lượng. |
| NOV-002 | [Zalo và hai lối tắt](docs/compatibility/novira-preview10-r4.md) | Bridge và điều phối | R4 mở lại ngoại tuyến. Còn báo bận khi mở trùng. Kiểm thử riêng lab12.25 trên bản sao R4 và đối chiếu máy thật. |
| NOV-003 | Nemo thiếu ô tìm kiếm và nút làm mới, Desktop thiếu Làm mới | Xử lý lỗi và điều phối | Đã thử thư mục cục bộ trên dev33 và tìm kiếm trên dev34 R4. Cần thử ổ rời, thư mục mạng và kiểm tra cảnh báo GTK. |
| NOV-004 | Chuẩn bị thư viện trước khi mở EXE/MSI | Bridge | Đã xác nhận đăng nhập QA dev26 sau khi tắt hẳn với lab12.24. Còn VC++, .NET Framework, quyền cài và phục hồi khi lỗi. |
| NOV-005 | Đăng nhập kiểu Windows | Điều phối | Đã thử đăng nhập và gỡ gói trên dev33, đăng nhập R4 trên dev34 và dev35. Còn nền đen trước Desktop trên TCG. Cần thử nhiều tài khoản, màn nhỏ, trợ năng và nâng cấp Slick. |
| NOV-006 | Biểu tượng bị cắt ở 125%, WordCraft chậm | Điều phối | Dev34 R4 chuyển tự động → 125% → tự động, thanh tác vụ 40 → 50 → 40 px. Cần thử nhiều lần trên laptop và đo WordCraft. |
| NOV-007 | Tách nguồn cập nhật và kiểm tra phiên bản trước phát hành | Điều phối | R4 có công cụ kiểm tra thủ công, đã thử kho APT ký cục bộ. Chưa cấp khóa phát hành, chưa triển khai cài OTA hay thử khôi phục. |
| NOV-008 | Dev34 WHPX mất phản hồi sau khi Zalo đã đóng | Điều phối | QMP tạm dừng, WHPX không lưu được RAM. Chờ quyền đóng dev34, kiểm tra nhật ký trên bản sao và đối chứng TCG. |
| NOV-009 | App Center tạm báo không phản hồi khi tải danh mục trên dev35 | Điều phối | Đã tự hồi phục. Cần đo lại trên máy thật và phân biệt ảnh hưởng TCG. |
| NOV-010 | [Ứng dụng Windows trong App Center](docs/architecture/novira-bridge-updates.md) | Điều phối và Bridge | [R5](docs/compatibility/novira-preview10-r5.md) dùng qa1, có bản vá qa2 đã thử trên dev36. Đưa qa2 và kiểm tra trạng thái cập nhật vào ảnh kế tiếp. ACW-03 thất bại do bộ cài Zalo tự gọi gỡ. Giữ khóa đến khi thử được quy trình không gỡ, bảo toàn dữ liệu, lối tắt và quay lui. |

Xem [biên bản sau R3B](docs/compatibility/novira-after-r3b.md) để dựng lại các gói và [hướng dẫn thử R4](docs/compatibility/novira-preview10-r4.md) để kiểm tra trên máy riêng.

## Phản hồi Zalo sau R3B

- [x] Tái hiện lỗi Desktop trên Wine 9 sau khi bật lại. Kiểm tra khóa, nhánh cài bị chọn nhầm và [công cụ phục hồi](docs/compatibility/novira-r3b-zalo-recovery.md).
- [ ] Đối chiếu trạng thái trên máy thật. Thử lại Wine 11.7 nhiều lần sau khi cài và sau khi tắt hẳn. Điều tra lần dev33 treo có thông báo systemd SIGSEGV. Chưa duyệt QR thật hay tự cập nhật.

## Sau phản hồi Preview 10 R2

- [x] Thử trên dev30 các thay đổi ở màn hình đăng nhập, Máy tính, Start, tìm kiếm, lịch chung, thông tin hệ thống và tiến trình âm thanh. Xem [kết quả từng mục](docs/compatibility/novira-preview10-r2-feedback.md).
- [x] Kiểm tra bộ lọc OEM trên cấu hình GRUB và ISOLINUX lấy từ R2. Dọn các ISO, ổ thử cũ đã xác minh.
- [x] Dựng lại gói giao diện 0.1.11~dev1 và Kho ứng dụng 0.1.7~dev1 cho [R3](docs/compatibility/novira-preview10-r3.md).
- [ ] Kiểm thử sáu mục ArtCraft với Launcher thật bằng cả hai ngôn ngữ.
- [x] Cài WordCraft 0.21.0 trên dev30 và [so sánh với Firefox](docs/compatibility/wordcraft-xim.md). Đã thử XIM, tên locale và chế độ Uinput. Giữ nguyên mặc định Preedit.
- [x] Thử lại từ đầu sau khi đăng nhập, mở WordCraft từ Cinnamon và chờ tải xong phông. Từ “ăn” hiện ngay trên dòng. Đối chiếu cấu hình máy thử với tệp do trình dựng tạo.
- [ ] Kiểm tra khi đang tải phông, gõ nhanh, sửa dấu, VNI, lưu và mở DOCX, ứng dụng XIM khác và máy thật trước khi chọn mặc định ổn định.
- [x] Trên dev29, đối chiếu gói, dựng và kiểm tra nội dung ISO R3. Đã loại lần dựng đầu bị kẹt ở bước đặt tên phân vùng.
- [ ] Xử lý [PPA còn được truy vấn khi kết thúc cài UEFI](docs/security/novira-release-review.md). Kiểm tra nguồn gói, kho thay thế, đường nâng cấp và lưu lượng sau cài. Không ngắt cập nhật bảo mật.
- [ ] Kiểm tra chuyển 100% ↔ 125% nhiều lần trên Latitude. Phân biệt biểu tượng ứng dụng với biểu tượng khay, so sánh độ trễ WordCraft khi đổi tỷ lệ màn hình với khi chỉ đổi cỡ chữ.
- [x] Cài R3 ở chế độ BIOS trên dev31 và UEFI trên dev32. Cả hai trả 0 và khởi động lại từ đĩa. Xem riêng lỗi bộ định thời WHPX khi thử bản cài thứ hai.
- [ ] Thử nâng cấp MintReport. Trên Latitude, kiểm tra menu, thoát Live, thông báo rút USB, tắt máy và khoảng màn hình đen lúc đăng nhập. Không coi kết quả VM là kiểm thử phần cứng.

## Kiểm tra Preview 10

- [x] Đóng gói [R3B](docs/compatibility/novira-preview10-r3b.md), kiểm tra Live, cài đặt BIOS, khởi động từ ổ ảo và mở lại Zalo sau khi tháo hết đĩa quang.
- [ ] R3B cần thử UEFI và phần cứng. Kiểm tra cách đưa nút tạo lối tắt lên trước cửa sổ cài, thông báo lúc Wine đang thoát và mở lại sau cập nhật. QR thật qua DEB chưa được xác nhận. Để tái kiểm tra ảnh cục bộ, chạy `python -B tools/customos/verify-dev-iso.py --iso-name NOVIRA-0.1-preview10-r3b-cinnamon-amd64.iso --expected-meta artifacts/customos/novira-preview10-r3b-meta`.

- [x] Đối chiếu gói Bridge lab12.13 của R2 với nguồn trên nhánh riêng. Kiểm tra thao tác hủy với EXE và MSI trong GTK.
- [x] Đối chiếu bàn giao `f336885`, hai commit thử nghiệm `32d5002`, `c06b4c7`, năm SHA-256 bằng chứng và danh sách gói R2. R2 cũng thiếu `mesa-vulkan-drivers:i386`.
- [x] Đo Vulkan i386 trên R3, thử Zalo 26.11.12 từ Nemo với cấu hình ISO và trên ổ sạch với lab12.18, Wine 11.7, GDI và phông mở. [Kết quả sau khởi động lại](docs/compatibility/novira-preview10-r3.md) chỉ xác nhận mở trang ngoại tuyến từ Start và Desktop trên WHPX với bộ thử riêng. Cấu hình ISO thất bại.
- [ ] Đo đối chứng từng thay đổi Mesa, Wine, GDI và phông. Kiểm tra thoát tự nhiên nhiều lần, hiện tượng đổi PID trên TCG, điều kiện phân phối runtime, chính sách mạng và dữ liệu trước khi đổi gói mặc định. Không đưa kênh mạng QA, bộ cài hay mã QR vào ảnh.
- [x] Đóng gói và đọc lại [ISO Preview 10](docs/compatibility/novira-preview10.md) trên máy dựng.
- [x] Khởi động UEFI từ ISO, kiểm tra Live, cài trên ổ ảo trống dev30 của R2, tắt Live và vào lại Cinnamon từ ổ đã cài.
- [x] Xác nhận tệp mã máy trống trước khi khởi động, có dữ liệu sau khi khởi động và mục NOVIRA vào màn hình đăng nhập cả hai lần khi tháo ISO.
- [ ] Giữ R2 ở dạng nháp. Rà quyền phân phối, ứng dụng và lưu lượng của đúng ảnh thử trước khi công bố.

### Windows Bridge

Ưu tiên của task độc lập `codex/novira-bridge` được ghi trong [yêu cầu cập nhật và ca kiểm thử](docs/architecture/novira-bridge-updates.md).

- [ ] **P0 · Mạng.** Cấp và thu hồi theo ứng dụng, tách quyền tự cập nhật, kiểm tra cả tiến trình con và trường hợp không áp dụng được chính sách.
- [ ] **P0 · Nâng cấp.** Nhận diện bản đang cài bằng ID ổn định, xử lý tự cập nhật và bộ cài EXE/MSI mới. Kiểm tra nguồn, giữ dữ liệu và các lối tắt kể cả khi đổi đường dẫn.
- [ ] **P0 · Khôi phục.** Thử sao lưu, cập nhật gián đoạn và phục hồi trước khi bật tự cập nhật cho từng hồ sơ. Đối chiếu dữ liệu mẫu và thử mở lại sau reboot.
- [ ] **P1 · Ứng dụng thật.** Ưu tiên Zalo PC, 7-Zip đối chứng, rồi HTKK, iTaxViewer và UltraViewer. Ghi kết quả theo từng cặp phiên bản.
- [ ] **P2 · Hệ thống.** Cài đặt, Trung tâm thông báo và sao lưu Restic theo lộ trình.

- [ ] **Zalo PC.** Tái hiện trường hợp cài xong nhưng mở từ Start không thấy cửa sổ. Thử lại từ Desktop và sau khi khởi động lại. Kiểm tra hiển thị và nhập tiếng Việt riêng biệt.
- [ ] **HTKK và iTaxViewer.** Xác minh nguồn bộ cài, thử đúng phiên bản thư viện cần thiết. Dùng tờ khai giả để kiểm tra nhập, lưu, mở lại, đọc XML và in.
- [ ] **UltraViewer.** Kiểm tra bước yêu cầu .NET 2.0 và SP2. Ghi riêng lỗi giải nén của trình cài. Không tạo phiên điều khiển từ xa trong lần thử cài đặt.
- [ ] **7-Zip.** Cài cả EXE và MSI để kiểm tra cách Start phân biệt hai bản. Thử nén, giải nén, cập nhật, gỡ một bản và mở lại bản còn lại.
- [ ] **Thư viện dùng chung.** Chỉ cài thành phần cần cho từng ứng dụng. Không tạo lối tắt cho bộ cài Visual C++, .NET hoặc DirectX.

Nhóm Bridge bàn giao phiên bản gói, mã băm, cách thử và lỗi còn lại. Nhóm dựng ISO kiểm tra lại gói trên hệ thống đích trước khi đưa vào bản thử. Xem [kết quả hiện có](docs/preview-9.md).

### Cài đặt và màn hình làm việc

- [ ] **Khởi động từ USB.** Theo dõi thời gian màn đen và lỗi D-Bus khi tạo tài khoản Live. Thử Tắt máy và Khởi động lại từ Cinnamon. Quay lại quá trình tắt trên Dell Latitude 7480.
- [ ] **Cài mới.** Thử nút Quay lại trong bước chọn ổ đĩa. Kiểm tra logo và lặp lại hai lần khởi động sau khi tháo USB trên máy thật.
- [ ] **Giao diện.** Chuyển Việt ↔ Anh, sáng ↔ tối và các mức thu phóng. Kiểm tra thẻ ổ đĩa, menu chuột phải, Thùng rác, tìm kiếm, lịch âm và thông báo ở cả màn hình 4:3 lẫn 16:9.
- [ ] **Bộ gõ.** Thử Telex, VNI và chuyển Anh/Việt trong Cinnamon, Nemo, GTK, Qt, trình duyệt, ứng dụng Craft và Wine. Ghi tên ứng dụng khi báo lỗi.

### Kho ứng dụng và thiết bị

- [ ] Đối chiếu danh mục với lựa chọn đã duyệt. Thử ẩn một ứng dụng đã cài và xác nhận ứng dụng vẫn mở được. Kiểm tra cache ngoại tuyến và chữ ký bản cập nhật.
- [ ] Kiểm tra ArtCraft Launcher và Mister Download Manager từ nguồn chính thức. Thử WordCraft, GridCraft, DeckCraft, PdfCraft và PhotoCraft qua Launcher.
- [ ] Thử cài, hủy, cập nhật và gỡ bộ phông tùy chọn. Xác nhận hủy trước bước cấp quyền sẽ không cài thêm gói.
- [ ] Thử nâng cấp trình Quản lý thiết bị, khởi động lại và đối chiếu thiết bị chưa nhận diện trên máy thật. Kiểm tra không còn liên kết gửi yêu cầu hỗ trợ sang dịch vụ cũ.

## Trước khi công bố 0.1

- [ ] Đo hai chế độ hiệu năng trên máy 4 GB. Ghi cấu hình và số đo khi nghỉ, khi duyệt web và khi mở tài liệu.
- [ ] Thử nâng cấp, tạo bản chụp và khôi phục bằng Timeshift. Kiểm tra dữ liệu cá nhân trước và sau trên đĩa ảo dùng riêng.
- [ ] Hoàn tất [kiểm tra bảo mật và quyền riêng tư](docs/security/novira-release-review.md), giấy phép, hướng dẫn cài và giới hạn tương thích.
- [ ] Đối chiếu SHA-256 với đúng ISO đã qua thử nghiệm. Không dùng kết quả của bản trước để thay cho bản mới.
