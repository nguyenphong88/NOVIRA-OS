# ArtCraft và lỗi gõ trong WordCraft trên Preview 10 R2

## Những gì người thử đã thấy

Trên máy thật, WordCraft hiện ký tự đang ghép dấu trong một khung nhỏ dưới dòng văn bản. Firefox trên cùng máy vẫn gõ bình thường. Ảnh chưa cho biết phiên bản WordCraft, ứng dụng mà Lotus nhận diện hoặc việc ký tự có bị mất sau khi kết thúc một từ.

## Thử riêng trong WordCraft

1. Mở tài liệu **trắng**, đặt con trỏ vào trang, bật Lotus và thử gõ “ăn cơm”, “ăn uống” rồi thêm dấu cách. Ghi lại chế độ Telex hoặc VNI và xem con trỏ có nằm đúng dòng.
2. Khi con trỏ vẫn ở trong WordCraft, nhấn phím dấu huyền ngược (phím dưới Esc trên bàn phím US). Xem tên ứng dụng trong menu Lotus. Nếu tên khác WordCraft, không xác định được ứng dụng hoặc không thấy menu, dừng ở đây.
3. Ghi nhớ chế độ cũ. Nếu đã có **Uinput (Smooth)** trong menu, chọn chế độ này riêng cho WordCraft trên máy thử. Không cài thêm dịch vụ hoặc thay đổi quyền thiết bị để làm bước này.
4. Gõ lại, đổi dấu, nhấn Backspace, di chuyển con trỏ, chuyển sang tiếng Anh rồi trở lại. Kiểm tra cả khi gõ nhanh. Dừng nếu chữ bị mất hoặc lặp. Thử lưu một bản mẫu và mở lại, kiểm tra Firefox vẫn dùng chế độ của nó.
5. Quay lại menu trong WordCraft để khôi phục chế độ cũ. Nếu ban đầu không có thiết lập riêng, chọn **Default Typing**. Đóng rồi mở lại để xác nhận.

Đây là cách thử có thể hoàn tác. Chưa xác nhận khắc phục trên thiết bị của người báo lỗi. Không áp dụng cho toàn hệ thống hay sửa các tệp cấu hình cá nhân.

## Căn cứ kỹ thuật

- [Hook bộ gõ](../../config/hooks/live/0150-fcitx5-lotus.hook.chroot) đặt mặc định Preedit, Unicode và phím mở menu là grave. Danh sách gói R2 ghi Lotus 7.1.0 và Fcitx5 5.1.7-1build3+caramos1.
- [Lotus 7.1.0](https://github.com/LotusInputMethod/fcitx5-lotus/blob/v7.1.0/src/lotus-engine.cpp) xác định ứng dụng đang nhận phím khi mở menu. Một số ngữ cảnh tạm chỉ giữ thiết lập trong phiên. [LotusState](https://github.com/LotusInputMethod/fcitx5-lotus/blob/v7.1.0/src/lotus-state.cpp) chuyển phần đang ghép cho ứng dụng khi ngữ cảnh hỗ trợ Preedit, nếu không sẽ dùng bảng nhập. Chế độ Smooth có cơ chế sửa ký tự đã gửi, nên phải kiểm tra mất hoặc lặp chữ trước khi dùng.
- [WordCraft v0.21.0](https://github.com/storytold/wordcraft/blob/v0.21.0/crates/ui-egui/src/canvas/caret.rs) dùng egui và có logic vẽ phần đang ghép ngay trên dòng. Chưa biết phiên bản được cài trên máy thử hoặc ngữ cảnh thực tế có chuyển đủ sự kiện đó hay không. Với XIM, [Fcitx5 5.1.7](https://github.com/fcitx/fcitx5/blob/5.1.7/src/frontend/xim/xim.cpp) chỉ công bố khả năng Preedit cho một số kiểu ngữ cảnh và không thực hiện xóa văn bản xung quanh. Chưa đối chiếu các bản vá riêng trong gói CaramOS. Chưa có căn cứ để đổi GTK, Qt hay ép chế độ Surrounding Text toàn hệ thống.

## Sáu mục ứng dụng trong Kho ứng dụng

Thay đổi sau R2 ở mã nguồn `customos-app-center-ui 0.1.7~dev1`. Không sửa ISO đã thử. [Danh sách chính thức của ArtCraft](https://getartcraft.com/) xác nhận tên sáu ứng dụng. [Launcher v0.20.9](https://github.com/storytold/craft-launcher/tree/v0.20.9) vẫn là gói được quản lý trong Kho ứng dụng. Bản DEB được lưu khi kiểm tra nguồn có SHA-256 trùng [mã trong công thức cài](../../custom/app-center/src/artcraft_recipe.py).

| Tìm ứng dụng | Chọn ứng dụng lần đầu | Mục hiển thị |
| --- | --- | --- |
| Văn phòng | Bộ ứng dụng văn phòng | WordCraft, GridCraft, DeckCraft, PdfCraft |
| Đồ họa | Phim, nhạc, ảnh và thiết kế | PhotoCraft, VectorCraft |

Chọn dòng hoặc nút ArtCraft Launcher để mở trang cài Launcher nếu chưa có, hoặc mở Launcher đã cài rồi chọn ứng dụng cần dùng trong đó. Nút trợ giúp của WordCraft giải thích cách thử bộ gõ. Không suy ra trạng thái cài từng ứng dụng từ trạng thái của Launcher. Không thay đổi các gói có thể cài, lựa chọn mặc định, quyền gỡ hoặc bộ xử lý đặc quyền.

## Bằng chứng và việc còn lại

- Đã thử bộ kiểm tra Python trên Windows với mã App Center `2ff73bb`. Trong 42 bài, 23 đạt và 19 bỏ qua do cần Linux. Đã kiểm tra tên, lọc theo nhóm và từ không dấu, ẩn theo Launcher, đường dẫn hành động, hướng dẫn Việt và Anh. Tín hiệu GTK dùng đối tượng mô phỏng. Kiểm tra dựng cây tệp dùng nguồn LF để đối chiếu đúng mã băm Linux.
- **Đã chạy trên dev30** với mô-đun mới trong bản sao tạm thư viện App Center. `python3 -B qa_craft_gtk.py` tạo hàng GTK thật, kiểm tra lọc và mô phỏng thao tác mở Launcher. **NOT RUN** với gói mới cài hoàn chỉnh. Vẫn cần thử chuyển trang, nút trợ giúp, cài, mở, cập nhật và gỡ thật trên VM. Kiểm tra riêng khi ngoại tuyến, khi đổi ngôn ngữ và ở độ phân giải nhỏ.
- **NOT RUN** thử lại gõ trong WordCraft. Khi kiểm tra kho tệp cục bộ chỉ tìm thấy DEB Launcher và hình biểu tượng WordCraft. Cần bản WordCraft đã xác minh, tài liệu trắng và phiên X11 có Lotus. Không gửi tài liệu hoặc dữ liệu gõ cá nhân.
