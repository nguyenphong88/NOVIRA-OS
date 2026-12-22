# Thử khôi phục Zalo trên Preview 10 R3B

Ngày 18/12/2026, chúng tôi ghi nhận biểu tượng Zalo biến mất khỏi khay hệ thống. Sau khi khởi động lại, mở từ Desktop hoặc Start vẫn không thấy cửa sổ, bấm thêm thì báo bận. Chưa có chẩn đoán từ máy thật. Không suy ra phiên bản Wine trên máy đó từ thông báo.

## Đối chứng trên dev33

Dùng bản cài [R3B](novira-preview10-r3b.md), BIOS, WHPX, 2 vCPU, 4 GiB, không card mạng. Dùng tài khoản thử. Tách riêng môi trường Wine 11.7 của lần thử trước, giữ hai lối tắt. Nhấp đúp đúng ZaloSetup 26.11.12 trong Nemo, chọn **Tiếp tục** trên lab12.20. Quan sát thiếu dấu .zalo117, CrBrowserMain ở trạng thái Z, CrGpuMain và wineserver64 còn chạy, khóa thư mục bận. Đã xác minh SHA-256 của Zalo.exe trong thư mục Zalo-26.11.12, phân biệt với trình khởi động và tiện ích chụp màn hình cùng tên.

Tắt hẳn, bật lại từ đĩa ảo không gắn CD. Nhấp đúp biểu tượng Desktop. Khi hộp xác nhận Wine 9 đang mở, khóa rảnh. Sau khi xác nhận, không có cửa sổ Zalo, tiến trình và khóa lặp lại như trên. Lần nhấp đúp thứ hai báo bận. Bridge dùng flock trên thư mục. Không có lý do xóa tệp khóa hoặc buộc dừng toàn bộ Wine. Trạng thái bận không chứng minh có ứng dụng ở khay.

## Bản thử sau cài đặt

- Gói Bridge từ nhánh riêng, mã c1cd859 và báo cáo 1c1968a. Đã kiểm tra SHA-256 và đối chiếu 11 tệp với mã nguồn. Không nhập nhánh, không thay ISO. Nút cài cho đúng bộ cài đã ghim chọn Wine 11.7, GDI và phông mở. Không tự gán dấu 11.7 cho dữ liệu cũ.
- Đọc [hướng dẫn sử dụng](../../custom/zalo-recovery/README.md). Công cụ chạy với tài khoản thường, chỉ chấp nhận đúng cặp phiên bản, dùng kiểm tra của Bridge cho runtime và tệp đã cài. Không đi theo liên kết thư mục. Chỉ đổi tên sau xác nhận và kiểm tra lại mã băm, định danh thư mục, khóa và đích trống. Giữ nguyên dữ liệu ở cùng ổ. Chưa hỗ trợ nhập dữ liệu, hoàn tác sau khi tạo môi trường mới hoặc tài khoản Zalo thật.
- Dựng bằng lệnh dưới từ thư mục gốc, dùng thư mục đích mới. Công cụ chuyển qua serial chỉ dành cho dev33 đang chạy bản cài và đã đăng nhập tài khoản qa. Nó chỉ chuyển hai DEB đã ghim và kiểm tra băm, không cài.

      python -B custom/zalo-recovery/build.py PATH_TO_LAB12_21_DEB artifacts/customos/R3B-Zalo-lab21
      python -B tools/customos/qa-r3b-zalo-transfer.py

| Tệp | SHA-256 |
| --- | --- |
| novira-windows-bridge_0.1~lab12.21_amd64.deb | 57c3fc26a2696b45d0ea832103471d35b4573a493e4a936ba6c943c015149555 |
| novira-zalo-recovery_0.1~lab1_amd64.deb | 15e1f3f3a403354cfa3a2072eb7fe79575209145ca68f94203e5d4dedc73b48f |
| NOVIRA-R3B-Zalo-lab12.21.zip | 968ee5275543f5b9eeda565676420d146d7047a67bba78a0700510dd45a63dd0 |

## Kết quả với hai DEB

Đã cài bằng dpkg trong guest, dpkg --audit không báo lỗi. Chạy python3 -I với test_recovery.py trong guest đạt 8/8, gồm đổi tên và hoàn tác trên dữ liệu giả. Kiểm tra thực tế khi Wine 9 vẫn giữ khóa báo busy. Sau reboot, lab12.21 chặn lối tắt cũ thiếu dấu. Mở Kiểm tra Zalo từ Start nhận archive. Gõ đường dẫn qua Ctrl+L cho kết quả setup, thư mục vẫn còn. Chọn trực tiếp tệp trong Downloads nhận saved. Trình cài mở lại từ Nemo cho chọn Wine 11.7 và cài thông thường. Ảnh kiểm tra lưu cục bộ trong artifacts/qa/p10/ với tiền tố r3-33-z-.

**Cài xong chưa ổn định.** Sau khi chọn tiếng Việt, có lúc chỉ thấy nền xanh, sau đó có cửa sổ trắng. Khi chuyển sang tty3 để kiểm tra, có thông báo systemd[2659] Caught SIGSEGV, core dump failed và Freezing execution. Không chuyển lại màn hình được. Dev33 không phản hồi powerdown và Ctrl+Alt+Delete, bộ đếm I/O đứng ở 5167865856 byte đọc và 3043451392 byte ghi. Đã kết thúc đúng QEMU dev33 bằng QMP quit. Không coi đây là lần tắt sạch, không quy nguyên nhân cho Zalo, Wine hoặc WHPX. Xem ảnh ps21 và acpi21.

**Mở từ Desktop sau lần bật lại**. Bản cài vào được Cinnamon, lối tắt cũ vượt kiểm tra tệp và nhận Wine 11.7. Chọn Mở ngoại tuyến. Quan sát màn hình đăng nhập tiếng Việt, báo không có mạng (ảnh coldlaunch21 và offline21). Không có QR khả dụng, không đăng nhập. Chưa kiểm tra lại trên chiếc máy gặp lỗi ban đầu. Không thay thế bản nháp GitHub.

**Mở từ Start**. Ctrl+Q ở cửa sổ trên, đợi 42 giây rồi tìm Zalo trong Start. Chọn Mở ngoại tuyến, quan sát lại màn hình đăng nhập tiếng Việt sau khoảng 26 giây (ảnh start21 và startoffline21). Các khoảng chờ này là thông số thử, chưa đo thời gian tối thiểu. Đã gửi ghi nhận cho nhóm Bridge độc lập để đối chứng lỗi sau cài. Bản thử không đạt điều kiện phát hành.
