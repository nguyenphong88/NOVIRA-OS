# NOVIRA 0.1 Preview 6 · Hướng dẫn thử Live USB

ISO 4.049.776.640 byte. SHA-256 `780836eeb3d2f5f18beb6704ab3f9f08a7740e2e7be524202f5c8419a778beb0`.

Đã đối chiếu SHA-256 trong VM và máy chủ, hai mục El Torito, checksum Casper và danh sách gói. Dev21 UEFI 2 vCPU/4096 MiB không mạng đã vào Cinnamon sau giai đoạn màn hình đen kéo dài trong QEMU TCG. VM hiển thị cửa sổ driver và Kho ứng dụng khi khởi động. Nhật ký có lỗi IBus cần rà lại, Fcitx5 chạy, chưa thử gõ Lotus. 24/24 kiểm tra phiên Live đạt trong dev21-live-check.log. Có 8 đường dẫn ảnh, 44 mục duyệt, cấu hình lưới 69/100. Đã thấy menu chuột phải thanh tác vụ, thử chọn đơn và nhấp đúp biểu tượng Tệp, kiểm tra menu tệp không có xóa vĩnh viễn và xác nhận nội dung tệp QA trong Thùng rác. Cut và Copy vẫn bằng tiếng Anh. Thấy lời nhắc tháo đĩa và VM tắt sau Enter. Bằng chứng artifacts/qa/dev21-*.png. Chưa thử cài, reboot, BIOS, phần cứng hoặc phục hồi tệp trên bản này.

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

Chưa xác nhận sửa lỗi Quay lại trong trình cài, tên EFI, nháy khi tắt hoặc tự cài codec bổ sung. Chỉ ẩn các lối vào Phòng Máy, chưa gỡ thành phần dùng chung. Sidebar dùng tính năng ổ đĩa của Nemo. Chưa thay toàn bộ icon hay sắp xếp lại mọi menu. Cấu hình cá nhân cũ được ưu tiên. Không kèm Wine, bộ cài Windows hoặc Bridge lab9. Dùng gói thử riêng cho Preview 6 bên dưới.

## Bridge lab9.1 riêng cho Preview 6 đã cài

Không dùng gói lab9 cũ do lỗi CRLF. Gói artifacts/customos/NOVIRA-Bridge-lab9.1-Preview6.zip có SHA256 bdc4a560af6dd25c08c2b9d6b4cd2846e2a83f8dd1e1d0086082ddd31fadc562.
Đã kiểm tra ZIP, bash -n, --verify, bốn phiên bản gói P6 và từ chối DEB bị sửa.
Giải nén trong Home trên máy thử có điểm khôi phục. Đọc THU-PREVIEW6.txt và chạy bash preview6.sh bằng tài khoản thường. Cần mạng tải Wine. Không dùng bản Live hoặc dữ liệu thật. Chưa thử cài lab9 và chạy EXE/MSI trên P6. Chưa duyệt bảo mật.
