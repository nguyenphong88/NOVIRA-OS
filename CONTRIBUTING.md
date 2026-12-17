# Đóng góp cho NOVIRA

[English](CONTRIBUTING_EN.md) · [Quy tắc ứng xử](CODE_OF_CONDUCT.md) · [Việc đang làm](TASKS.md)

Một báo cáo có cách tái hiện rõ ràng thường giúp ích hơn một danh sách lỗi dài. Nếu bạn gặp lỗi khi mở ứng dụng, hãy cho biết bạn mở từ Start, từ Desktop hay từ tệp cài đặt. Ba cách đó có thể dẫn đến ba kết quả khác nhau.

## Góp kết quả thử nghiệm

Bạn có thể bổ sung kết quả vào tài liệu tương ứng trong [docs/compatibility](docs/compatibility/) và gửi một pull request. Với kết quả chưa có tài liệu riêng, tạo tệp Markdown ngắn trong cùng thư mục.

- Ghi phiên bản NOVIRA, tên ứng dụng và phiên bản của ứng dụng.
- Cho biết bạn chạy từ USB hay ổ đã cài, máy thật hay máy ảo. Nếu liên quan đến hiển thị, ghi cả độ phân giải và mức thu phóng.
- Liệt kê các bước để người khác thử lại, điều bạn mong đợi và điều thực sự xảy ra.
- Dùng dữ liệu mẫu. Đọc lại nhật ký và ảnh trước khi gửi. Bỏ tên tài khoản, đường dẫn riêng, số giấy tờ và thông tin đăng nhập.

Nếu phát hiện vấn đề có thể làm lộ dữ liệu, đừng đăng chi tiết nhạy cảm trong pull request công khai. Hãy liên hệ riêng với người duy trì NOVIRA qua kênh đã xác minh.

## Lấy mã nguồn

```bash
git clone --recurse-submodules https://github.com/nguyenphong88/NOVIRA-OS.git
cd NOVIRA-OS
git submodule status
```

Chỉ cần đọc tài liệu hoặc sửa câu chữ thì bạn có thể dùng trình soạn thảo trên GitHub. Nếu thay đổi mã, hãy tạo một nhánh riêng từ nhánh mặc định của NOVIRA.

| Nội dung | Nơi bắt đầu |
| --- | --- |
| Start, thanh tác vụ và Nemo | [custom/desktop](custom/desktop/) |
| Nhận diện, đăng nhập và khởi động | [custom/branding](custom/branding/) |
| Danh mục hiển thị | [Quy tắc chọn ứng dụng](custom/app-center/src/customos_policy.py) |
| Trình cài và thiết bị | [custom/installer](custom/installer/) và [custom/drivers](custom/drivers/) |
| EXE và MSI | [custom/windows-bridge](custom/windows-bridge/) |
| Dựng và kiểm tra ảnh cài đặt | [tools/customos](tools/customos/) |

## Kiểm tra thay đổi

Ví dụ, khi sửa Start hoặc danh mục ứng dụng, chạy từ thư mục gốc trên Linux với Python 3 và các thành phần cần cho từng bộ thử.

```bash
python3 -m unittest discover -s custom/desktop/tests -p 'test_start_menu.py'
python3 -m unittest discover -s custom/app-center/tests
git diff --check
```

Một số phép thử cần tệp mẫu lấy từ bản dựng. Ghi rõ bước bị bỏ qua hoặc thiếu đầu vào. Nếu sửa trình cài, EFI hay cách tắt máy, hãy dùng máy ảo với đĩa thử riêng. Không gắn ổ vật lý. Các lệnh dựng hệ nền trong Makefile chưa bao gồm toàn bộ bước tích hợp NOVIRA.

## Gửi thay đổi

Chọn **nguyenphong88/NOVIRA-OS** làm kho đích trong [Pull requests](https://github.com/nguyenphong88/NOVIRA-OS/pulls). GitHub có thể gợi ý kho gốc của bản fork. Hãy kiểm tra lại kho đích và chọn nhánh mặc định của NOVIRA trước khi gửi.

Mỗi đề xuất nên giải quyết một vấn đề. Mô tả thay đổi theo góc nhìn người dùng, cách bạn kiểm tra và điều còn chưa chắc chắn. Giữ [ghi công và giấy phép](LICENSES.md). Không đưa ISO, đĩa máy ảo, khóa ký, bộ cài thương mại hoặc nhật ký cá nhân vào Git.
