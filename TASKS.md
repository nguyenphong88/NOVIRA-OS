# Việc đang làm

**29/12 · [Field 11.3.1](docs/tinh-trang.md#r8-field-1131)** · Thử chuyển ô khi gõ tiếng Việt, mở lại Zalo sau khi cập nhật và in qua máy Windows. Ghi rõ bước gặp lỗi, chỉ dùng dữ liệu mẫu.

## Các đợt trước

**27/12 · [Field 9.1](docs/tinh-trang.md#r8-field-91)** đã cài và vào lại màn hình làm việc trên máy ảo BIOS và UEFI. Còn ba nhóm việc cần thử trên máy thật.

- **Sử dụng hằng ngày.** Gõ tiếng Việt liên tục trong Bảng tính, kiểm tra Enter đã chuyển ô, lưu và mở lại. Thử cài phông cho một tài khoản rồi mở tài liệu ở ứng dụng khác.
- **Ứng dụng và thiết bị.** Cài mới HTKK, xuất hồ sơ giả rồi mở bằng iTaxViewer. Kiểm tra màn hình ngoài, chuyển tệp với máy Windows và in giấy.
- **Sau khi cập nhật.** Kiểm tra nhấp đúp và Thông tin hệ thống sau khi nâng Cinnamon. Thử cập nhật từng ứng dụng qua Kho ứng dụng và kiểm tra lại dữ liệu.

Các bảng dưới đây ghi cả những phép thử đã đặt ra ở các bản trước. Xem [kết quả theo từng bản](docs/tinh-trang.md) để biết bước nào đã xong.

## Bốn việc có thể làm song song

| Hạng mục | Vấn đề cần giải quyết | Khi nào có thể chuyển sang bước tiếp theo? |
| --- | --- | --- |
| S1 · Hệ thống | Sau khi cập nhật Mint, một nhấp lại mở mục cài đặt và trang thông tin trở về giao diện Mint | Thử trên hệ đã cài, cập nhật từng gói và cả đợt, rồi đăng nhập lại. Kiểm tra nhấp đúp, logo, phiên bản và nút tải báo cáo |
| B4 · Windows Bridge | Trên Field 5, 7-Zip vẫn có mặt sau khi hủy gỡ. Khi gỡ xong và khởi động lại, hai danh sách đều bỏ 7-Zip và giữ ứng dụng còn lại | Thử cài lại, gỡ một ứng dụng trong môi trường dùng chung và kiểm tra trường hợp trình gỡ trả mã 1. Đối chiếu mã bản cài ở cả hai nơi |
| D6 · Giao diện | Chỉnh tỷ lệ toàn màn hình và cỡ chữ ở hai nơi dễ khiến giao diện quá lớn | Trên laptop 14 inch Full HD, đổi giữa 100% và 125%, cắm thêm màn hình rồi đăng nhập lại mà không bị phóng hai lần |
| Q2 · Kiểm thử nâng cấp | Đã thử nâng và hạ bộ gói trên bản sao có nền R8 thử nghiệm | Lặp lại trên bản cài sạch từ ISO Field 4, so phiên bản, lối tắt và dữ liệu qua mỗi lần khởi động |

## Mạng văn phòng

Chúng tôi đã [đọc, ghi và thu hồi quyền từ máy Windows](docs/tinh-trang.md#mạng-văn-phòng) trong mạng thử cách ly với NOVIRA làm máy chủ. [Kế hoạch thử](docs/r8-field4-plan.md#mạng-văn-phòng) còn các tình huống sau.

- [ ] **N1.** Từ NOVIRA, tìm và mở thư mục do máy Windows, Linux, macOS hoặc NAS chia sẻ.
- [ ] **N2.** Kiểm tra qua File Explorer trên mạng thật, thử nhiều tài khoản có quyền khác nhau và xác nhận thu hồi quyền sau khi khởi động lại.
- [ ] **N3.** In qua máy khác, chia sẻ máy in từ NOVIRA và in trực tiếp qua mạng. Xác nhận từng đường in bằng bản in thật.

## Sau lượt đầu

- **Hệ thống (S2).** Máy ảo chọn Firefox cho HTTPS dù hồ sơ mặc định còn trỏ đến Chrome. Cần thử mở trình duyệt từ nút Đăng nhập Google, nhận kết quả, hủy đăng nhập và mất mạng.
- **Bridge (B3).** Đơn giản hóa danh sách ứng dụng và giữ đường mở Zalo quen thuộc. Chỉ bỏ mục tải trùng khi đã có cách cập nhật thay thế. Cài mới HTKK, xuất XML mẫu, mở và in bằng iTaxViewer. UltraViewer xếp sau ba ứng dụng này.
- **Giao diện (D5, D7).** Kiểm tra Win+P với màn hình ngoài, Alt+F4 trên nền desktop và trong ứng dụng. Đã thử hai lượt Hoàn tác bằng tệp mẫu. Cần nhấn Delete trong cửa sổ quản lý tệp và thử khi trùng tên.
- **Kiểm thử (Q2, Q3).** Thử nâng và hạ từng gói, kiểm lại dữ liệu. Sau khi tích hợp, đối chiếu các gói trên ISO, trong phiên Live và trên máy đã cài.

## Những việc vẫn cần hoàn thành trước bản 0.1

- [ ] Lặp lại khởi động nguội BIOS và UEFI trên máy thật sau khi tháo bộ cài. Kiểm tra màn hình đen, nhân dự phòng, quyền gắn USB và máy in thật.
- [ ] Kiểm tra bộ gõ, dữ liệu và phím mũi tên trong GridCraft. Xác nhận từng ô giữ đúng giá trị sau khi nhập, di chuyển và hoàn tác.
- [ ] Đo thời gian hiện vùng nhận tệp của Zalo. Trên máy thật, Files6.ole2 đã nhận nhiều lượt kéo và mở đúng hai thư mục. Cần kiểm tra lại sau nâng cấp.
- [ ] Hoàn thành [các điều kiện của bản 0.1](ROADMAP.md), gồm hiệu năng trên máy 4 GB, danh mục ứng dụng, phục hồi, bảo mật và quyền riêng tư.

Xem [kế hoạch thử chi tiết](docs/r8-field4-plan.md) và [kết quả theo bản dựng](docs/tinh-trang.md).

## Tiếp nhận lỗi từ người thử

Bạn hãy ghi phiên bản NOVIRA, gói cài thêm, các bước ngắn nhất để gặp lỗi, điều bạn mong đợi và điều thực tế xảy ra. Nếu sự cố chỉ xuất hiện trên một máy, hãy thêm mẫu máy và thiết bị liên quan. Không gửi mật khẩu, mã QR hoặc nội dung trò chuyện.

Chúng tôi ghi lại cách tái hiện, chuyển lỗi đến nhóm phụ trách và kiểm tra lại trên đúng phiên bản. Một thay đổi có trong mã nguồn có thể chưa nằm trong ISO bạn đang dùng. Xem [cách chúng tôi kiểm tra bản sửa](docs/field-work.md).

## Ghi chép từ các mốc trước

Các bảng và danh sách bên dưới lưu kết quả tại thời điểm thử từng bản. Trạng thái cũ giúp đối chiếu lỗi tái phát. Danh sách đầu trang phản ánh thứ tự ưu tiên hiện tại.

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

Xem các mục tiêu của Windows Bridge trong [yêu cầu cập nhật và ca kiểm thử](docs/architecture/novira-bridge-updates.md).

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
