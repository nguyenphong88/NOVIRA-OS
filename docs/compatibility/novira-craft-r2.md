# ArtCraft và lỗi gõ trong WordCraft trên Preview 10 R2

## Những gì người thử đã thấy

Trên máy thật, WordCraft hiện ký tự đang ghép dấu trong một khung nhỏ dưới dòng văn bản. Firefox trên cùng máy vẫn gõ bình thường. Ảnh chưa cho biết phiên bản WordCraft, ứng dụng mà Lotus nhận diện hoặc việc ký tự có bị mất sau khi kết thúc một từ.

## Kết quả thử trên máy ảo

Đã [cài WordCraft 0.21.0 và gõ trực tiếp](wordcraft-xim.md) trên dev30. Khi dùng cấu hình ban đầu, từ đang ghép hiện dưới con trỏ trong cửa sổ Fcitx5. Sau dấu cách, cả cụm “ăn cơm ăn uống” nằm đúng trên dòng. Firefox hiển thị ngay trong ô nhập. Kết hợp XIM tại chỗ và tên locale đầy đủ `vi_VN.UTF-8` đã hiển thị đúng trên dòng ở lần gõ lại. Lần đầu còn chữ thô. Tạm giữ chế độ Gạch chân (Preedit). Không tự đặt Uinput (Mượt) cho WordCraft vì đã thấy lặp và mất ký tự trên máy ảo.

Trong lần [thử lại sau khi đăng nhập](wordcraft-xim.md), mở ứng dụng từ Cinnamon và chờ phông tải xong. Chữ “ăn” hiện trên dòng ngay từ đầu. Cấu hình này được chuẩn bị cho R3, chưa có trong ISO R2.

Phím dưới Esc trên R2 có thể chỉ chèn dấu huyền ngược. Nếu gặp trường hợp này, xóa ký tự vừa chèn. Bản sửa cấu hình cho tài khoản mới đã thử trên bản sao trong máy ảo. Khi phím tắt hoạt động, menu phải ghi “App: wordcraft”. Nếu trước đó dùng mặc định và đã đổi riêng ứng dụng, chọn “Chế độ gõ mặc định” trong menu đó để khôi phục.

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
- Đã thử nhập văn bản vào WordCraft qua DEB độc lập. Chưa thử lại trên máy Dell hoặc kiểm tra lưu và mở lại DOCX.
