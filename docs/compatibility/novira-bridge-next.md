# Windows Bridge • thử nghiệm dev23

Máy thử Live Preview 7 chạy QEMU TCG 2 vCPU, RAM 8 GiB, không có card mạng, chỉ dùng dữ liệu giả. Kết quả này không đại diện cho hệ đã cài, máy thật hoặc cấu hình đích 4 GiB. Không đưa bộ cài ứng dụng hay đĩa thử vào ISO.

## Cách tái hiện

1. Dùng cấu hình `-BridgeLiveLab` trên dev23 mới khởi động. Chỉ chạy với tài khoản Live thường. Kiểm tra mã băm đĩa từ máy điều khiển. Trên guest dùng `qa-wine11-stage.sh base`. Sau khi giải nén, kiểm tra và tháo cả điểm gắn tự động của đĩa NOVIRA_BRIDGE nếu có. Giữ nguyên đĩa khởi động.
2. Đổi đĩa lab10 sang GL32 sau khi kiểm tra điểm gắn. Chạy `bash stage-gl.sh gl`, tháo điểm gắn tự động của GL32 nếu có, đổi GL32 sang EGL32 rồi chạy `bash stage-gl.sh egl`. Các script giải nén trong Home của Live, không cài các gói này lên hệ thống.
3. Dùng `qmp.py --port 58243 package-media artifacts/qa/customos-packages-wine11.iso`, chạy `qa-wine11-stage.sh wine`. Dùng hai lệnh riêng `python3 qa-wine11-zalo.py init` và `python3 qa-wine11-zalo.py install`. Lệnh install cũ không gắn bộ thư viện đồ họa. Biến thể `python3 -IB zalo-default.py --confirm-install-gl` dùng chính bộ cài và prefix thử, kiểm tra X11, thêm GL/EGL32, Vulkan loader 32-bit và Mesa phần mềm trong môi trường của bộ cài. Chỉ thử khi đã xác minh trạng thái trước đó. Không đăng nhập.
4. Chạy `python3 observe-zalo.py` trong phiên X11 rồi `python3 zalo-default.py --confirm-local-test`. So với [lần 3](novira-bridge-lab121.md), bỏ riêng cờ `--disable-gpu` của ứng dụng. Vẫn dùng Mesa phần mềm, WineHQ 11, Bridge lab11.2 trích từ đĩa thử, mạng bị cách ly, X11 được dùng chung. Không tắt cơ chế bảo vệ của Chromium. Theo dõi cửa sổ đã hiển thị, kiểm tra trực quan và ghi nhận trạng thái tiến trình. Vai trò tiến trình chỉ là gợi ý khi thấy đối số tương ứng. Lấy mẫu định kỳ có thể bỏ sót tiến trình ngắn.

| Đĩa QA chỉ đọc | SHA-256 |
| --- | --- |
| customos-packages-bridge32.iso | cdac2d81f99fab922f4bb40bc142da7025481d1a2ccc0b43bab6eb15782905b8 |
| customos-packages-wine11.iso | 3e11503a848336aeb89fafa7f0c601f1becbbd2ca6f0485b189e84c63b3e7599 |
| customos-packages-gl32.iso | dfd409b46395d73ff200383d4a5311b9b987b29ea9dd8190863c4f87d70a8df9 |
| customos-packages-egl32.iso | 779f1dbe327699333108cddeab5f84d73c65b55c52fb413f682c050d59f96e51 |

## Kết quả dev23

- Bằng chứng lọc trong `artifacts/qa/dev23-next-results.log`. Tổng cộng 249 gói nền, 40 gói trên đĩa GL32, 3 gói EGL32 và 5 tệp trên đĩa Wine 11 qua kiểm tra SHA-256. Chỉ giải nén gói cần dùng, không cài APT. Wine 11.0, ZaloSetup-26.11.12.exe dài 213 516 168 byte, SHA-256 `dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8`.
- Khi init không có DISPLAY, loader báo chờ quá hạn và lỗi tải kernel32.dll. Bridge chờ wineserver hoàn tất, sau đó kiểm tra đủ 6 tệp ở system32 và syswow64. Lệnh init trả 0. Cài bằng lệnh install cũ lần này thất bại, bwrap trả 255, Python trả 1. Không tìm thấy Zalo.exe. Có lỗi nạp libvulkan.so.1 và nodrv_CreateWindow. [Lần trước](novira-bridge-lab121.md) đã cài được. Chưa chứng minh nguyên nhân chênh lệch.
- Kiểm tra lại trước lần có GL32, tài khoản Live sở hữu .Xauthority quyền 0600, DISPLAY=:0. Cửa sổ gốc X11 1280×800 IsViewable, cả bên ngoài và khi gọi xwininfo với runner Bridge. Điều này không tự chứng minh rằng Wine đã tạo được cửa sổ ứng dụng.
- Lần cài thứ hai nạp GL32, EGL32 và libvulkan.so.1 ngay từ lúc cài. Thấy hộp ngôn ngữ (một số chữ tiếng Việt hiển thị thành ô vuông) và tiến trình cài đặt. Ảnh `dev23-next-zinst-dialog.png`, `dev23-next-zinst-progress2.png`, `dev23-next-zinst-progress4.png`. Sau khoảng 20 phút, mã thoát 0 nhưng log cuối có `Unhandled page fault` ở luồng 011c. Tìm thấy launcher 778 280 byte, EXE chính 136 638 504 byte và tệp phụ plugins/capture/Zalo.exe 591 984 byte. Không suy ra một thư viện riêng lẻ đã khắc phục sự cố, lần thử dùng lại prefix sau lần lỗi.
- Chạy lại EXE chính Zalo-26.11.12/Zalo.exe x86 SHA-256 `7d5e8900760f998ae965294ae86c434d27b254fcdba668a84c3d7ec176890641`, bỏ cờ --disable-gpu. Giới hạn 720 giây **bao gồm** kiểm tra tệp và chuẩn bị Wine. Mẫu đầu của tiến trình Zalo.exe tại giây 275, sau đó CrBrowserMain. Log có nodrv_CreateWindow, WSALookupServiceBegin và `Unhandled exception 0x80000003` luồng 0024. Ảnh `dev23-next-zapp-exception.png` không có giao diện Zalo. Không gán nguyên nhân cho chế độ ngoại tuyến hoặc đồ họa chỉ từ các dòng log này.
- **FAILED** cho mở ứng dụng trong điều kiện trên. `timeout 720s` trả 124. Từ 22:26:18 đến 22:38:18 giờ guest, 53 mẫu xwininfo, 0 lỗi lấy mẫu, 0 cửa sổ đúng bộ lọc tên và lớp Zalo ở trạng thái IsViewable. CrBrowserMain còn ở mẫu giây 709. Ảnh `dev23-next-zapp-final.png`, wmctrl và quan sát GUI cũng không thấy ứng dụng. Không đăng nhập. Không chuyển thay đổi cờ GPU sang gói Bridge. Cần thử trên môi trường riêng có đồ họa và thời gian thực thi đại diện hơn, xác minh độc lập đường hiển thị Wine trước lần chạy lại.

