# Sau R8 Field 4 · Kế hoạch ngày 23/12/2026

Giữ nền Mint 22.3 và Ubuntu 24.04 LTS. Mốc kế tiếp của 0.1 là cập nhật được máy đang dùng mà không phải cài lại hoặc mất thiết lập. Bảng này bổ sung [lộ trình](../ROADMAP.md) và [việc đang làm](../TASKS.md). Chúng tôi đã mô phỏng một số lỗi ở S1 và B4. Các bước kiểm tra dưới đây trên máy đã cài vẫn **chưa chạy**.

## Mốc đã xác nhận và thứ tự thực hiện

Trên máy thật, chúng tôi đã kéo thả nhiều tệp liên tiếp vào Zalo với Bridge Files6.ole2. Vùng nhận đôi lúc hiện chậm. Hai nút Màn hình nền và Tài liệu Zalo chỉ xuất hiện trong hộp tệp được hỗ trợ của Zalo đã cài, tùy quyền thư mục. Hộp chuyển kho và các ứng dụng khác vẫn giữ giao diện cũ. Chúng tôi sẽ dùng bản này để đo độ trễ khi thử bản sửa tiếp theo.

| Mốc | Phụ trách | Kết quả phải có trước khi đi tiếp |
| --- | --- | --- |
| 1 · S1 | Hệ thống | Bảo toàn nhấp đúp và Thông tin hệ thống qua cập nhật Mint trên máy đã cài |
| 1 · B4 | Windows Bridge | Bridge, Start và App Center hiển thị đúng tên và cùng ghi nhận khi gỡ ứng dụng. Dữ liệu vẫn còn |
| 1 · D6 | Desktop & UX | So sánh 100% và 125% trên màn hình 14 inch, chỉnh tỷ lệ ở một nơi, tránh phóng to hai lần |
| 1 · Q1 | QA & Release | Bảng ca thử độc lập, kết quả bản cũ cho S1, B4, D6 và danh sách điều kiện còn thiếu |
| 2 · S2 | Hệ thống | Từ Google mở được trình duyệt, quay lại được hoặc báo lỗi có thể xử lý |
| 2 · B3 | Windows Bridge | Sau B4, sắp xếp lại danh sách ứng dụng và thử cập nhật Zalo trước khi bỏ mục tải trùng |
| 2 · D5 → D7 | Desktop & UX | Rà xung đột phím theo ngữ cảnh, hoàn tác đúng thao tác trong Nemo |
| 2 · Q2 | QA & Release | Kiểm từng gói đã nhận, nâng và hạ trên bản sao, thử kết hợp và phục hồi |
| 3 · Q3 | QA & Release | Khi có ISO ứng viên, kiểm gói trong ảnh, Live, hệ đã cài và sau cập nhật |
| Xuyên suốt | Điều phối | Giao việc, giữ phần dùng chung, duyệt gói, dựng ISO khi đủ điều kiện và sao lưu |

Chúng tôi bắt đầu S1, B4, D6 và Q1 song song. Nhóm kiểm thử dùng bản cũ để ghi kết quả đối chiếu, sau đó thử từng gói khi có phiên bản, mã kiểm tra và hướng dẫn hoàn tác. Nếu phát hiện lỗi nghiêm trọng, chúng tôi tạm dừng tích hợp gói liên quan.

Bản vá GridCraft chỉ được xem xét lại khi di chuyển đúng số ô, giữ đủ dữ liệu và hoàn tác chính xác. Với Bridge, chúng tôi ưu tiên Zalo, HTKK và iTaxViewer trước UltraViewer.

## Mạng văn phòng

Một phòng kế toán có thể lưu chứng từ trên máy Windows, mở bảng tính từ NOVIRA và in qua máy nối USB ở bàn bên. Chúng tôi sẽ kiểm tra từng bước riêng. Thấy tên máy trong danh sách chưa đủ để xác nhận có thể mở tệp hay in ra giấy.

