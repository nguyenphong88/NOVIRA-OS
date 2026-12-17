# Kiểm tra chữ đang ghép dấu trong WordCraft

Mục tiêu là phân biệt hai hiện tượng. Chữ đang gõ có thể nằm trong một ô bên ngoài trang, còn nội dung sau khi nhấn dấu cách vẫn đúng. Chỉ kiểm tra tài liệu đã lưu sẽ bỏ sót lỗi hiển thị.

## Bản cài thử

Máy ảo dev30 chạy bản cài từ Preview 10 R2 đã có những thay đổi giao diện thử nghiệm. QEMU UEFI, 2 CPU ảo, RAM 4 GiB, không card mạng. Dùng tùy chọn `-DisableHpet -VirtualClock` sau hai lần kẹt trước khi vào Linux. Không dùng thời gian phản hồi này để đánh giá máy thật.

Gói [WordCraft v0.21.0](https://github.com/storytold/wordcraft/releases/tag/v0.21.0) có tên `wordcraft-0.21.0-linux-x86_64.deb`, phiên bản Debian `0.21.0-1`, kiến trúc amd64. SHA-256 khớp cả siêu dữ liệu GitHub và bảng băm của dự án.

```text
139cc656e75fb1a4c945dece297877d0c24c09138f58e58a0431965ff4b7b356
```

GPG xác minh chữ ký `SHA256SUMS.txt.asc` trên `SHA256SUMS.txt` bằng [khóa ArtCraft đi kèm Launcher](https://github.com/storytold/craft-launcher/blob/7d6f4558fc4e3098991646a452ab589f87cb3217/crates/native/assets/linux-release-signing-key.asc). Dấu vân tay khóa chính là `2B76741B414AAD6CD33E631213A005C0B9D7C3ED`. Kho khóa tạm không có chứng nhận danh tính độc lập. Đã đọc hai script sau cài đặt và sau gỡ, chúng làm mới bộ nhớ đệm ứng dụng, MIME và biểu tượng.

Trên máy dựng, đặt gói đã xác minh vào `artifacts/qa/p10/wordcraft/`. Để tạo lại đĩa thử mới khi chưa có tệp đích, chạy `python tools/customos/prepare-review-media.py custom/localization/wordcraft-qa.json`. Truyền tên đĩa qua `-ReviewMedia` và SHA-256 của chính đĩa vừa tạo qua `-ReviewSHA256` khi chạy dev30 ở chế độ installed. Đĩa chỉ đọc dùng riêng để chuyển gói vào VM. Không kèm WordCraft trong ISO NOVIRA.

## Vì sao cần kiểm tra XIM

- [Lotus 7.1.0](https://github.com/LotusInputMethod/fcitx5-lotus/blob/v7.1.0/src/lotus-state.cpp#L205-L223) chọn gửi chữ đang ghép cho ứng dụng khi ngữ cảnh khai báo hỗ trợ. Nếu thiếu khả năng này, Lotus gửi phần đang ghép sang bảng nhập.
- [Cấu hình XIM của Fcitx5 5.1.7](https://github.com/fcitx/fcitx5/blob/5.1.7/src/frontend/xim/xim.h#L30-L33) mặc định tắt `UseOnTheSpot`. [Mã chọn kiểu nhập](https://github.com/fcitx/fcitx5/blob/5.1.7/src/frontend/xim/xim.cpp#L30-L46) quyết định có cung cấp chế độ gọi lại để ứng dụng tự vẽ hay không. Thay đổi có thể ảnh hưởng mọi ứng dụng XIM của tài khoản.
- [winit mà WordCraft dùng](https://github.com/storytold/winit/blob/3fd7ae64762f82a73b78bd24f453f82c4291067d/src/platform_impl/linux/x11/ime/input_method.rs#L58-L90) ưu tiên `XIMPreeditCallbacks | XIMStatusNothing` (0x402). [WordCraft](https://github.com/storytold/wordcraft/blob/v0.21.0/crates/ui-egui/src/canvas/caret.rs#L329-L354) có mã vẽ chữ và gạch chân tại vị trí soạn thảo.

Trong phiên X11 của người dùng thử, chạy `python3 custom/localization/qa_xim.py` trước và sau thay đổi. Công cụ chỉ hỏi máy chủ XIM về danh sách kiểu nhập. Nó không chứng minh ứng dụng đã chọn kiểu nào. Phải thử gõ trực tiếp, quan sát trước và sau dấu cách rồi đối chiếu văn bản.

## Kiểm tra trực tiếp trên dev30

Đã kiểm tra mã băm trong máy ảo, chạy thử cài đặt bằng `dpkg --no-act` rồi cài DEB bằng `dpkg -i`. Ứng dụng chạy bằng tài khoản thử thông thường, ghi phiên bản 0.21.0 (261c6192) và dùng Vulkan với llvmpipe. Máy ảo không có mạng nên bước kiểm tra cập nhật GitHub của WordCraft không kết nối được. Chưa thử cài qua Launcher.

Giữ Lotus 7.1.0, Telex, Unicode, Preedit, Fcitx5 5.1.7-1build3+caramos1 và Cinnamon X11. Gửi từng phím `awn cowm awn uoongs` qua bàn phím ảo QEMU, dừng trước dấu cách cuối cùng rồi mới nhấn cách. Không dùng thao tác dán.

- Trong ô nhập HTML cục bộ của Firefox, “ăn cơm ăn uống” nằm ngay trên dòng cả trước và sau dấu cách.
- Trong tài liệu trắng của WordCraft với cấu hình R2, “ăn cơm ăn” nằm trên dòng, “uống” trong ô riêng. `xwininfo` xác nhận cửa sổ `Fcitx5 Input Window` (46 × 33, +432+332) đang hiện. Sau dấu cách cửa sổ ẩn đi và cả cụm hiện đúng dấu trên dòng. XIM qua `@im=fcitx` cung cấp 0x104, 0x404, 0x804, 0x408 và 0x808, thiếu 0x402.
- Ảnh cục bộ ở `artifacts/qa/p10/` gồm `wc-ff-pre2.png`, `wc-ff-commit.png`, `wc-a-preedit.png` và `wc-a-final2.png`.

### Thử bật UseOnTheSpot

Sau khi đóng WordCraft, sao chép cấu hình Fcitx5 của tài khoản thử sang thư mục tạm và chỉ thêm `fcitx5/conf/xim.conf` chứa `UseOnTheSpot=True`. Chạy lại Fcitx5 với `XDG_CONFIG_HOME` trỏ đến bản sao rồi mở lại WordCraft. `diff -qr` xác nhận chỉ khác tệp này. XIM lúc này cung cấp 0x404, 0x402, 0x408, 0x204, 0x202 và 0x208.

**Không đạt.** Ô nổi đã ẩn nhưng từ “uống” cũng chưa hiện trong trang trước khi nhấn cách. Sau dấu cách, cả cụm hiển thị đúng. Xem `wc-b-preedit2.png` và `wc-b-commit2.png`. Nhật ký WordCraft có cảnh báo `invalid chg range: buffer length=0, but chg_first=0 chg_length=4`. [winit xử lý callback](https://github.com/storytold/winit/blob/3fd7ae64762f82a73b78bd24f453f82c4291067d/src/platform_impl/linux/x11/ime/context.rs#L70-L115) bỏ qua cập nhật khi khoảng thay thế vượt quá nội dung đang có. Chưa xác định vì sao bộ đệm trống. Không bật tùy chọn này làm mặc định.

Để trở về cấu hình ban đầu, dùng một bản sao mới không có `xim.conf`. Khi khởi động lại Fcitx5 lúc WordCraft còn mở, nhật ký ứng dụng báo lỗi X11 `BadWindow`. Phải kết thúc tiến trình WordCraft của tài khoản thử sau khi ứng dụng không phản hồi lệnh đóng. Tài liệu chỉ có chữ thử. Cần đóng ứng dụng trước khi đổi máy chủ XIM và mở lại sau đó.

### Menu Lotus và Uinput (Mượt)

Ở R2, phím dưới Esc chèn dấu huyền ngược vào trang. Cả cấu hình mẫu và cấu hình của tài khoản thử có SHA-256 `fc0153998e087a1ab93b7e5dc73c1b2035c1c909da6cec83d78fcea80b8eb00e`. Mẫu dùng `ModeMenuKey="grave"` trong khi Lotus khai báo `List|Key`. Truy vấn `org.fcitx.Fcitx.Controller1.GetConfig` với `fcitx://config/addon/lotus` cho thấy phím thực tế rỗng. Sửa ở bản sao tạm, bỏ dòng đơn rồi thêm cuối tệp:

```ini
[ModeMenuKey]
0=grave
```

Sau `ReloadAddonConfig lotus`, giá trị là `{'0': <'grave'>}`. Phím mở được menu “App: wordcraft”. Lỗi phím tắt độc lập với ô nổi. [Bước chuẩn bị ISO](../../custom/localization/stage.py) chỉ chỉnh đúng mẫu R2 trong `/etc/skel`, giữ lựa chọn của tài khoản hiện có.

Đã xác nhận dịch vụ Lotus của tài khoản thử đang chạy. Phím 1 trong menu đặt `wordcraft=1` trong `lotus-app-rules.conf` của bản sao thử. Đã xóa dấu huyền ngược ban đầu và gõ lại cùng chuỗi Telex. **Không đạt** với tốc độ gửi phím này. Ô nổi biến mất nhưng chữ bị lặp và mất, kể cả sau dấu cách. Xem `wc-c-fixed-menu2.png`, `wc-c-select.png`, `wc-c-text3.png` và `wc-c-exit.png`. Chưa tách được ảnh hưởng của độ trễ giả lập khi Lotus mô phỏng Backspace. Không tự động đặt chế độ này.

### XIM tại chỗ và tên locale đầy đủ

Trong phiên Cinnamon đã cài, `LANG=vi_VN`. Cả `vi_VN` và `vi_VN.UTF-8` đều trả về UTF-8 khi kiểm tra bằng libc. Tuy nhiên, trên máy này `/usr/share/X11/locale/locale.alias` ánh xạ `vi_VN` sang `vi_VN.TCVN`. Nhật ký WordCraft ban đầu báo xkbcommon không đọc được `vi_VN.tcvn/Compose` dưới dạng UTF-8.

Sau khi đóng WordCraft, nạp lại bản sao cấu hình có `UseOnTheSpot=True` của phép thử thứ hai, không có quy tắc Uinput. Chạy `LANG=vi_VN.UTF-8 /usr/bin/wordcraft` bằng tài khoản thử trên X11. Chỉ thay LANG của tiến trình ứng dụng. Đã kiểm tra lại bằng `qa_xim.py`. Hai tên locale đều có kiểu 0x402 khi bật tùy chọn này.

**Kết quả một phần ngày 18/12/2026.** Ở dòng đầu có “awn” chưa chuyển. Trong lúc chờ xử lý, có bấm vào trang và gửi thêm `as`, nên không dùng dòng này để kết luận độ chính xác. Dòng thứ hai gõ `awn`, chờ thấy “ăn”, rồi gõ ` cowm awn uoongs`. “ăn cơm ăn uống” hiện đúng trên dòng, gạch chân từ cuối trước dấu cách. Sau dấu cách, gạch chân mất và chữ giữ nguyên. Gõ tiếp `as`, thấy “á” gạch chân đúng vị trí. Cửa sổ nhập Fcitx5 ẩn. Không còn cảnh báo xkbcommon hay `invalid chg range` trong nhật ký lần này. Ảnh đầy đủ gồm `wc-d-preedit.png`, `wc-d-committed.png` và `wc-d-acute2.png`. Hàng đầu là lần chưa đạt.

Tổ hợp trên là phương án thử nghiệm. Không kết luận đổi LANG riêng lẻ đủ sửa lỗi. Chưa thử XIM tại chỗ với các ứng dụng khác, gõ nhanh ổn định, VNI, sửa dấu, lưu và mở lại DOCX hay thiết bị thật. Giữ nguyên XIM và locale mặc định. Phiên sau cần mở mới WordCraft, chờ phông tải xong, xác nhận vị trí nhập, gõ lại từ đầu nhiều lần và so sánh với trường hợp chỉ đổi LANG. Dùng tài liệu trắng và cấu hình Fcitx5 tạm như trên.
