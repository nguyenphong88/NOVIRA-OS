# NOVIRA 0.1 · Kết quả thử nghiệm ngày 29/12/2026

**30/12/2026 · [Phạm vi NOVIRA Office](novira-office.md)** gồm 112 thao tác của bốn ứng dụng chọn cài trong Kho thử nghiệm Field 11.4.2. Chỉ năm thao tác Bảng tính có kết quả trực tiếp trên phiên Live của bản này trong bảng tra. Chưa nghiệm thu hoặc phát hành Field 11.4.2. Các kết quả bên dưới ghi theo từng bản cũ.

**[Field 11.3.1](#r8-field-1131) đang được thử nội bộ.** Chưa có bộ cài công khai. [Tra các thao tác quen thuộc trên Windows](tu-windows-sang-novira.md).

> **Dừng sử dụng bộ cài Field 10 và Field 11a.** Hai bản này đã bị thu hồi vì có chứa khóa riêng của máy dựng. Không cài đặt hoặc đăng ký khóa kèm theo. Nếu đã đăng ký, hãy báo riêng cho nhóm dự án. Đừng gửi khóa hoặc tự đặt lại firmware.

## R8 Field 11.3.1

**Đã kiểm tra trên máy ảo**

- Nhóm đã cài đặt và khởi động từ ổ đĩa trên hai máy ảo x86-64, mỗi máy hai nhân và 4 GiB RAM. Cả hai lượt BIOS và UEFI đều cần mở lại Terminal khi công cụ kiểm tra hết thời gian chờ.
- Trong phiên chạy thử từ bộ cài, nhóm đã kiểm tra sáu trường hợp nhập liệu trong Bảng tính sau khi nâng ứng dụng. Khi chuyển ô nhanh, hãy kiểm tra cả dấu tiếng Việt và vị trí con trỏ.

**Hai lỗi khi thử tài liệu mẫu**

- **PDF.** Trên giao diện, nhóm nhập danh sách 1.001 dòng để tìm chữ cần che. Bản nháp chỉ giữ 1.000 dòng đầu. Một cụm từ dài cũng bị mất dấu tiếng Việt ở cuối. Nhóm dừng trước khi áp dụng vĩnh viễn. Không dùng bản này để che thông tin nhạy cảm.
- **Văn bản.** Khi nhóm dùng API của ứng dụng để thay hai đoạn bằng ba đoạn, đoạn cuối vùng thay mất kiểu **Tiêu đề 2** và dấu kết thúc đoạn mất định dạng đậm. Hoàn tác khôi phục đúng định dạng. Lỗi xuất hiện lại khi làm lại và vẫn còn sau khi mở lại bản sao DOCX. Chưa kiểm tra thao tác tương đương trên giao diện.

**Lỗi đã gặp** · Sau lần đăng nhập đầu trên máy ảo UEFI, `Alt + F4` có thể đóng được cửa sổ nhưng chưa mở được bảng nguồn trên màn hình nền. Dùng Start để tắt máy.

**Đang thử** · Còn phải xác nhận việc cập nhật, mở lại và gọi bằng Zalo PC, in qua mạng, truy cập thư mục Windows và hoạt động trên từng máy thật. Chưa mở cập nhật hệ thống qua mạng.

## Lịch sử thử nghiệm

## R8 Field 9.1

**Tôi có thể làm gì trên bản này?**

- [Cài nhiều phông chữ](huong-dan-su-dung.md#cài-phông-chữ) từ một thư mục. Trên máy ảo đã cài NOVIRA, chúng tôi đã mở menu chuột phải, xem mẫu tiếng Việt của bộ DejaVu và thấy đủ tám tệp. Chúng tôi đã thử ghi phông và bỏ qua tệp trùng trên Field 8 với cùng trình cài.
- [Cài riêng từng ứng dụng văn phòng](huong-dan-su-dung.md#novira-office) khi không có mạng. Bảng tính đã hiện chữ “ăn” ngay trong ô trước dấu cách. Trong 11 lượt có nhập liệu khi thử gói mới, 10 lượt lưu và mở lại đúng. Một lượt vẫn ở ô cũ sau khi nhấn Enter. Hãy thử trên bản sao.
- Dùng Bridge B4.10 để thử **HTKK 5.8.9** và **iTaxViewer 2.8.4**. Với HTKK, giữ `setup.exe`, `HTKK.msi` và `Data1.cab` cùng thư mục sau giải nén. Mở bộ cài qua Bridge và kiểm tra tùy chọn Wine Mono. Với iTaxViewer, có thể chọn một tệp XML hoặc cho đọc thư mục Tài liệu/iTaxViewer qua ổ D và Màn hình nền qua ổ E trong phiên đó. Vẫn cần thử trọn quy trình bằng hồ sơ mẫu.

**Máy nào đã được thử?** Hai máy ảo, mỗi máy hai nhân và RAM 4 GiB. Cả BIOS và UEFI đều vào được màn hình làm việc từ ổ đã cài sau khi tháo ISO. Lượt UEFI có tăng tốc WHPX dừng trước màn hình dùng thử. Lượt dùng chế độ mô phỏng TCG đã qua. Cần thử trên máy thật, với màn hình ngoài, máy Windows cùng mạng và máy in.

**Tôi đang dùng bản cũ, máy có tự lên 9.1 không?** Chưa. Nút Làm mới trong Kho ứng dụng kiểm tra những gì máy đang có. [Lộ trình](../ROADMAP.md) tách phần cập nhật hệ thống, Kho ứng dụng và từng ứng dụng. Hãy giữ dữ liệu đã sao lưu và tránh cài đè chỉ để thử một tính năng.

## Cách kiểm tra bản đang dùng

Với bản thử mới, mở Terminal rồi gõ `cat /etc/novira-field-version`. Nếu kết quả là `11.3.1`, bạn đang dùng Field 11.3.1. Khi báo lỗi, hãy ghi lại con số này và thao tác vừa thực hiện. Nếu máy báo không có tệp, đối chiếu với tên bộ cài ban đầu.

### Các bản cũ

Trên Field 9.1, thông tin hệ thống của Bridge vẫn ghi `R8 Field 9`. Hãy ghi cả tên ISO ban đầu nếu bạn còn giữ.

Để kiểm tra, mở Terminal và chạy hai lệnh sau. Lệnh đầu cho biết bản cài ban đầu. Lệnh sau cho biết phiên bản Bridge hiện có trên máy.

```sh
cat /etc/novira-bridge-build
dpkg-query -W novira-windows-bridge
```

Nếu dòng đầu ghi `R8 Field 4` và phiên bản Bridge kết thúc bằng `files6.ole2` hoặc `files6.ole2.b4.6`, bạn đang dùng Field 4 với bản vá riêng. Khi báo lỗi, bạn chỉ cần ghi hai phiên bản và thao tác gây lỗi.

Xem kết quả của [Field 8](#r8-field-8), [Field 7](#r8-field-7), [Field 6](#r8-field-6) hoặc [Field 5](#r8-field-5). Bảng dưới đây tóm tắt các bản cũ hơn.

| Bản thử | Đã kiểm tra | Còn cần kiểm tra |
| --- | --- | --- |
| R8 Field 4 và Bridge Files6.ole2 | Kéo nhiều tệp liên tiếp vào Zalo trên máy thật. Hộp chọn tệp mở được hai thư mục đã cấp quyền | Đo thời gian chờ vùng nhận tệp và kiểm tra lại sau khi nâng cấp |
| ISO R8 Field 4 | Cài và khởi động lại từ đĩa trên máy ảo BIOS và UEFI. Máy BIOS đọc, ghi được tệp trên USB giả lập | Màn hình đen không liên tục, USB thật, lỗi sau cập nhật Mint và đánh giá bảo mật |
| R8 thử trên bản sao R7 | Nâng 340 gói, thêm 6 gói, gồm Linux 7.0 HWE. Không gỡ gói nào | Kết quả này chỉ áp dụng cho bản sao R7 |
| [Field 3 cho R7](novira-r7-source.md) | Cài ba gói thử rồi khôi phục ba gói gốc trên R7 Live ngoại tuyến | Chưa kiểm tra đầy đủ tải ứng dụng, gõ và gọi trên cấu hình này |
| R7 | Cài mới và khởi động lại từ đĩa trên máy ảo BIOS và UEFI, 2 nhân, 4 GiB RAM | Độ ổn định, phần cứng và bảo mật |

## R8 Field 8

Chúng tôi đã cài bản này trên máy ảo hai nhân, RAM 4 GiB, lần lượt với BIOS và UEFI. Sau khi tháo ISO, cả hai máy đều vào lại Cinnamon từ ổ đã cài.

Trên máy UEFI, chúng tôi đã mở bảng nguồn bằng Alt+F4 từ màn hình nền, mở phần Hiển thị bằng Win+P và khôi phục tệp vừa chuyển vào Thùng rác bằng nút **Hoàn tác**. Tệp lấy lại có đúng nội dung ban đầu. Cần thử tiếp với máy thật và màn hình thứ hai.

Hai điểm cần lưu ý khi thử bản này

- **Bảng tính.** Khi gõ thẳng vào ô đang chọn, chữ tiếng Việt có thể chưa hiện trong lúc ghép dấu. Hãy thử với một bảng trống và kiểm tra lại sau khi lưu, đóng rồi mở tệp.
- **Firefox.** Nếu thấy phiên bản đề xuất chứa `1snap1`, hãy bỏ qua riêng mục đó. Trên máy thử ngoại tuyến, gói này cần một thành phần không có sẵn nên thao tác cài mô phỏng đã dừng. Chúng tôi vẫn giữ bản Firefox của Mint.

## R8 Field 7

Field 7 giữ bốn bộ cài trong máy. Mở **App Center → Gợi ý → Văn phòng NOVIRA**, chọn Văn bản, Bảng tính, PDF hoặc Trình chiếu rồi bấm **Cài đặt**. Bạn có thể chọn từng ứng dụng khi đang ngoại tuyến.

Chúng tôi đã cài lên hai ổ ảo trống, tháo bộ cài và khởi động lại từ từng ổ. Cả máy BIOS lẫn máy UEFI đều có hai nhân và RAM 4 GiB. Sau khi đăng nhập, App Center nhận đủ bốn ứng dụng ở trạng thái chưa cài. Bản này giữ nhân Linux 7.0.0-44-generic và Bridge B4.8 của Field 6.

Trên máy thật, chúng tôi cần kiểm tra bước nhập mật khẩu quản trị, cách hiển thị phông chữ, gõ tiếng Việt và mở lại tài liệu. Bạn nên thử bằng bản sao tài liệu.

## R8 Field 6

**Nút Hoàn tác đang thử riêng.** Trong cửa sổ Tệp rộng 800 pixel, nút chữ bị khuất. Chúng tôi đổi sang biểu tượng mũi tên cong ngay bên trái ô tìm kiếm. Khi thử trên máy ảo, chúng tôi đưa hai tệp vào Thùng rác, nhấp nút để lấy lại cả hai, rồi làm lại với một tệp ngay trong cửa sổ đó. Cả tên và nội dung đều được giữ nguyên. Nút này làm cùng việc với Ctrl+Z. Nếu bạn đổi tên tệp sau khi xóa, thao tác được hoàn tác trước là lần đổi tên.

**Alt+F4 trên màn hình nền.** Hộp Nguồn đã nhận phím Esc ngay khi mở và vẫn hoạt động sau khi khởi động lại. Các nút trong hộp xem thử chỉ ghi nhận lựa chọn. Trên Field 6, bạn vẫn dùng menu chính để tắt máy.

**Nếu bạn còn tài liệu chưa lưu.** Trong một phép thử riêng, chúng tôi để mở một bản nháp trong Xed rồi yêu cầu Cinnamon tắt máy và khởi động lại. Cả hai lần, Cinnamon đều báo còn tài liệu chưa lưu. Khi chọn Hủy, bản nháp vẫn mở. Sau khi lưu và khởi động lại, chúng tôi kiểm tra được nội dung tệp còn nguyên. Các ứng dụng khác có thể xử lý bản nháp theo cách riêng.

Field 6 có thêm hai tiện ích để mở thư mục trên máy Windows và chia sẻ thư mục từ NOVIRA. Bạn tự chọn lúc nào bật chia sẻ. Nếu muốn cài Zalo PC, bạn có thể tải bộ cài riêng trong Kho ứng dụng.

Bản cài có 2.238 gói, gồm Bridge B4.8, App Center B4.1, công cụ nhận diện ứng dụng Windows QA6 và gói Desktop .18. Phiên bản nhân Linux là `7.0.0-44-generic`.

| Bước | Kết quả trên máy ảo 2 nhân, RAM 4 GiB |
| --- | --- |
| Cài bằng BIOS, tháo ISO và bật lại | Vào được Cinnamon. App Center hiện thẻ tải Zalo. |
| Cài bằng UEFI, tháo ISO và bật lại | Máy dùng mục khởi động mặc định, vào Cinnamon và nhận đúng các phiên bản gói. |
| Kiểm tra chia sẻ sau khi cài | Dịch vụ tắt và chưa có thư mục nào được chia sẻ. |
| Bật rồi tắt chia sẻ trong phiên Live | Lần đầu bị từ chối. Sau khi nạp lại cấu hình dịch vụ, thao tác thành công trong mạng ảo trên cùng máy. |

**Khi dùng máy ảo UEFI, chúng tôi gặp gì?**

- **Gõ tiếng Việt trong Xed.** Chúng tôi gõ “chồng tiếng Việt” hai lần, một lần bằng Telex và một lần bằng VNI. Sau khi lưu và đóng Xed, cả hai tệp đều giữ đúng dấu.
- **Tìm và mở ứng dụng.** `Win + S` tìm được Nemo. `Win + E` mở thư mục cá nhân ở lần thử lại. Lần đầu, cửa sổ dòng lệnh nhận nhiều chữ `e`.
- **Khôi phục tệp trong Nemo.** Lần đầu đưa tệp vào Thùng rác, chúng tôi không thấy nút **Hoàn tác** nhưng nhấn `Ctrl + Z` thì tệp trở về chỗ cũ. Ở lần thử sau, chúng tôi mở rồi đóng menu chuột phải trước khi xóa. Lần đó nút xuất hiện và khôi phục đúng tệp.
- **Mở Cài đặt hệ thống.** `Win + I` mở được lưới biểu tượng. Nhấp một lần chỉ chọn **Hiệu ứng**. Chúng tôi phải thử nhấp đúp lần thứ hai mới mở được mục này.
- **Đóng cửa sổ.** `Alt + F4` đóng được ứng dụng. Trên màn hình nền của Field 6, tổ hợp này chưa mở được hộp thoại tắt máy.
- **Dùng hai màn hình.** Trên máy ảo, `Win + P` chuyển từ nhân đôi sang mở rộng. Hai lần nhấn tiếp theo vẫn để màn hình ở chế độ mở rộng. Nếu gặp tình trạng này, bạn có thể mở **Cài đặt hệ thống → Hiển thị** để chọn lại bố cục.

**Những gì chưa có trong bản cài.** Tiện ích in thử tạo được PDF tiếng Việt hai trang. Chúng tôi đã xem từng trang và kiểm tra tệp sau khi gỡ tiện ích. Khi thử cập nhật danh mục, bản thử từ chối dữ liệu sai chữ ký và giữ danh mục đã nhận trước đó.

**Win+P trên bản thử đầu tiên.** Tùy chọn này mở thẳng bảng **Hiển thị** để bạn chọn cách dùng màn hình phụ. Trên máy ảo có hai màn hình, khi giữ Win+P khoảng một giây rưỡi, chúng tôi thấy tám cửa sổ cùng mở. Bản sửa giới hạn mỗi phiên ở một cửa sổ mở từ phím tắt này.

**Hoàn tác trong cửa sổ Tệp.** Nút mới đã trả lại cả hai tệp khi chúng tôi bấm ngay sau khi xóa. Ở lần thử tiếp theo, chúng tôi xóa B và C cùng lúc rồi tạo một tệp B mới. Khi bấm Hoàn tác, chỉ C trở về. B mới vẫn ở thư mục ban đầu, B cũ vẫn trong **Thùng rác**. Nếu gặp trường hợp này, hãy kiểm tra Thùng rác trước khi dọn. Chúng tôi đã thêm lời nhắc vào bản thử tiếp theo, còn chờ kiểm tra trong cửa sổ Tệp.

**Máy dừng trước hay sau logo?** Hai bản sao máy ảo BIOS vào được hệ đã cài sau khi tháo ISO và sau khi khởi động lại. Trước đó, cả BIOS và UEFI đều có lần dừng ở bước khởi tạo bộ định thời trước khi hiện logo. Ở một lượt UEFI khác, màn hình tối sau logo nhưng máy vẫn đọc dữ liệu, rồi hiện con trỏ và thanh tác vụ. Chúng tôi chưa xác nhận nguyên nhân trên máy thật. Khi báo lỗi, bạn hãy cho biết đã thấy logo chưa, có thấy con trỏ không và máy có đang cắm màn hình phụ không.

**Thử lại Win+P.** Giữ phím trên bản thử mới chỉ mở một bảng, cả khi dùng một lẫn hai màn hình ảo. Đóng rồi bấm lại đều mở được. Trên máy hai màn hình, có lần chữ `p` lặp trong cửa sổ Terminal. Bố cục màn hình vẫn giữ nguyên. Chúng tôi đã thử trả phím về mặc định của Cinnamon.

**Nâng cấp và in thử.** Trên bản sao hệ thống tệp của Field 6, chúng tôi đã nâng cùng lúc năm gói mà không phải cài thêm hay gỡ gói nào. Cả 2.238 phiên bản đều khớp với kế hoạch. Trong lần kiểm tra bố cục in A4, cả mẫu cũ và mẫu mới đều giữ đủ tám vạch ở mỗi cạnh trên tệp kết quả. Chúng tôi vẫn cần kiểm tra bằng máy in thật.

Chúng tôi còn cần thử Field 6 trên máy thật, truyền tệp giữa hai máy và in ra giấy. Kết quả [thử với Windows trên Field 5](#mạng-văn-phòng) chỉ áp dụng cho phiên bản và bộ gói của lần thử đó.

## R8 Field 5

Ảnh cài có 2.232 gói. Chúng tôi đã kiểm tra danh sách gói, các tệp của Bridge và App Center cùng cơ chế khôi phục nhấp đúp sau khi Cinnamon cập nhật. Với Field 5 nguyên bản, hai lệnh trên cho biết `R8 Field 5` và phiên bản Bridge có đuôi `files6.ole2.b4.6`.

| Thành phần | Phiên bản trong ISO | Thay đổi so với Field 4 |
| --- | --- | --- |
| Windows Bridge | B4.6 | Nâng cấp |
| Trình kiểm kê ứng dụng Windows | QA6 | Nâng cấp |
| Giao diện App Center | B4.1 | Nâng cấp |
| Gói duy trì nhấp đúp trong Cài đặt hệ thống | 0.1~r8.2 | Bổ sung |
| Hai thư viện camera 32 bit, `libv4l-0t64:i386` và `libv4lconvert0t64:i386` | 1.26.1-4build3 | Bổ sung |

15 bài kiểm tra tĩnh đã đạt. Trong đó, chúng tôi thử thay từng tệp trong 59 tệp của Bridge, trình kiểm kê và giao diện App Center để xác nhận công cụ phát hiện sai lệch.

### Kết quả máy ảo

Chúng tôi đã cài mới với 2 nhân, RAM 4 GiB và tháo ISO trước khi khởi động từ đĩa. Cả hai máy dùng tài khoản thử tự đăng nhập và không kết nối mạng.

| Lượt thử | Kết quả |
| --- | --- |
| BIOS | Cài xong nhưng lần khởi động nguội đầu bằng WHPX bị đen màn hình. Máy vào desktop sau khi khởi động lại. Cùng đĩa đó khởi động được ở chế độ TCG. |
| UEFI mặc định | Với TCG, máy cài xong và tự vào Cinnamon từ đĩa. Với WHPX, trình giả lập dừng trước khi vào hệ điều hành. |
| UEFI dự phòng (noapic) | Vào desktop với đủ hai nhân. Tài khoản thường ghi, đọc và tháo USB giả lập. Sau khi mô phỏng việc ghi đè tệp Cinnamon bằng bản gốc đã biết, hệ thống tự áp lại bản vá nhấp đúp. Đã kiểm tra lại bằng chuột. |

Trên cả hai hệ đã cài, 59 tệp của Bridge và App Center khớp bản đã kiểm. App Center hiển thị Zalo 26.11.12 ở trạng thái chưa tải. Trên UEFI, một nhấp chọn mục Hiệu ứng và nhấp đúp mở mục đó. Trang Thông tin hệ thống hiển thị NOVIRA, không có nút tải thông tin lên Pastebin. Dòng bản dựng chỉ ghi R8, nên hãy dùng lệnh ở đầu trang để xem số Field.

Chúng tôi còn thử nâng và hạ sáu gói trên một bản sao R8 có bộ gói của Field 4. Sau khi hạ gói và khởi động lại, danh sách gói và 37 tệp khớp ban đầu. Vẫn cần thử trên máy cài từ ISO Field 4, cập nhật Mint thực tế và kiểm tra phần cứng. Kết quả này chưa xác nhận nâng cấp tự động cho người dùng.

### Sau khi cài Field 5

**Cập nhật hệ nền.** Trên bản sao ngoại tuyến, nếu chỉ chọn 14 gói Ubuntu, trình quản lý gói dự kiến gỡ tám gói khác. Chúng tôi đã chặn phương án đó, bổ sung hai gói phụ thuộc đúng phiên bản và tạo bản chụp Timeshift. Lượt thử tiếp theo nâng đúng 16 gói, không thêm hoặc gỡ gói nào. Chúng tôi đã kiểm tra lại danh sách sau khi bật máy từ nhân Linux vào phiên dòng lệnh. Đây là thử nghiệm riêng. Field 5 chưa nhận các gói này qua OTA.

**Quay lại trạng thái trước nâng cấp.** Trên một đĩa ảo dùng riêng, chúng tôi đã khôi phục 2.371 mục hệ thống từ bản chụp Timeshift và gỡ 319 mục gỡ lỗi mới. Lần đầu thử vào giao diện, máy dừng ở màn hình đen. Sau khi đổi cách máy ảo chạy hai nhân, chúng tôi đã vào được Cinnamon, kiểm tra danh sách gói khớp với trước khi nâng cấp và xác nhận tệp thử trong thư mục cá nhân còn nguyên. Vẫn cần thử phục hồi bằng USB. Bản chụp trên cùng ổ đĩa không bảo vệ được dữ liệu khi ổ hỏng.

**Máy hai nhân với 4 GiB RAM.** Chúng tôi mở năm cửa sổ thử ở mỗi lượt, lần lượt ở chế độ Tiêu chuẩn, Nhẹ rồi Tiêu chuẩn. Thời gian trung vị đến khung hình đầu tiên là 21,87 ms, 21,90 ms và 18,23 ms. Lượt Nhẹ dùng ít CPU hơn, nhưng chưa cho thấy cửa sổ mở nhanh hơn. Máy ảo chỉ chạy một phần phiên Cinnamon. Cần đo lại với công việc thực tế.

**Các gói thử ở mốc này.** Với Bridge B4.8, khi mô phỏng gỡ một trong hai ứng dụng dùng chung môi trường, App Center tự hiện đúng ứng dụng còn lại. Chúng tôi cũng đã hủy và gỡ thật 7-Zip ở một môi trường riêng rồi khởi động lại. Vẫn cần thử trình gỡ thật khi hai ứng dụng dùng chung dữ liệu. Gói Desktop .18 đã qua kiểm tra giao diện tiếng Việt và tiếng Anh, nâng và hạ phiên bản trên máy ảo.

**Khi hủy hoặc gỡ ứng dụng, danh sách có đúng không?** Chúng tôi thử 7-Zip và ứng dụng mẫu Sổ tay Mùa Thu trên bản sao đã cài. Bridge B4.6 và App Center đọc được cả hai tên. Hủy gỡ giữ nguyên 7-Zip và lối tắt. Sau khi gỡ 7-Zip, xác nhận dọn lối tắt và khởi động lại, hai danh sách chỉ còn Sổ tay Mùa Thu. Tệp mẫu vẫn nguyên vẹn. Chúng tôi chưa kiểm tra trình gỡ HWiNFO trên máy thật.

**Bản gốc khác các gói thử ở đâu?** ISO vẫn chứa Bridge B4.6. Trên một bản sao khác, chúng tôi đã nâng lên B4.7, hạ về B4.6 rồi nâng lại. B4.7 dùng chung cách hiển thị mã bản cài với App Center. Bài thử hủy và gỡ 7-Zip cũng đạt trên B4.7.

**Nếu hai ứng dụng dùng chung một môi trường Wine thì sao?** Chúng tôi đã cài 7-Zip và ứng dụng mẫu trong cùng môi trường, rồi mô phỏng việc gỡ ứng dụng mẫu. Sau khi làm mới danh sách và khởi động lại, 7-Zip, lối tắt và tệp thử vẫn còn. Ứng dụng mẫu không có trình gỡ riêng, nên còn phải thử với hai phần mềm có trình gỡ đầy đủ.

**Các gói trên máy có khớp bộ cài không?** Trước khi thử gói mới, hai bản sao của cùng một đĩa UEFI đều có 2.126 gói. Đủ 2.121 gói dự kiến sau khi loại các thành phần chỉ dùng để cài. Máy giữ thêm năm gói ngôn ngữ và khởi động. Không phát hiện chênh lệch phiên bản so với danh sách gốc.

**Vì sao đăng nhập Google chưa mở trình duyệt?** Cấu hình cũ trỏ tới Chrome, nhưng máy ảo vẫn chọn được Firefox cho liên kết HTTPS. Chúng tôi đã kiểm tra các ứng dụng nhận kết quả đăng nhập trong phiên ngoại tuyến. Còn phải thử đăng nhập thực để xác định bước gặp lỗi.

**Có cần thay đổi trình duyệt không?** Nếu liên kết mở đúng, bạn cứ giữ nguyên. Chúng tôi đã thử bỏ năm dòng trỏ đến Chrome trên một hồ sơ mẫu. Nút Hủy giữ nguyên tệp, nút Hoàn tác trả lại cấu hình ban đầu. Sáu liên kết mở bộ cài Windows được giữ nguyên.

**Nhấp đúp và Hoàn tác đã hoạt động đến đâu?** Sau hai lần thay tệp Cài đặt bằng bản Cinnamon gốc đã biết, hệ thống đều tự áp lại thay đổi. Còn phải kiểm tra khi Mint ra phiên bản khác. Với gói Desktop thử riêng, chúng tôi đã khôi phục hai tệp liên tiếp, kể cả lần đầu chuyển tệp vào Thùng rác. Phép thử dùng danh sách chọn mô phỏng. Cần thử thêm phím Delete trong cửa sổ quản lý tệp.

**Khi in tiếng Việt, nên kiểm tra gì?** Một cách chuyển văn bản thuần sang PDF bằng CUPS làm mất ba chữ có dấu trong mẫu hai trang. Cùng nội dung tạo bằng PangoCairo hiển thị đúng. Trước khi in, hãy mở bản PDF và xem lại các chữ có dấu. Chúng tôi chưa thử với máy in thật.

**Đã phục hồi được những gì từ bản chụp?** Chúng tôi thử trên một bản sao máy ảo. Sau khi kiểm tra 10 tệp trong bản chụp Timeshift, chúng tôi làm sai nội dung tệp nhận diện phiên bản và chuyển tệp Cài đặt Cinnamon sang chỗ khác. Dùng rsync lấy lại đúng hai tệp từ bản chụp, chúng tôi kiểm tra thấy nội dung đã khớp cả sau khi khởi động lại ở chế độ chỉ đọc. Tệp mẫu trong thư mục cá nhân vẫn còn nguyên. Còn phải thử khôi phục toàn hệ thống và vào lại màn hình làm việc.

**Vì sao vẫn là bản thử?** Chúng tôi còn phải kiểm tra một đợt cập nhật Mint, khôi phục toàn hệ thống, máy in và việc chia sẻ giữa các hệ điều hành. Kết quả trên máy ảo chưa bao quát các thiết bị thật.

## R7

Trên máy ảo BIOS, nhóm thử đã kiểm tra tìm kiếm bằng `Super + S`, tự lưu ảnh khi nhấn `Print Screen`, nhấp đúp trong Cài đặt hệ thống và bỏ nút tải báo cáo lên mạng. Tab PPA không còn mục CaramOS. Một số gói nền vẫn mang phiên bản tùy chỉnh từ dự án gốc.

## R8

Field 4 thiếu gói tự phục hồi nhấp đúp. Sau khi bổ sung riêng gói này trên máy ảo, chúng tôi kiểm tra được mã xử lý nhấp đúp sau mỗi lần khởi động. Vẫn cần nâng Cinnamon rồi thử lại bằng chuột.

Sau khi cập nhật Mint trên máy đã cài, chúng tôi nhận được phản hồi rằng một lần nhấp lại mở mục trong Cài đặt hệ thống. Trang Thông tin hệ thống cũng trở về giao diện Mint và hiện nút tải lên Pastebin. [Kế hoạch kiểm tra](r8-field4-plan.md) tách hai lỗi này để kiểm tra từng gói cập nhật.

### Các thay đổi đang thử sau Field 4

| Tình huống | Đã kiểm tra | Còn cần xác nhận |
| --- | --- | --- |
| Cập nhật Cinnamon | Trên R8 Live, gói thử nhận được tín hiệu cập nhật khi tệp đã có bản vá nhấp đúp. Sau khi hoàn tác, cả hai tệp được kiểm tra đều khớp bản ban đầu | Thử nâng Cinnamon trên hệ đã cài và kiểm tra lại bằng chuột, bàn di |
| Thông tin hệ thống | Trong mô phỏng, nếu MintReport thay đổi hoặc thiếu tệp, trang NOVIRA vẫn hiện thông tin và có nút Sao chép | Mở từ Cài đặt sau khi nâng Mint thật |
| Tên ứng dụng Windows ngoài danh mục | Trên máy ảo R8 Live, cả Bridge và App Center đều hiện “Sổ tay Mùa Thu” và “7-Zip 26.06 (x64)”. Khi thiếu tên, chúng tôi chỉ dùng tên thư mục nếu có một lựa chọn rõ ràng. Tên trùng với Zalo không cấp quyền cập nhật | Thử thêm ứng dụng trên máy đã cài, kể cả bộ cài không ghi tên |
| Gỡ 7-Zip 26.06 | Trên R8 Live với B4.4, hủy giữ nguyên ứng dụng. Sau khi gỡ qua giao diện, App Center tự bỏ dòng 7-Zip. Trên bản sao đã cài, B4.5 qua phép thử tự động gỡ, giữ tệp mẫu và chuyển lối tắt vào Thùng rác. Ứng dụng vẫn ẩn sau khi bật lại và đổi thứ tự ổ | Thử toàn bộ qua giao diện B4.5 trên máy thật |
| Gỡ HWiNFO | Với hồ sơ giả lập, Bridge từ chối ẩn khi còn chương trình. Sau khi gỡ, bấm Hủy vẫn giữ dòng cũ. Khi xác nhận ẩn, App Center tự bỏ dòng đó | Kiểm tra lỗi mã 1 bằng trình gỡ HWiNFO thật và hồ sơ có sẵn |
| Laptop 14 inch Full HD | Khi mô phỏng chuyển tỷ lệ toàn màn hình lên 125%, phần phóng chữ và thanh tác vụ tự động được bỏ đi để tránh phóng hai lần | Thử trên máy thật với một màn hình, sau đó cắm thêm màn hình ngoài |

Đây là kết quả thử trên mã đang phát triển. Chưa có ISO hay bản cập nhật công khai cho các thay đổi này.

### Lượt thử đầu tiên trên bản sao R7

Giữ Linux Mint 22.3 và Ubuntu 24.04 LTS. Đợt thử dùng 344 gói từ Ubuntu Noble Security cùng Firefox và gói ngôn ngữ từ Mint. Kiểm tra trạng thái cài đặt và phụ thuộc đã đạt. Phạm vi này chưa bao quát mọi ứng dụng và nguồn phần mềm.

Máy ảo UEFI được cấp 2 nhân và 4 GiB RAM. Lượt đầu dừng ở màn hình đen. Khi chuyển QEMU sang chế độ mô phỏng dùng đồng hồ ảo, hệ thống chạy nhân `7.0.0-44-generic` với cả hai CPU hoạt động. Chưa xác định nguyên nhân lần khởi động đầu và chưa có kết quả trên máy thật.

**Thông tin hệ thống** tách mã bản dựng NOVIRA, phiên bản Mint, nền Ubuntu và nhân Linux đang chạy. Bản sửa thử trong phiên Cinnamon đã hiện đúng Cinnamon 6.6.4, 2 nhân, 2 luồng, 4 GB RAM và phiên bản của bảy thành phần. Cách tính dung lượng ổ cứng mới chỉ được kiểm tra bằng dữ liệu mô phỏng.

**Thiết bị rời** còn lỗi trên máy ảo. Hệ thống nhận USB và CD thử nhưng báo lỗi phân quyền khi tự gắn. Chưa xác nhận trên phần cứng thật.

## Mạng văn phòng

**Windows đã mở và sửa được tệp trên NOVIRA trong mạng thử riêng.** Chúng tôi cài thêm Samba và hai tiện ích thử trên bản sao Field 5. Máy Windows dùng một ứng dụng khách SMB. Kết nối dùng SMB 3.1.1 có mã hóa. Chúng tôi tạo tệp có tên tiếng Việt, sửa tài liệu từ NOVIRA rồi mở lại trên Windows để kiểm tra nội dung.

Windows đã mở cùng một tệp hai lần để đọc. Khi một lượt mở chỉ cho phép cùng đọc, yêu cầu ghi bị từ chối và tệp giữ nguyên nội dung. Sau khi đóng tệp, chúng tôi lưu được bản mới và đọc lại đúng nội dung ở cả hai đầu. Cả hai lượt mở dùng chung một tài khoản và phiên kết nối. Vẫn cần kiểm tra trường hợp hai người cùng sửa một tài liệu.

Trong lần thử đầu, sau khi tắt chia sẻ, máy đã kết nối vẫn có thể ghi tệp. Bản thử tiếp theo ngắt cả phiên đang mở. Khi kiểm tra lại từ Windows, cả phiên cũ và kết nối mới đều bị từ chối. Tệp gốc còn nguyên.

| Công việc | Đã kiểm tra | Việc cần thử tiếp |
| --- | --- | --- |
| Mở tài liệu từ NOVIRA | Nhập đường dẫn vào hộp kết nối, đăng nhập và mở thư mục Samba trong Tệp | Dùng Windows 10 và 11 làm máy chủ, tìm máy theo tên, thử quyền khi hai người cùng sửa |
| Chia sẻ từ NOVIRA | Chặn khách, kiểm tra quyền chỉ đọc và quyền sửa, thu hồi quyền | Thử File Explorer trên mạng thật, nhiều tài khoản, máy Linux, macOS và NAS |
| In tài liệu | Windows đọc đúng tệp in mẫu từ thư mục chung. Mẫu PDF hai trang qua Pango và CUPS giữ được chữ tiếng Việt | Đối chiếu giấy thật khi in qua Windows, USB và máy in mạng |

Field 5 gốc có công cụ truy cập thư mục SMB và CUPS. Từ [Field 6](#r8-field-6), ảnh cài có thêm máy chủ Samba cùng tiện ích chia sẻ. [Xem các tình huống mạng văn phòng](r8-field4-plan.md#mạng-văn-phòng).

## Bridge

**Zalo trên R8 Field 4.** Chúng tôi đã thử được camera và chuyển kho dữ liệu sang Documents/Zalo trên máy thật. ZaloCap hoạt động khi cài Files5.2. Với Files6.ole2, hai nút **Màn hình nền** và **Tài liệu Zalo** mở đúng thư mục đã cấp quyền trong hộp mở và lưu tệp của Zalo. Hộp chọn thư mục chuyển kho vẫn dùng giao diện cũ. Các ứng dụng Windows khác chưa có hai nút này.

**Các lần thử trước trên R7 và các gói riêng**

| Ứng dụng | Kết quả và giới hạn |
| --- | --- |
| Zalo PC 26.11.12 | R7 nhận diện ứng dụng đã cài. Field 3 bổ sung thẻ tải trong App Center và lựa chọn quyền theo phiên. Ở bản thử riêng dùng thiết bị âm thanh ảo, phía nhận đã thấy cả cuộc gọi thoại và video. Chưa xác nhận truyền âm thanh và hình ảnh bằng thiết bị thật. |
| HTKK 5.8.6 | Khi mở trực tiếp ô ngành nghề, câu thử tiếng Việt giữ đúng dấu ở hai tốc độ gõ, sau khi mở lại hồ sơ và trong XML xuất ra. Cần thử lại từ lúc cài mới. |
| iTaxViewer 2.9.3 | Đã mở tờ khai mẫu, cuộn và đối chiếu nội dung cả hai trang PDF. Máy ảo bị treo sau thông báo lưu. Chúng tôi chưa xác nhận mở lại được tệp đã lưu sau khi khởi động. |
| UltraViewer | Chưa xác nhận điều khiển từ xa ổn định. Ưu tiên hiện tại là Zalo, HTKK và iTaxViewer. |

**Riêng với Field 3.** Trong lần thử này, gõ có dấu đã hiện trực tiếp ở ô email thử. Phím `Ctrl + Alt + S` gọi Flameshot để chọn vùng, `Esc` để hủy. Nút chụp tích hợp của Zalo vẫn lỗi. Khi bật ổ D, ứng dụng đọc được toàn bộ thư mục Tài liệu và ghi được thư mục con Zalo. Khi cấp mạng, ứng dụng có thể truy cập cả mạng nội bộ.

Chưa bật nâng cấp tự động Zalo. Bộ cài 26.11.12 từng gọi trình gỡ 26.11.11 và hỏi xóa dữ liệu. Xem [quy trình đánh giá cập nhật](architecture/novira-bridge-updates.md).

## Ứng dụng văn phòng

Chúng tôi đang duy trì bốn nhánh riêng dựa trên [WordCraft 0.22.0](https://github.com/storytold/wordcraft/tree/v0.22.0), [GridCraft 0.20.0](https://github.com/storytold/gridcraft/tree/v0.20.0), [PdfCraft 0.23.2](https://github.com/storytold/pdfcraft/tree/v0.23.2) và [DeckCraft 0.21.0](https://github.com/storytold/deckcraft/tree/v0.21.0) của nhóm ArtCraft. Mỗi nhánh giữ lịch sử và ghi công tác giả gốc. Các thay đổi do Novira team thực hiện.

| Văn bản | Bảng tính | PDF | Trình chiếu |
| :---: | :---: | :---: | :---: |
| ![Trang giấy và bút chì](../custom/office/icons/novira-writer.svg) | ![Bảng và ô chọn](../custom/office/icons/novira-sheets.svg) | ![Tài liệu PDF](../custom/office/icons/novira-pdf.svg) | ![Bảng trình chiếu](../custom/office/icons/novira-slides.svg) |

Chúng tôi đã dựng thử cả bốn ứng dụng trên Linux và kiểm tra từng biểu tượng trong tệp thực thi. Cả 28 bài kiểm tra tự động được chọn đều đạt. Các kết quả dưới đây chưa thay thế việc thử bản cài trên máy thật.

- **Văn bản.** Trên WordCraft 0.22.0 gốc trong máy ảo Field 6, cả `choongf` và `choofng` đều hiện “chồng” ngay trên dòng trước khi bấm cách. Nhánh NOVIRA đã qua bài kiểm tra sửa dấu và giữ phụ âm cuối. Còn cần kiểm VNI, gõ trực tiếp rồi lưu và mở lại DOCX trên bản mới.
- **Bảng tính.** Chúng tôi đã sửa lỗi chuyển đủ hai ô nhưng đôi khi Ctrl+S không lưu. Xem [cách thử và giới hạn](#gridcraft).
- **PDF.** Đã tìm chữ, tô sáng, thêm chú thích, mở lại bản sao và tạo tệp in bằng công cụ dòng lệnh. Tệp gốc giữ nguyên. Chưa in ra giấy.
- **Trình chiếu.** Bài thử gõ tiếng Việt, di chuyển trong hộp văn bản và mở lại PPTX đã đạt.

Trong mã thử, chúng tôi đã bỏ mục Discord và dùng tên mặc định `Novira` cho người chưa đặt tên. Tên này có thể xuất hiện trên bình luận mới hoặc trong thông tin người sửa cuối, tùy ứng dụng. Bạn vẫn có thể dùng tên riêng.

Các cửa sổ chính trên Linux dùng tên NOVIRA và tiếng Việt. Tên gốc vẫn có trong phần ghi công. Một số hộp thoại ít gặp có thể còn tiếng Anh.

**Khi nào có nút Cập nhật?** Khi máy đã nhận kho mới có bản nâng phù hợp với ứng dụng đang cài, App Center sẽ cho bạn chọn **Cập nhật**. Bạn có thể xác nhận hoặc hủy riêng từng ứng dụng. Bản thử chưa tự tải kho mới qua Internet.

Trên máy ảo Field 6, chúng tôi đã thử cài mới, hủy cập nhật, nâng từ qa1 lên qa3 rồi gỡ từng ứng dụng. Tệp đánh dấu trong hồ sơ thử vẫn còn. Cả bốn ứng dụng đều mở được cửa sổ mới và tệp mẫu. Chúng tôi kiểm tra nút hủy trên giao diện và thực hiện các giao dịch bằng công cụ quản lý gói với quyền quản trị trong máy ảo.

Bốn bộ cài chưa có liên kết tải công khai. Nếu bạn đã dùng Launcher, cứ giữ bản đang có. Từ Field 9.1, bạn có thể [cài phông trực tiếp](huong-dan-su-dung.md#cài-phông-chữ).

## GridCraft

**Kết quả mới nhất.** Có trường hợp con trỏ đã tới đúng ô nhưng lưới không còn nhận phím sau khi đóng ô nhập. Trong tám tình huống thử, Ctrl+S ghi được tệp ở sáu tình huống trước khi sửa và cả tám sau khi sửa. Trên bản có ghi sự kiện trong máy ảo Field 6, nhập `77` ở F4 rồi nhấn → hai lần đã tới H4. Nhấn ↓ hai lần từ F4 đã tới F6. Cả hai lượt đều lưu, hoàn tác và mở lại đúng. Mỗi hướng mới thử một lần trên giao diện. Thay đổi này nằm trong nhánh Bảng tính của NOVIRA. Cần thử lại với bộ cài trên máy thật.

### Các lượt đối chứng trước đó

Trong GridCraft 0.20.0 trên Field 6, chúng tôi nhập `77` ở F4 rồi nhấn hai lần phím → hoặc ↓ cách nhau 40 mili giây. Khi ứng dụng nhận cả hai lần nhấn trong cùng một lượt xử lý, cả ba lần thử đều đi thiếu một ô. Bản sửa thử vẫn dừng ở G4 hoặc F5. Lần ứng dụng nhận hai phím ↓ ở hai lượt riêng, con trỏ đến đúng F6.

Cả bốn lần, tệp đã lưu vẫn giữ đủ hai chữ số. Hoàn tác xóa đúng giá trị vừa nhập và không làm thay đổi ô mẫu khác. Mở lại bản sao đã lưu cũng thấy đúng số. Đây là kết quả của vòng đối chiếu đầu tiên.

**Thử bản sửa thứ hai ngày 27/12.** Có một lượt trên máy ảo nhận cả số `77` và hai phím → cùng lúc. Con trỏ đã đi từ F4 đến H4. Lưu, hoàn tác và mở lại đều đúng. Với hai lần nhấn ↓, chúng tôi thấy con trỏ đến F6 khi ứng dụng nhận từng phím ở hai lượt riêng. Chưa kiểm được hai lần nhấn ↓ trong cùng lượt trên bản này. Ở một số lượt khác, tệp chưa thay đổi khi chúng tôi kiểm tra sau Ctrl+S. Chúng tôi chưa kết luận được vì sao và chưa đưa bản sửa vào ISO.

Trên mã gốc có thêm bộ đếm, cả bốn lần nhận hai mũi tên trong cùng lượt xử lý đều chọn sai ô. Khi tách thành hai lượt, cả 16 ca đều đúng. Trong cửa sổ thực trên R7, hai lần thử cách nhau khoảng 400 ms giữa hai phím lại cho kết quả khác nhau. Một lần vẫn đang sửa F4, lần kia đã đến H4. Chúng tôi giữ bản vá ngoài bộ cài.

Nếu mở bảng mới mà ô A1 đứng yên, hãy thử nhấp vào thanh tiêu đề rồi dùng lại phím mũi tên. Cách này có tác dụng trong một lần thử trên R7. Lỗi di chuyển sau khi nhập số vẫn cần kiểm tra riêng.

[Quay lại mục lục](README.md) · [Tiến độ chi tiết](../PROGRESS.md)