| Việc | Tình huống cần thử | Điều kiện để ghi nhận đạt |
| --- | --- | --- |
| N1 · Mở tài liệu dùng chung | Từ trình quản lý tệp của NOVIRA, tìm máy trong mạng hoặc nhập thẳng địa chỉ thư mục. Thử với Windows 10 và 11, Linux, macOS và ổ lưu trữ mạng (NAS) hỗ trợ SMB | Ghi riêng kết quả tìm máy và kết nối trực tiếp. Mở, sửa, lưu lại tệp có dấu theo đúng quyền. Máy bên kia đọc được đúng bản vừa lưu |
| N2 · Chia sẻ từ NOVIRA | Chọn một thư mục, cho một tài khoản chỉ đọc và một tài khoản được ghi. Thử từ Windows, một máy NOVIRA khác, Linux và macOS | Người lạ không vào được. Người chỉ đọc không sửa hay xóa được. Dừng chia sẻ rồi thử lại cả phiên đang mở và kết nối mới. Tệp gốc còn nguyên |
| N3 · Máy in dùng chung | NOVIRA in qua máy Windows, qua máy Linux và trực tiếp tới máy in mạng. Thử chiều ngược lại khi NOVIRA chia sẻ máy in USB cho các máy khác | Ghi riêng từng chiều, hệ điều hành, mẫu máy và cách kết nối. Kiểm tra bản in tiếng Việt nhiều trang trên giấy, quyền in, hủy lệnh và nối lại sau mất mạng. Không in trùng |

**Lượt đầu trên R8 Field 4.** Nhóm kiểm thử ghi kết quả N1–N3 trên bản cài gốc, ưu tiên Windows 10/11. Nhóm hệ thống kiểm tra những gì cần cài thêm khi muốn chia sẻ. Nhóm giao diện kiểm tra xem người dùng có tìm được thư mục, nhận ra quyền của mình và biết cách dừng chia sẻ hay không. Sau mỗi lần nâng cấp, chúng tôi sẽ lặp lại các bước trên máy 2 nhân, RAM 4 GiB.

**Bảo vệ dữ liệu.** Dùng thư mục và tài khoản thử. Kiểm tra hai máy cùng sửa một tệp, ngắt mạng trong khi lưu và kết nối lại sau khi khởi động. Nếu ứng dụng không hỗ trợ sửa đồng thời, phải cảnh báo hoặc mở chỉ đọc để tránh ghi đè. Kiểm tra việc chuyển từ mạng văn phòng sang Wi-Fi công cộng. Không tự chia sẻ thư mục cá nhân hoặc máy in.

## QA độc lập và bàn giao

| Ca | Đối chứng bắt buộc | Điều kiện chặn bàn giao |
| --- | --- | --- |
| Q1 · S1 | Cùng hệ đã cài trước nâng, sau nâng và sau đăng nhập mới. So lúc thay từng gói và cả đợt | Mất nhấp đúp, sai nhận diện, hiện lại nút tải dữ liệu |
| Q1 · B4 | Cài ứng dụng ngoài danh mục có tên khác tên tệp. So tên và mã bản cài ở hai nơi. Thử hủy, gỡ, giữ dữ liệu và cài lại | Xóa nhầm, cấp nhầm quyền, ứng dụng còn chạy nhưng bị ẩn hoặc đã gỡ vẫn hiện |
| Q1 · D6 | Màn đơn, màn ngoài, quay lại tỷ lệ cũ và đăng nhập lại | Phóng hai lần, mất tùy chọn, không thể hoàn tác |
| Q2 · Từng gói | Kiểm phiên bản, băm, dữ liệu giả trước và sau nâng, hạ, khởi động lại. Đối chiếu đường OTA riêng nếu có bản thử được phép | Gói không khớp, thiếu phục hồi, thay đổi dữ liệu ngoài phạm vi |
| Q3 · Ảnh cài | Đối chiếu danh sách gói và băm với bản đã thử. Thử BIOS, UEFI và nhánh dự phòng trên 2 nhân, 4 GiB, tháo ISO trước khi khởi động từ đĩa | Sai bản, không khởi động, lỗi hồi quy hoặc thiếu kết quả thuộc phạm vi phát hành |

