# Đăng nhập NOVIRA

## Bật hoặc tắt đăng nhập tự động

1. Mở Start, tìm **Màn hình đăng nhập** (Login Window). Xác nhận quyền quản trị.
2. Chọn **Người dùng** (Users). Trong phần **Đăng nhập tự động** (Automatic login), nhập tên đăng nhập cục bộ, không dùng tên hiển thị.
3. Chọn thời gian chờ bằng 0 giây để vào thẳng Desktop. Đóng cửa sổ và khởi động lại để kiểm tra.
4. Để tắt, xóa tên trong phần đăng nhập tự động và khởi động lại. Không cần xóa tài khoản hoặc đổi mật khẩu.

Giữ yêu cầu đăng nhập trên máy công cộng, máy dùng chung, máy có dữ liệu cá nhân hoặc nghiệp vụ. Khi bật tự đăng nhập, người có máy có thể mở phiên của bạn sau khi khởi động. Giữ mật khẩu để quản trị và mở khóa. Ổ đĩa được mã hóa vẫn có thể yêu cầu mở khóa trước khi Linux khởi động. Công cụ LightDM cảnh báo tự đăng nhập không hoạt động với thư mục cá nhân mã hóa. Kho khóa của ứng dụng cũng có thể hỏi mật khẩu.

## Phạm vi kiểm thử

Preview 4 có lightdm-settings 2.1.1, LightDM 1.30.0 và Slick Greeter 2.2.6. Xác nhận tên trình cài đặt hệ thống và các trường trong mã đã cài trên dev14. Tham khảo [cấu hình LightDM](https://github.com/ubuntu/lightdm/blob/main/data/lightdm.conf). Không đưa người dùng thử nghiệm hay chính sách tự đăng nhập vào ảnh ISO.

Thử trên dev15, đĩa con UEFI ngoại tuyến của dev14. Áp dụng riêng cấu hình do greeter.py tạo từ mẫu Preview 4. Ảnh artifacts/qa/dev15-login-centered.png xác nhận hình nền Hạ Long, khung ở giữa và ẩn hostname tại 1280×800. Chưa có avatar tròn lớn, chưa thử nhiều người dùng hoặc nhiều màn hình. Chưa đóng gói lại ISO.

### Bằng chứng VM ngày 13/12/2026

- Bật trên dev15 bằng cấu hình thử LightDM riêng, không sửa mật khẩu, PAM hoặc quyền sudo. Khởi động lại vào thẳng Cinnamon. `dev15-auto2.png` và `p4-dev15-login.log` xác nhận phiên X11 dùng lightdm-autologin.
- Super + L, sau đó Shift hiện ô xác thực. Đã dùng mật khẩu QA mở khóa thành công. Xem `dev15-auth-lock.png` và `dev15-unlocked.png`. loginctl trả LockedHint=no khi màn hình chờ hoạt động, cần kiểm tra riêng đồng bộ trạng thái khóa với logind. Không kết luận về các cơ chế khóa khác.
- Đã gỡ cấu hình thử và khởi động lại LightDM. Tài khoản vẫn có mật khẩu, khung đăng nhập xuất hiện lại trong `dev15-optout-confirm.png`. Chưa thử nhập và lưu qua giao diện lightdm-settings. Tên CustomOS QA trong ảnh là tên hiển thị tài khoản thử.
