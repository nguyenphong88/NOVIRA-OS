# NOVIRA 0.1 Preview 5 · Thử Live USB ngoại tuyến

Chỉ dùng trên máy thử. Để mạng ngắt, tránh mở phân vùng dữ liệu, nhập tài khoản thật, ký số hoặc chạy bộ cài bên ngoài. Chưa duyệt bảo mật hoặc cài lên máy chính. Dùng USB trống đã sao lưu vì thao tác ghi ảnh sẽ xóa nội dung USB.

## Kiểm tra trước khi ghi

Trong thư mục chứa ISO và SHA256SUMS, chạy PowerShell nếu muốn kiểm tra bằng dòng lệnh.

```powershell
$name = 'NOVIRA-0.1-preview5-cinnamon-amd64.iso'
$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $name).Hash.ToLowerInvariant()
if ((Get-Content SHA256SUMS) -cnotcontains "$hash  $name") { throw 'Sai SHA-256, dừng ghi USB' }
$hash
```

Đối chiếu thêm với mã nhận trực tiếp từ người dựng. Dùng công cụ ghi ISO quen thuộc, kiểm tra tên và dung lượng USB đích trước khi xác nhận. Chọn USB từ menu khởi động một lần. Giữ nguyên thiết lập bảo mật máy.

## Thứ tự thử

1. Chọn dòng khởi động NOVIRA đầu tiên. Nếu màn hình đen, ghi nhận cấu hình GPU và thử lại với NOVIRA (compatibility mode). Khi vào Cinnamon, bỏ qua biểu tượng cài đặt. Live có thể tự đăng nhập nên chưa đánh giá được màn hình đăng nhập sau cài đặt.
2. Kiểm tra tỷ lệ logo, hình nền, thanh tác vụ, Start, tìm kiếm và đổi giao diện sáng/tối. Thử Super+E, Super+R, Super+D, Super+I, Super+mũi tên, Ctrl+Shift+Esc và Super+Shift+S.
3. Mở Nemo, tạo và đổi tên một thư mục thử trong phiên Live bằng F2. Thử nhập “Tiếng Việt có dấu” trong trình soạn thảo, kiểm tra chuyển Anh/Việt. Mở App Center ngoại tuyến, kiểm tra danh mục. Bản này chưa tích hợp Windows Bridge, Wine hoặc thư viện Microsoft.
4. Tắt máy từ menu, theo dõi nháy hình và chỉ rút USB khi hệ thống yêu cầu hoặc máy đã tắt. Nếu gặp lỗi, ghi model máy, CPU, GPU, RAM, chế độ boot, độ phân giải, bước xảy ra và thời lượng. Che thông tin cá nhân trong ảnh hoặc video.

## Giới hạn

Đối chiếu manifest 2.077 gói với dữ liệu Noble lưu từ [lần đánh giá Preview 4](../security/preview4-patch-review.md) cho 432 gói dưới ngưỡng phiên bản, 1.556 gói chưa có quy tắc phù hợp. Đây là các mục cần rà soát. Chưa xác nhận CVE áp dụng, lưu lượng ra ngoài, quyền riêng tư hoặc độ an toàn của từng ứng dụng. Cần đánh giá lại hệ đã cài và bản phát hành cuối.
