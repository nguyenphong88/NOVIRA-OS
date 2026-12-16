# NOVIRA Preview 9 · bản thử Bridge

Mục tiêu là thử từ Live và sau khi cài trên máy thử. Không dùng để làm việc với dữ liệu thật. Gói Bridge là bản thử. Không đăng nhập tài khoản thật hoặc dùng hồ sơ thuế, sổ kế toán hay USB Token thật. Hệ thống vẫn cần xác minh độc lập trước khi phát hành. Không công bố ISO.

## Theo dõi tích hợp

- Nhánh desktop cục bộ ghép checkpoint 0f5311f của task Bridge tại 5bcd411. Không lấy thay đổi đang dở từ dev23. Dùng customos-desktop-defaults 0.1.10~dev1 với tám ảnh 4K, lịch âm tùy chọn, lịch sử thông báo, tìm kiếm và thẻ ổ đĩa. Chưa xác nhận tất cả hoạt động sau khi cài.
- Wine 9.0~repack-4build3 của Ubuntu trên amd64 và i386, các gói đồ họa i386 gồm GL, EGL, Mesa DRI và Vulkan loader. Không kèm bộ cài Windows, Winetricks, bộ thư viện hay phông Microsoft. Bridge có tùy chọn cài VC++ v14 từ tệp người dùng đưa vào với SHA-256 được ghim. Các mục .NET và DirectX trong trình quản lý chỉ đối chiếu tệp. Không cam kết mọi ứng dụng Windows chạy được.
- APT thử trong VM customos-builder với lớp OverlayFS riêng, không có mạng. 292 giao dịch cục bộ gồm 153 nâng cấp và 139 cài mới, không gỡ gói. Danh sách đã duyệt bằng SHA-256 `a52fb584de44af00c9d626ddeed679b4e5a1c820c2d3bcc6521b76297b08a8c5`. Hash ba đĩa, gói, số lượng mục và giới hạn đường dẫn trong tools/customos/guest-p9-runtime.sh. Đĩa QA chỉ cấp các DEB đã duyệt.
- Nguồn lab12.4 trên builder ban đầu tạo thư mục share và tệp menu với quyền 0775/0664 vì umask 002. So sánh từng tệp, không khác nội dung. Dựng lại với umask 022 được DEB trùng từng byte gói của task Bridge, SHA-256 `6900114d8b624f9a33ae99beb892d3f630ebb1124df76818ca5b1599f5061c46`. Giai đoạn cuối dùng gói này, kiểm tra quyền và tệp trên hệ thống đích. Không phân phối gói thử trung gian.
- Bộ kiểm thử Linux trên builder chạy 63/63 cho Bridge, 36/36 cho desktop, gồm mẫu Applet gốc và UHD. Các lần thiếu mẫu thử, mẫu sai phiên bản và lỗi thiếu gi trên Windows đã được kiểm tra lại bằng bộ dữ liệu đúng trên Linux. Đây là kiểm thử mã.

## Dùng thử sau khi xác minh ảnh

1. Sao lưu trước. Ưu tiên Live trên máy thử riêng. Không chọn xóa đĩa có dữ liệu. Thử cài mới chỉ trên ổ trống dành cho thử nghiệm. Không coi Live hoặc máy ảo là bằng chứng mọi máy thật đều hoạt động.
2. Với tài khoản mới, nhấp đúp EXE hoặc MSI trong Tệp. Bridge phải hiện tên, SHA-256 và hộp thoại xác nhận mặc định Hủy. Nếu hiện Wine trực tiếp, dừng thử. Chọn **Cài đặt / chạy** cho bộ cài, **Chạy portable** chỉ cho EXE độc lập một tệp. Lần đầu phải tạo môi trường riêng. Kiểm tra lại ứng dụng từ Start và Desktop sau khi thoát.
3. Từ Start → NOVIRA Windows Bridge có thể quản lý môi trường và khôi phục liên kết nhấp đúp. Không tự xóa prefix. Lối tắt có thể cần lựa chọn thủ công nếu không tìm được EXE chính. Thư viện không cần lối tắt.
4. Bridge dùng màn hình X11 chung với phiên Linux, có giới hạn truy cập nhưng không bảo đảm an toàn cho mã lạ. Mạng bên trong Bridge bị cách ly. Không dùng bản này để đăng nhập Zalo, tải thành phần từ trong bộ cài hoặc giao dịch trực tuyến. Cần phân biệt cài tệp, mở cửa sổ, đăng nhập và dùng được chức năng nghiệp vụ.

