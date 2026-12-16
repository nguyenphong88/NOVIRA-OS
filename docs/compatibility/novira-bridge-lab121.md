# Bridge lab12.1 • Preview 7 và 8

Dành riêng cho lần thử trên máy đã cài NOVIRA. Không giải nén bộ cài vào thư mục tài liệu quan trọng. Không dùng dữ liệu cá nhân. Phiên X11 dùng chung. Prefix không phải sandbox bảo mật. Phiên bản này không cung cấp Internet cho ứng dụng Windows.

## Gói

| Vật phẩm | SHA-256 |
| --- | --- |
| novira-windows-bridge.deb | 54f160e96bf6f21df263e853a1aec38465ba945bcf81d20badbb05776eaa5701 |
| NOVIRA-Bridge-lab12.1-Preview7.zip | e588dc251e614219a15bd0b6a5081316640b8f1546bd5a257254a694a2270722 |
| NOVIRA-Bridge-lab12.1-Preview8.zip | 3f0ee54967083127a9a3c05a84b9e77192fa01a17fc67945efe315f4a9744e96 |

Trình kiểm tra mỗi ZIP dùng đúng các phiên bản gói nền trên ISO. Cùng DEB, script khác nhau. Đọc THU-PREVIEW trong ZIP. Trên máy thử đã có lab9.1, đóng ứng dụng, sao lưu prefix và tạo điểm khôi phục đã kiểm tra, sau đó giải nén đúng ZIP và chạy `bash preview7.sh --upgrade` bằng tài khoản thường trên Preview 7. Script dừng nếu APT định thay đổi gói khác. Trên Preview 8 mới cài dùng `bash preview8.sh`. Đọc danh sách gói trước khi xác nhận. Chưa kiểm thử nâng cấp trực tiếp trên máy thật.

## Hành vi

- Không tạo lối tắt cho thư viện Microsoft được nhận diện theo SHA-256 hoặc mẫu tên bộ cài. Tên chỉ được dùng để loại khỏi luồng lối tắt, không cấp quyền chạy.
- Ứng dụng được nhận diện tạo mục Start và lối tắt Desktop khi Desktop là thư mục cục bộ hợp lệ. Không ghi đè lối tắt của người dùng. Nếu có mục Start mà thiếu Desktop, dùng Quản lý để tạo lại. So sánh các EXE mới trước và sau cài đặt trong Program Files, Program Files (x86) và AppData/Local/Programs. Giới hạn độ sâu và số tệp. Không tự chọn nếu có nhiều ứng viên. Bộ cài tùy chỉnh, portable hoặc tên lạ có thể cần chọn EXE chính thủ công.
- Visual C++ v14 dùng bộ cài cục bộ 14.52.37025 đúng SHA-256 cho x86 hoặc x64 trong prefix của ứng dụng. Không kèm phần mềm Microsoft. DirectX June 2010, .NET Framework 3.5 SP1 và 4.8 chỉ kiểm tra nhận dạng. Không kích hoạt mscoree hoặc tự tải gói.
- Báo cáo máy thật Preview 7 lab9.1, UltraViewer 6.6.133 vi FAILED tại 117:206, ExtractTemporaryFile với tên rỗng. Danh sách phụ thuộc hiển thị .NET 2.0 và SP2. [Microsoft xác nhận .NET 3.5 SP1 đầy đủ chứa 2.0 SP2](https://www.microsoft.com/en-us/download/details.aspx?id=25150). Chưa tái hiện lỗi bộ cài trên VM. Mạng bị cách ly và mscoree bị tắt. Không thể khẳng định cài thư viện sẽ khắc phục. Chưa hỗ trợ truy cập từ xa.

## Kiểm thử

- 50 bài mã Python qua trên Linux Live. Windows 45 qua, 5 bỏ qua. Cả hai ZIP đã đối chiếu nội dung, script --verify đúng SHA-256 trong VM. Đã loại bản thử sai mã hóa nhãn tiếng Việt và dựng lại DEB, kiểm tra Comment[vi] trong tệp đóng gói. Kiểm tra GUI lab12 bằng GTK thực trên Live đã đổi qua cả năm lựa chọn và đóng, không chạy bộ cài. Lab12.1 cần thử toàn bộ luồng từ Nemo.
- Thử riêng WineHQ 11.0.0.0~noble-1, kiểm tra InRelease và SHA-256 trong artifacts/qa/wine11. Wine 11 không đi kèm lab12.1. Không đăng nhập, không dùng tài liệu hoặc giao tiếp với tài khoản thật. tools/customos/qa-wine11-zalo.py dùng mã lab11.2 và cùng bộ cài Zalo 26.11.12. Giải nén riêng gói Wine và thư viện i386 trên RAM của dev23. Lần đổi CD đầu đọc nhầm cache cũ và bị chặn bởi SHA-256. Sau khi tháo cả hai điểm gắn của CD thử, băm lại toàn bộ thành công.
- Trình cài Zalo kết thúc mã 0. Khởi động lại EXE x86 SHA-256 7d5e8900760f998ae965294ae86c434d27b254fcdba668a84c3d7ec176890641. Lần đầu Wine 11 không có GL32, cửa sổ 420×644 ở trạng thái IsUnMapped, không thấy cửa sổ dùng được sau 10 phút. Không thấy stack overflow của Wine 9, có lỗi OpenGL, EGL và dịch vụ mạng Chromium. Dừng riêng lần thử này trước khi thêm đồ họa. Chưa chứng minh lỗi gốc trên máy thật.
- Đã chạy tools/customos/qa-lab12-picker.py với ứng dụng và module giải nén từ chính DEB lab12.1. GTK_PICKER_OK cho năm lựa chọn và đóng bằng Cancel. Hai script Preview 7 và 8 đã qua kiểm tra cú pháp và --verify khi đặt cạnh đúng DEB. Cài nâng cấp máy thật và toàn bộ luồng từ Nemo vẫn chưa thử.

- Lần 2 có GL32 và llvmpipe LLVM 20.1.2, vẫn thiếu libEGL.so.1, cửa sổ không hiện sau 10 phút. Lần 3 đã thêm libegl1, libegl-mesa0, libwayland-egl1 i386 có mã băm khớp kho Ubuntu. Sau hơn 12 phút wmctrl và ảnh dev23-w11-egl-result.png vẫn không có cửa sổ Zalo sử dụng được. Dịch vụ mạng Chromium báo lỗi và khởi động lại. Kết luận FAILED cho mở ứng dụng trên dev23 TCG ngoại tuyến. Không xác định được nguyên nhân duy nhất. Không thử đăng nhập. Bằng chứng lọc ở artifacts/qa/dev23-w11-results.log. Lần tới cần kiểm tra riêng đồ họa và tiến trình Chromium trên máy thử không có dữ liệu thật.