Mỗi ca ghi bản gốc, bản cần kiểm, môi trường, bước thử, kỳ vọng, thực tế, bằng chứng, kết quả và người nhận lỗi. Mặc định **chưa chạy**. Tách lỗi đã tái hiện khỏi lỗi đã sửa. QA chuyển ca lỗi cho bên sửa và chạy lại đúng bản mới. Đánh giá OTA không cho phép bật kênh, ký hay phát hành.

## S1 · Chống mất tùy chỉnh sau cập nhật

1. Tạo bản sao R8 Field 4 đã cài, lưu điểm phục hồi đã thử. So bản gốc và bản có công cụ nhấp đúp r8.2. Ghi phiên bản gói, chủ sở hữu tệp, băm, Exec và tiến trình thực khi mở từ Start, Win+I và Cài đặt. So trước cập nhật, ngay sau, sau đăng xuất và sau khởi động nguội. Không kết luận từ bản Live.
2. Thử cài lại cùng phiên bản, sau đó cập nhật thật từng gói Cinnamon và MintReport rồi cập nhật cùng đợt. Phân biệt tệp bị thay, lối vào bị đổi, cửa sổ cũ còn chạy và mã mới không tương thích. Công cụ nhấp đúp hiện chỉ xử lý nguồn đã nhận diện. Khi gặp lỗi, Thông tin hệ thống có thể mở lại MintReport gốc.
3. Ưu tiên đóng gói trang Thông tin hệ thống riêng để NOVIRA có thể mở trang này ngay cả khi MintReport thay đổi. Đọc đúng bản dựng NOVIRA, bản nền, kernel đang chạy và Cinnamon thực tế. Giữ công cụ chẩn đoán riêng. Nếu Mint đổi API, vẫn có trang cục bộ và nút sao chép, không tự mở giao diện tải lên. Không sửa tên bản nền để đánh lừa APT.
4. Với lưới Settings, dùng cơ chế cấu hình được hỗ trợ nếu có. Nếu cần bản dẫn xuất, tạo trong vùng gói NOVIRA, theo phiên bản đã kiểm. Sau giao dịch dpkg, kiểm lại các tệp và điểm vào liên quan, cập nhật nguyên tử, chạy lặp an toàn. Lúc đăng nhập chỉ kiểm và báo một lần nếu có sai lệch. Nguồn lạ phải giữ đường mở Settings an toàn, thông báo cần tương thích và giữ cập nhật bảo mật hoạt động. Không ghi đè mù hoặc khóa phiên bản Mint.
5. Nghiệm thu bằng chuột và touchpad. Một nhấp chỉ chọn, hai nhấp mở đúng một mục, Enter vẫn mở. Kiểm logo, tên, phiên bản, sao chép, không có nút Pastebin. Thử nguồn lạ, thiếu tệp, dpkg bận và gỡ gói. Không coi băm khớp là đủ.

## B4 · Tên ứng dụng và gỡ cài đặt

HWiNFO và 7-Zip là ví dụ về ứng dụng ngoài danh mục. Bridge và App Center cần đọc tên do bộ cài đăng ký trong Wine. Chỉ dùng tên để hiển thị. Khi nhiều ứng dụng dùng chung một hồ sơ, giữ một mã bản cài và không tự gỡ theo tên. Sau khi gỡ, đối chiếu các tệp còn lại trước khi ẩn mục. Một mã thoát hoặc một thư mục còn sót chưa đủ để kết luận.

