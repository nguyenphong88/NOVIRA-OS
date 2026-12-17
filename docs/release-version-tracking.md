# Theo dõi phiên bản NOVIRA

Tên bản người dùng đang thử và phiên bản từng gói phục vụ hai việc khác nhau. Ví dụ, khi báo lỗi mở ứng dụng Windows, hãy ghi cả **NOVIRA 0.1 Preview 9** và **Windows Bridge lab12.4**. Nếu đã thay gói Bridge sau khi cài máy, ghi phiên bản đang chạy.

## Khi chuẩn bị bản thử

1. Ghi mốc mã nguồn, phiên bản các gói được chọn và những thay đổi so với bản trước. Kiểm tra tên hiển thị trong [cấu hình nhận diện](../custom/branding/brand.json).
2. Dựng một ISO có tên riêng. Lưu nhật ký, SHA-256, danh sách gói và thông tin môi trường thử. Không thay một ISO đã gửi bằng tệp khác cùng tên.
3. Thử Live, cài đặt, tháo bộ cài, khởi động lại từ ổ đã cài và tắt máy. Ghi rõ đâu là kết quả trên máy ảo, đâu là kết quả trên máy thật.
4. Cập nhật [tiến độ](../PROGRESS.md), [nhật ký thay đổi](../CHANGELOG.md) và [việc cần làm](../TASKS.md). Tách riêng kết quả thử gói lẻ từ sau khi dựng ISO.

## Trước khi phát hành

Đối chiếu bản cuối với [điều kiện của 0.1](../ROADMAP.md) và [yêu cầu kiểm tra bảo mật](security/novira-release-review.md). Việc đăng mã nguồn lên GitHub không tự động phát hành ảnh cài đặt.

Các quy ước OTA của dự án gốc được giữ trong [hồ sơ lịch sử](upstream/CaramOS-release-version-tracking.md) để tra cứu khi cần đối chiếu mã kế thừa.