## Đối chiếu cách cài trên Pop!_OS

Mô tả [video TuTaEcos, mục Zalo từ phút 20:25](https://www.youtube.com/watch?v=KYYLKnYNCXc&t=1225s) đề cập phông Microsoft và tiếng Việt. [Tài liệu lệnh của tác giả](https://docs.google.com/document/d/16yF-8sTiR2Dcn_pcq-eSIHPRZmP8WJae9hYCv8QyTDo) dùng WineHQ Devel, Wine32, Winetricks. Chưa có nguồn hình hoặc phụ đề để xác nhận từng mục chọn. Không sao chép hướng dẫn tải Zalo qua bên thứ ba. [Một thử nghiệm trên Mint](https://tinhte.vn/thread/cai-zalo-tren-linux-moi-nhat.4126063/) dùng 11.7, lưu ý đồ họa trên X11. Chọn 11.7 để đối chứng riêng, không suy ra số phiên bản trong video.

Đã kiểm tra chữ ký InRelease WineHQ Noble ngày 12/12/2026, fingerprint D43F640145369C51D786DDEA76F1A20FF987672F. Đối chiếu tên, kiến trúc, phiên bản và SHA-256 ba gói 11.7~noble-1 với chỉ mục. Đĩa do tools/customos/qa-p9-media.py tạo chỉ để thử ngoại tuyến, tuyệt đối không phát hành. Thử trên dev25 đã cài bằng tools/customos/qa-p9-zalo.py, giữ prefix riêng và xác nhận từng bước. Mở cửa sổ và dùng ứng dụng bằng WineHQ Devel vẫn NOT RUN. HTKK, iTaxViewer và MISA SME đang thiếu bộ cài đã xác minh và các điều kiện thử chức năng.

## Nhật ký thử 17/12/2026

- Cấu hình đủ 292 gói từ đĩa đã pin, dpkg --audit rỗng. Có cảnh báo ghi log PTY và đọc đường dẫn APT đã cách ly trong chroot. Không kết nối kho trực tuyến. Log riêng apply.log lưu bên ngoài image. Sau giao dịch, danh sách initramfs có scripts/casper và 365 PNG NOVIRA.
- Giữ mã băm sau khi dpkg-deb hoàn tất. Lần đầu thử lớp tạm dừng vì lấy nhầm SHA-256 lúc đang ghi DEB desktop. Dựng lại độc lập hai lần, đối chiếu bằng cmp và SHA-256 `664b50de4799f8e12589b9229aebcb3c0715b317022f9a2462c8bf642cad479c`. Dùng đúng gói cho cả hai lớp thử và đóng ISO.
- guest-p9.sh smoke trong lớp tạm, Xvfb, tài khoản thường mới. Hai tệp 7-Zip 26.06 x64 EXE/MSI đúng SHA-256. GIO chọn novira-windows-bridge.desktop, hộp thoại GTK thật hiện đúng tên và SHA, mặc định Hủy. Đã gửi Hủy cho cả hai, khôi phục liên kết rồi bật lại thành công. Không chạy payload. Các cảnh báo FUSE, XKB và D-Bus của phiên thử không làm hỏng phép thử này. Tệp QA và người dùng tạm không được đưa vào lớp đóng gói.
- Task độc lập bàn giao 7862b44, không đổi mã gói so với 0f5311f. Trên dev23 thử với Wine 11.0 riêng, shortcut giữ tên và icon, ứng dụng đối chứng x86/x64 gõ tiếng Việt thành công khi có XIM. Zalo đã cài nhưng kiểm thử mở lại 720 giây FAILED, không có cửa sổ hiển thị trong hai chuỗi 49 và 34 mẫu chồng thời gian. Đã chuyển yêu cầu thử WineHQ Devel cho task riêng. Không coi các kết quả này là thử trên Preview 9.