- Tái hiện HWiNFO và 7-Zip từ bộ cài bên ngoài, so thêm một ứng dụng portable và hai ứng dụng trùng tên. Theo dõi đường đi từ nhận diện, bản kê Bridge đến mục hiển thị trong App Center. Giữ định danh ổn định theo hồ sơ và ứng dụng, độc lập với tên và phiên bản.
- Ưu tiên DisplayName của bản cài đã đối chiếu, rồi ProductName hoặc FileDescription của EXE chính, tên lối tắt hợp lệ và cuối cùng tên tệp dễ nhận biết. Lọc ký tự điều khiển, độ dài và tên chung. Không chạy EXE để đọc tên. Đọc lại mục cũ mà không cài mới hay tạo bản trùng.
- Đo riêng mã trả về của trình gỡ, tiến trình con, hộp dọn lối tắt và bước kiểm kê lại. Mã 1 chưa chứng minh thành công hoặc thất bại. Chờ tiến trình kết thúc có giới hạn, kiểm khóa gỡ, tệp chính và bản kê. Nếu mâu thuẫn, báo cần kiểm tra lại thay vì xóa hồ sơ. Khi xác nhận đã gỡ, chỉ dọn lối tắt thuộc ứng dụng theo lựa chọn và làm mới cả hai danh sách ngay, kiểm lại sau reboot.
- Thử gỡ thành công, hủy, mã khác 0, còn tệp, từ chối dọn shortcut, lỗi làm mới và cài lại. Tệp người dùng, ứng dụng chung hồ sơ và thư mục ngoài phải nguyên vẹn.

## S2 · Đăng nhập Google

Phân biệt chọn nhà cung cấp, nút Đăng nhập, mở HTTPS trong trình duyệt mặc định và trả kết quả về dịch vụ tài khoản. Lần thử cũ chỉ tới bảng đăng nhập. Kiểm mạng, giờ, dịch vụ GOA trên D-Bus, trình xử lý HTTPS và goa-oauth2, cửa sổ bị che, hồ sơ mới và cũ. So Firefox với trình duyệt mặc định khác. Không ép đổi trình duyệt. Thử cả hủy, mất mạng và thiếu trình xử lý. Người thử tự xác thực bằng tài khoản kiểm thử được phép. Không ghi URL đăng nhập, mã hoặc nội dung tài khoản.

## B3 · Bridge và App Center

Gói desktop tạo novira-get-zalo.desktop, trong khi gói giao diện App Center đã có bước chuyển mục này ra khỏi Start bằng dpkg-divert. Kiểm đúng gói sở hữu, cache menu và bản sao của tài khoản sau nâng/hạ. Không xóa lệnh novira-get-zalo mà App Center còn dùng. Kiểm riêng mục Tệp Zalo trước khi quyết định ẩn mục nào.

App Center là nơi tìm, tải và cập nhật. Bridge mở vào **Ứng dụng đã cài**, mỗi ứng dụng có tên, phiên bản, trạng thái, Mở và menu Quyền, Sửa, Gỡ. Đặt Cài từ tệp ở vị trí dễ tìm, dồn công cụ chẩn đoán vào Nâng cao. Đối chiếu trên màn hình nhỏ và 125%.

Phân biệt mục tải bộ cài, mục quản lý tệp và lối chạy Zalo. Chỉ bỏ mục tải trùng do NOVIRA quản lý khi có gói cập nhật thay thế đã thử từ App Center trên máy cũ và mới. Giữ lối mở Zalo, tệp nhận, quyền và đường cài từ ngoài. Kiểm không cài trùng khi cập nhật. Đo nhiều lần từ khi rê vào đến lúc hiện vùng nhận. Thử hủy giữa chừng, đính kèm, lưu và chụp vùng. Không áp thư mục Zalo cho HTKK hoặc iTaxViewer. Kiểm cài mới, gõ, lưu, khởi động lại, xuất XML giả từ HTKK, mở, cuộn, in và lưu PDF bằng iTaxViewer trên cùng bản Bridge.

## D6 · Một nơi chỉnh giao diện

