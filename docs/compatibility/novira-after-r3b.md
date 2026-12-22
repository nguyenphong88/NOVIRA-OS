# Thử nghiệm sau Preview 10 R3B · 18/12/2026

Đây là các thử nghiệm riêng trên hệ đã cài. Chưa có ISO chứa toàn bộ thay đổi. Không thay bản nháp phát hành.

## Đăng nhập

Dùng [Slick Greeter 2.2.6](https://github.com/linuxmint/slick-greeter/tree/d1f81b4406d5a756d2274c3dbbbd39bd1bd0f6d4) GPL-3.0-only của Linux Mint. [Bộ dựng](../../custom/branding/login/build.sh) kiểm tra SHA-256 của nguồn và 24 gói công cụ Noble trước khi dùng. Hai tệp slick-greeter.vala và user-list.vala giữ nguyên từng byte. Trình chọn người dùng gọi lại cơ chế có sẵn. Không giả lập PIN, không đổi PAM, không nới quyền đọc thư mục cá nhân.

Trên dev33 chạy R3B đã cài, 1280×800, LightDM hiển thị tài khoản QA, hình thay thế khi không đọc được .face và ô Mật khẩu. Đăng nhập thành công vào Cinnamon. Gỡ đúng gói novira-login bằng dpkg --purge trong VM thử, khởi động lại LightDM sau khi đóng phiên, xác nhận tệp 98-novira-login.conf biến mất và giao diện cũ trở lại. Không khởi động lại LightDM khi còn công việc chưa lưu.

Bằng chứng cục bộ trong `artifacts/qa/p10/` gồm `next-login-novira.png`, `next-novira-auth.png` và `next-greeter-back.png`. Hai lần đổi tài khoản ở góc dưới trái trong `next-switched.png` và `next-returned.png` dùng chế độ thử với người dùng giả, chưa xác minh nhiều tài khoản thật. Có cảnh báo GTK về kích thước lúc khởi tạo và đổi tài khoản trong chế độ thử. Kiểm tra tiếp màn 4:3, màn nhỏ, bàn phím, trợ năng, mật khẩu sai và chính sách ẩn người dùng.

- Gói đã thử `login4/novira-login_0.1~qa1_amd64.deb` có SHA-256 `92615820f2a1787e56c3baf2c3ffb8186dba58204b8326c86656777655645011`.
- Dựng lại cho cùng tệp thực thi `fb2579e4ca48bc5e59aa5e6ddaafbba8734edd8df3f5c35cb755f06243dbe66b`. Thời gian đóng gói làm thay đổi hash DEB.
- Gói thử phụ thuộc đúng slick-greeter 2.2.6+zena. Trước khi đưa vào ISO cần thử nâng cấp và cách chuyển về greeter của Mint để tránh giữ lại bản vá. Chưa đưa vào danh sách OTA.

Dựng lại trên máy Linux cô lập bằng tài khoản thường. Đặt archive đã kiểm tra và các tệp tên <package>.deb theo ubuntu-noble.sha256 trong AUDIT, đặt ROOT là cây hệ nền ngoại tuyến và OUT là đường dẫn chưa tồn tại.

```sh
python3 -IB -m unittest discover -s custom/branding/tests -p test_novira_login_package.py
bash custom/branding/login/build.sh "$AUDIT/source.tar.gz" "$AUDIT" "$ROOT" "$OUT"
```

## Desktop và hiệu năng

Đã thử từng thành phần tạm thời trên dev33. Nemo tìm được tệp Zalo trong Downloads, nút tải lại có trên thanh công cụ và có thể chọn Làm mới bằng chuột phải Desktop. Còn cảnh báo g_object_weak_unref khi kích hoạt tìm kiếm. Chưa thử ổ rời và mạng. Xem next-finalsearch.png, next-searchfinalhit.png và next-deskrefresh.png.

Trình cài đặt giao diện được chạy thử bằng GTK với đường dẫn tạm. Đổi nhiều lần giữa 100% và 125%, thanh tác vụ từ 40 lên 50 px, không thấy cắt biểu tượng. Tự động trở lại 100% trên VM. Xem next-page125.png và next-125bis.png. Các mức 100, 110, 125, 150% điều chỉnh chữ và thanh tác vụ mặc định. Chưa xác nhận tình trạng giật trong WordCraft trên laptop.

Dev33 WHPX x86-64 BIOS, 2 vCPU, RAM 4 GiB, nhân 6.14.0-37-generic, không NIC. Lấy trung bình mỗi giây, RAM dùng bằng MemTotal trừ MemAvailable. Log JSON tại artifacts/qa/p10. Swap trống 5855,99 MiB, gồm ZRAM zstd 2.053.111.808 byte.

| Log | Bắt đầu (Unix) | Tình huống | Giây | Dùng MiB | MemAvailable MiB | CPU |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| next-standard | 1797595179 | Nemo và App Center | 12 | 1024,52 | 2891,96 | 0% |
| next-lite | 1797595200 | Cùng ứng dụng, Lite | 12 | 1032,76 | 2883,71 | 0,132% |
| next-closed | 1797595934 | Còn hộp thoại App Center | 20 | 1055,90 | 2860,57 | 0,075% |
| next-idle | 1797596039 | Đã đóng ứng dụng | 20 | 987,43 | 2929,04 | 0,075% |

Lite hạn chế ảnh xem trước và hiệu ứng. Mẫu ngắn chưa cho thấy giảm RAM hay CPU. Cần đo lặp lại cùng khối lượng công việc và xác minh trên máy tham chiếu.

## Gói và cập nhật

Bốn gói nội bộ ở artifacts/customos/after-r3b-internal có SHA256SUMS đã đối chiếu. Desktop 0.1.12~dev1, catalog 0.1.4~dev1, UI 0.1.8~dev1 và update-isolation 0.1.2~dev1. Trên builder8 chạy đủ nguồn ở 7effeda và App Center 2ff73bb, 42/42 bài App Center và 20/20 bài update-isolation đạt. Lượt builder7 thiếu một số tệp upstream. Kiểm thử APT cần Linux. Ba bài kiểm tra nguồn và đóng gói đăng nhập đạt trên host với archive đã ghim.

- Hệ nền và driver qua Mint/Ubuntu. R3B vẫn có caramos-ppa.sources. Trên bản sao, đã tách hai lần rồi so sánh sau hoàn tác. Danh sách URI còn Mint Zena, Ubuntu Noble và Lotus. Phải xử lý sáu gói Fcitx5 +caramos1 và fastfetch 2.71.0-0caramos1 mà vẫn giữ được bộ gõ. Đo lại lưu lượng cài UEFI và sau reboot. Chưa cập nhật toàn bộ hệ nền.
- App Center đã đối chiếu phiên bản, kiến trúc, checksum và chữ ký danh sách checksum chính thức của ArtCraft Launcher 0.21.0-1 và Mister Download Manager 0.6.0. Chưa thử cài, mở hoặc nâng cấp hai bản này. Chạy `python3 -IB tools/customos/check-update-inputs.py --apps-only` để đối chiếu lại hai tag. Khi có cây tích hợp trong VM dựng kết nối được tới nguồn đã duyệt, chạy lại với `--root "$ROOT"` thay cho --apps-only. Nếu có thay đổi cần duyệt và dựng lại, lệnh này chỉ kiểm tra.
- NOVIRA có trình kiểm tra theo yêu cầu, không chạy nền. Dự kiến dùng kho APT tĩnh qua HTTPS trên GitHub Pages. Chưa triển khai Pages hay cấp khóa. Cần /etc/novira/ota.json với url và channel cùng /usr/share/keyrings/novira-archive.gpg do root quản lý. Đã thử kho tạm có InRelease ký và DEB thử, từ chối thiếu chữ ký hoặc dữ liệu sửa đổi. Chỉ mô phỏng APT. Chưa cho cài, chưa kiểm thử Timeshift, quay lui, chống phát lại và nâng cấp thật.
- Bridge ở nhánh riêng. Theo biên bản 5d08e0f trên codex/novira-bridge, lab12.22 lỗi quyền tệp, lab12.23 đã thử chuẩn bị Wine Mono sau xác nhận cho HTKK 5.8.6 và TCSOFT CRM 5.0.8 trên dev26 P9. Lần mở HTKK từ Desktop gặp màn đen, chưa kết luận nguyên nhân. Đã tìm thấy import VC++ v14 trong thành phần x86 của MISA. Chưa suy ra đầy đủ thư viện, chưa cài tự động VC++ hay .NET Framework, chưa gộp vào ảnh.

## Bàn giao NOV-004 · 2b9fd80

Điều phối đọc hai biên bản và tự đối chiếu gói amd64 lab12.23 trong worktree Bridge. Kích thước 39.036 byte và SHA-256 `7f1df07105e8334a75bbe788ae89ca3a74b498c8de168b5eb49899d56cc33c8c` khớp. Việc kiểm tra 11 tệp, 133 bài Linux và kết quả bên dưới do nhóm Bridge thực hiện trên môi trường riêng, chưa lặp lại trên R3B.

- HTKK mở từ Start lưu được hồ sơ giả và xuất XML 3.602 byte. Không ký hoặc nộp. Hai lần thử Telex đều còn nguyên phím gõ. Chưa thử in. Lần thử từ Desktop làm phiên VM mất phản hồi, cần xác minh trạng thái đĩa trước khi tiếp tục.
- iTaxViewer tự thoát. Cần thử lại với bộ đếm mới phân biệt XML do HTKK xuất và mẫu kiểm soát. CRM DEMO lỗi SQL. Chưa đủ điều kiện tích hợp lab12.23 hoặc phân phối bộ nhớ đệm thư viện.

### Bổ sung 2cc9b74 · lab12.24

Đã đối chiếu 39.492 byte và SHA-256 `81baee457bfb6c4f67dd198645f227ff83867f3e59875c3364be7c5283bd90a9` của DEB amd64. Mã chỉ lấy biểu tượng lối tắt mới từ MSI CRM 5.0.8 khi khớp cả bộ cài, tệp thực thi và biểu tượng. Giữ lối tắt cũ. Lỗi SQL vẫn mở. Chưa cài gói này trên VM. Thử nghiệm Nemo ở trên thuộc lab12.23.

Theo bàn giao, dev26 đang tạm dừng qua QMP sau khi không phản hồi. Giữ nguyên máy ảo cho đến khi phương án khôi phục được phê duyệt. Không dùng máy này để thử đăng nhập.

Tiếp theo thử nâng cấp greeter trên bản sao, kiểm tra các gói thay thế PPA, rồi chạy lại rà soát [trước phát hành](../security/novira-release-review.md) trên đúng ISO và hệ đã cài.
