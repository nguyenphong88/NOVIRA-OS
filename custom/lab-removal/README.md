# Preview 7 · bỏ Phòng Máy khỏi ISO

Chạy sau bước cài gói desktop, chỉ trên cây dựng ISO dùng một lần.

```sh
python3 custom/lab-removal/stage.py --rootfs "$WORK_DIR/squashfs"
python3 -B -m unittest discover -s custom/lab-removal
```

Phòng Máy thuộc gói dùng chung caramos-ota. Đối chiếu 15 SHA-256 từ SquashFS
Preview 6 với mã trong packages/caramos-ota. Xóa launcher đã ẩn, lệnh, phiên
tự khởi động, hai unit systemd và toàn bộ mã riêng của ứng dụng. Bỏ đúng một
action PolicyKit. Giữ nguyên các action khác, lịch sử migration, cơ sở dữ liệu
dpkg, các gói dùng chung, icon chủ đề và dữ liệu cá nhân.

Nếu có dữ liệu cấu hình phòng máy, timer đã bật, mã thay đổi hoặc tệp lạ
trong thư mục ứng dụng thì dừng trước khi thay đổi. Để khôi phục, dựng lại
từ cây gốc. Cài lại caramos-ota có thể khôi phục tệp, vì vậy phải chạy lại
bước kiểm tra sau thay đổi gói và giữ kênh cập nhật CaramOS cách ly.
Danh sách tệp dpkg vẫn phản ánh nội dung DEB ban đầu.