### Tắt máy ảo

Đã yêu cầu `systemctl poweroff` trong guest. Sau Esc, ảnh `dev23-next-shutdown-status.png` cho thấy hai dòng lỗi tháo /cdrom và thông báo không mở được /dev/sr1, /dev/sr2. Phiên này có hai đĩa QA thay đổi trong lúc chạy bên cạnh đĩa khởi động. Không xác định nguyên nhân hoặc phạm vi ảnh hưởng. QMP báo khay ide0-cd0 của Preview 7 đã mở. Không thấy dòng nhắc tháo đĩa trên console khi đó. Gửi Enter rồi xác nhận QEMU PID 12852 đã thoát. Không dùng kết quả này để nghiệm thu shutdown.

## Mã Bridge thử riêng

Gói riêng `artifacts/bridge-next/novira-windows-bridge.deb`, phiên bản `0.1~lab12.2`, 17 142 byte, SHA-256 `87429ec4549c6ff9a01e477a14fc9d14e78ed4bcc4425c2bba82e0b280001c22`. Trên dev23, 54/54 bài kiểm thử Linux qua trước khi dựng gói bằng `SOURCE_DATE_EPOCH=1797206400 bash build.sh`. Trên Windows, 47 qua, 7 bỏ qua. Đã so sánh launcher và runtime_catalog.py trong DEB với mã nguồn, kiểm tra Comment[vi], tên gói, phiên bản và SHA-256 khi chép ra ngoài VM. Chưa cài hoặc nâng cấp. Các script ZIP và ISO giữ nguyên bản lab12.1 đã khóa.

GTK_PICKER_OK cho năm lựa chọn khi chạy hộp thoại Thư viện từ chính DEB đã giải nén. Dùng qa-lab12-picker.py thay đường dẫn tới check122/usr trong RAM. Kết thúc bằng Hủy, không chạy bộ cài thư viện.

- Trước khi xác nhận EXE, đọc trường CLR Runtime Header theo [Microsoft PE Format](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format) trong cùng dữ liệu dùng để băm. Có cảnh báo khi tệp khai báo CLR và mscoree đang tắt. Không kết luận phiên bản .NET, không đoán phụ thuộc nằm trong MSI hoặc bộ cài tự giải nén. Không tự tải hay kích hoạt thư viện. Chỉ hai gói VC++ v14 đúng mã băm được chạy trong luồng Thư viện.
- Trong thời gian một lệnh Wine đang chạy, dùng khóa thư mục Linux để tránh khởi động thêm wineserver cùng prefix qua một lần mở khác của Bridge. Khóa không chặn lệnh Wine ngoài Bridge, không bao trùm khoảng nghỉ giữa hai lệnh và không xóa dữ liệu.

## Ứng dụng nghiệp vụ

- [Cổng hỗ trợ của Cục Thuế](https://dichvucong.gdt.gov.vn/tthc/trogiup/views) dẫn tới Fshare cho HTKK và iTaxViewer. Công cụ tra cứu không mở được hai liên kết tải. Chưa xác minh bộ cài, không lấy tệp từ trang tổng hợp. Khi có bản đã xác minh, kiểm tra riêng tờ khai giả lưu và mở lại trong HTKK, sau đó đọc bản XML giả bằng iTaxViewer. Không dùng token, ký hoặc nộp tờ khai.
- [Hướng dẫn cài SME 2026](https://helpsme.misa.vn/2026/kb/cai_dat/) đề cập .NET Framework 4.6.2. [Hướng dẫn SQL Server](https://helpsme.misa.vn/2026/kb/tu-dong-cai-dat-sql-server-tuong-thich-theo-he-dieu-hanh/) mô tả việc chọn phiên bản SQL theo Windows. Cần kiểm thử độc lập chạy giao diện, kết nối dữ liệu thử, lưu và mở lại sổ giả, sao lưu và khôi phục có kiểm tra. Chưa thử MISA trên Bridge, chưa có bằng chứng tương thích cho các ứng dụng kế toán khác.
- Không tích hợp vào ISO ở mốc này.
