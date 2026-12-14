# NOVIRA 0.1 Preview 6 · Hướng dẫn thử Live USB

Chỉ thử ngoại tuyến trên máy thử. [Kiểm tra bảo mật](../security/novira-release-review.md) còn mở. Không đăng nhập tài khoản thật, mở phân vùng chứa dữ liệu hoặc cắm USB Token. Chưa duyệt cài thay Windows.

## Kiểm tra USB

Trong thư mục chứa ISO và SHA256SUMS, chạy PowerShell để kiểm tra tệp nếu cần.

```powershell
$name = 'NOVIRA-0.1-preview6-cinnamon-amd64.iso'
$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $name).Hash.ToLowerInvariant()
if ((Get-Content SHA256SUMS) -cnotcontains "$hash  $name") { throw 'Sai SHA-256, dừng ghi USB' }
$hash
```

Dùng USB trống đã sao lưu. Ghi ISO sẽ xóa dữ liệu trên USB đích. Kiểm tra tên và dung lượng trước khi ghi. Dùng menu khởi động một lần và giữ thiết lập bảo mật của máy. Chọn NOVIRA, tránh mở trình cài đặt.

## Các thao tác cần đối chiếu với Preview 5

1. Kiểm tra khoảng cách biểu tượng ngoài cùng bên trái và nhãn ở độ phân giải mặc định. Một lần nhấp chọn, hai lần mở. Thử trên desktop và cửa sổ Tệp.
2. Nhấn Super+E, kiểm tra danh sách vị trí và ổ đĩa bên trái. Trong thư mục cá nhân của phiên Live, tạo tệp nháp. Thử Delete rồi khôi phục trong Thùng rác. Thử Shift+Delete với tệp nháp và chọn Hủy. Không dùng dữ liệu trên ổ thật.
3. Nhấp phải vùng trống trên thanh tác vụ. Thử Trình quản lý tác vụ, Hiện màn hình nền, cài đặt thanh tác vụ và phím Ctrl+Shift+Esc. Thử ghim ứng dụng bằng menu của biểu tượng. Thử giao diện sáng và tối.
4. Mở Hình nền, tìm Novira và thử tám ảnh. Kiểm tra Start không hiện Phòng Máy, CaramOS Audit, Restore Look, Help và Update Center của CaramOS. Giữ trình cập nhật Linux Mint.
5. Trong Kho ứng dụng, thử tìm Teams for Linux và Zalo bên thứ ba. Hai mục được ẩn khi duyệt. Các bản đã cài không bị gỡ. Công cụ **Tải Zalo PC cho Windows** nằm riêng trong Start. Có thể mở và bấm Hủy để kiểm tra giao diện ngoại tuyến. Công cụ cần mạng khi xác nhận tải và chỉ chấp nhận bản đã ghim. Nếu nhà phát hành đổi tệp, cần duyệt lại. Không tự chạy EXE.
6. Khi tắt, ghi nhận nháy hình xảy ra trước hay sau lời nhắc rút USB trên Latitude 7480. Chỉ tháo USB khi máy yêu cầu hoặc đã tắt.

## Giới hạn

Chưa xác nhận sửa lỗi Quay lại trong trình cài, tên EFI, nháy khi tắt hoặc tự cài codec bổ sung. Chỉ ẩn các lối vào Phòng Máy, chưa gỡ thành phần dùng chung. Sidebar dùng tính năng ổ đĩa của Nemo. Chưa thay toàn bộ icon hay sắp xếp lại mọi menu. Cấu hình cá nhân cũ được ưu tiên. Không kèm Wine, bộ cài Windows hoặc Bridge lab9. Trình cài thử lab9 dành riêng cho Preview 5 và kiểm tra phiên bản trước khi chạy.