Đưa tùy chọn NOVIRA vào cùng điểm vào Giao diện của Cinnamon. Tỷ lệ toàn màn hình mở đúng mục Màn hình của Cinnamon. Chữ và thanh tác vụ là tùy chỉnh riêng, không tự nhân đôi khi đã phóng toàn màn hình. Giữ tùy chọn cá nhân, có xem trước và quay lại khi không xác nhận. Thử màn 14 inch Full HD ở 100% và 125%, gắn và tháo màn ngoài, đăng nhập lại, kiểm chuột và hộp thoại.

## D5 · Danh mục phím dự kiến

Đối chiếu cấu hình thực tế, ghi nhận xung đột và giữ phím người dùng đã đổi. Kiểm trong cửa sổ thường, toàn màn hình, Wine và khi chỉ có desktop. Không chiếm phím trong phiên khóa hoặc hộp xác thực.

| Phím | Hành vi cần kiểm hoặc bổ sung |
| --- | --- |
| Win+P | Chọn chỉ màn chính, nhân đôi, mở rộng hoặc chỉ màn phụ khi có thiết bị, tự quay về nếu không xác nhận |
| Alt+F4 | Đóng cửa sổ đang dùng, tôn trọng nhắc lưu. Chỉ khi nền desktop có tiêu điểm mới mở menu nguồn, Esc hủy, không tự tắt |
| Win, Win+S, Win+I, Win+E | Start, tìm kiếm, Cài đặt, quản lý tệp |
| Win+D, Win+L, Alt+Tab | Hiện và khôi phục desktop, khóa phiên, chuyển cửa sổ |
| Win+←, →, ↑, ↓ | Ghép cửa sổ, phóng to và khôi phục |
| Ctrl+Shift+Esc, Win+R | Quản lý tác vụ, chạy lệnh |
| Print Screen, Win+Shift+S | Lưu ảnh có thông báo, chọn vùng. Kiểm xung đột với ZaloCap |
| F2, Delete, Ctrl+Z | Đổi tên, đưa vào thùng rác, hoàn tác đúng thao tác trong trình quản lý tệp |

## D7 · Hoàn tác xóa

Ưu tiên dùng lịch sử thao tác của Nemo. Chỉ sau khi chuyển vào thùng rác thành công mới hiện **Hoàn tác** cho đúng lô vừa xóa ở Desktop hoặc cửa sổ Nemo. Không gửi Ctrl+Z toàn cục. Kiểm xóa nhiều tệp, hai lô liên tiếp, trùng tên, đường dẫn gốc đã mất, ổ tháo rời, hết thời gian và thùng rác đã dọn. Không ghi đè tệp mới. Xóa vĩnh viễn hoặc Shift+Delete không được hứa khôi phục.

## Chọn gói hay ISO

Ưu tiên gói sửa riêng cho S1 và B4, phát thử độc lập khi đã kiểm nâng, hạ, dữ liệu cũ và khởi động lại. S2, B3, D5–D7 chỉ đi theo gói nếu có thể cô lập và hoàn tác. Không bật tự cập nhật khi chưa kiểm nguồn, chữ ký, điểm phục hồi và xử lý lỗi. Máy đang chạy Files6 chưa cần cài lại.

Dựng ISO ứng viên khi thay đổi thuộc khởi động, trình cài, mặc định người dùng mới hoặc khi các gói ổn định cần hợp nhất cho máy cài mới. Trước khi giao, đối chiếu phiên bản và băm trong ảnh, Live và hệ cài. Lặp BIOS, UEFI mặc định và dự phòng, tháo ISO, khởi động nguội, cập nhật Mint, thử lại S1–D7 trên 2 nhân và 4 GiB. Giữ các hạng mục chưa đóng về màn đen UEFI, USB, hiệu năng, sao lưu và phục hồi, bảo mật và quyền riêng tư. Ghi rõ hạng mục chưa đạt, không phát hành công khai từ kết quả thử.
